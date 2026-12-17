#!/usr/bin/env python3
"""
music_tagger_z.py - Music Tagger Z (single-file edition)

Writes Title, Album, Album Artist and Artist(s) metadata into music files,
guessing the title and artist from the FILENAME so you only have to review
and fix what was detected wrong before saving.
Escreve Titulo, Album, Artista do Album e Artista(s) nos arquivos de musica,
adivinhando titulo e artista pelo NOME DO ARQUIVO; voce so revisa e corrige o
que foi detectado errado antes de salvar.

Run / Executar:
    python music_tagger_z.py                  # GUI
    python music_tagger_z.py --extract-icons DIR

Supported formats / Formatos: MP3, FLAC, OGG (Vorbis/Opus), M4A/MP4, WMA

How the files are protected / Como os arquivos sao protegidos
--------------------------------------------------------------
Nothing is ever written to the original file directly:
  1. The file is copied to a hidden temporary file in the same folder.
  2. The tags are written to that COPY only.
  3. The copy is verified: it must re-open, keep the same duration / sample
     rate / channels / cover art, contain the tags you asked for and - for
     MP3, FLAC and M4A - its raw audio data must be byte-for-byte identical
     (SHA-256) to the original's.
  4. Optional: the original is copied to "_tag_backups/<date_time>/".
  5. Only then is the copy swapped in over the original (atomic rename).
If any step fails, the original is left exactly as it was.
Only the four fields above are touched; cover art, lyrics, track numbers,
ReplayGain, etc. are preserved. Empty fields are never written.

Linux/BigLinux note: the GUI uses Tk composition (self.root = tk.Tk()) instead
of subclassing tk.Tk, like the other Z-suite apps.
"""

import os
import re
import sys
import shutil
import base64
import io
import hashlib
import zlib
import struct
import queue
import threading
import subprocess
import datetime
import configparser
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from collections import Counter, OrderedDict
from pathlib import Path

# -- Optional mutagen (required for reading / writing tags) -------------------
try:
    import mutagen
    from mutagen.mp3 import MP3
    from mutagen.id3 import ID3, ID3NoHeaderError, TIT2, TALB, TPE1, TPE2, APIC
    from mutagen.flac import FLAC, Picture
    from mutagen.oggvorbis import OggVorbis
    from mutagen.oggopus import OggOpus
    from mutagen.mp4 import MP4, MP4Cover
    from mutagen.asf import ASF
    _MUTAGEN_OK = True
except ImportError:
    _MUTAGEN_OK = False

# -- Optional Pillow (only used for the cover preview when hovering a row; without it
#    PNG / GIF covers still show, JPEG ones need Pillow) -----------------------------
try:
    from PIL import Image as _PILImage
    _PIL_OK = True
except ImportError:
    _PIL_OK = False

APP_VERSION = "1.0"
SUPPORTED_EXTS = (".mp3", ".flac", ".ogg", ".oga", ".opus", ".m4a", ".mp4", ".wma")
BACKUP_DIR_NAME = "_tag_backups"
FIELDS = ("title", "artists", "album", "albumartist")
TREE_COLUMNS = ("play", "file", "title", "artists", "album", "albumartist", "cover", "status")
PATTERN_KEYS = ("auto", "artist_title", "title_artist", "title_only")


# -- Built-in application icon -------------------------------------------------
# Embedded so the icon is "built-in" both when running from source and inside
# the frozen PyInstaller executable (no external asset file needed).
#   _ICON_SVG        - vector source, used for the Linux icon
#   _ICON_ICO_ZB64   - multi-resolution Windows .ico (16..256 px), zlib-compressed
#                      + base64. EVERY size is a classic BMP/DIB entry (not
#                      PNG-compressed) because PyInstaller's Windows icon
#                      embedding silently fails on PNG-compressed entries.
#   _ICON_PNG64_B64  - 64x64 PNG, used for the live Tk window / taskbar icon
_ICON_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="256" height="256">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#7C6AF7"/>
      <stop offset="100%" stop-color="#F76AC8"/>
    </linearGradient>
  </defs>
  <rect x="16" y="16" width="224" height="224" rx="54" fill="url(#bg)"/>
  <ellipse cx="82" cy="150" rx="25" ry="18" transform="rotate(-22 82 150)" fill="#FFFFFF"/>
  <ellipse cx="148" cy="134" rx="25" ry="18" transform="rotate(-22 148 134)" fill="#FFFFFF"/>
  <rect x="101" y="62" width="11" height="86" fill="#FFFFFF"/>
  <rect x="167" y="46" width="11" height="86" fill="#FFFFFF"/>
  <polygon points="101,62 178,44 178,70 101,88" fill="#FFFFFF"/>
  <polygon points="150,196 172,172 226,172 226,224 172,224" fill="#1F1F2E" stroke="#FFFFFF" stroke-width="4" stroke-linejoin="miter"/>
  <circle cx="206" cy="198" r="6" fill="#FFFFFF"/>
</svg>"""

_ICON_PNG64_B64 = (
    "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"
)

_ICON_ICO_ZB64 = (
    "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"
    "Sm//H9wVUYY="
)


def _apply_window_icon(root: "tk.Tk") -> None:
    """Set the live window/taskbar icon from the embedded PNG, best-effort."""
    try:
        icon_img = tk.PhotoImage(data=base64.b64decode(_ICON_PNG64_B64))
        root.iconphoto(True, icon_img)
        root._icon_ref = icon_img   # keep a reference alive (Tk needs this)
    except Exception:
        pass


# =============================================================================
#  Text helpers
# =============================================================================

def _natural_key(s: str):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", s)]


def _clean_spaces(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def split_artists(text: str) -> list:
    """'A; B' -> ['A', 'B'] (case-insensitive de-duplication, order kept)."""
    out, seen = [], set()
    for part in re.split(r"[;\n\x00]+", text or ""):
        p = part.strip()
        if p and p.lower() not in seen:
            seen.add(p.lower())
            out.append(p)
    return out


def join_artists(lst) -> str:
    return "; ".join(lst)


def _canon(s: str) -> str:
    """Separator-insensitive form used to compare artist lists after a
    round-trip (ID3v2.3 stores several artists as 'A/B')."""
    return re.sub(r"[;/\x00\s]+", "", s or "").lower()


# =============================================================================
#  Filename guessing
# =============================================================================

_JUNK_RE = re.compile(
    r"\s*[\(\[\{]\s*(?:official\s+(?:music\s+)?(?:video|audio|lyric\s+video|visuali[sz]er)"
    r"|lyrics?(?:\s+video)?|audio|video|hd|hq|4k|mv|visuali[sz]er)\s*[\)\]\}]\s*$",
    re.I)
_FEAT_RE = re.compile(r"\s+(?:feat\.?|ft\.?|featuring)\s+", re.I)
_SPACED_SEP_RE = re.compile(r"\s+[-\u2010-\u2015\u2212~]\s+")
_NUM_PUNCT_RE = re.compile(r"^\s*\d{1,3}\s*[-._)\]]\s*(?=\S)")      # "01 - ", "01. ", "01_"
_NUM_SPACE_RE = re.compile(r"^\s*\d{1,3}\s+(?=\S)")                 # "01 Title"
_DISC_TRACK_RE = re.compile(
    r"^(?P<rest>.*?)[\s_-]*(?:disc|cd)[\s_-]*(?P<disc>\d+)[\s_-]*track[\s_-]*(?P<track>\d+)\s*$",
    re.I)


def _detect_space_numbers(stems) -> bool:
    """True when most files start with 'NN ' (track-number prefix without a
    punctuation separator), so it is safe to strip it from all of them."""
    stems = list(stems)
    if len(stems) < 2:
        return False
    hits = sum(1 for s in stems if _NUM_SPACE_RE.match(s.replace("_", " ")))
    return hits >= 2 and hits / len(stems) >= 0.6


def _prep(stem: str, strip_space_num: bool):
    """-> (clean string without track number, parts split on ' - ')."""
    had_us = "_" in stem
    s = _clean_spaces(stem.replace("_", " ")) if had_us else _clean_spaces(stem)
    s2 = _NUM_PUNCT_RE.sub("", s, count=1)
    if s2 == s and strip_space_num:
        s2 = _NUM_SPACE_RE.sub("", s, count=1)
    s = s2.strip() or s
    parts = _SPACED_SEP_RE.split(s)
    if len(parts) == 1 and had_us and s.count("-") == 1:      # "Artist_Name-Song_Title"
        a, b = s.split("-")
        if a.strip() and b.strip():
            parts = [a.strip(), b.strip()]
    return s, [p.strip() for p in parts if p.strip()]


def resolve_order(stems, order: str, strip_space_num: bool) -> str:
    """Turn 'auto' into 'artist_title' or 'title_artist' by looking at the whole
    batch: the segment that repeats across files is the artist."""
    if order != "auto":
        return order
    firsts, lasts, n = Counter(), Counter(), 0
    for st in stems:
        _, parts = _prep(st, strip_space_num)
        if len(parts) == 2:
            firsts[parts[0].lower()] += 1
            lasts[parts[1].lower()] += 1
            n += 1
    if n >= 2 and max(lasts.values()) > max(firsts.values()) and max(lasts.values()) >= max(2, n * 0.5):
        return "title_artist"
    return "artist_title"


def guess_from_filename(stem: str, order: str = "artist_title",
                        strip_space_num: bool = False, clean_junk: bool = True) -> dict:
    """Guess {'title', 'artists', 'album'} from a filename (no extension).
    'order' must already be resolved ('artist_title' | 'title_artist' | 'title_only')."""
    res = {"title": "", "artists": "", "album": ""}

    m = _DISC_TRACK_RE.match(stem)                    # "<Album>_Disc_1_Track_4"
    if m:
        res["title"] = f"Track {int(m.group('track'))}"
        res["album"] = _clean_spaces(m.group("rest").replace("_", " "))
        return res

    s, parts = _prep(stem, strip_space_num)
    title, artist = s, ""
    if len(parts) >= 2 and order != "title_only":
        if order == "title_artist":
            title, artist = " - ".join(parts[:-1]), parts[-1]
        else:
            artist, title = parts[0], " - ".join(parts[1:])
    if clean_junk:
        prev = None
        while prev != title:
            prev = title
            title = _JUNK_RE.sub("", title)
    if artist:
        names = [n.strip() for n in _FEAT_RE.split(artist) if n.strip()]
        artist = join_artists(split_artists("; ".join(names)))
    res["title"] = title.strip() or s
    res["artists"] = artist
    return res


# =============================================================================
#  Tag reading
# =============================================================================

class TagWriteError(Exception):
    pass


def _kind_of(audio):
    if not _MUTAGEN_OK or audio is None:
        return None
    if isinstance(audio, MP3):
        return "mp3"
    if isinstance(audio, FLAC):
        return "flac"
    if isinstance(audio, (OggVorbis, OggOpus)):
        return "ogg"
    if isinstance(audio, MP4):
        return "mp4"
    if isinstance(audio, ASF):
        return "asf"
    return None


def _joined(vals) -> str:
    return "; ".join(str(v).strip() for v in (vals or []) if str(v).strip())


def read_tags(path) -> dict:
    """-> {'kind','title','artists','album','albumartist','length'} (strings)."""
    audio = mutagen.File(str(path))
    kind = _kind_of(audio)
    if kind is None:
        raise ValueError("unsupported or unreadable audio file")
    t = audio.tags
    if kind == "mp3":
        def g(fid):
            fr = t.get(fid) if t is not None else None
            return [str(x) for x in fr.text] if fr is not None else []
        vals = (g("TIT2"), g("TPE1"), g("TALB"), g("TPE2"))
    elif kind in ("flac", "ogg"):
        vals = tuple(list(audio.get(k, [])) for k in ("title", "artist", "album", "albumartist"))
    elif kind == "mp4":
        vals = tuple(list(t.get(k, [])) if t is not None else []
                     for k in ("\xa9nam", "\xa9ART", "\xa9alb", "aART"))
    else:   # asf
        vals = tuple([str(v) for v in (t.get(k, []) if t is not None else [])]
                     for k in ("Title", "Author", "WM/AlbumTitle", "WM/AlbumArtist"))
    return {
        "kind": kind,
        "title": _joined(vals[0]), "artists": _joined(vals[1]),
        "album": _joined(vals[2]), "albumartist": _joined(vals[3]),
        "length": float(getattr(audio.info, "length", 0.0) or 0.0),
        "art": _art_count(audio, kind),
    }


# =============================================================================
#  Cover preview (read-only helpers for the hover popup)
# =============================================================================

def _asf_picture_data(raw: bytes):
    """Image bytes of a WMA WM/Picture value: type(1) size(4) mime\\0 desc\\0 data."""
    if len(raw) < 5:
        return None
    size = struct.unpack("<I", raw[1:5])[0]
    pos = 5
    for _ in range(2):                      # mime type, description: UTF-16LE ending in 00 00
        while pos + 1 < len(raw) and raw[pos:pos + 2] != b"\x00\x00":
            pos += 2
        pos += 2
    return raw[pos:pos + size] or None


def _any_cover(audio, kind):
    """The front cover if there is one, otherwise the first picture of any type."""
    data = _front_cover(audio, kind)
    if data:
        return data
    try:
        t = audio.tags
        if kind == "mp3":
            for fr in t.getall("APIC"):
                return bytes(fr.data)
        elif kind == "flac":
            for pic in audio.pictures:
                return bytes(pic.data)
        elif kind == "ogg":
            for raw in audio.get("metadata_block_picture", []):
                try:
                    return bytes(Picture(base64.b64decode(raw)).data)
                except Exception:
                    continue
        elif kind == "asf":
            for attr in (t.get("WM/Picture", []) if t is not None else []):
                data = _asf_picture_data(bytes(attr.value))
                if data:
                    return data
    except Exception:
        pass
    return None


def _read_cover_bytes(path):
    """Open the file read-only and return its cover image bytes (None if it has none)."""
    audio = mutagen.File(str(path))
    kind = _kind_of(audio)
    return _any_cover(audio, kind) if kind else None


def _cover_photo(data: bytes, box: int):
    """Cover bytes -> (tk.PhotoImage no bigger than box x box, original width, height).
    With Pillow any format works; without it only PNG / GIF (Tk's own decoders)."""
    if _PIL_OK:
        im = _PILImage.open(io.BytesIO(data))
        w, h = im.size
        try:
            im.draft("RGB", (box * 2, box * 2))         # JPEG: decode at reduced size (fast)
        except Exception:
            pass
        im.load()
        im = im.convert("RGBA" if im.mode in ("P", "PA", "LA", "RGBA") else "RGB")
        resample = getattr(_PILImage, "Resampling", _PILImage).LANCZOS
        im.thumbnail((box, box), resample)
        buf = io.BytesIO()
        im.save(buf, "PNG")
        return tk.PhotoImage(data=buf.getvalue()), w, h
    photo = tk.PhotoImage(data=data)                    # TclError for JPEG etc.
    w, h = photo.width(), photo.height()
    step = -(-max(w, h) // box)
    if step > 1:
        photo = photo.subsample(step)
    return photo, w, h


# =============================================================================
#  Safe tag writing
# =============================================================================

def _art_count(audio, kind) -> int:
    try:
        t = audio.tags
        if kind == "mp3":
            return len(t.getall("APIC")) if t is not None else 0
        if kind == "flac":
            return len(audio.pictures)
        if kind == "ogg":
            return len(audio.get("metadata_block_picture", []))
        if kind == "mp4":
            return len(t.get("covr", [])) if t is not None else 0
        if kind == "asf":
            return len(t.get("WM/Picture", [])) if t is not None else 0
    except Exception:
        pass
    return 0


MAX_COVER_BYTES = 20 * 1024 * 1024


def _probe_image(data: bytes):
    """-> (mime, width, height, bits per pixel) for a JPEG or PNG. Anything else (or a
    damaged header) raises ValueError('img_err_type') - the text key shown to the user."""
    try:
        if data[:8] == b"\x89PNG\r\n\x1a\n" and data[12:16] == b"IHDR":
            w, h = struct.unpack(">II", data[16:24])
            bits, ctype = data[24], data[25]
            chans = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}.get(ctype, 3)
            if w and h:
                return "image/png", w, h, bits * chans
        elif data[:3] == b"\xff\xd8\xff":
            i, n = 2, len(data)
            while i + 4 <= n:
                if data[i] != 0xFF:
                    i += 1
                    continue
                marker = data[i + 1]
                if marker == 0xFF:                              # fill byte
                    i += 1
                    continue
                if marker in (0x01, 0xD8) or 0xD0 <= marker <= 0xD7:   # no length field
                    i += 2
                    continue
                if marker in (0xD9, 0xDA):                      # end / scan data before any SOF
                    break
                if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):   # a SOFn header
                    prec = data[i + 4]
                    h, w = struct.unpack(">HH", data[i + 5:i + 9])
                    comps = data[i + 9]
                    if w and h:
                        return "image/jpeg", w, h, prec * comps
                    break
                i += 2 + struct.unpack(">H", data[i + 2:i + 4])[0]
    except (struct.error, IndexError):
        pass
    raise ValueError("img_err_type")


def _read_image(path) -> dict:
    """Load a cover image file -> {'name','data','mime','w','h','depth'}.
    ValueError carries a GUI text key; OSError is a normal read failure."""
    path = Path(path)
    if path.stat().st_size > MAX_COVER_BYTES:
        raise ValueError("img_err_big")
    data = path.read_bytes()
    mime, w, h, depth = _probe_image(data)
    return {"name": path.name, "path": str(path), "data": data, "mime": mime,
            "w": w, "h": h, "depth": depth}


def _picture_block(cv: dict):
    pic = Picture()
    pic.type = 3                                   # front cover
    pic.mime = cv["mime"]
    pic.desc = ""
    pic.width, pic.height, pic.depth = cv.get("w", 0), cv.get("h", 0), cv.get("depth", 0)
    pic.data = cv["data"]
    return pic


def _front_cover(audio, kind):
    """The bytes of the file's front-cover picture (None if it has none)."""
    try:
        t = audio.tags
        if kind == "mp3":
            for fr in t.getall("APIC"):
                if fr.type == 3:
                    return bytes(fr.data)
        elif kind == "flac":
            for pic in audio.pictures:
                if pic.type == 3:
                    return bytes(pic.data)
        elif kind == "ogg":
            for raw in audio.get("metadata_block_picture", []):
                try:
                    pic = Picture(base64.b64decode(raw))
                except Exception:
                    continue
                if pic.type == 3:
                    return bytes(pic.data)
        elif kind == "mp4":
            covers = t.get("covr", []) if t is not None else []
            if covers:
                return bytes(covers[0])
    except Exception:
        pass
    return None


def _hash_range(f, start: int, end: int) -> str:
    h = hashlib.sha256()
    f.seek(start)
    remaining = end - start
    while remaining > 0:
        chunk = f.read(min(1 << 20, remaining))
        if not chunk:
            break
        h.update(chunk)
        remaining -= len(chunk)
    return h.hexdigest()


def _mp3_audio_hash(path):
    size = os.path.getsize(path)
    with open(path, "rb") as f:
        head = f.read(10)
        start = 0
        if len(head) == 10 and head[:3] == b"ID3":
            sz = (head[6] & 0x7F) << 21 | (head[7] & 0x7F) << 14 | (head[8] & 0x7F) << 7 | (head[9] & 0x7F)
            start = 10 + sz + (10 if head[5] & 0x10 else 0)       # +10 if a footer is present
        end = size
        if size >= 128:
            f.seek(size - 128)
            if f.read(3) == b"TAG":                                # trailing ID3v1 is ignored
                end = size - 128
        return _hash_range(f, start, end) if start <= end else None


def _flac_audio_hash(path):
    with open(path, "rb") as f:
        if f.read(4) != b"fLaC":
            return None
        while True:
            h = f.read(4)
            if len(h) < 4:
                return None
            last, length = h[0] & 0x80, int.from_bytes(h[1:4], "big")
            f.seek(length, 1)
            if last:
                break
        start = f.tell()
        return _hash_range(f, start, os.path.getsize(path))


def _mp4_audio_hash(path):
    size, pos, found = os.path.getsize(path), 0, False
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while pos < size:
            f.seek(pos)
            hdr = f.read(8)
            if len(hdr) < 8:
                break
            asz, typ, hlen = int.from_bytes(hdr[:4], "big"), hdr[4:8], 8
            if asz == 1:
                asz, hlen = int.from_bytes(f.read(8), "big"), 16
            elif asz == 0:
                asz = size - pos
            if asz < hlen:
                return None
            if typ == b"mdat":
                found = True
                h.update(_hash_range(f, pos + hlen, pos + asz).encode())
            pos += asz
    return h.hexdigest() if found else None


def _audio_hash(path, kind):
    try:
        if kind == "mp3":
            return _mp3_audio_hash(path)
        if kind == "flac":
            return _flac_audio_hash(path)
        if kind == "mp4":
            return _mp4_audio_hash(path)
    except Exception:
        return None
    return None


def _copy_file(src: Path, dst: Path) -> None:
    """Copy contents, then metadata best-effort (some NTFS/exFAT/FUSE mounts
    refuse chmod/utime, which must not make a perfectly good copy fail)."""
    shutil.copyfile(src, dst)
    try:
        shutil.copystat(src, dst)
    except OSError:
        pass


def _apply_plan(tmp: Path, kind: str, plan: dict, id3_new_version: int):
    """Write the plan into the temporary copy. Returns the number of pictures the file must
    contain afterwards when a cover is part of the plan (else None) - checked by _verify_copy."""
    p = str(tmp)
    expected = None
    cv = plan.get("cover")
    if kind == "mp3":
        try:
            tags = ID3(p)
            ver = 4 if tags.version[:2] == (2, 4) else 3        # keep the file's own version
        except ID3NoHeaderError:
            tags, ver = ID3(), (4 if id3_new_version == 4 else 3)
        enc = 3 if ver == 4 else 1                              # UTF-8 for v2.4, UTF-16 for v2.3
        if "title" in plan:
            tags.setall("TIT2", [TIT2(encoding=enc, text=[plan["title"]])])
        if "artists" in plan:
            tags.setall("TPE1", [TPE1(encoding=enc, text=list(plan["artists"]))])
        if "album" in plan:
            tags.setall("TALB", [TALB(encoding=enc, text=[plan["album"]])])
        if "albumartist" in plan:
            tags.setall("TPE2", [TPE2(encoding=enc, text=[plan["albumartist"]])])
        if cv:                                   # replaces the FRONT cover, keeps other pictures
            kept = [f for f in tags.getall("APIC") if f.type != 3]
            used = {f.desc for f in kept}
            desc, k = "Cover", 1
            while desc in used:
                k += 1
                desc = f"Cover {k}"
            tags.delall("APIC")
            for f in kept:
                tags.add(f)
            tags.add(APIC(encoding=enc, mime=cv["mime"], type=3, desc=desc, data=cv["data"]))
            expected = len(kept) + 1
        tags.save(p, v2_version=ver, v23_sep="/")
    elif kind in ("flac", "ogg"):
        audio = mutagen.File(p)
        if audio.tags is None:
            audio.add_tags()
        if "title" in plan:
            audio["title"] = [plan["title"]]
        if "artists" in plan:
            audio["artist"] = list(plan["artists"])
        if "album" in plan:
            audio["album"] = [plan["album"]]
        if "albumartist" in plan:
            audio["albumartist"] = [plan["albumartist"]]
        if cv and kind == "flac":
            kept = [pic for pic in audio.pictures if pic.type != 3]
            audio.clear_pictures()
            audio.add_picture(_picture_block(cv))
            for pic in kept:
                audio.add_picture(pic)
            expected = len(kept) + 1
        elif cv:                                 # ogg / opus: picture block inside a comment
            kept = []
            for raw in audio.get("metadata_block_picture", []):
                try:
                    front = Picture(base64.b64decode(raw)).type == 3
                except Exception:
                    front = False
                if not front:
                    kept.append(raw)
            new = base64.b64encode(_picture_block(cv).write()).decode("ascii")
            audio["metadata_block_picture"] = [new] + kept
            expected = len(kept) + 1
        audio.save()
    elif kind == "mp4":
        audio = MP4(p)
        if audio.tags is None:
            audio.add_tags()
        if "title" in plan:
            audio["\xa9nam"] = [plan["title"]]
        if "artists" in plan:
            audio["\xa9ART"] = list(plan["artists"])
        if "album" in plan:
            audio["\xa9alb"] = [plan["album"]]
        if "albumartist" in plan:
            audio["aART"] = [plan["albumartist"]]
        if cv:                                   # MP4 has no picture types: the cover is replaced
            fmt = MP4Cover.FORMAT_PNG if cv["mime"] == "image/png" else MP4Cover.FORMAT_JPEG
            audio["covr"] = [MP4Cover(cv["data"], imageformat=fmt)]
            expected = 1
        audio.save()
    elif kind == "asf":
        if cv:
            raise TagWriteError("cover art is not supported for WMA files")
        audio = ASF(p)
        if "title" in plan:
            audio["Title"] = [plan["title"]]
        if "artists" in plan:
            audio["Author"] = list(plan["artists"])
        if "album" in plan:
            audio["WM/AlbumTitle"] = [plan["album"]]
        if "albumartist" in plan:
            audio["WM/AlbumArtist"] = [plan["albumartist"]]
        audio.save()
    else:
        raise TagWriteError("unsupported format")
    return expected


def _verify_copy(tmp: Path, kind: str, plan: dict, pre: dict) -> None:
    audio = mutagen.File(str(tmp))
    if audio is None or _kind_of(audio) != kind:
        raise TagWriteError("the written copy could not be re-opened as the same format")
    info = audio.info
    length = float(getattr(info, "length", 0.0) or 0.0)
    if abs(length - pre["length"]) > max(0.05, pre["length"] * 0.001):
        raise TagWriteError("duration changed after writing")
    for attr in ("sample_rate", "channels"):
        a, b = pre[attr], getattr(info, attr, None)
        if a and b and a != b:
            raise TagWriteError(f"{attr} changed after writing")
    if _art_count(audio, kind) != pre["art"]:
        raise TagWriteError("cover art count changed after writing")
    if plan.get("cover") and _front_cover(audio, kind) != plan["cover"]["data"]:
        raise TagWriteError("cover art did not read back correctly")
    if pre["hash"] is not None and _audio_hash(tmp, kind) != pre["hash"]:
        raise TagWriteError("audio data would have changed - aborted")
    rb = read_tags(tmp)
    if "title" in plan and rb["title"].strip() != plan["title"]:
        raise TagWriteError("title did not read back correctly")
    if "artists" in plan and _canon(rb["artists"]) != _canon(join_artists(plan["artists"])):
        raise TagWriteError("artist(s) did not read back correctly")
    if "album" in plan and rb["album"].strip() != plan["album"]:
        raise TagWriteError("album did not read back correctly")
    if "albumartist" in plan and rb["albumartist"].strip() != plan["albumartist"]:
        raise TagWriteError("album artist did not read back correctly")


def safe_write_tags(path: Path, plan: dict, backup: bool, id3_new_version: int, run_id: str) -> str:
    """Write 'plan' into 'path' without ever risking the original.
    Returns the backup file path ('' if none). Raises TagWriteError; on any
    error the original file is untouched."""
    path = Path(path)
    if not path.is_file():
        raise TagWriteError("file not found")
    if not os.access(path, os.W_OK):
        raise TagWriteError("file is read-only")
    size = path.stat().st_size
    try:
        if shutil.disk_usage(path.parent).free < size + 2 * 1024 * 1024 + (len(plan["cover"]["data"]) if plan.get("cover") else 0):
            raise TagWriteError("not enough free disk space")
    except OSError:
        pass

    tmp = path.with_name(f".{path.stem}.mtz{os.getpid()}.tmp{path.suffix}")
    try:
        audio = mutagen.File(str(path))
        kind = _kind_of(audio)
        if kind is None:
            raise TagWriteError("unsupported or unreadable audio file")
        pre = {
            "length": float(getattr(audio.info, "length", 0.0) or 0.0),
            "sample_rate": getattr(audio.info, "sample_rate", None),
            "channels": getattr(audio.info, "channels", None),
            "art": _art_count(audio, kind),
            "hash": _audio_hash(path, kind),
        }
        del audio

        _copy_file(path, tmp)
        expected_art = _apply_plan(tmp, kind, plan, id3_new_version)
        if expected_art is not None:
            pre["art"] = expected_art              # a new cover changes the picture count on purpose
        _verify_copy(tmp, kind, plan, pre)

        backup_path = ""
        if backup:
            bdir = path.parent / BACKUP_DIR_NAME / run_id
            bdir.mkdir(parents=True, exist_ok=True)
            bfile = bdir / path.name
            _copy_file(path, bfile)
            if bfile.stat().st_size != size:
                raise TagWriteError("backup copy is incomplete - aborted")
            backup_path = str(bfile)

        os.replace(tmp, path)                       # atomic swap
        return backup_path
    except TagWriteError:
        raise
    except PermissionError:
        raise TagWriteError("permission denied (is the file open in a player?)")
    except Exception as e:
        raise TagWriteError(f"{type(e).__name__}: {e}")
    finally:
        try:
            if tmp.exists():
                tmp.unlink()
        except OSError:
            pass


def build_plan(fields: dict, original: dict, aa_fallback: bool = False) -> dict:
    """Only fields that are non-empty AND different from what is already in
    the file are written; everything else is left untouched."""
    plan = {}
    title = (fields["title"] or "").strip()
    if title and title != original["title"].strip():
        plan["title"] = title
    artists = split_artists(fields["artists"])
    if artists and join_artists(artists) != original["artists"].strip():
        plan["artists"] = artists
    album = (fields["album"] or "").strip()
    if album and album != original["album"].strip():
        plan["album"] = album
    aa = (fields["albumartist"] or "").strip()
    if aa and aa != original["albumartist"].strip():
        plan["albumartist"] = aa
    elif aa_fallback and not aa and not original["albumartist"].strip() and artists:
        plan["albumartist"] = artists[0]
    return plan


def collect_audio_files(folder: str, recursive: bool, cancel=None) -> list:
    """List the audio files of *folder*. *cancel* is an optional threading.Event: when it
    gets set the scan stops early and returns an empty list (the caller is discarding the
    result anyway)."""
    out = []
    if recursive:
        for root, dirs, files in os.walk(folder):
            if cancel is not None and cancel.is_set():
                return []
            dirs[:] = [d for d in dirs if d != BACKUP_DIR_NAME and not d.startswith(".")]
            for f in files:
                if not f.startswith(".") and f.lower().endswith(SUPPORTED_EXTS):
                    out.append(Path(root) / f)
    else:
        try:
            for f in os.listdir(folder):
                if cancel is not None and cancel.is_set():
                    return []
                p = Path(folder) / f
                if not f.startswith(".") and f.lower().endswith(SUPPORTED_EXTS) and p.is_file():
                    out.append(p)
        except OSError:
            pass
    out.sort(key=lambda p: _natural_key(str(p)))
    return out


# =============================================================================
#  Persistent config (saved next to the executable / script)
# =============================================================================

_INI_SECTION = "settings"


def _program_dir() -> Path:
    """Folder of the running program: the .exe's folder when frozen by
    PyInstaller, or the .py script's folder otherwise."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent
    return Path(__file__).resolve().parent


def _config_path() -> Path:
    suffix = "windows" if os.name == "nt" else "linux"
    return _program_dir() / f"music_tagger_z_config_{suffix}.ini"


def _load_config() -> dict:
    try:
        p = _config_path()
        if p.exists():
            cfg = configparser.ConfigParser(interpolation=None)
            cfg.read(p, encoding="utf-8")
            return dict(cfg[_INI_SECTION]) if _INI_SECTION in cfg else {}
    except Exception:
        pass
    return {}


def _save_config(data: dict) -> None:
    try:
        cfg = configparser.ConfigParser(interpolation=None)
        cfg[_INI_SECTION] = {k: str(v) for k, v in data.items()}
        with open(_config_path(), "w", encoding="utf-8") as fh:
            cfg.write(fh)
    except Exception:
        pass


# -- Colour palette (same two palettes as the other Z-suite apps) --------------
_PALETTES = {
    "dark": {
        "BG": "#0f0f13", "SURFACE": "#1a1a22", "BORDER": "#2a2a38",
        "ACCENT": "#7c6af7", "ACCENT2": "#f76ac8", "TEXT": "#e8e8f0",
        "MUTED": "#7878a0", "GREEN": "#4ade80", "RED": "#f87171",
        "GOLD": "#c89b3c", "ORANGE": "#e07c30",
    },
    "light": {
        "BG": "#f5f5f7", "SURFACE": "#ffffff", "BORDER": "#d8d8e0",
        "ACCENT": "#6552d6", "ACCENT2": "#d6489f", "TEXT": "#1c1c24",
        "MUTED": "#6b6b80", "GREEN": "#1f9d55", "RED": "#d33d3d",
        "GOLD": "#9c7a1f", "ORANGE": "#b85c1e",
    },
}
THEME = _load_config().get("theme", "dark")
if THEME not in _PALETTES:
    THEME = "dark"
_PAL = _PALETTES[THEME]
BG, SURFACE, BORDER = _PAL["BG"], _PAL["SURFACE"], _PAL["BORDER"]
ACCENT, ACCENT2, TEXT, MUTED = _PAL["ACCENT"], _PAL["ACCENT2"], _PAL["TEXT"], _PAL["MUTED"]
GREEN, RED, GOLD, ORANGE = _PAL["GREEN"], _PAL["RED"], _PAL["GOLD"], _PAL["ORANGE"]


def UI_FONT(size: int = 10, weight: str = "normal"):
    family = "Segoe UI" if os.name == "nt" else "Noto Sans"
    return (family, size, weight)


# -- GUI string table (EN / PT-BR) ---------------------------------------------
_STRINGS = {
    "en": {
        "app_name": "Music Tagger Z",
        "language": "Language", "theme": "Theme", "theme_dark": "Dark", "theme_light": "Light",
        "theme_saved_title": "Theme saved",
        "theme_saved_body": "The new theme will be applied the next time you start the program.",
        "folder": "Music folder", "browse": "Browse...", "add_files": "Add files...",
        "recursive": "Include subfolders", "load": "Load folder",
        "remove_sel": "Remove selected from list", "clear": "Clear list",
        "drop_sub_title": "Remove subfolder files?",
        "drop_sub_body": "{n} file(s) in subfolders have unsaved changes and will be removed from the list.\n\nContinue?",
        "log_sub_on": "Subfolders ON - scanning for more files...",
        "log_sub_off": "Subfolders OFF - removed {n} file(s) from the list.",
        "pattern": "Filename pattern",
        "pat_auto": "Auto-detect", "pat_artist_title": "Artist - Title",
        "pat_title_artist": "Title - Artist", "pat_title_only": "Title only",
        "opt_backup": "Keep a backup of each original before saving",
        "opt_clean": "Strip junk like (Official Video) from guessed titles",
        "opt_aa": "If album artist is empty, use the first artist",
        "id3_new": "Tag version for MP3s without tags:", "id3_v23": "ID3v2.3 (most compatible)", "id3_v24": "ID3v2.4",
        "sec_album": "Album info and cover image for many files",
        "album": "Album", "album_artist": "Album artist",
        "apply_all": "Apply to all", "apply_sel": "Apply to selected",
        "album_from_folder": "Album from folder name",
        "col_file": "File", "col_title": "Title", "col_artists": "Artist(s)",
        "col_album": "Album", "col_albumartist": "Album artist", "col_status": "Status",
        "sec_editor": "Selected file",
        "ed_title": "Title", "ed_artists": "Artist(s) - separate with ;",
        "reguess": "Guess again from filename", "revert": "Revert",
        "hint_none": "Select a file in the list to edit it.",
        "hint_multi": "{n} files selected - use the buttons below or the album fields above.",
        "legend": ("Gold text = guessed from the filename: check it!   Empty fields are never written.\n"
                   "Double-click: play   |   Right-click: show in folder   |   Drag a row: reorder   |   Heading: click = sort A-Z / Z-A, drag = move column"),
        "st_tags": "No changes", "st_guess": "Guessed", "st_edit": "Edited",
        "st_saved": "Saved", "st_error": "Error",
        "save_all": "Save all changes", "save_sel": "Save selected",
        "confirm_title": "Write tags?",
        "confirm_body": ("{n} file(s) will be updated.\n\nEach file is written to a temporary copy, "
                         "checked (the audio data must stay identical) and only then swapped in.\n\n{bk}"),
        "bk_on": "Backups of the originals go to '_tag_backups' inside each music folder.",
        "bk_off": "Backups are OFF.",
        "nothing_title": "Nothing to save", "nothing_body": "No file has pending changes.",
        "busy_title": "Please wait", "busy_body": "An operation is still running.",
        "no_mutagen_title": "Missing library",
        "no_mutagen_body": "The 'mutagen' library is not installed.\n\nInstall it with:\n    pip install mutagen",
        "log_loading": "Reading tags from {n} file(s)...",
        "log_loaded": "Loaded {n} file(s).",
        "cancel_load": "Cancel loading",
        "col_cover": "Cover", "cover_new": "New", "cover_yes": "Yes", "cover_no": "No",
        "cover_image": "Cover image", "cover_none": "No image chosen",
        "cover_choose": "Choose image...", "pick_image": "Choose the cover image",
        "cover_reset": "Reset image",
        "nosel_title": "Nothing selected",
        "apply_need_sel": "Select one or more files in the list first.",
        "apply_nothing_title": "Nothing to apply",
        "apply_nothing_body": "Fill in the album and/or album artist, or choose a cover image, first.",
        "apply_no_files": "The list is empty - load some files first.",
        "apply_all_title": "Apply to ALL files?",
        "apply_all_body": "This sets the values below on ALL {n} file(s) in the list:\n\n{what}\n\nNothing is written to the files until you click Save.",
        "log_bulk_applied": "Applied to {n} file(s) - click Save to write it.",
        "img_err_title": "Image not usable",
        "img_err_type": "Only JPEG and PNG images are supported.",
        "img_err_big": "The image is larger than 20 MB.",
        "img_err_read": "Could not read the image: {err}",
        "log_cover_applied": "Cover \"{name}\" set on {n} file(s) - click Save to write it.",
        "log_cover_skipped": "Cover not applied to {name}: WMA files do not support it.",
        "log_cancelling": "Cancelling... (finishing the file being read)",
        "log_load_cancelled": "Loading cancelled - nothing was added to the list.",
        "log_load_error": "Loading stopped by an error: {err}",
        "log_skipped": "Skipped (unreadable): {name} - {err}",
        "log_ok": "OK       {name}",
        "log_err": "FAILED   {name} - {err}",
        "log_done": "Finished: {ok} saved, {fail} failed.",
        "pick_folder": "Choose the music folder", "pick_files": "Choose music files",
        "tip_double": "Double-click to play\nRight-click to show in folder",
        "tip_click": "Click to play\nRight-click to show in folder",
        "tip_nocover": "This file has no cover image",
        "tip_nopreview": "Install Pillow to preview this cover:\npip install pillow",
        "tip_badimg": "The cover image could not be shown",
        "prev_title": "Cover of the selected file",
        "prev_none": "Select a file to see its cover",
        "prev_multi": "{n} files selected",
        "log_folder_err": "Could not open the folder of {name} - {err}",
        "log_play_err": "Could not play {name} - {err}",
        "credits": "Made by Ium101",
    },
    "pt": {
        "app_name": "Music Tagger Z",
        "language": "Idioma", "theme": "Tema", "theme_dark": "Escuro", "theme_light": "Claro",
        "theme_saved_title": "Tema salvo",
        "theme_saved_body": "O novo tema será aplicado na próxima vez que você abrir o programa.",
        "folder": "Pasta de músicas", "browse": "Procurar...", "add_files": "Adicionar arquivos...",
        "recursive": "Incluir subpastas", "load": "Carregar pasta",
        "remove_sel": "Remover selecionados da lista", "clear": "Limpar lista",
        "drop_sub_title": "Remover arquivos das subpastas?",
        "drop_sub_body": "{n} arquivo(s) em subpastas têm alterações não salvas e serão removidos da lista.\n\nContinuar?",
        "log_sub_on": "Subpastas LIGADO - procurando mais arquivos...",
        "log_sub_off": "Subpastas DESLIGADO - {n} arquivo(s) removido(s) da lista.",
        "pattern": "Padrão do nome do arquivo",
        "pat_auto": "Detectar automaticamente", "pat_artist_title": "Artista - Título",
        "pat_title_artist": "Título - Artista", "pat_title_only": "Só o título",
        "opt_backup": "Guardar um backup de cada original antes de salvar",
        "opt_clean": "Remover lixo como (Official Video) dos títulos sugeridos",
        "opt_aa": "Se o artista do álbum estiver vazio, usar o primeiro artista",
        "id3_new": "Versão da tag para MP3 sem tags:", "id3_v23": "ID3v2.3 (mais compatível)", "id3_v24": "ID3v2.4",
        "sec_album": "Informações do álbum e imagem de capa para vários arquivos",
        "album": "Álbum", "album_artist": "Artista do álbum",
        "apply_all": "Aplicar a todos", "apply_sel": "Aplicar aos selecionados",
        "album_from_folder": "Álbum = nome da pasta",
        "col_file": "Arquivo", "col_title": "Título", "col_artists": "Artista(s)",
        "col_album": "Álbum", "col_albumartist": "Artista do álbum", "col_status": "Status",
        "sec_editor": "Arquivo selecionado",
        "ed_title": "Título", "ed_artists": "Artista(s) - separe com ;",
        "reguess": "Adivinhar de novo pelo nome", "revert": "Reverter",
        "hint_none": "Selecione um arquivo na lista para editá-lo.",
        "hint_multi": "{n} arquivos selecionados - use os botões abaixo ou os campos de álbum acima.",
        "legend": ("Texto dourado = adivinhado pelo nome do arquivo: confira!   Campos vazios nunca são gravados.\n"
                   "Clique duplo: tocar   |   Botão direito: mostrar na pasta   |   Arrastar linha: reordenar   |   Título: clique = ordenar A-Z / Z-A, arrastar = mover coluna"),
        "st_tags": "Sem alterações", "st_guess": "Adivinhado", "st_edit": "Editado",
        "st_saved": "Salvo", "st_error": "Erro",
        "save_all": "Salvar todas as alterações", "save_sel": "Salvar selecionados",
        "confirm_title": "Gravar tags?",
        "confirm_body": ("{n} arquivo(s) será(ão) atualizado(s).\n\nCada arquivo é gravado em uma cópia temporária, "
                         "verificado (o áudio precisa continuar idêntico) e só então substituído.\n\n{bk}"),
        "bk_on": "Os backups dos originais vão para '_tag_backups' dentro de cada pasta de músicas.",
        "bk_off": "Backups DESLIGADOS.",
        "nothing_title": "Nada para salvar", "nothing_body": "Nenhum arquivo tem alterações pendentes.",
        "busy_title": "Aguarde", "busy_body": "Uma operação ainda está em andamento.",
        "no_mutagen_title": "Biblioteca ausente",
        "no_mutagen_body": "A biblioteca 'mutagen' não está instalada.\n\nInstale com:\n    pip install mutagen",
        "log_loading": "Lendo tags de {n} arquivo(s)...",
        "log_loaded": "{n} arquivo(s) carregado(s).",
        "cancel_load": "Cancelar carregamento",
        "col_cover": "Capa", "cover_new": "Nova", "cover_yes": "Sim", "cover_no": "Não",
        "cover_image": "Imagem de capa", "cover_none": "Nenhuma imagem escolhida",
        "cover_choose": "Escolher imagem...", "pick_image": "Escolha a imagem de capa",
        "cover_reset": "Redefinir imagem",
        "nosel_title": "Nada selecionado",
        "apply_need_sel": "Selecione um ou mais arquivos na lista primeiro.",
        "apply_nothing_title": "Nada para aplicar",
        "apply_nothing_body": "Preencha o álbum e/ou o artista do álbum, ou escolha uma imagem de capa, primeiro.",
        "apply_no_files": "A lista está vazia - carregue alguns arquivos primeiro.",
        "apply_all_title": "Aplicar a TODOS os arquivos?",
        "apply_all_body": "Isto define os valores abaixo em TODOS os {n} arquivo(s) da lista:\n\n{what}\n\nNada é gravado nos arquivos até você clicar em Salvar.",
        "log_bulk_applied": "Aplicado em {n} arquivo(s) - clique em Salvar para gravar.",
        "img_err_title": "Imagem inválida",
        "img_err_type": "Só imagens JPEG e PNG são aceitas.",
        "img_err_big": "A imagem tem mais de 20 MB.",
        "img_err_read": "Não foi possível ler a imagem: {err}",
        "log_cover_applied": "Capa \"{name}\" definida em {n} arquivo(s) - clique em Salvar para gravar.",
        "log_cover_skipped": "Capa não aplicada a {name}: arquivos WMA não suportam capa.",
        "log_cancelling": "Cancelando... (terminando o arquivo que está sendo lido)",
        "log_load_cancelled": "Carregamento cancelado - nada foi adicionado à lista.",
        "log_load_error": "O carregamento parou por causa de um erro: {err}",
        "log_skipped": "Ignorado (ilegível): {name} - {err}",
        "log_ok": "OK       {name}",
        "log_err": "FALHOU   {name} - {err}",
        "log_done": "Concluído: {ok} salvo(s), {fail} com falha.",
        "pick_folder": "Escolha a pasta de músicas", "pick_files": "Escolha os arquivos de música",
        "tip_double": "Clique duas vezes para tocar\nBotão direito para mostrar na pasta",
        "tip_click": "Clique para tocar\nBotão direito para mostrar na pasta",
        "tip_nocover": "Este arquivo não tem imagem de capa",
        "tip_nopreview": "Instale o Pillow para ver esta capa:\npip install pillow",
        "tip_badimg": "Não foi possível mostrar a imagem de capa",
        "prev_title": "Capa do arquivo selecionado",
        "prev_none": "Selecione um arquivo para ver a capa",
        "prev_multi": "{n} arquivos selecionados",
        "log_folder_err": "Não foi possível abrir a pasta de {name} - {err}",
        "log_play_err": "Não foi possível tocar {name} - {err}",
        "credits": "Feito por Ium101",
    },
}


def _tr(lang: str, key: str, **kw) -> str:
    s = _STRINGS.get(lang, _STRINGS["en"]).get(key)
    if s is None:
        s = _STRINGS["en"].get(key, key)
    return s.format(**kw) if kw else s


# =============================================================================
#  Native file dialogs: kdialog -> zenity -> tkinter fallback
# =============================================================================

def _run_dialog(cmd):
    """-> (stdout or None, was_clean_cancel)."""
    try:
        r = subprocess.run(cmd, capture_output=True, text=True)
    except Exception:
        return None, False
    if r.returncode == 0:
        return r.stdout, False
    return None, (r.returncode == 1 and not (r.stderr or "").strip())


def _native_dir_dialog(title: str, initialdir: str = ""):
    start = initialdir if initialdir and os.path.isdir(initialdir) else str(Path.home())
    if os.name != "nt":
        for tool, cmd in (
            ("kdialog", ["kdialog", "--getexistingdirectory", start, "--title", title]),
            ("zenity", ["zenity", "--file-selection", "--directory", "--title", title,
                        "--filename", start.rstrip("/") + "/"]),
        ):
            if shutil.which(tool):
                out, cancelled = _run_dialog(cmd)
                if out and os.path.isdir(out.strip()):
                    return out.strip()
                if cancelled:
                    return None
    p = filedialog.askdirectory(title=title, initialdir=start)
    return p or None


def _native_files_dialog(title: str, initialdir: str = ""):
    start = initialdir if initialdir and os.path.isdir(initialdir) else str(Path.home())
    pats = " ".join("*" + e for e in SUPPORTED_EXTS)
    if os.name != "nt":
        for tool, cmd in (
            ("kdialog", ["kdialog", "--getopenfilename", start, f"{pats}|Audio files",
                         "--multiple", "--separate-output", "--title", title]),
            ("zenity", ["zenity", "--file-selection", "--multiple", "--separator=\n",
                        "--title", title, "--filename", start.rstrip("/") + "/",
                        f"--file-filter=Audio | {pats}"]),
        ):
            if shutil.which(tool):
                out, cancelled = _run_dialog(cmd)
                if out:
                    files = [l.strip() for l in out.splitlines() if l.strip()]
                    files = [f for f in files if os.path.isfile(f)]
                    if files:
                        return files
                if cancelled:
                    return None
    files = filedialog.askopenfilenames(title=title, initialdir=start,
                                        filetypes=[("Audio", pats), ("All files", "*.*")])
    return list(files) or None


def _native_image_dialog(title: str, initialdir: str = ""):
    """Pick ONE cover image (JPEG / PNG) -> path or None."""
    start = initialdir if initialdir and os.path.isdir(initialdir) else str(Path.home())
    pats = "*.jpg *.jpeg *.png *.JPG *.JPEG *.PNG"
    if os.name != "nt":
        for tool, cmd in (
            ("kdialog", ["kdialog", "--getopenfilename", start, f"{pats}|Images", "--title", title]),
            ("zenity", ["zenity", "--file-selection", "--title", title,
                        "--filename", start.rstrip("/") + "/", f"--file-filter=Images | {pats}"]),
        ):
            if shutil.which(tool):
                out, cancelled = _run_dialog(cmd)
                if out and os.path.isfile(out.strip()):
                    return out.strip()
                if cancelled:
                    return None
    f = filedialog.askopenfilename(title=title, initialdir=start,
                                   filetypes=[("Images", pats), ("All files", "*.*")])
    return f or None


# =============================================================================
#  GUI
# =============================================================================

class Track:
    __slots__ = ("path", "display", "kind", "length", "original", "fields",
                 "guessed", "edited", "saved", "error", "art", "cover")

    def __init__(self, path: Path, display: str, info: dict):
        self.path = path
        self.display = display
        self.kind = info["kind"]
        self.length = info["length"]
        self.original = {k: info[k] for k in FIELDS}
        self.fields = dict(self.original)
        self.guessed = set()
        self.edited = False
        self.saved = False
        self.error = ""
        self.art = int(info.get("art", 0) or 0)     # pictures already inside the file
        self.cover = None                            # pending new cover (dict) - not written yet


class App:
    def __init__(self):
        if os.name == "nt":
            try:
                import ctypes
                ctypes.windll.shcore.SetProcessDpiAwareness(1)
            except Exception:
                pass
        self.root = tk.Tk()
        cfg = _load_config()
        self.lang = cfg.get("lang") if cfg.get("lang") in ("en", "pt") else "en"
        self.pattern_key = cfg.get("pattern") if cfg.get("pattern") in PATTERN_KEYS else "auto"

        self.root.title(self.t("app_name"))
        self.root.configure(bg=BG)
        _apply_window_icon(self.root)

        def _b(key, default):
            return str(cfg.get(key, default)).lower() in ("1", "true", "yes", "on")

        self.folder_var = tk.StringVar(value=cfg.get("last_folder", ""))
        self.recursive_var = tk.BooleanVar(value=_b("recursive", False))
        self.backup_var = tk.BooleanVar(value=_b("backup", True))
        self.clean_var = tk.BooleanVar(value=_b("clean_junk", True))
        self.aa_var = tk.BooleanVar(value=_b("use_first_artist_if_album_artist_empty",
                                              _b("aa_fallback", False)))      # aa_fallback: old name
        saved = cfg.get("new_mp3_tag_version", cfg.get("id3_new", ""))     # id3_new: old 3 / 4 form
        self.id3_var = tk.StringVar(value="4" if saved in ("ID3v2.4", "4") else "3")
        self.bulk_album = tk.StringVar()
        self.bulk_aa = tk.StringVar()
        self.cover_var = tk.StringVar()
        self._cover = None             # the chosen cover image (dict from _read_image)
        self._cover_dir = ""
        saved_cover = cfg.get("cover_image", "")
        if saved_cover:
            try:
                self._cover = _read_image(saved_cover)
                self._cover_dir = str(Path(saved_cover).parent)
            except (ValueError, OSError):
                pass                   # moved or deleted since last time: start without one
        self.lang_var = tk.StringVar(value=self.lang)
        self.theme_var = tk.StringVar(value=THEME)
        self.ed_vars = {f: tk.StringVar() for f in ("title", "artists", "album", "albumartist")}

        self.tracks = []
        self._tr_widgets = []          # (widget, key, attr) for live relabelling
        self._busy = False
        self._loading = False          # True only while a LOAD is running (saves can't be cancelled)
        self._load_cancel = threading.Event()
        self._base_before_load = ""    # restored if a load is cancelled
        self._ed_loading = False
        self._base_folder = ""
        self._pending = []
        self._q = queue.Queue()
        self._custom_order = False     # True once rows were dragged by hand / sorted by a heading
        self._sort = None              # (column, descending) while a heading sort is active
        self._hdr = None               # heading being clicked / dragged sideways
        self._col_order = list(TREE_COLUMNS)
        saved = [c for c in str(cfg.get("column_order", "")).split(",") if c]
        if saved and saved[0] == "play" and sorted(saved) == sorted(TREE_COLUMNS):
            self._col_order = saved
        self._col_widths = {}               # column -> width in px, restored from the .ini
        for part in str(cfg.get("column_widths", "")).split(","):
            name, _, val = part.partition(":")
            if name.strip() in TREE_COLUMNS and val.strip().isdigit():
                self._col_widths[name.strip()] = min(max(int(val), 20), 3000)
        self._drag = None
        self._tip = self._tip_after = self._tip_cell = None
        self._cover_cache = OrderedDict()      # (file, mtime) -> thumbnail entry for the hover popup
        _dpi = min(2.0, max(1.0, self.root.winfo_fpixels("1i") / 96))
        self._cover_box = int(260 * _dpi)      # hover popup image size
        self._panel_box = int(128 * _dpi)      # size of the always-visible cover box in the editor
        self._panel_after = None

        self._build_ui()
        self._style_ttk()
        self._apply_lang()
        self._on_select()
        self._fit_window()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self.root.bind("<Escape>", self._cancel_load)
        self.root.after(60, self._poll)
        if os.path.isdir(self.folder_var.get().strip()):
            self.root.after(200, self._load_folder)     # rescan the last folder on startup

    def _fit_window(self):
        """Make the default size tall enough for every row with the current fonts
        and display scaling, without going past the screen."""
        root = self.root
        root.update_idletasks()
        need_h = root.winfo_reqheight()
        screen_w, screen_h = root.winfo_screenwidth(), root.winfo_screenheight()
        max_h = screen_h - 80                               # title bar + taskbar/panel
        w = min(max(1180, root.winfo_reqwidth()), screen_w)
        h = min(max(880, need_h), max_h)
        pos = ""
        if os.name == "nt" and h == max_h:                  # short screen: start at the top
            pos = f"+{max(0, (screen_w - w) // 2)}+0"
        root.geometry(f"{w}x{h}{pos}")
        root.minsize(min(1020, w), min(max(800, need_h), h))

    # ---- small helpers -------------------------------------------------------
    def t(self, key, **kw):
        return _tr(self.lang, key, **kw)

    def _reg(self, widget, key, attr="text"):
        self._tr_widgets.append((widget, key, attr))
        widget.configure(**{attr: self.t(key)})
        return widget

    def _label(self, parent, key, muted=True, bold=False, size=9, **kw):
        lb = tk.Label(parent, bg=kw.pop("bg", BG), fg=MUTED if muted else TEXT,
                      font=UI_FONT(size, "bold" if bold else "normal"), **kw)
        return self._reg(lb, key)

    def _button(self, parent, key, command, primary=False):
        b = tk.Button(parent, command=command, relief="flat", cursor="hand2", bd=0,
                      bg=ACCENT if primary else SURFACE, fg="#ffffff" if primary else TEXT,
                      activebackground=ACCENT2 if primary else BORDER,
                      activeforeground="#ffffff" if primary else TEXT,
                      disabledforeground=MUTED, highlightthickness=1,
                      highlightbackground=ACCENT if primary else BORDER,
                      font=UI_FONT(9, "bold"), padx=12, pady=5)
        return self._reg(b, key)

    def _check(self, parent, key, var, command=None):
        c = tk.Checkbutton(parent, variable=var, command=command, bg=BG, fg=TEXT,
                           selectcolor=SURFACE, activebackground=BG, activeforeground=ACCENT,
                           font=UI_FONT(9), cursor="hand2", anchor="w", bd=0, highlightthickness=0)
        return self._reg(c, key)

    def _entry(self, parent, textvariable, width=30):
        return tk.Entry(parent, textvariable=textvariable, width=width, bg=SURFACE, fg=TEXT,
                        insertbackground=TEXT, relief="flat", font=UI_FONT(10),
                        highlightthickness=1, highlightbackground=BORDER, highlightcolor=ACCENT,
                        disabledbackground=SURFACE, disabledforeground=MUTED)

    # ---- UI ------------------------------------------------------------------
    def _build_ui(self):
        root = self.root

        hdr = tk.Frame(root, bg=BG)
        hdr.pack(fill="x", padx=20, pady=(16, 4))
        self.lbl_title = tk.Label(hdr, font=UI_FONT(18, "bold"), bg=BG, fg=TEXT)
        self.lbl_title.pack(side="left", padx=4)

        lang_f = tk.Frame(hdr, bg=BG)
        lang_f.pack(side="right")
        self._label(lang_f, "language").pack(side="left", padx=(0, 6))
        for val, label in (("en", "EN"), ("pt", "PT")):
            tk.Radiobutton(lang_f, text=label, variable=self.lang_var, value=val,
                           command=self._on_lang_change, bg=BG, fg=TEXT, selectcolor=SURFACE,
                           activebackground=BG, activeforeground=ACCENT, font=UI_FONT(9, "bold"),
                           cursor="hand2", relief="flat", borderwidth=0).pack(side="left", padx=2)
        theme_f = tk.Frame(hdr, bg=BG)
        theme_f.pack(side="right", padx=(0, 16))
        self._label(theme_f, "theme").pack(side="left", padx=(0, 6))
        for val, key in (("dark", "theme_dark"), ("light", "theme_light")):
            rb = tk.Radiobutton(theme_f, variable=self.theme_var, value=val,
                                command=self._on_theme_change, bg=BG, fg=TEXT, selectcolor=SURFACE,
                                activebackground=BG, activeforeground=ACCENT, font=UI_FONT(9, "bold"),
                                cursor="hand2", relief="flat", borderwidth=0)
            self._reg(rb, key).pack(side="left", padx=2)

        ttk.Separator(root, orient="horizontal").pack(fill="x", padx=20, pady=(4, 8))

        # -- folder row
        r1 = tk.Frame(root, bg=BG)
        r1.pack(fill="x", padx=20, pady=3)
        self._label(r1, "folder", muted=False, bold=True).pack(side="left")
        self._entry(r1, self.folder_var).pack(side="left", fill="x", expand=True, padx=8, ipady=3)
        self._button(r1, "browse", self._browse_folder).pack(side="left", padx=2)
        self._button(r1, "add_files", self._add_files).pack(side="left", padx=2)
        self._check(r1, "recursive", self.recursive_var, self._on_recursive_toggle).pack(side="left", padx=(10, 4))
        self._button(r1, "load", self._load_folder, primary=True).pack(side="left", padx=(6, 0))

        # -- options
        r2 = tk.Frame(root, bg=BG)
        r2.pack(fill="x", padx=20, pady=3)
        self._label(r2, "pattern", muted=False, bold=True).pack(side="left")
        self.cb_pattern = ttk.Combobox(r2, state="readonly", width=24, font=UI_FONT(9))
        self.cb_pattern.pack(side="left", padx=8)
        self.cb_pattern.bind("<<ComboboxSelected>>", self._on_pattern_change)
        self._check(r2, "opt_clean", self.clean_var, self._save_cfg).pack(side="left", padx=(10, 0))
        self._label(r2, "id3_new").pack(side="left", padx=(18, 6))
        self.cb_id3 = ttk.Combobox(r2, state="readonly", width=24, font=UI_FONT(9))
        self.cb_id3.pack(side="left")
        self.cb_id3.bind("<<ComboboxSelected>>", self._on_id3_change)

        r3 = tk.Frame(root, bg=BG)
        r3.pack(fill="x", padx=20, pady=(0, 3))
        self._check(r3, "opt_backup", self.backup_var, self._save_cfg).pack(side="left")
        self._check(r3, "opt_aa", self.aa_var, self._on_aa_toggle).pack(side="left", padx=(18, 0))

        # -- album bulk row
        sec = tk.Frame(root, bg=SURFACE, highlightthickness=1, highlightbackground=BORDER)
        sec.pack(fill="x", padx=20, pady=(8, 4))
        self._label(sec, "sec_album", bold=True, bg=SURFACE).grid(row=0, column=0, columnspan=8,
                                                                    sticky="w", padx=10, pady=(6, 2))
        self._label(sec, "album", bg=SURFACE).grid(row=1, column=0, sticky="w", padx=(10, 4), pady=(0, 8))
        self._entry(sec, self.bulk_album, 28).grid(row=1, column=1, sticky="ew", pady=(0, 8), ipady=2)
        self._label(sec, "album_artist", bg=SURFACE).grid(row=1, column=2, sticky="w", padx=(14, 4), pady=(0, 8))
        # The album-artist field also covers column 4 (nothing sits there in this row), so the
        # two button rows line up on the right: column 5 = helpers (from folder / reset image),
        # column 6 = the two "apply" actions. sticky="ew" gives buttons stacked in a column one width.
        self._entry(sec, self.bulk_aa, 24).grid(row=1, column=3, columnspan=2, sticky="ew", padx=(0, 10),
                                                pady=(0, 8), ipady=2)
        self._button(sec, "album_from_folder", self._album_from_folder).grid(row=1, column=5, sticky="ew",
                                                                              padx=2, pady=(0, 8))
        self._button(sec, "apply_all", lambda: self._apply_to(False)).grid(row=1, column=6, sticky="ew",
                                                                            padx=(2, 10), pady=(0, 8))
        self._label(sec, "cover_image", bg=SURFACE).grid(row=2, column=0, sticky="w", padx=(10, 4), pady=(0, 8))
        self.cover_entry = self._entry(sec, self.cover_var, 28)
        self.cover_entry.configure(state="readonly", readonlybackground=SURFACE)
        self.cover_entry.grid(row=2, column=1, columnspan=3, sticky="ew", pady=(0, 8), ipady=2)
        self._button(sec, "cover_choose", self._choose_cover).grid(row=2, column=4, padx=(12, 2), pady=(0, 8))
        self._button(sec, "cover_reset", self._reset_cover).grid(row=2, column=5, sticky="ew", padx=2, pady=(0, 8))
        self._button(sec, "apply_sel", lambda: self._apply_to(True)).grid(row=2, column=6, sticky="ew",
                                                                           padx=(2, 10), pady=(0, 8))
        sec.columnconfigure(1, weight=1)
        sec.columnconfigure(3, weight=1)

        # -- file list
        mid = tk.Frame(root, bg=BG)
        cols = TREE_COLUMNS
        self.tree = ttk.Treeview(mid, columns=cols, show="headings", selectmode="extended", height=6)
        for c, w in zip(cols, (40, 230, 220, 200, 170, 150, 70, 100)):
            self.tree.column(c, width=w, anchor="w", stretch=True)
        self.tree.column("play", minwidth=40, anchor="center", stretch=False)
        for c, w in self._col_widths.items():                      # user-chosen column widths
            self.tree.column(c, width=w)
        self.tree.configure(displaycolumns=self._col_order)         # user-chosen column order
        sb = ttk.Scrollbar(mid, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="left", fill="y")
        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        self.tree.bind("<ButtonPress-1>", self._on_tree_press)
        self.tree.bind("<B1-Motion>", self._on_tree_drag)
        self.tree.bind("<ButtonRelease-1>", self._on_tree_release)
        self.tree.bind("<Double-Button-1>", self._on_tree_double)
        self.tree.bind("<Motion>", self._on_tree_hover)
        self.tree.bind("<Button-3>", self._on_tree_right)
        for seq in ("<Leave>", "<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.tree.bind(seq, lambda _e: self._hide_tip())
        for tag, color in (("guess", GOLD), ("edit", ACCENT2), ("saved", GREEN), ("error", RED), ("plain", TEXT)):
            self.tree.tag_configure(tag, foreground=color)

        lg = tk.Frame(root, bg=BG)
        self._label(lg, "legend", justify="left").pack(side="left")
        self._button(lg, "clear", self._clear_list).pack(side="right", padx=(4, 0))
        self._button(lg, "remove_sel", self._remove_selected).pack(side="right", padx=4)

        # -- editor for the selected file
        ed = tk.Frame(root, bg=SURFACE, highlightthickness=1, highlightbackground=BORDER)
        self._label(ed, "sec_editor", bold=True, bg=SURFACE).grid(row=0, column=0, columnspan=4,
                                                                    sticky="w", padx=10, pady=(6, 0))
        self.lbl_hint = tk.Label(ed, bg=SURFACE, fg=MUTED, font=UI_FONT(9))
        self.lbl_hint.grid(row=0, column=2, columnspan=2, sticky="e", padx=10, pady=(6, 0))
        self.ed_entries = {}
        spec = (("title", "ed_title", 1, 0), ("artists", "ed_artists", 1, 2),
                ("album", "album", 3, 0), ("albumartist", "album_artist", 3, 2))
        for field, key, row, col in spec:
            self._label(ed, key, bg=SURFACE).grid(row=row, column=col, columnspan=2, sticky="w", padx=10, pady=(4, 0))
            e = self._entry(ed, self.ed_vars[field], 40)
            e.grid(row=row + 1, column=col, columnspan=2, sticky="ew", padx=10, pady=(0, 4), ipady=3)
            self.ed_entries[field] = e
            self.ed_vars[field].trace_add("write", lambda *_a, f=field: self._on_editor_change(f))
        ed.columnconfigure(0, weight=1)
        ed.columnconfigure(2, weight=1)
        # Cover box: always shows the cover of the selected file. The hover popup on the
        # rows keeps working independently (it needs no selection at all).
        pv = tk.Frame(ed, bg=SURFACE)
        pv.grid(row=0, column=4, rowspan=6, sticky="n", padx=(6, 12), pady=(6, 8))
        self._label(pv, "prev_title", bg=SURFACE).pack(anchor="w")
        box = tk.Frame(pv, bg=BG, width=self._panel_box, height=self._panel_box,
                       highlightthickness=1, highlightbackground=BORDER)
        box.pack(pady=(4, 3))
        box.pack_propagate(False)
        self.lbl_cover = tk.Label(box, bg=BG, fg=MUTED, font=UI_FONT(8), bd=0,
                                  wraplength=self._panel_box - 16, justify="center")
        self.lbl_cover.pack(expand=True)
        self.lbl_cover_info = tk.Label(pv, bg=SURFACE, fg=MUTED, font=UI_FONT(8))
        self.lbl_cover_info.pack()
        btns = tk.Frame(ed, bg=SURFACE)
        btns.grid(row=5, column=0, columnspan=4, sticky="w", padx=10, pady=(2, 8))
        self._button(btns, "reguess", self._reguess_selected).pack(side="left", padx=(0, 6))
        self._button(btns, "revert", self._revert_selected).pack(side="left", padx=6)

        # -- save row + progress + log
        sv = tk.Frame(root, bg=BG)
        self.btn_save_all = self._button(sv, "save_all", lambda: self._save(False), primary=True)
        self.btn_save_all.pack(side="left")
        self.btn_save_sel = self._button(sv, "save_sel", lambda: self._save(True))
        self.btn_save_sel.pack(side="left", padx=8)
        self.progress = ttk.Progressbar(sv, mode="determinate", style="Horizontal.TProgressbar")
        self.progress.pack(side="left", fill="x", expand=True, padx=(12, 0))
        self.btn_cancel_load = self._button(sv, "cancel_load", self._cancel_load)
        self.btn_cancel_load.pack(side="left", padx=(8, 0))
        self.btn_cancel_load.configure(state="disabled")

        self.log = tk.Text(root, height=5, bg=SURFACE, fg=TEXT, relief="flat", font=("Courier", 9),
                           highlightthickness=1, highlightbackground=BORDER, state="disabled", wrap="none")
        for tag, color in (("ok", GREEN), ("err", RED), ("info", MUTED)):
            self.log.tag_configure(tag, foreground=color)

        ft = tk.Frame(root, bg=BG)
        self._label(ft, "credits").pack(side="right")

        # Bottom rows are packed first (from the bottom up) and the file list last:
        # when the window is short, only the list shrinks and the credits stay whole.
        ft.pack(side="bottom", fill="x", padx=20, pady=(0, 8))
        self.log.pack(side="bottom", fill="x", padx=20, pady=(4, 4))
        sv.pack(side="bottom", fill="x", padx=20, pady=(4, 2))
        ed.pack(side="bottom", fill="x", padx=20, pady=(6, 4))
        lg.pack(side="bottom", fill="x", padx=20)
        mid.pack(fill="both", expand=True, padx=20, pady=(6, 2))

    def _style_ttk(self):
        s = ttk.Style(self.root)
        s.theme_use("clam")
        s.configure("Treeview", background=SURFACE, fieldbackground=SURFACE, foreground=TEXT,
                    bordercolor=BORDER, lightcolor=BORDER, darkcolor=BORDER,
                    rowheight=24, font=UI_FONT(9))
        s.configure("Treeview.Heading", background=BG, foreground=TEXT, relief="flat",
                    font=UI_FONT(9, "bold"), bordercolor=BORDER)
        s.map("Treeview", background=[("selected", ACCENT)], foreground=[("selected", "#ffffff")])
        s.map("Treeview.Heading", background=[("active", BORDER)])
        s.configure("Horizontal.TProgressbar", troughcolor=SURFACE, background=ACCENT, thickness=6,
                    bordercolor=SURFACE, lightcolor=ACCENT, darkcolor=ACCENT)
        s.configure("TSeparator", background=BORDER)
        s.configure("TCombobox", fieldbackground=SURFACE, background=SURFACE, foreground=TEXT,
                    arrowcolor=TEXT, bordercolor=BORDER, lightcolor=SURFACE, darkcolor=SURFACE)
        s.map("TCombobox", fieldbackground=[("readonly", SURFACE)], foreground=[("readonly", TEXT)],
              selectbackground=[("readonly", SURFACE)], selectforeground=[("readonly", TEXT)])
        s.configure("Vertical.TScrollbar", background=BORDER, troughcolor=SURFACE, bordercolor=SURFACE,
                    lightcolor=BORDER, darkcolor=BORDER, arrowcolor=TEXT)
        s.map("Vertical.TScrollbar", background=[("active", ACCENT)])
        self.root.option_add("*TCombobox*Listbox.background", SURFACE)
        self.root.option_add("*TCombobox*Listbox.foreground", TEXT)
        self.root.option_add("*TCombobox*Listbox.selectBackground", ACCENT)

    # ---- language / theme / config ----------------------------------------------
    def _apply_lang(self):
        self.root.title(self.t("app_name"))
        self.lbl_title.configure(text=self.t("app_name"))
        for widget, key, attr in self._tr_widgets:
            try:
                widget.configure(**{attr: self.t(key)})
            except tk.TclError:
                pass
        self._update_headings()
        self._refresh_cover_label()
        self.cb_pattern.configure(values=[self.t("pat_" + k) for k in PATTERN_KEYS])
        self.cb_pattern.current(PATTERN_KEYS.index(self.pattern_key))
        self.cb_id3.configure(values=[self.t("id3_v23"), self.t("id3_v24")])
        self.cb_id3.current(1 if self.id3_var.get() == "4" else 0)
        for i in range(len(self.tracks)):
            self._refresh_row(i)
        self._on_select()

    def _on_lang_change(self):
        self.lang = self.lang_var.get()
        self._apply_lang()
        self._save_cfg()

    def _on_theme_change(self):
        self._save_cfg()
        messagebox.showinfo(self.t("theme_saved_title"), self.t("theme_saved_body"), parent=self.root)

    def _on_pattern_change(self, *_):
        self.pattern_key = PATTERN_KEYS[self.cb_pattern.current()]
        self._save_cfg()

    def _on_id3_change(self, *_):
        self.id3_var.set("4" if self.cb_id3.current() == 1 else "3")
        self._save_cfg()

    def _on_recursive_toggle(self):
        """Rescan automatically when 'Include subfolders' is switched. Edits already
        made are kept: ON only adds the newly found files; OFF only drops files that
        live in subfolders of the loaded folder (asking first if any has unsaved
        changes). Does nothing until a folder has been loaded."""
        self._save_cfg()
        base = self._base_folder
        if not base or not os.path.isdir(base):
            return
        if self._busy:
            self.recursive_var.set(not self.recursive_var.get())      # undo the click
            messagebox.showinfo(self.t("busy_title"), self.t("busy_body"), parent=self.root)
            self._save_cfg()
            return
        if self.recursive_var.get():
            self._log(self.t("log_sub_on"), "info")
            self._start_load(None, base=base)
            return
        drop = []
        for i, tr in enumerate(self.tracks):
            try:
                in_sub = len(Path(tr.path).relative_to(base).parts) > 1
            except ValueError:
                in_sub = False
            if in_sub:
                drop.append(i)
        # only YOUR edits count - filename guesses are simply regenerated on any rescan
        dirty = sum(1 for i in drop
                    if self.tracks[i].edited
                    and self._plan(self.tracks[i]))
        if dirty and not messagebox.askyesno(self.t("drop_sub_title"),
                                             self.t("drop_sub_body", n=dirty), parent=self.root):
            self.recursive_var.set(True)                             # keep subfolders ON
            self._save_cfg()
            return
        gone = set(drop)
        self.tracks = [t for i, t in enumerate(self.tracks) if i not in gone]
        self._rebuild_tree()
        self._log(self.t("log_sub_off", n=len(gone)), "info")

    def _on_aa_toggle(self):
        self._save_cfg()
        for i in range(len(self.tracks)):
            self._refresh_row(i)
        self._float_changed()

    def _save_cfg(self):
        _save_config({
            "lang": self.lang, "theme": self.theme_var.get(), "pattern": self.pattern_key,
            "last_folder": self.folder_var.get(), "recursive": self.recursive_var.get(),
            "backup": self.backup_var.get(), "clean_junk": self.clean_var.get(),
            "use_first_artist_if_album_artist_empty": self.aa_var.get(),
            "new_mp3_tag_version": f"ID3v2.{self.id3_var.get()}",
            "column_order": ",".join(self._col_order),
            "column_widths": self._current_col_widths(),
            "cover_image": self._cover["path"] if self._cover else "",
        })

    def _current_col_widths(self) -> str:
        """'play:40,file:230,...' - the widths the columns have right now."""
        try:
            return ",".join(f"{c}:{int(self.tree.column(c, 'width'))}" for c in TREE_COLUMNS)
        except tk.TclError:                 # tree already destroyed
            return ",".join(f"{c}:{w}" for c, w in self._col_widths.items())

    def _on_close(self):
        if self._loading:
            # Loading only READS tags, so quitting in the middle is safe: stop the worker
            # and close. (A save in progress is still protected below.)
            self._load_cancel.set()
        elif self._busy:
            messagebox.showinfo(self.t("busy_title"), self.t("busy_body"), parent=self.root)
            return
        self._save_cfg()
        self.root.destroy()

    # ---- logging -------------------------------------------------------------------
    def _log(self, text, tag="info"):
        self.log.configure(state="normal")
        self.log.insert("end", text + "\n", tag)
        self.log.see("end")
        self.log.configure(state="disabled")

    # ---- loading -------------------------------------------------------------------
    def _browse_folder(self):
        p = _native_dir_dialog(self.t("pick_folder"), self.folder_var.get())
        if p:
            self.folder_var.set(p)
            self._save_cfg()
            self._load_folder()

    def _add_files(self):
        files = _native_files_dialog(self.t("pick_files"), self.folder_var.get())
        if files:
            self._start_load([Path(f) for f in files], base=None)

    def _load_folder(self):
        folder = self.folder_var.get().strip()
        if not folder or not os.path.isdir(folder):
            return
        self._save_cfg()
        self._start_load(None, base=folder)

    def _start_load(self, files, base):
        if not _MUTAGEN_OK:
            messagebox.showerror(self.t("no_mutagen_title"), self.t("no_mutagen_body"), parent=self.root)
            return
        if self._busy:
            messagebox.showinfo(self.t("busy_title"), self.t("busy_body"), parent=self.root)
            return
        self._busy = True
        self._loading = True
        self._pending = []
        self._base_before_load = self._base_folder
        cancel = self._load_cancel = threading.Event()     # fresh flag for every load
        self.btn_cancel_load.configure(state="normal")
        self.progress.configure(value=0, maximum=1)
        recursive = self.recursive_var.get()
        known = {str(t.path) for t in self.tracks}

        def worker():
            total = 0
            try:
                paths = files if files is not None else collect_audio_files(base, recursive, cancel)
                paths = [p for p in paths if str(p) not in known]
                total = len(paths)
                if not cancel.is_set():
                    self._q.put(("load_start", total))
                for n, p in enumerate(paths, 1):
                    if cancel.is_set():
                        break
                    try:
                        self._q.put(("loaded", p, read_tags(p), base, n))
                    except Exception as e:
                        self._q.put(("load_fail", p, str(e), n))
            except Exception as e:
                self._q.put(("load_error", f"{type(e).__name__}: {e}"))
            # ALWAYS end with exactly one terminal message, so the UI can never stay locked
            self._q.put(("load_cancelled" if cancel.is_set() else "load_done", total))

        threading.Thread(target=worker, daemon=True).start()

    def _cancel_load(self, *_):
        """Ask the running load to stop. Only loads can be cancelled - never a save. The
        worker stops after the file it is reading; everything it read so far is thrown away,
        so the list stays exactly as it was before the load started."""
        if not self._loading or self._load_cancel.is_set():
            return
        self._load_cancel.set()
        self.btn_cancel_load.configure(state="disabled")
        self._log(self.t("log_cancelling"), "info")

    def _finish_load_cancelled(self):
        self._pending = []                         # discard the half-read batch
        self._base_folder = self._base_before_load
        self._loading = False
        self._busy = False
        self.btn_cancel_load.configure(state="disabled")
        self.progress.configure(value=0)
        self._log(self.t("log_load_cancelled"), "info")

    def _batch_params(self, stems):
        strip = _detect_space_numbers(stems)
        return resolve_order(stems, self.pattern_key, strip), strip

    def _init_fields(self, tr: Track, guess: dict):
        tr.fields = dict(tr.original)
        tr.guessed = set()
        tr.edited = tr.saved = False
        tr.error = ""
        tr.cover = None                 # Revert also drops a pending cover
        for f in FIELDS:
            if not tr.fields[f] and guess.get(f):
                tr.fields[f] = guess[f]
                tr.guessed.add(f)

    def _finish_load(self, n_total):
        batch = self._pending
        self._pending = []
        if batch:
            stems = [t.path.stem for t in batch]
            order, strip = self._batch_params(stems)
            chosen = [self.tracks[i] for i in self._selected()]
            for t in batch:
                self._init_fields(t, guess_from_filename(t.path.stem, order, strip, self.clean_var.get()))
            batch.sort(key=lambda t: _natural_key(str(t.path)))
            self.tracks.extend(batch)
            if not self._custom_order:
                self.tracks.sort(key=lambda t: _natural_key(str(t.path)))
            if self._sort:
                self.tracks = self._sorted_tracks(*self._sort)           # keep the heading sort
            else:
                self.tracks.sort(key=lambda t: not self._has_changes(t))     # stable
            self.tree.selection_set([])
            self._rebuild_tree()
            self.tree.selection_set([str(i) for i, t in enumerate(self.tracks) if t in chosen])
        self._busy = False
        self._loading = False
        self.btn_cancel_load.configure(state="disabled")
        self.progress.configure(value=0)
        self._log(self.t("log_loaded", n=len(batch)), "info")

    # ---- tree --------------------------------------------------------------------------
    def _plan(self, tr: Track) -> dict:
        """What would be written to this file: changed text fields + a pending cover."""
        plan = build_plan(tr.fields, tr.original, self.aa_var.get())
        if tr.cover is not None:
            plan["cover"] = tr.cover
        return plan

    def _status_key(self, tr: Track, plan: dict) -> str:
        if tr.error:
            return "st_error"
        if plan:
            # still "Guessed" while any guessed field is waiting to be written, so
            # bulk album edits can never hide an unreviewed title/artist guess
            return "st_guess" if (tr.guessed & set(plan)) else "st_edit"
        return "st_saved" if tr.saved else "st_tags"

    def _row_values(self, tr: Track):
        plan = self._plan(tr)
        aa = tr.fields["albumartist"]
        if not aa and "albumartist" in plan:
            aa = plan["albumartist"] + "  (auto)"
        key = self._status_key(tr, plan)
        tag = {"st_error": "error", "st_edit": "edit", "st_guess": "guess",
               "st_saved": "saved"}.get(key, "plain")
        cover = self.t("cover_new") if tr.cover is not None else self.t("cover_yes" if tr.art else "cover_no")
        return ("\u25b6", tr.display, tr.fields["title"], tr.fields["artists"], tr.fields["album"],
                aa, cover, self.t(key)), tag

    def _refresh_row(self, i: int):
        if 0 <= i < len(self.tracks) and self.tree.exists(str(i)):
            vals, tag = self._row_values(self.tracks[i])
            self.tree.item(str(i), values=vals, tags=(tag,))

    def _rebuild_tree(self):
        sel = {int(s) for s in self.tree.selection()}
        self.tree.delete(*self.tree.get_children())
        base = Path(self._base_folder) if self._base_folder else None
        for i, tr in enumerate(self.tracks):
            try:
                if base and not tr.display:
                    tr.display = str(tr.path.relative_to(base))
            except ValueError:
                pass
            vals, tag = self._row_values(tr)
            self.tree.insert("", "end", iid=str(i), values=vals, tags=(tag,))
        keep = [str(i) for i in sel if i < len(self.tracks)]
        if keep:
            self.tree.selection_set(keep)
        self._on_select()

    def _selected(self):
        return [int(s) for s in self.tree.selection()]

    def _targets(self, only_selected: bool):
        return self._selected() if only_selected else list(range(len(self.tracks)))

    def _remove_selected(self):
        if self._busy:
            return
        drop = set(self._selected())
        self.tracks = [t for i, t in enumerate(self.tracks) if i not in drop]
        self._rebuild_tree()

    def _clear_list(self):
        if self._busy:
            return
        self.tracks = []
        self._base_folder = ""
        self._custom_order = False
        self._sort = None
        self._update_headings()
        self._rebuild_tree()

    # ---- order ---------------------------------------------------------------------------
    def _has_changes(self, tr: Track) -> bool:
        return bool(self._plan(tr))

    def _reorder(self, new_order):
        """Show the same files in a new order; the selection follows the files."""
        if new_order == self.tracks:
            return
        chosen = [self.tracks[i] for i in self._selected()]
        self.tracks = new_order
        for i in range(len(self.tracks)):
            self._refresh_row(i)
        self.tree.selection_set([str(i) for i, t in enumerate(self.tracks) if t in chosen])
        self._on_select()

    def _update_headings(self):
        """Column headings: translated, clickable (sort), with an arrow on the sorted one."""
        for c in self.tree["columns"]:
            if c == "play":
                self.tree.heading(c, text="")
                continue
            arrow = ""
            if self._sort and self._sort[0] == c:
                arrow = "  \u25bc" if self._sort[1] else "  \u25b2"
            self.tree.heading(c, text=self.t("col_" + c) + arrow)

    def _sorted_tracks(self, col, descending):
        """self.tracks sorted by what the column SHOWS (numbers in names sort naturally:
        2 before 10). Files with pending changes come first (sorted among themselves), then
        the rest; empty cells always stay at the bottom of their group, in either direction."""
        idx = list(self.tree["columns"]).index(col)

        def ordered(group):
            filled, empty = [], []
            for tr in group:
                val = str(self._row_values(tr)[0][idx]).strip()
                (filled if val else empty).append((val, tr))
            filled.sort(key=lambda vt: _natural_key(vt[0]), reverse=descending)
            return [tr for _, tr in filled] + [tr for _, tr in empty]

        changed = [tr for tr in self.tracks if self._has_changes(tr)]
        same = [tr for tr in self.tracks if not self._has_changes(tr)]
        return ordered(changed) + ordered(same)     # files with pending changes stay on top

    def _sort_by(self, col):
        """Heading click: A-Z first, the next click on the same heading flips to Z-A."""
        if col == "play" or self._busy:      # a running save/load refers to rows by position
            return
        descending = bool(self._sort and self._sort[0] == col and not self._sort[1])
        self._sort = (col, descending)
        self._custom_order = True            # new files are added at the end, not re-sorted by path
        self._reorder(self._sorted_tracks(col, descending))
        self._update_headings()
        if self.tree.selection():
            self.tree.see(self.tree.selection()[0])

    def _float_changed(self):
        """Files with pending changes go to the top; otherwise the order is kept."""
        if self._busy:              # a running save refers to rows by position
            return
        if self._sort:              # heading sort stays, changed files still go on top
            self._reorder(self._sorted_tracks(*self._sort))
        else:
            self._reorder(sorted(self.tracks, key=lambda t: not self._has_changes(t)))
        if self.tree.selection():
            self.tree.see(self.tree.selection()[0])

    # ---- mouse: play, drag to reorder, hover tip -----------------------------------------
    def _cell_at(self, event):
        """-> (row id, is it the play column), or (None, False) outside the rows."""
        row = self.tree.identify_row(event.y)
        if not row or self.tree.identify_region(event.x, event.y) not in ("cell", "tree"):
            return None, False
        return row, self.tree.identify_column(event.x) == "#1"

    def _play(self, i: int):
        path = self.tracks[i].path
        try:
            if not path.is_file():
                raise OSError("file not found")
            if os.name == "nt":
                os.startfile(str(path))
                return
            opener = "open" if sys.platform == "darwin" else "xdg-open"
            proc = subprocess.Popen([opener, str(path)], stdout=subprocess.DEVNULL,
                                    stderr=subprocess.DEVNULL, start_new_session=True)
        except OSError as e:
            self._log(self.t("log_play_err", name=path.name, err=e), "err")
            return

        def wait():
            code = proc.wait()
            if code > 0:
                self._q.put(("play_fail", path.name, f"{opener} exit code {code}"))

        threading.Thread(target=wait, daemon=True).start()

    def _show_in_folder(self, i: int):
        """Open the system file manager with this file selected."""
        path = Path(os.path.abspath(self.tracks[i].path))

        def fail(err):
            self._q.put(("folder_fail", path.name, str(err)))

        if not path.parent.is_dir():
            fail("folder not found")
            return
        if os.name == "nt":
            try:
                if path.is_file():
                    subprocess.Popen(f'explorer /select,"{path}"')     # quotes are required here
                else:
                    os.startfile(str(path.parent))
            except OSError as e:
                fail(e)
            return

        def work():
            quiet = {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
            try:
                if sys.platform == "darwin":
                    subprocess.run(["open", "-R", str(path)], **quiet)
                    return
                if path.is_file():
                    # the standard Linux request (Dolphin, Nautilus, Nemo, Thunar...)
                    if shutil.which("dbus-send") and subprocess.run(
                            ["dbus-send", "--session", "--print-reply",
                             "--dest=org.freedesktop.FileManager1", "--type=method_call",
                             "/org/freedesktop/FileManager1",
                             "org.freedesktop.FileManager1.ShowItems",
                             f"array:string:{path.as_uri()}", "string:"], **quiet).returncode == 0:
                        return
                    for manager in ("dolphin", "nautilus"):
                        if shutil.which(manager):
                            subprocess.Popen([manager, "--select", str(path)],
                                             start_new_session=True, **quiet)
                            return
                # last resort: open the folder, without selecting the file
                code = subprocess.run(["xdg-open", str(path.parent)], **quiet).returncode
                if code:
                    fail(f"xdg-open exit code {code}")
            except OSError as e:
                fail(e)

        threading.Thread(target=work, daemon=True).start()

    def _on_tree_right(self, event):
        row, _ = self._cell_at(event)
        if row is None or self._drag:
            return None
        self._hide_tip(forget=False)
        if row not in self.tree.selection():
            self.tree.selection_set(row)
            self.tree.focus(row)
        self._show_in_folder(int(row))
        return "break"

    def _col_spans(self):
        """[(column id, left x, right x)] in the order the columns are shown."""
        out, x = [], 0
        for c in self._col_order:
            w = int(self.tree.column(c, "width"))
            out.append((c, x, x + w))
            x += w
        return out

    def _col_at_x(self, x):
        for c, left, right in self._col_spans():
            if left <= x < right:
                return c
        return None

    def _drag_heading(self, event):
        """Move the pressed column left/right as the pointer crosses the middle of its
        neighbour. The play column stays first."""
        hdr = self._hdr
        if not hdr["moved"] and abs(event.x - hdr["x"]) < 8:
            return
        hdr["moved"] = True
        self.tree.configure(cursor="fleur")
        for tgt, left, right in self._col_spans():
            if left <= event.x < right:
                break
        else:
            return
        if tgt in ("play", hdr["col"]):
            return
        order = list(self._col_order)
        i, j = order.index(hdr["col"]), order.index(tgt)
        mid = (left + right) / 2
        if (j > i and event.x > mid) or (j < i and event.x < mid):
            order.insert(j, order.pop(i))
            self._col_order = order
            self.tree.configure(displaycolumns=order)

    def _on_tree_press(self, event):
        self._hide_tip(forget=False)
        self._drag = None
        self._hdr = None
        if self.tree.identify_region(event.x, event.y) == "heading":
            col = self._col_at_x(event.x)
            if col and col != "play":       # click = sort, drag sideways = move the column
                self._hdr = {"col": col, "x": event.x, "moved": False}
                self.tree.focus_set()
                return "break"
            return None
        row, on_play = self._cell_at(event)
        if row is None:
            return None                     # column borders: keep column resizing
        if on_play:
            self._play(int(row))
            return "break"                  # playing does not change the selection
        self._drag = {"row": row, "y": event.y, "moved": False, "keep": False}
        sel = self.tree.selection()
        if row in sel and len(sel) > 1 and not event.state & 0x0005:    # no Shift / Ctrl
            self._drag["keep"] = True       # so that several rows can be dragged together
            self.tree.focus_set()
            return "break"
        return None

    def _on_tree_drag(self, event):
        if self._hdr is not None:
            self._drag_heading(event)
            return "break"
        drag = self._drag
        if drag is None:
            return None
        if self._busy or (not drag["moved"] and abs(event.y - drag["y"]) < 6):
            return "break"
        drag["moved"] = True
        self.tree.configure(cursor="sb_v_double_arrow")
        if event.y < 28:
            self.tree.yview_scroll(-1, "units")
        elif event.y > self.tree.winfo_height() - 12:
            self.tree.yview_scroll(1, "units")
        target = self.tree.identify_row(event.y)
        sel = sorted(self._selected())
        if not target or not sel or int(target) in sel:
            return "break"
        t = int(target)
        moving = [self.tracks[i] for i in sel]
        rest = [tr for i, tr in enumerate(self.tracks) if i not in sel]
        at = rest.index(self.tracks[t]) + (1 if t > sel[0] else 0)
        self._custom_order = True
        if self._sort:                      # hand-made order: drop the heading arrow
            self._sort = None
            self._update_headings()
        self._reorder(rest[:at] + moving + rest[at:])
        return "break"

    def _on_tree_release(self, _event):
        hdr, self._hdr = self._hdr, None
        if hdr is not None:
            self.tree.configure(cursor="")
            if hdr["moved"]:
                self._save_cfg()            # remember the new column order
            elif (self.tree.identify_region(_event.x, _event.y) == "heading"
                  and self._col_at_x(_event.x) == hdr["col"]):
                self._sort_by(hdr["col"])   # plain click on the heading
            return "break"
        drag, self._drag = self._drag, None
        self.tree.configure(cursor="")
        if drag and drag["keep"] and not drag["moved"]:     # plain click inside a selection
            self.tree.selection_set(drag["row"])
            self.tree.focus(drag["row"])
        widths = self._current_col_widths()
        if widths != getattr(self, "_saved_widths", None):  # a column border was dragged
            self._saved_widths = widths
            self._save_cfg()

    def _on_tree_double(self, event):
        row, on_play = self._cell_at(event)
        if row is None:
            return None
        self._hide_tip(forget=False)
        if not on_play:                     # the play column already acted on the first click
            self._play(int(row))
        return "break"

    def _on_tree_hover(self, event):
        row, on_play = self._cell_at(event)
        if row is None:
            self.tree.configure(cursor="")
            self._hide_tip()
            return
        self.tree.configure(cursor="hand2" if on_play else "")
        if (row, on_play) != self._tip_cell:
            self._hide_tip()
            self._tip_cell = (row, on_play)
            if on_play:
                self._tip_after = self.root.after(500, self._show_tip, "tip_click")
            else:                                   # anywhere else on the row: its cover image
                self._tip_after = self.root.after(350, self._show_cover_tip, row)

    def _place_tip(self, tip, x, y):
        """Put the popup next to the pointer, kept inside the screen."""
        tip.update_idletasks()
        w, h = tip.winfo_reqwidth(), tip.winfo_reqheight()
        sw, sh = tip.winfo_screenwidth(), tip.winfo_screenheight()
        px = x + 14 if x + 14 + w <= sw else max(0, x - 14 - w)
        py = y + 18 if y + 18 + h <= sh else max(0, sh - h - 8)
        tip.wm_geometry(f"+{px}+{py}")

    def _show_tip(self, key):
        self._tip_after = None
        x, y = self.root.winfo_pointerxy()
        self._tip = tip = tk.Toplevel(self.root)
        tip.wm_overrideredirect(True)
        tk.Label(tip, text=self.t(key), bg=SURFACE, fg=TEXT, font=UI_FONT(9), padx=8, pady=3,
                 highlightthickness=1, highlightbackground=ACCENT, justify="left").pack()
        self._place_tip(tip, x, y)

    def _cover_entry(self, tr, box=None):
        """Cached thumbnail (at most box x box px) of the track's cover: None = no cover,
        {'photo': None} = the image could not be decoded. A cover that is chosen but not
        saved yet is previewed too."""
        box = box or self._cover_box
        if tr.cover is not None:
            key, data = ("new", id(tr.cover["data"]), box), tr.cover["data"]
        else:
            try:
                key, data = (str(tr.path), tr.path.stat().st_mtime_ns, box), None
            except OSError:
                return None
        if key in self._cover_cache:
            self._cover_cache.move_to_end(key)
            return self._cover_cache[key]
        if data is None:
            try:
                data = _read_cover_bytes(tr.path)
            except Exception:
                data = None
        entry = None
        if data:
            try:
                photo, w, h = _cover_photo(data, box)
                entry = {"photo": photo, "w": w, "h": h}
            except Exception:
                entry = {"photo": None}
        self._cover_cache[key] = entry
        while len(self._cover_cache) > 80:
            self._cover_cache.popitem(last=False)
        return entry

    def _show_cover_tip(self, row):
        """Popup with the cover image of the row under the pointer."""
        self._tip_after = None
        try:
            tr = self.tracks[int(row)]
        except (ValueError, IndexError):
            return
        if self._busy:                              # a save is running: leave the files alone
            return
        try:
            entry = self._cover_entry(tr)
        except Exception:
            entry = {"photo": None}
        if entry is None:
            self._show_tip("tip_nocover")
            return
        if entry["photo"] is None:
            self._show_tip("tip_badimg" if _PIL_OK else "tip_nopreview")
            return
        x, y = self.root.winfo_pointerxy()
        self._tip = tip = tk.Toplevel(self.root)
        tip.wm_overrideredirect(True)
        frame = tk.Frame(tip, bg=SURFACE, highlightthickness=1, highlightbackground=ACCENT)
        frame.pack()
        pic = tk.Label(frame, image=entry["photo"], bg=SURFACE, bd=0)
        pic.image = entry["photo"]                  # keep a reference alive
        pic.pack(padx=6, pady=(6, 2))
        tk.Label(frame, text=f"{entry['w']} \u00d7 {entry['h']}", bg=SURFACE, fg=MUTED,
                 font=UI_FONT(8)).pack(pady=(0, 5))
        self._place_tip(tip, x, y)

    def _hide_tip(self, forget=True):
        if self._tip_after:
            self.root.after_cancel(self._tip_after)
        if self._tip:
            self._tip.destroy()
        self._tip = self._tip_after = None
        if forget:
            self._tip_cell = None

    # ---- cover box of the selected file ------------------------------------------------
    def _schedule_cover_panel(self):
        """Refresh the cover box a moment later, so holding an arrow key to run down the
        list doesn't read a file's cover for every row it passes."""
        if self._panel_after:
            self.root.after_cancel(self._panel_after)
        self._panel_after = self.root.after(60, self._refresh_cover_panel)

    def _set_cover_panel(self, photo=None, text="", info=""):
        self.lbl_cover.configure(image=photo or "", text="" if photo else text)
        self.lbl_cover.image = photo                # keep a reference alive
        self.lbl_cover_info.configure(text=info)

    def _refresh_cover_panel(self):
        self._panel_after = None
        sel = self._selected()
        if len(sel) != 1:
            self._set_cover_panel(text=self.t("prev_multi", n=len(sel)) if sel else self.t("prev_none"))
            return
        tr = self.tracks[sel[0]]
        if self._busy and tr.cover is None:         # a save is running: leave the files alone
            self._set_cover_panel(text="\u2026")    # (refreshed again when it finishes)
            return
        try:
            entry = self._cover_entry(tr, self._panel_box)
        except Exception:
            entry = {"photo": None}
        if entry is None:
            self._set_cover_panel(text=self.t("tip_nocover"))
        elif entry["photo"] is None:
            self._set_cover_panel(text=self.t("tip_badimg" if _PIL_OK else "tip_nopreview"))
        else:
            info = f"{entry['w']} \u00d7 {entry['h']}"
            if tr.cover is not None:
                info += f"  \u2022  {self.t('cover_new')}"
            self._set_cover_panel(entry["photo"], info=info)

    # ---- editor ------------------------------------------------------------------------
    def _on_select(self, *_):
        sel = self._selected()
        self._ed_loading = True
        try:
            if len(sel) == 1:
                tr = self.tracks[sel[0]]
                for f in ("title", "artists", "album", "albumartist"):
                    self.ed_vars[f].set(tr.fields[f])
                    self.ed_entries[f].configure(state="normal", fg=GOLD if f in tr.guessed else TEXT)
                self.lbl_hint.configure(text=f"{tr.path.name}")
            else:
                for f in self.ed_vars:
                    self.ed_vars[f].set("")
                    self.ed_entries[f].configure(state="disabled")
                self.lbl_hint.configure(text=self.t("hint_multi", n=len(sel)) if sel else self.t("hint_none"))
        finally:
            self._ed_loading = False
        self._schedule_cover_panel()

    def _on_editor_change(self, field):
        if self._ed_loading:
            return
        sel = self._selected()
        if len(sel) != 1:
            return
        tr = self.tracks[sel[0]]
        tr.fields[field] = self.ed_vars[field].get()
        tr.guessed.discard(field)
        tr.edited = True
        tr.saved = False
        tr.error = ""
        self.ed_entries[field].configure(fg=TEXT)
        self._refresh_row(sel[0])

    # ---- cover image ---------------------------------------------------------------------
    def _refresh_cover_label(self):
        c = self._cover
        if c is None:
            self.cover_var.set(self.t("cover_none"))
        else:
            self.cover_var.set(f"{c['name']}  -  {c['w']}x{c['h']} {c['mime'].split('/')[1].upper()}, "
                               f"{max(1, len(c['data']) // 1024)} KB")

    def _choose_cover(self):
        """Pick the image. Nothing is changed in any file here. -> True if one was chosen."""
        sel = self._selected()
        start = (self._cover_dir or (str(self.tracks[sel[0]].path.parent) if sel else "")
                 or self.folder_var.get())
        path = _native_image_dialog(self.t("pick_image"), start)
        if not path:
            return False
        try:
            cover = _read_image(path)
        except ValueError as e:
            messagebox.showerror(self.t("img_err_title"), self.t(str(e)), parent=self.root)
            return False
        except OSError as e:
            messagebox.showerror(self.t("img_err_title"), self.t("img_err_read", err=e), parent=self.root)
            return False
        self._cover = cover
        self._cover_dir = str(Path(path).parent)
        self._refresh_cover_label()
        self._save_cfg()
        return True

    def _reset_cover(self):
        """Forget the chosen image (also removes it from the .ini). Covers already applied to
        rows stay pending - use Revert on those rows to drop them."""
        self._cover = None
        self._refresh_cover_label()
        self._save_cfg()

    def _apply_to(self, only_selected: bool):
        """Apply everything set in the "Album info and cover image" box - album, album artist and,
        if one is chosen, the cover - to the SELECTED files or to ALL files in the list.
        Empty fields are ignored. Applying to ALL asks for confirmation first. Nothing reaches
        the music files until Save (same checks and backups as the tags)."""
        if self._busy:                       # a running load/save refers to rows by position
            messagebox.showinfo(self.t("busy_title"), self.t("busy_body"), parent=self.root)
            return
        targets = self._targets(only_selected)
        if not targets:
            messagebox.showinfo(self.t("nosel_title") if only_selected else self.t("apply_nothing_title"),
                                self.t("apply_need_sel" if only_selected else "apply_no_files"),
                                parent=self.root)
            return
        album, aa, cover = self.bulk_album.get().strip(), self.bulk_aa.get().strip(), self._cover
        if not (album or aa or cover):
            messagebox.showinfo(self.t("apply_nothing_title"), self.t("apply_nothing_body"), parent=self.root)
            return
        if not only_selected:                # the risky one: make the user confirm
            what = "\n".join(f"  - {self.t(key)}: {val}" for key, val in
                             (("album", album), ("album_artist", aa),
                              ("cover_image", cover["name"] if cover else "")) if val)
            if not messagebox.askyesno(self.t("apply_all_title"),
                                       self.t("apply_all_body", n=len(targets), what=what),
                                       icon="warning", default="no", parent=self.root):
                return
        cover_done = 0
        for i in targets:
            tr = self.tracks[i]
            for f, v in (("album", album), ("albumartist", aa)):
                if v:
                    tr.fields[f] = v
                    tr.guessed.discard(f)
                    tr.edited, tr.saved, tr.error = True, False, ""
            if cover is not None:
                if tr.kind == "asf":
                    self._log(self.t("log_cover_skipped", name=tr.path.name), "err")
                else:
                    tr.cover = cover
                    tr.edited, tr.saved, tr.error = True, False, ""
                    cover_done += 1
            self._refresh_row(i)
        self._log(self.t("log_bulk_applied", n=len(targets)), "info")
        if cover_done:
            self._log(self.t("log_cover_applied", name=cover["name"], n=cover_done), "info")
        self._on_select()
        self._float_changed()

    def _album_from_folder(self):
        sel = self._selected()
        pool = sel or list(range(len(self.tracks)))
        if pool:
            self.bulk_album.set(self.tracks[pool[0]].path.parent.name)
        elif self.folder_var.get().strip():
            self.bulk_album.set(Path(self.folder_var.get().strip()).name)

    def _reguess_selected(self):
        if not self.tracks:
            return
        order, strip = self._batch_params([t.path.stem for t in self.tracks])
        for i in self._selected():
            tr = self.tracks[i]
            g = guess_from_filename(tr.path.stem, order, strip, self.clean_var.get())
            for f in ("title", "artists"):
                if g[f]:
                    tr.fields[f] = g[f]
                    tr.guessed.add(f)
            if g["album"] and not tr.fields["album"]:
                tr.fields["album"] = g["album"]
                tr.guessed.add("album")
            tr.edited, tr.saved, tr.error = tr.cover is not None, False, ""
            self._refresh_row(i)
        self._on_select()
        self._float_changed()

    def _revert_selected(self):
        if not self.tracks:
            return
        order, strip = self._batch_params([t.path.stem for t in self.tracks])
        for i in self._selected():
            tr = self.tracks[i]
            self._init_fields(tr, guess_from_filename(tr.path.stem, order, strip, self.clean_var.get()))
            self._refresh_row(i)
        self._on_select()
        self._float_changed()

    # ---- saving ------------------------------------------------------------------------
    def _save(self, only_selected: bool):
        if self._busy:
            messagebox.showinfo(self.t("busy_title"), self.t("busy_body"), parent=self.root)
            return
        jobs = []
        for i in self._targets(only_selected):
            tr = self.tracks[i]
            plan = self._plan(tr)
            if plan:
                jobs.append((i, tr.path, plan))
        if not jobs:
            messagebox.showinfo(self.t("nothing_title"), self.t("nothing_body"), parent=self.root)
            return
        bk = self.t("bk_on") if self.backup_var.get() else self.t("bk_off")
        if not messagebox.askyesno(self.t("confirm_title"), self.t("confirm_body", n=len(jobs), bk=bk),
                                   parent=self.root):
            return
        self._busy = True
        self._save_cfg()
        self.progress.configure(value=0, maximum=len(jobs))
        backup, id3v = self.backup_var.get(), 4 if self.id3_var.get() == "4" else 3
        run_id = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

        def worker():
            ok = fail = 0
            for n, (i, path, plan) in enumerate(jobs, 1):
                try:
                    safe_write_tags(path, plan, backup, id3v, run_id)
                    art = None
                    if "cover" in plan:
                        try:
                            art = read_tags(path)["art"]
                        except Exception:
                            art = None
                    ok += 1
                    self._q.put(("save_ok", i, plan, n, art))
                except TagWriteError as e:
                    fail += 1
                    self._q.put(("save_err", i, str(e), n))
                except Exception as e:
                    fail += 1
                    self._q.put(("save_err", i, f"{type(e).__name__}: {e}", n))
            self._q.put(("save_done", ok, fail))

        threading.Thread(target=worker, daemon=True).start()

    # ---- worker queue ---------------------------------------------------------------------
    def _poll(self):
        try:
            while True:
                msg = self._q.get_nowait()
                kind = msg[0]
                if kind == "load_start":
                    self._log(self.t("log_loading", n=msg[1]), "info")
                    self.progress.configure(maximum=max(1, msg[1]), value=0)
                elif kind == "loaded":
                    _, p, info, base, n = msg
                    if base:
                        self._base_folder = base
                        try:
                            disp = str(p.relative_to(base))
                        except ValueError:
                            disp = p.name
                    else:
                        disp = p.name
                    self._pending.append(Track(p, disp, info))
                    self.progress.configure(value=n)
                elif kind == "load_fail":
                    _, p, err, n = msg
                    self._log(self.t("log_skipped", name=p.name, err=err), "err")
                    self.progress.configure(value=n)
                elif kind == "load_done":
                    self._finish_load(msg[1])
                elif kind == "load_cancelled":
                    self._finish_load_cancelled()
                elif kind == "load_error":
                    self._log(self.t("log_load_error", err=msg[1]), "err")
                elif kind == "save_ok":
                    _, i, plan, n, art = msg
                    tr = self.tracks[i]
                    for f, v in plan.items():
                        if f != "cover":
                            tr.original[f] = join_artists(v) if f == "artists" else v
                    if "cover" in plan:
                        tr.cover = None
                        tr.art = art if art is not None else max(tr.art, 1)
                    tr.guessed.clear()
                    tr.edited, tr.saved, tr.error = False, True, ""
                    self._refresh_row(i)
                    self.progress.configure(value=n)
                    self._log(self.t("log_ok", name=tr.path.name), "ok")
                elif kind == "save_err":
                    _, i, err, n = msg
                    tr = self.tracks[i]
                    tr.error = err
                    self._refresh_row(i)
                    self.progress.configure(value=n)
                    self._log(self.t("log_err", name=tr.path.name, err=err), "err")
                elif kind == "save_done":
                    self._busy = False
                    self._log(self.t("log_done", ok=msg[1], fail=msg[2]), "ok" if not msg[2] else "err")
                    self._on_select()
                    self._float_changed()
                elif kind == "folder_fail":
                    self._log(self.t("log_folder_err", name=msg[1], err=msg[2]), "err")
                elif kind == "play_fail":
                    self._log(self.t("log_play_err", name=msg[1], err=msg[2]), "err")
        except queue.Empty:
            pass
        self.root.after(60, self._poll)

    def mainloop(self):
        self.root.mainloop()


# =============================================================================
#  Entry point
# =============================================================================

def _extract_icons(out_dir: str) -> None:
    """Write the embedded icon assets to *out_dir* (used by build.sh/build.bat):
    music_tagger_z.svg (Linux), music_tagger_z.ico (Windows .exe), .png (64x64)."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "music_tagger_z.svg").write_text(_ICON_SVG, encoding="utf-8")
    (out / "music_tagger_z.ico").write_bytes(zlib.decompress(base64.b64decode(_ICON_ICO_ZB64)))
    (out / "music_tagger_z.png").write_bytes(base64.b64decode(_ICON_PNG64_B64))
    if sys.stdout:
        print(f"Icons extracted to: {out}")


def main_entry():
    argv = sys.argv[1:]
    if len(argv) == 2 and argv[0] == "--extract-icons":
        _extract_icons(argv[1])
        return
    if argv == ["--version"]:
        if sys.stdout:
            print(f"Music Tagger Z {APP_VERSION}")
        return
    if not _MUTAGEN_OK:
        r = tk.Tk()
        r.withdraw()
        messagebox.showerror(_tr("en", "no_mutagen_title"), _tr("en", "no_mutagen_body"))
        r.destroy()
        return
    App().mainloop()


if __name__ == "__main__":
    main_entry()
