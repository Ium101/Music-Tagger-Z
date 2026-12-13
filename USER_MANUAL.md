<div align="center">

# Music Tagger Z - User Manual
### Manual do Usuário

Version / Versão 1.0

**[English](#en)** &nbsp;|&nbsp; **[Português (BR)](#pt)**

</div>

---

<a id="en"></a>

# English

## Contents

1. [Introduction](#en-intro)
2. [Installation](#en-install)
3. [The window, step by step](#en-tour)
4. [Tagging an album: a complete walkthrough](#en-workflow)
5. [The four fields and the cover image](#en-fields)
6. [How filenames are guessed](#en-guessing)
7. [Status and colors](#en-status)
8. [Buttons and options reference](#en-reference)
9. [Saving safely](#en-saving)
10. [Settings file, language and theme](#en-settings)
11. [Command line](#en-cli)
12. [Troubleshooting](#en-trouble)
13. [Tips](#en-tips)
14. [Limitations](#en-limits)
15. [Uninstalling](#en-uninstall)

---

<a id="en-intro"></a>

## 1. Introduction

Music files carry information about themselves - **tags** - that players use to show the song title, the artist and the album. Files downloaded or ripped over the years often have empty or wrong tags, but a useful hint in their **name**, like `Luna Vega - Neon Skyline.mp3`.

**Music Tagger Z** turns that hint into proper tags:

1. It reads the filename and **guesses** the title and the artist.
2. It shows you the guesses in a list. **You** check and correct them.
3. When you say so, it **writes** the tags into the files - in a way designed so that a file can never be damaged.

It edits four text fields: **Title**, **Artist(s)**, **Album** and **Album artist** - and, if you ask, sets a **cover image**. Everything else in your files (lyrics, track numbers, genre, year, ReplayGain, any other pictures...) is left alone.

---

<a id="en-install"></a>

## 2. Installation

### Requirements

| | Linux | Windows |
|---|---|---|
| Python | 3.10 or newer | 3.10 or newer, **only on the PC that builds the .exe** |
| Tk (tkinter) | Required (`build.sh` installs it if missing) | Included with the python.org installer |
| `mutagen` | Installed by `build.sh` | Installed by `build.bat` into a temporary environment |
| Pillow *(optional)* | Installed by `build.sh` | Installed by `build.bat` and bundled into the `.exe` |

Pillow is only used to preview cover images (in the cover box of the selected file and when you rest the mouse on a row). Without it the program works fully; PNG and GIF covers are still previewed, JPEG covers are not.

### Linux (BigLinux, Manjaro/Arch, Debian/Ubuntu, Fedora...)

```bash
git clone https://github.com/Ium101/Music-Tagger-Z.git
cd Music-Tagger-Z
chmod +x build.sh
./build.sh
```

`build.sh`:

- finds Python 3.10+ and checks Tk (installing it with `pacman`, `apt-get` or `dnf` if it is missing);
- installs `mutagen` for your user with `pip install --user` (on systems that block this, it retries with `--break-system-packages`), and then Pillow the same way - Pillow is an optional extra, so if it cannot be installed the setup continues with a warning;
- extracts the built-in icon and installs it to `~/.local/share/icons/`;
- creates a launcher `~/.local/bin/Music_Tagger_Z`, an **application-menu entry** (`~/.local/share/applications/Music_Tagger_Z.desktop`) and a **Desktop shortcut**;
- prints the exact location of each thing it created and refreshes the KDE menu cache;
- removes any `.venv`, `build/`, `dist/` or `__pycache__` left in the project folder.

The shortcuts point at the project folder, so the program always runs the file that is there. **If you move the folder, run `build.sh` again.**

You will find the entry in the application launcher under *Multimedia* (*Sound & Video*), or just search for "Music Tagger Z".

### Windows

Double-click **`build.bat`** (or run it from a terminal). It:

- finds Python 3.10+ and creates a temporary virtual environment;
- installs PyInstaller, `mutagen` and Pillow into it;
- builds a single file, **`Music_Tagger_Z.exe`**, in the same folder, with the icon built in;
- creates a **Desktop** shortcut and a **Start Menu** shortcut (it asks Windows for the real folders, so a Desktop redirected to OneDrive works too) and prints where it put them;
- refreshes the Windows Search icon cache (this briefly restarts the Start Menu process - the taskbar flickers once);
- deletes the temporary environment and build files.

The resulting `.exe` is self-contained: copy it anywhere, no Python needed. If you move it, run `build.bat` again so the shortcuts follow.

### Running from source (any system)

```bash
pip install mutagen pillow
python music_tagger_z.py
```

Pillow is optional (cover preview of JPEG images); `pip install mutagen` alone is enough to tag files.

---

<a id="en-tour"></a>

## 3. The window, step by step

From top to bottom:

| Area | What it is |
|---|---|
| **Header** | Program name, **Theme** (Dark / Light) and **Language** (EN / PT) switches. |
| **Music folder** | The folder to load. **Browse...** picks it, **Add files...** adds individual files, **Include subfolders** also reads subfolders, **Load folder** loads it. |
| **Filename pattern** | Tells the program how your filenames are organised (see [section 6](#en-guessing)). Next to it: *Strip junk...* and *Tag version for MP3s without tags*. |
| **Backup / Album artist options** | *Keep a backup of each original before saving* and *If album artist is empty, use the first artist*. |
| **Album info and cover image for many files** | Type an *Album* and/or *Album artist* and apply it to all files or only the selected ones. Below them, choose a *Cover image* and apply it to the selected files. |
| **File list** | One row per file: a play button, file name, title, artist(s), album, album artist, **cover** (Yes / No / New) and **status**. Select one or several rows. See *Working with the file list* below. |
| **List buttons** | *Remove selected from list* and *Clear list* (they never delete files from disk). |
| **Selected file** | The editor for the highlighted row: Title, Artist(s), Album, Album artist, plus *Swap title / artist*, *Guess again from filename* and *Revert*. On its right, the **cover box** always shows the cover of the selected file (see [Cover images](#en-cover)). |
| **Save row** | *Save all changes*, *Save selected* and a progress bar. |
| **Log** | A short history of what was loaded, saved or failed. |

### Working with the file list

| Do this | What happens |
|---|---|
| **Click the play button** (first column) | Plays the file with your system's default player. **Double-clicking** anywhere else on a row does the same. |
| **Select a row** | The **cover box** at the right of the *Selected file* panel shows that file's cover (see [Cover images](#en-cover)). |
| **Rest the mouse on a row** | After a moment a small window shows the file's **cover image** and its original size in pixels - no need to select the row first (see [Cover images](#en-cover)). |
| **Right-click a row** | Opens your file manager with that file selected (Dolphin, Nautilus, Explorer, Finder...). |
| **Drag a row** up or down | Reorders the list. Several selected rows move together. |
| **Click a column heading** | Sorts by that column A-Z; click again for Z-A. Numbers sort naturally (2 before 10) and empty cells stay at the bottom. |
| **Drag a heading** sideways | Moves the column (the play-button column always stays first). |
| **Drag the border** between two headings | Changes the width of the column. |

Files that have changes waiting to be saved are kept at the top of the list, whatever the sorting. The **order and widths of the columns are remembered** between sessions in the settings file ([section 10](#en-settings)). The order of the rows is not remembered - the last folder is simply scanned again at start-up.

---

<a id="en-workflow"></a>

## 4. Tagging an album: a complete walkthrough

Imagine a folder `Neon Skyline` with files like `Luna Vega - Neon Skyline.mp3`, `Luna Vega - Paper Planes.mp3`, `03 - Kite Runners feat. Mira - Golden Hour (Official Video).mp3`...

**Step 1 - Load.** Click **Browse...**, choose the folder. It loads immediately. (Or paste the path and press **Load folder**.) Every file appears with the status **Guessed**.

**Step 2 - Check the guesses.** Gold text means "guessed from the filename". Click each row and look at the **Selected file** panel. If a title and artist are the wrong way round, click **Swap title / artist** (it works on several selected rows at once). If the whole batch is `Title - Artist`, change **Filename pattern** and use **Guess again from filename** on the selected rows.

**Step 3 - Fix the odd ones.** Type directly in the Title or Artist(s) box of the selected row. The row updates as you type. Separate several artists with `;`, for example `Kite Runners; Mira`.

**Step 4 - Album info.** Type the album (e.g. `Neon Skyline`) and, if you want, an album artist (e.g. `Various Artists`) in **Album info for many files**, then click **Apply to all**. *Album from folder name* copies the folder's name into the Album box for you. If you want a cover as well, click **Choose image...**, select the rows and click **Apply to all selected** (see [Cover images](#en-cover)).

**Step 5 - Save.** Click **Save all changes**. A window explains what is about to happen and asks for confirmation. After you accept, each file is written safely; rows turn green and say **Saved**, and the log lists every file.

*After saving: every row is green and the log reports 6 saved, 0 failed. (Screenshot shown with the light theme and Portuguese interface.)*

---

<a id="en-fields"></a>

## 5. The four fields and the cover image

| Field | Notes |
|---|---|
| **Title** | The song title. |
| **Artist(s)** | One or more artists, separated by **`;`** - for example `Kite Runners; Mira`. Duplicates (ignoring upper/lower case) are removed. |
| **Album** | The album name. |
| **Album artist** | The artist the *album* belongs to (`Various Artists` for compilations, the composer for a soundtrack...). Players use it to group an album. |

Rules that apply to every field:

- **Empty fields are never written.** Clearing a box does not erase the tag in the file; it simply leaves it as it is.
- **Unchanged values are not rewritten.** Only fields that differ from what the file already contains are written. A file with nothing to change is skipped.
- **Existing tags win.** When a file is loaded, any tag it already has is shown as is; guesses only fill the empty Title/Artist boxes.

**Several artists** are stored in the way each format prefers:

| Format | How `A; B` is stored |
|---|---|
| ID3v2.4 (MP3), FLAC, Ogg, Opus, M4A, WMA | Two separate values: *A* and *B* |
| ID3v2.3 (MP3) | One text: `A/B` (the v2.3 convention - the format cannot hold separate values) |

An MP3 that already has an ID3 tag keeps its version (v2.3 stays v2.3, v2.4 stays v2.4; an old v2.2 tag is upgraded to v2.3). For MP3s **without** tags, the option *Tag version for MP3s without tags* chooses v2.3 (most compatible, default) or v2.4.

<a id="en-cover"></a>

### Cover images

Besides the text fields, the program can set the **front cover** of your files. The controls are in the *Album info and cover image for many files* panel:

1. Click **Choose image...** and pick a JPEG or PNG file (up to 20 MB). Its name appears in the *Cover image* line. (**Reset image** forgets the choice.)
2. Select the files in the list and click **Apply to all selected**. If you have not chosen an image yet, you are asked for one first.
3. The rows now show **New** in the **Cover** column and count as *Edited*. Nothing has been written yet.
4. Click **Save all changes** (or **Save selected**). The cover goes through the same safe procedure as the tags ([section 9](#en-saving)), with the same backups.

Good to know:

- Only the **front cover** is replaced; any other pictures in the file are kept. (M4A / MP4 files have no picture types, so their cover is simply replaced.)
- **WMA files cannot receive a cover.** They are skipped and the log says so.
- **Revert** drops the cover that a row is waiting to receive. **Reset image** does not: rows that already received the image keep it until you save or revert them.
- The **Cover** column shows **Yes** when the file already contains a picture, **No** when it has none and **New** while a cover is waiting to be saved.
- The chosen image is remembered in the settings file, so it is still selected next time you start the program.

#### Cover box for the selected file

At the right of the **Selected file** panel there is a square box titled *Cover of the selected file*. Click a row and the box shows that file's cover, with its original size in pixels underneath.

- If a new cover is waiting to be saved, the box shows **that** image and adds *New* next to the size. After you save, it shows the cover that is now inside the file.
- With several rows selected it says how many are selected, with nothing selected it asks you to select a file, and a file without a picture shows *This file has no cover image*.
- Like the hover preview below, it only **reads** the file and is not refreshed from the file while a save is running.

#### Cover preview when you hover a row

The hover preview works on **any** row, selected or not, and independently of the cover box above. Rest the mouse on a row (anywhere except the play button) for about a third of a second and a small window shows the file's cover image, with its original size in pixels underneath. The picture is scaled down to fit (about 260 pixels on the long side, more on high-resolution screens); small pictures are not enlarged.

- If a new cover is waiting to be saved, the preview shows **that** image.
- A file without a picture shows *This file has no cover image*. If the file has pictures but none is marked as the front cover, the first one is shown.
- The preview only **reads** the file - it never changes it - and it is skipped while a save is running.
- JPEG covers (the most common kind) need the optional **Pillow** library, which the build scripts install. Without it PNG and GIF covers are still shown, and for the others the window says *Install Pillow to preview this cover: pip install pillow*. A damaged picture shows *The cover image could not be shown*.

---

<a id="en-guessing"></a>

## 6. How filenames are guessed

The program reads the filename (without the extension) and applies these steps:

1. **Disc/Track names** such as `My_Album_Disc_1_Track_4` are recognised: the title becomes `Track 4` and the album `My Album`.
2. **Underscores** become spaces.
3. **Track numbers** at the start are removed:
   - `01 - `, `01. `, `01_`, `01)` (1-3 digits followed by a separator) are always removed;
   - `01 ` (a number followed only by a space) is removed only when **most files** in the batch start that way - so `99 Luftballons` is left alone in a normal folder.
4. The rest is **split** on a spaced dash: ` - ` (also an en dash, em dash or `~` with spaces). A name such as `Artist_Name-Song_Title` (underscores and a single plain dash) is also split.
5. The parts are assigned according to **Filename pattern**:

   | Pattern | Meaning |
   |---|---|
   | **Auto-detect** (default) | Looks at the whole batch: if the *second* part repeats across files more than the first (for example `Song One - Luna Vega`, `Song Two - Luna Vega`), it assumes **Title - Artist**; otherwise **Artist - Title**. |
   | **Artist - Title** | First part = artist, everything after it = title. |
   | **Title - Artist** | Last part = artist, everything before it = title. |
   | **Title only** | The whole name is the title, no artist. |

6. **Guests** are split out of the artist: `Kite Runners feat. Mira` (also `ft.` and `featuring`) becomes two artists, `Kite Runners; Mira`.
7. **Junk** at the end of the title is removed when *Strip junk...* is ticked: `(Official Video)`, `(Official Music Video)`, `(Official Audio)`, `(Official Lyric Video)`, `(Official Visualizer)`, `(Lyrics)`, `(Lyric Video)`, `(Audio)`, `(Video)`, `(HD)`, `(HQ)`, `(4K)`, `(MV)`, `(Visualizer)` - in `()`, `[]` or `{}`.
8. If nothing can be split, the whole cleaned name becomes the **title** and the artist stays empty.

### Examples

| Filename | Pattern | Title | Artist(s) |
|---|---|---|---|
| `Luna Vega - Neon Skyline` | Artist - Title | Neon Skyline | Luna Vega |
| `07. Luna Vega - Paper Planes` | Artist - Title | Paper Planes | Luna Vega |
| `03 - Kite Runners feat. Mira - Golden Hour (Official Video)` | Artist - Title | Golden Hour | Kite Runners; Mira |
| `Static_Bloom_-_Slow_Motion` | Artist - Title | Slow Motion | Static Bloom |
| `Static_Bloom-Slow_Motion` | Artist - Title | Slow Motion | Static Bloom |
| `Neon Skyline - Luna Vega` | Title - Artist | Neon Skyline | Luna Vega |
| `02 Slow Motion` (most files start with a number) | Artist - Title | Slow Motion | *(empty)* |
| `Midnight Radio` | any | Midnight Radio | *(empty)* |
| `Ocean Drive Mix - Part 1 - Intro` (three parts) | Artist - Title | Part 1 - Intro | Ocean Drive Mix |
| `Hyperspace_Neptunia_Unlimited_Disc_1_Track_4` | any | Track 4 | *(empty)*, album *Hyperspace Neptunia Unlimited* |
| `Neon Skyline - Luna Vega` | Title only | Neon Skyline - Luna Vega | *(empty)* |

**What a guess cannot know:** a filename like `1999 - Prince` is ambiguous (artist or title first?), and names with three or more parts are split at the first dash. The guesses are only a starting point - that is why they are shown in gold and nothing is written until you save. Use **Swap title / artist** and the editor to correct them.

---

<a id="en-status"></a>

## 7. Status and colors

| Status | Row color | Meaning |
|---|---|---|
| **No changes** | normal text | The file already has these values - nothing to write. |
| **Guessed** | gold | There are values waiting to be written that still come from the filename. The row stays gold until every such field has been edited or saved - so applying an album to everyone can never hide an unchecked guess. |
| **Edited** | pink | Everything waiting to be written was set by you. |
| **Saved** | green | Written and verified. |
| **Error** | red | The file could not be written; the log and the file itself are untouched. |

In the **Selected file** panel, an individual box with gold text is a guessed value; it turns normal as soon as you edit it.

A new cover waiting to be saved counts as a change too: such a row shows **Edited** (and **New** in the Cover column).

When *If album artist is empty, use the first artist* is ticked, the Album artist column shows the value that will be written followed by `(auto)`.

---

<a id="en-reference"></a>

## 8. Buttons and options reference

### Loading

| Control | What it does |
|---|---|
| **Browse...** | Opens a folder picker (native KDE dialog on KDE, then zenity, then the standard Tk dialog) and loads the chosen folder. |
| **Add files...** | Adds individual music files, even from different folders. |
| **Include subfolders** | Also reads subfolders. **Toggling it rescans automatically:** switching it on adds the files from subfolders; switching it off removes them from the list. Edits you have made to other files are kept; if a subfolder file has edits of yours, you are asked before it is removed. Does nothing until a folder has been loaded. |
| **Load folder** | Loads the folder in the box. Files already in the list are not added twice. |
| **Remove selected from list** | Removes rows from the list. Files on disk are never touched. |
| **Clear list** | Empties the list. |

### Guessing options

| Control | What it does |
|---|---|
| **Filename pattern** | Auto-detect, Artist - Title, Title - Artist or Title only (see [section 6](#en-guessing)). It is used when files are loaded and by *Guess again*. |
| **Strip junk like (Official Video)...** | Removes tags such as `(Official Video)` from guessed titles. |

### Saving options

| Control | What it does |
|---|---|
| **Keep a backup of each original before saving** | Copies each original to `_tag_backups/<date_time>/` inside its own folder before replacing it. On by default. |
| **If album artist is empty, use the first artist** | For files with no album artist (in the file or in the list), writes the first artist as album artist. Off by default. |
| **Tag version for MP3s without tags** | ID3 version for MP3s that have no tag yet: v2.3 (most compatible) or v2.4. Files that already have a tag keep their version. |

### Album info and cover image for many files

| Control | What it does |
|---|---|
| **Album** / **Album artist** | The values to apply. Empty boxes apply nothing. |
| **Apply to all** | Applies them to every file in the list. |
| **Apply to selected** | Applies them only to the selected rows. |
| **Album from folder name** | Puts the folder's name in the Album box (it is applied only when you press an *Apply* button). |
| **Cover image** | Shows the name of the chosen image (or *No image chosen*). |
| **Choose image...** | Picks a JPEG or PNG image (up to 20 MB). Nothing is changed in any file yet. |
| **Reset image** | Forgets the chosen image. Rows that already received it keep it waiting. |
| **Apply to all selected** | Marks the image as the new front cover of the **selected** rows only (WMA files are skipped). It is written when you save. See [Cover images](#en-cover). |

### Selected file

| Control | What it does |
|---|---|
| **Title**, **Artist(s)**, **Album**, **Album artist** | Edit the highlighted file. Changes show in the list immediately. With several rows selected the boxes are disabled - use the buttons below or the album panel. |
| **Swap title / artist** | Exchanges the two values on all selected rows. Rows without an artist are skipped (and reported in the log). |
| **Guess again from filename** | Re-reads the filename for the selected rows and replaces Title/Artist(s) with the new guess (it also fills an empty Album if the name has a Disc/Track pattern). |
| **Revert** | Returns the selected rows to what is in the file, plus fresh guesses for the empty fields. It also drops a cover that was waiting to be saved. |
| **Cover box** | To the right of the boxes: the cover of the selected file and its size in pixels. Hovering any row with the mouse still shows the larger preview without selecting it. |

### Saving

| Control | What it does |
|---|---|
| **Save all changes** | Writes every file that has something to write (after a confirmation). |
| **Save selected** | The same, but only for the selected rows. |
| **Progress bar / Log** | Progress of the current load or save, and a history of results. |

---

<a id="en-saving"></a>

## 9. Saving safely

When you confirm, each file goes through the same sequence:

| # | What happens |
|---|---|
| 1 | The program checks that the file exists, is writable and that the drive has room for a temporary copy. |
| 2 | It notes the file's duration, sample rate, channels, cover-art count and (MP3 / FLAC / M4A) a **SHA-256 fingerprint of the raw audio data**. |
| 3 | It copies the file to a hidden temporary file in the same folder (`.<name>.mtz<number>.tmp<ext>`). |
| 4 | The new tags are written to the **copy**. |
| 5 | The copy is verified: it must open as the same format; duration, sample rate, channels and cover-art count must match; the audio fingerprint must be **identical**; and the tags must read back exactly as requested. |
| 6 | If backups are on, the original is copied to `_tag_backups/<date_time>/` and the copy is checked to be complete. |
| 7 | The verified copy replaces the original in a single atomic rename. |
| 8 | The temporary file is removed. |

If **any** step fails, steps after it are not performed, the temporary file is deleted, the original is untouched, and the row shows **Error** with the reason.

**Ogg, Opus and WMA** do not have a byte-level audio fingerprint; they are verified through duration, sample rate, channels and tag read-back.

**When a cover is part of the save**, the number of pictures is expected to change, and the front cover read back from the copy must be byte-for-byte the image you chose; otherwise the file is not replaced.

**While saving** the window cannot be closed, so a save is never interrupted halfway by the program itself.

### Backups and how to restore

Backups live in `_tag_backups/<YYYYMMDD_HHMMSS>/` inside each music folder, one sub-folder per save. To restore a file, copy it from there over the current one. When you no longer need them, delete the `_tag_backups` folder. Backup folders and hidden files are ignored when loading folders.

---

<a id="en-settings"></a>

## 10. Settings file, language and theme

The program remembers your choices in an `.ini` file **next to the program** (so the program folder can be carried around as is):

- Linux: `music_tagger_z_config_linux.ini`
- Windows: `music_tagger_z_config_windows.ini`

| Key | Values | Meaning |
|---|---|---|
| `lang` | `en`, `pt` | Interface language (changes immediately). |
| `theme` | `dark`, `light` | Color theme (applied the **next time you start** the program). |
| `pattern` | `auto`, `artist_title`, `title_artist`, `title_only` | Filename pattern. |
| `last_folder` | path | Last folder used. |
| `recursive` | `True` / `False` | *Include subfolders*. |
| `backup` | `True` / `False` | *Keep a backup...* |
| `clean_junk` | `True` / `False` | *Strip junk...* |
| `use_first_artist_if_album_artist_empty` | `True` / `False` | *If album artist is empty...* (older versions called it `aa_fallback`; that name is still understood). |
| `new_mp3_tag_version` | `ID3v2.3`, `ID3v2.4` | Tag version for MP3s without tags (older versions used `id3_new` = `3` / `4`; still understood). |
| `column_order` | `play,file,title,artists,album,albumartist,cover,status` | Order of the list's columns. `play` must stay first and every column must appear exactly once, otherwise the default order is used. |
| `column_widths` | `play:40,file:230,title:220,...` | Width of each column in pixels (20 to 3000). A column that is missing or invalid keeps its default width. |
| `cover_image` | path | The image chosen in *Cover image* (empty = none). |

The column order is saved as soon as you finish moving a heading; the widths when you finish dragging a column border and when you close the program. To get the default layout back, delete the `column_order` and `column_widths` lines.

You can edit the file with any text editor while the program is closed, or delete it to go back to the defaults.

---

<a id="en-cli"></a>

## 11. Command line

```text
python music_tagger_z.py                       # open the GUI
python music_tagger_z.py --version             # print the version and exit
python music_tagger_z.py --extract-icons DIR   # write music_tagger_z.svg / .ico / .png into DIR
```

`--extract-icons` is what the build scripts use to get the built-in icon; you normally never need it.

---

<a id="en-trouble"></a>

## 12. Troubleshooting

| Problem | Cause and solution |
|---|---|
| *"The 'mutagen' library is not installed"* | Run `pip install mutagen` (or re-run `build.sh`). |
| The program does not start on Linux and mentions `tkinter` | Install Tk: `sudo pacman -S tk` (Arch/BigLinux), `sudo apt install python3-tk` (Debian/Ubuntu) or `sudo dnf install python3-tkinter` (Fedora). |
| The list is empty after loading | The folder has no supported files (`.mp3 .flac .ogg .oga .opus .m4a .mp4 .wma`), or they are in subfolders - tick **Include subfolders**. |
| A file appears in the log as *Skipped (unreadable)* | The file is damaged or is not really the format its extension says. It is left out of the list. |
| Error: *permission denied (is the file open in a player?)* | Another program holds the file open (common on Windows). Close the player and save again. The original was not changed. |
| Error: *file is read-only* | Remove the read-only attribute (Windows: Properties, untick *Read-only*; Linux: `chmod u+w file`). |
| Error: *not enough free disk space* | A temporary copy (and a backup, if enabled) needs room on the drive: free at least the file's size plus 2 MB. |
| Error: *audio data would have changed - aborted* | The safety check stopped a write that would have altered the audio. The original is untouched. Please report it with the file format. |
| Several artists show as `A/B` after saving an MP3 | The file uses ID3v2.3, which stores them as one text `A/B`. This is normal. For separate values use ID3v2.4 (new tags: set *Tag version for MP3s without tags* to v2.4). |
| I changed the theme but nothing happened | The theme is applied the next time you start the program. |
| After moving the project folder on Linux the shortcut does nothing | The shortcuts remember the folder path. Run `build.sh` again from the new place. |
| A hidden file like `.song.mtz1234.tmp.mp3` is in my folder | It is the temporary copy of a save that was interrupted (for example the computer lost power). It is safe to delete; the original is intact. |
| Hovering a row shows *Install Pillow to preview this cover* | The cover is not a PNG or GIF and the optional Pillow library is missing. Run `pip install pillow` (or re-run `build.sh`; on Windows rebuild with `build.bat`). |
| Hovering a row shows *The cover image could not be shown* | The picture stored in the file is damaged or in an unusual format. The file itself is not affected. |
| No preview window appears when I hover | Keep the pointer still on the row for a moment, and not on the play button (that one shows *Click to play*). The preview is also skipped while a save is running. |
| *Image not usable* when choosing a cover | Only JPEG and PNG images up to 20 MB are accepted. |
| The log says *Cover not applied to ...: WMA files do not support it* | WMA files cannot receive a cover. The other selected files were handled normally. |
| The columns went back to the default order or width | The `column_order` / `column_widths` lines of the settings file were missing or invalid (for example edited by hand). Arrange the columns again; they are saved automatically. |
| A shortcut was not created | Read the last lines printed by `build.sh` / `build.bat`: they show the exact folder used or the reason it could not be created. |

---

<a id="en-tips"></a>

## 13. Tips

- **Start with the pattern.** If the first row's artist/title look reversed, change *Filename pattern* (or use *Auto-detect*), then select all rows (`Ctrl+A`) and press **Guess again from filename**.
- **Select many rows quickly** with `Ctrl+A`, `Shift+click` and `Ctrl+click`, then use **Apply to selected**, **Swap title / artist** or **Save selected**.
- **Soundtracks and compilations:** put the game or film name in *Album* and the composer or `Various Artists` in *Album artist*; keep the individual performers in *Artist(s)*.
- **Disc/Track filenames** such as `Name_Disc_2_Track_5.mp3` give you the album for free, but the title is only `Track 5` - paste the real names into the Title box (or the track list from where you got the music).
- **Players not updating?** Most players cache tags. Refresh or re-scan the library after saving.
- **A cover for a whole album:** choose the image once, press `Ctrl+A` in the list and click **Apply to all selected**. Rest the mouse on a few rows afterwards to check the covers before saving.
- **Make the list fit your screen:** drag the column borders and headings - the layout is remembered next time.
- **Test on a copy first** if you are nervous - or keep *Keep a backup...* ticked (the default).

---

<a id="en-limits"></a>

## 14. Limitations

- Edits only **Title, Artist(s), Album, Album artist** and the **front cover image**. It does not edit track/disc numbers, year, genre or comments, and it does not rename files.
- Cover images must be JPEG or PNG, up to 20 MB, and WMA files cannot receive one.
- The hover preview of JPEG covers needs the optional Pillow library.
- WAV, AIFF, raw AAC and APE files are not supported.
- Ogg, Opus and WMA files are verified by duration, sample rate, channels and tag read-back rather than by a byte-level audio fingerprint.
- ID3v2.3 stores several artists as `A/B` (see [section 5](#en-fields)).
- Filename guessing is a heuristic. Always review the gold values.

---

<a id="en-uninstall"></a>

## 15. Uninstalling

**Linux**

```bash
rm -f ~/.local/bin/Music_Tagger_Z
rm -f ~/.local/share/applications/Music_Tagger_Z.desktop
rm -f ~/.local/share/icons/Music_Tagger_Z.svg
rm -f ~/Desktop/Music_Tagger_Z.desktop        # or your localized Desktop folder
```

Then delete the project folder. To remove `mutagen` and Pillow as well (only if nothing else uses them):

```bash
python3 -m pip uninstall mutagen pillow --break-system-packages
```

(drop `--break-system-packages` if your system does not need it).

**Windows**

Delete `Music_Tagger_Z.exe` (and the project folder), the **Music Tagger Z** shortcut on your Desktop and the one in the Start Menu (`%APPDATA%\Microsoft\Windows\Start Menu\Programs`). Nothing else is installed on the system.

---

<div align="center"><sub><a href="#en">English</a> &nbsp;|&nbsp; <a href="#pt">Português (BR)</a> &nbsp;|&nbsp; Made by Ium101</sub></div>

---

<a id="pt"></a>

# Português (BR)

## Sumário

1. [Introdução](#pt-intro)
2. [Instalação](#pt-install)
3. [A janela, passo a passo](#pt-tour)
4. [Etiquetando um álbum: passo a passo completo](#pt-workflow)
5. [Os quatro campos e a imagem de capa](#pt-fields)
6. [Como os nomes de arquivo são interpretados](#pt-guessing)
7. [Status e cores](#pt-status)
8. [Referência de botões e opções](#pt-reference)
9. [Salvando com segurança](#pt-saving)
10. [Arquivo de configurações, idioma e tema](#pt-settings)
11. [Linha de comando](#pt-cli)
12. [Solução de problemas](#pt-trouble)
13. [Dicas](#pt-tips)
14. [Limitações](#pt-limits)
15. [Desinstalação](#pt-uninstall)

---

<a id="pt-intro"></a>

## 1. Introdução

Os arquivos de música carregam informações sobre si mesmos - as **tags** - que os players usam para mostrar o título, o artista e o álbum. Arquivos baixados ou copiados ao longo dos anos costumam ter tags vazias ou erradas, mas uma dica útil no **nome**, como `Luna Vega - Neon Skyline.mp3`.

O **Music Tagger Z** transforma essa dica em tags de verdade:

1. Ele lê o nome do arquivo e **adivinha** o título e o artista.
2. Mostra as sugestões em uma lista. **Você** confere e corrige.
3. Quando você mandar, ele **grava** as tags nos arquivos - de um jeito pensado para que um arquivo nunca seja danificado.

Ele edita quatro campos de texto: **Título**, **Artista(s)**, **Álbum** e **Artista do álbum** - e, se você pedir, define uma **imagem de capa**. Todo o resto dos seus arquivos (letras, número da faixa, gênero, ano, ReplayGain, outras imagens...) é deixado em paz.

---

<a id="pt-install"></a>

## 2. Instalação

### Requisitos

| | Linux | Windows |
|---|---|---|
| Python | 3.10 ou mais novo | 3.10 ou mais novo, **só no PC que compila o .exe** |
| Tk (tkinter) | Necessário (o `build.sh` instala se faltar) | Já vem no instalador do python.org |
| `mutagen` | Instalado pelo `build.sh` | Instalado pelo `build.bat` em um ambiente temporário |
| Pillow *(opcional)* | Instalado pelo `build.sh` | Instalado pelo `build.bat` e embutido no `.exe` |

O Pillow só serve para mostrar a prévia da capa (na caixa da capa do arquivo selecionado e quando você deixa o mouse parado sobre uma linha). Sem ele o programa funciona por completo; capas PNG e GIF continuam aparecendo na prévia, capas JPEG não.

### Linux (BigLinux, Manjaro/Arch, Debian/Ubuntu, Fedora...)

```bash
git clone https://github.com/Ium101/Music-Tagger-Z.git
cd Music-Tagger-Z
chmod +x build.sh
./build.sh
```

O `build.sh`:

- encontra o Python 3.10+ e confere o Tk (instalando com `pacman`, `apt-get` ou `dnf` se faltar);
- instala o `mutagen` para o seu usuário com `pip install --user` (em sistemas que bloqueiam isso, tenta de novo com `--break-system-packages`) e depois o Pillow do mesmo jeito - o Pillow é um extra opcional, então, se não puder ser instalado, a instalação continua com um aviso;
- extrai o ícone embutido e o instala em `~/.local/share/icons/`;
- cria um lançador `~/.local/bin/Music_Tagger_Z`, uma **entrada no menu de aplicativos** (`~/.local/share/applications/Music_Tagger_Z.desktop`) e um **atalho na Área de Trabalho**;
- mostra o local exato de cada coisa criada e atualiza o cache do menu do KDE;
- remove qualquer `.venv`, `build/`, `dist/` ou `__pycache__` que tenha sobrado na pasta do projeto.

Os atalhos apontam para a pasta do projeto, então o programa sempre executa o arquivo que está lá. **Se você mover a pasta, rode o `build.sh` de novo.**

A entrada fica no lançador de aplicativos em *Multimídia* (*Som e Vídeo*), ou é só pesquisar por "Music Tagger Z".

### Windows

Dê dois cliques em **`build.bat`** (ou rode-o em um terminal). Ele:

- encontra o Python 3.10+ e cria um ambiente virtual temporário;
- instala o PyInstaller, o `mutagen` e o Pillow nele;
- gera um único arquivo, **`Music_Tagger_Z.exe`**, na mesma pasta, com o ícone embutido;
- cria um atalho na **Área de Trabalho** e outro no **Menu Iniciar** (ele pergunta ao Windows quais são as pastas reais, então uma Área de Trabalho redirecionada para o OneDrive também funciona) e mostra onde os colocou;
- atualiza o cache de ícones da Pesquisa do Windows (isso reinicia o processo do Menu Iniciar rapidamente - a barra de tarefas pisca uma vez);
- apaga o ambiente temporário e os arquivos de compilação.

O `.exe` resultante é independente: copie para onde quiser, sem precisar de Python. Se mover, rode o `build.bat` de novo para os atalhos acompanharem.

### Executando direto do código-fonte (qualquer sistema)

```bash
pip install mutagen pillow
python music_tagger_z.py
```

O Pillow é opcional (prévia de imagens JPEG); só o `pip install mutagen` já basta para etiquetar arquivos.

---

<a id="pt-tour"></a>

## 3. A janela, passo a passo

De cima para baixo:

| Área | O que é |
|---|---|
| **Cabeçalho** | Nome do programa, chaves de **Tema** (Escuro / Claro) e **Idioma** (EN / PT). |
| **Pasta de músicas** | A pasta a carregar. **Procurar...** escolhe, **Adicionar arquivos...** adiciona arquivos avulsos, **Incluir subpastas** lê também as subpastas, **Carregar pasta** carrega. |
| **Padrão do nome do arquivo** | Diz ao programa como seus nomes estão organizados (veja a [seção 6](#pt-guessing)). Ao lado: *Remover lixo...* e *Versão da tag para MP3 sem tags*. |
| **Opções de backup / artista do álbum** | *Guardar um backup de cada original antes de salvar* e *Se o artista do álbum estiver vazio, usar o primeiro artista*. |
| **Informações do álbum e imagem de capa para vários arquivos** | Digite um *Álbum* e/ou *Artista do álbum* e aplique a todos os arquivos ou só aos selecionados. Logo abaixo, escolha uma *Imagem de capa* e aplique aos arquivos selecionados. |
| **Lista de arquivos** | Uma linha por arquivo: botão de tocar, nome, título, artista(s), álbum, artista do álbum, **capa** (Sim / Não / Nova) e **status**. Selecione uma ou várias linhas. Veja *Trabalhando com a lista de arquivos* abaixo. |
| **Botões da lista** | *Remover selecionados da lista* e *Limpar lista* (nunca apagam arquivos do disco). |
| **Arquivo selecionado** | O editor da linha destacada: Título, Artista(s), Álbum, Artista do álbum, mais *Trocar título / artista*, *Adivinhar de novo pelo nome* e *Reverter*. À direita, a **caixa da capa** mostra sempre a capa do arquivo selecionado (veja [Imagens de capa](#pt-cover)). |
| **Linha de salvar** | *Salvar todas as alterações*, *Salvar selecionados* e uma barra de progresso. |
| **Registro** | Um histórico curto do que foi carregado, salvo ou falhou. |

### Trabalhando com a lista de arquivos

| Faça isto | O que acontece |
|---|---|
| **Clique no botão de tocar** (primeira coluna) | Toca o arquivo no player padrão do sistema. **Clicar duas vezes** em qualquer outro ponto da linha faz o mesmo. |
| **Selecione uma linha** | A **caixa da capa**, à direita do painel *Arquivo selecionado*, mostra a capa desse arquivo (veja [Imagens de capa](#pt-cover)). |
| **Deixe o mouse parado sobre uma linha** | Depois de um instante, uma janelinha mostra a **imagem de capa** do arquivo e o tamanho original em pixels - sem precisar selecionar a linha antes (veja [Imagens de capa](#pt-cover)). |
| **Clique com o botão direito** em uma linha | Abre o gerenciador de arquivos com aquele arquivo selecionado (Dolphin, Nautilus, Explorer, Finder...). |
| **Arraste uma linha** para cima ou para baixo | Reordena a lista. Várias linhas selecionadas se movem juntas. |
| **Clique no título de uma coluna** | Ordena por ela de A a Z; clique de novo para Z-A. Números são ordenados do jeito natural (2 antes de 10) e células vazias ficam no fim. |
| **Arraste um título** para o lado | Move a coluna (a coluna do botão de tocar sempre fica em primeiro). |
| **Arraste a borda** entre dois títulos | Muda a largura da coluna. |

Arquivos com alterações esperando para serem salvas ficam no topo da lista, qualquer que seja a ordenação. A **ordem e a largura das colunas são lembradas** entre as sessões no arquivo de configurações ([seção 10](#pt-settings)). A ordem das linhas não é lembrada - a última pasta é simplesmente escaneada de novo ao abrir o programa.

---

<a id="pt-workflow"></a>

## 4. Etiquetando um álbum: passo a passo completo

Imagine uma pasta `Neon Skyline` com arquivos como `Luna Vega - Neon Skyline.mp3`, `Luna Vega - Paper Planes.mp3`, `03 - Kite Runners feat. Mira - Golden Hour (Official Video).mp3`...

**Passo 1 - Carregar.** Clique em **Procurar...** e escolha a pasta. Ela carrega na hora. (Ou cole o caminho e use **Carregar pasta**.) Todos os arquivos aparecem com o status **Adivinhado**.

**Passo 2 - Conferir as sugestões.** Texto dourado significa "adivinhado pelo nome do arquivo". Clique em cada linha e olhe o painel **Arquivo selecionado**. Se título e artista estiverem trocados, clique em **Trocar título / artista** (funciona em várias linhas selecionadas de uma vez). Se o lote inteiro for `Título - Artista`, mude o **Padrão do nome do arquivo** e use **Adivinhar de novo pelo nome** nas linhas selecionadas.

**Passo 3 - Corrigir os diferentes.** Digite direto na caixa Título ou Artista(s) da linha selecionada. A linha atualiza enquanto você digita. Separe vários artistas com `;`, por exemplo `Kite Runners; Mira`.

**Passo 4 - Informações do álbum.** Digite o álbum (ex.: `Neon Skyline`) e, se quiser, um artista do álbum (ex.: `Various Artists`) em **Informações do álbum para vários arquivos** e clique em **Aplicar a todos**. *Álbum = nome da pasta* copia o nome da pasta para a caixa Álbum para você. Se quiser definir também uma capa, clique em **Escolher imagem...**, selecione as linhas e clique em **Aplicar a todos os selecionados** (veja [Imagens de capa](#pt-cover)).

**Passo 5 - Salvar.** Clique em **Salvar todas as alterações**. Uma janela explica o que vai acontecer e pede confirmação. Depois de aceitar, cada arquivo é gravado com segurança; as linhas ficam verdes e mostram **Salvo**, e o registro lista cada arquivo.

*Depois de salvar: todas as linhas verdes e o registro informando 6 salvos, 0 com falha.*

---

<a id="pt-fields"></a>

## 5. Os quatro campos e a imagem de capa

| Campo | Observações |
|---|---|
| **Título** | O título da música. |
| **Artista(s)** | Um ou mais artistas, separados por **`;`** - por exemplo `Kite Runners; Mira`. Duplicados (ignorando maiúsculas/minúsculas) são removidos. |
| **Álbum** | O nome do álbum. |
| **Artista do álbum** | O artista a quem o *álbum* pertence (`Various Artists` em coletâneas, o compositor em uma trilha sonora...). Os players usam para agrupar o álbum. |

Regras que valem para todos os campos:

- **Campos vazios nunca são gravados.** Apagar o conteúdo de uma caixa não apaga a tag no arquivo; ela simplesmente fica como está.
- **Valores iguais não são regravados.** Só são gravados os campos diferentes do que o arquivo já contém. Um arquivo sem nada a mudar é ignorado.
- **As tags existentes têm prioridade.** Ao carregar, toda tag que o arquivo já tem é mostrada como está; as sugestões só preenchem as caixas vazias de Título/Artista.

**Vários artistas** são guardados do jeito que cada formato prefere:

| Formato | Como `A; B` é guardado |
|---|---|
| ID3v2.4 (MP3), FLAC, Ogg, Opus, M4A, WMA | Dois valores separados: *A* e *B* |
| ID3v2.3 (MP3) | Um texto: `A/B` (a convenção do v2.3 - o formato não consegue guardar valores separados) |

Um MP3 que já tem tag ID3 mantém a versão (v2.3 continua v2.3, v2.4 continua v2.4; uma tag v2.2 antiga é atualizada para v2.3). Para MP3 **sem** tags, a opção *Versão da tag para MP3 sem tags* escolhe v2.3 (mais compatível, padrão) ou v2.4.

<a id="pt-cover"></a>

### Imagens de capa

Além dos campos de texto, o programa pode definir a **capa (frente)** dos seus arquivos. Os controles ficam no painel *Informações do álbum e imagem de capa para vários arquivos*:

1. Clique em **Escolher imagem...** e escolha um arquivo JPEG ou PNG (até 20 MB). O nome aparece na linha *Imagem de capa*. (**Redefinir imagem** esquece a escolha.)
2. Selecione os arquivos na lista e clique em **Aplicar a todos os selecionados**. Se você ainda não escolheu uma imagem, o programa pede uma antes.
3. As linhas passam a mostrar **Nova** na coluna **Capa** e contam como *Editado*. Nada foi gravado ainda.
4. Clique em **Salvar todas as alterações** (ou **Salvar selecionados**). A capa passa pelo mesmo procedimento seguro das tags ([seção 9](#pt-saving)), com os mesmos backups.

Vale saber:

- Só a **capa (frente)** é substituída; outras imagens que o arquivo tenha são mantidas. (Arquivos M4A / MP4 não têm tipos de imagem, então a capa deles é simplesmente trocada.)
- **Arquivos WMA não aceitam capa.** Eles são pulados e o registro avisa.
- **Reverter** descarta a capa que a linha estava esperando para receber. **Redefinir imagem** não faz isso: as linhas que já receberam a imagem continuam com ela até você salvar ou reverter.
- A coluna **Capa** mostra **Sim** quando o arquivo já contém uma imagem, **Não** quando não tem nenhuma e **Nova** enquanto uma capa espera para ser gravada.
- A imagem escolhida é lembrada no arquivo de configurações, então continua escolhida na próxima vez que você abrir o programa.

#### Caixa da capa do arquivo selecionado

À direita do painel **Arquivo selecionado** há uma caixa quadrada chamada *Capa do arquivo selecionado*. Clique numa linha e a caixa mostra a capa desse arquivo, com o tamanho original em pixels embaixo.

- Se uma capa nova estiver esperando para ser gravada, a caixa mostra **essa** imagem e acrescenta *Nova* ao lado do tamanho. Depois de salvar, mostra a capa que agora está dentro do arquivo.
- Com várias linhas selecionadas ela informa quantas são, sem nenhuma selecionada pede que você selecione um arquivo, e um arquivo sem imagem mostra *Este arquivo não tem imagem de capa*.
- Assim como a prévia ao passar o mouse, ela só **lê** o arquivo e não lê o arquivo de novo enquanto um salvamento está em andamento.

#### Prévia da capa ao passar o mouse

A prévia ao passar o mouse funciona em **qualquer** linha, selecionada ou não, e independe da caixa da capa acima. Deixe o mouse parado sobre uma linha (em qualquer ponto, menos no botão de tocar) por cerca de um terço de segundo e uma janelinha mostra a imagem de capa do arquivo, com o tamanho original em pixels embaixo. A imagem é reduzida para caber (cerca de 260 pixels no lado maior, mais em telas de alta resolução); imagens pequenas não são ampliadas.

- Se uma capa nova espera para ser gravada, a prévia mostra **essa** imagem.
- Um arquivo sem imagem mostra *Este arquivo não tem imagem de capa*. Se o arquivo tiver imagens, mas nenhuma marcada como capa (frente), a primeira é mostrada.
- A prévia só **lê** o arquivo - nunca o altera - e é ignorada enquanto uma gravação está em andamento.
- Capas JPEG (as mais comuns) precisam da biblioteca opcional **Pillow**, que os scripts de compilação instalam. Sem ela, capas PNG e GIF continuam aparecendo e, para as outras, a janela diz *Instale o Pillow para ver esta capa: pip install pillow*. Uma imagem danificada mostra *Não foi possível mostrar a imagem de capa*.

---

<a id="pt-guessing"></a>

## 6. Como os nomes de arquivo são interpretados

O programa lê o nome do arquivo (sem a extensão) e aplica estes passos:

1. **Nomes com Disc/Track** como `Meu_Album_Disc_1_Track_4` são reconhecidos: o título vira `Track 4` e o álbum `Meu Album`.
2. **Sublinhados** viram espaços.
3. **Números de faixa** no começo são removidos:
   - `01 - `, `01. `, `01_`, `01)` (1 a 3 dígitos seguidos de um separador) são sempre removidos;
   - `01 ` (número seguido só de espaço) só é removido quando **a maioria dos arquivos** do lote começa assim - então `99 Luftballons` fica intacto em uma pasta comum.
4. O restante é **dividido** em um traço com espaços: ` - ` (também travessão curto/longo ou `~` com espaços). Um nome como `Nome_Artista-Nome_Musica` (sublinhados e um único traço simples) também é dividido.
5. As partes são atribuídas conforme o **Padrão do nome do arquivo**:

   | Padrão | Significado |
   |---|---|
   | **Detectar automaticamente** (padrão) | Olha o lote inteiro: se a *segunda* parte se repete entre os arquivos mais do que a primeira (por exemplo `Musica Um - Luna Vega`, `Musica Dois - Luna Vega`), assume **Título - Artista**; caso contrário, **Artista - Título**. |
   | **Artista - Título** | Primeira parte = artista, tudo depois = título. |
   | **Título - Artista** | Última parte = artista, tudo antes = título. |
   | **Só o título** | O nome inteiro é o título, sem artista. |

6. **Convidados** são separados do artista: `Kite Runners feat. Mira` (também `ft.` e `featuring`) vira dois artistas, `Kite Runners; Mira`.
7. **Lixo** no fim do título é removido quando *Remover lixo...* está marcado: `(Official Video)`, `(Official Music Video)`, `(Official Audio)`, `(Official Lyric Video)`, `(Official Visualizer)`, `(Lyrics)`, `(Lyric Video)`, `(Audio)`, `(Video)`, `(HD)`, `(HQ)`, `(4K)`, `(MV)`, `(Visualizer)` - entre `()`, `[]` ou `{}`.
8. Se nada puder ser dividido, o nome inteiro, já limpo, vira o **título** e o artista fica vazio.

### Exemplos

| Nome do arquivo | Padrão | Título | Artista(s) |
|---|---|---|---|
| `Luna Vega - Neon Skyline` | Artista - Título | Neon Skyline | Luna Vega |
| `07. Luna Vega - Paper Planes` | Artista - Título | Paper Planes | Luna Vega |
| `03 - Kite Runners feat. Mira - Golden Hour (Official Video)` | Artista - Título | Golden Hour | Kite Runners; Mira |
| `Static_Bloom_-_Slow_Motion` | Artista - Título | Slow Motion | Static Bloom |
| `Static_Bloom-Slow_Motion` | Artista - Título | Slow Motion | Static Bloom |
| `Neon Skyline - Luna Vega` | Título - Artista | Neon Skyline | Luna Vega |
| `02 Slow Motion` (a maioria dos arquivos começa com número) | Artista - Título | Slow Motion | *(vazio)* |
| `Midnight Radio` | qualquer | Midnight Radio | *(vazio)* |
| `Ocean Drive Mix - Part 1 - Intro` (três partes) | Artista - Título | Part 1 - Intro | Ocean Drive Mix |
| `Hyperspace_Neptunia_Unlimited_Disc_1_Track_4` | qualquer | Track 4 | *(vazio)*, álbum *Hyperspace Neptunia Unlimited* |
| `Neon Skyline - Luna Vega` | Só o título | Neon Skyline - Luna Vega | *(vazio)* |

**O que uma sugestão não tem como saber:** um nome como `1999 - Prince` é ambíguo (artista ou título primeiro?), e nomes com três ou mais partes são divididos no primeiro traço. As sugestões são só um ponto de partida - por isso aparecem em dourado e nada é gravado até você salvar. Use **Trocar título / artista** e o editor para corrigir.

---

<a id="pt-status"></a>

## 7. Status e cores

| Status | Cor da linha | Significado |
|---|---|---|
| **Sem alterações** | texto normal | O arquivo já tem esses valores - nada a gravar. |
| **Adivinhado** | dourado | Há valores esperando para serem gravados que ainda vieram do nome do arquivo. A linha continua dourada até todos esses campos serem editados ou salvos - assim aplicar um álbum a todos nunca esconde uma sugestão não conferida. |
| **Editado** | rosa | Tudo que espera para ser gravado foi definido por você. |
| **Salvo** | verde | Gravado e verificado. |
| **Erro** | vermelho | O arquivo não pôde ser gravado; o registro explica e o arquivo continua intacto. |

No painel **Arquivo selecionado**, uma caixa individual com texto dourado é um valor adivinhado; ela volta ao normal assim que você a edita.

Uma capa nova esperando para ser gravada também conta como alteração: a linha mostra **Editado** (e **Nova** na coluna Capa).

Com *Se o artista do álbum estiver vazio, usar o primeiro artista* marcado, a coluna Artista do álbum mostra o valor que será gravado seguido de `(auto)`.

---

<a id="pt-reference"></a>

## 8. Referência de botões e opções

### Carregamento

| Controle | O que faz |
|---|---|
| **Procurar...** | Abre um seletor de pasta (diálogo nativo do KDE no KDE, depois zenity, depois o diálogo padrão do Tk) e carrega a pasta escolhida. |
| **Adicionar arquivos...** | Adiciona arquivos de música avulsos, mesmo de pastas diferentes. |
| **Incluir subpastas** | Lê também as subpastas. **Ao marcar ou desmarcar, ele reescaneia automaticamente:** ligando, adiciona os arquivos das subpastas; desligando, tira-os da lista. As edições já feitas nos outros arquivos são mantidas; se um arquivo de subpasta tiver edições suas, o programa pergunta antes de removê-lo. Não faz nada enquanto nenhuma pasta tiver sido carregada. |
| **Carregar pasta** | Carrega a pasta da caixa. Arquivos que já estão na lista não são adicionados duas vezes. |
| **Remover selecionados da lista** | Tira linhas da lista. Os arquivos no disco nunca são tocados. |
| **Limpar lista** | Esvazia a lista. |

### Opções de sugestão

| Controle | O que faz |
|---|---|
| **Padrão do nome do arquivo** | Detectar automaticamente, Artista - Título, Título - Artista ou Só o título (veja a [seção 6](#pt-guessing)). É usado ao carregar arquivos e em *Adivinhar de novo*. |
| **Remover lixo como (Official Video)...** | Remove trechos como `(Official Video)` dos títulos sugeridos. |

### Opções de gravação

| Controle | O que faz |
|---|---|
| **Guardar um backup de cada original antes de salvar** | Copia cada original para `_tag_backups/<data_hora>/` dentro da própria pasta antes de substituí-lo. Ligado por padrão. |
| **Se o artista do álbum estiver vazio, usar o primeiro artista** | Para arquivos sem artista do álbum (no arquivo ou na lista), grava o primeiro artista como artista do álbum. Desligado por padrão. |
| **Versão da tag para MP3 sem tags** | Versão do ID3 para MP3 que ainda não têm tag: v2.3 (mais compatível) ou v2.4. Arquivos que já têm tag mantêm a versão. |

### Informações do álbum e imagem de capa para vários arquivos

| Controle | O que faz |
|---|---|
| **Álbum** / **Artista do álbum** | Os valores a aplicar. Caixas vazias não aplicam nada. |
| **Aplicar a todos** | Aplica a todos os arquivos da lista. |
| **Aplicar aos selecionados** | Aplica só às linhas selecionadas. |
| **Álbum = nome da pasta** | Coloca o nome da pasta na caixa Álbum (só é aplicado quando você usar um botão *Aplicar*). |
| **Imagem de capa** | Mostra o nome da imagem escolhida (ou *Nenhuma imagem escolhida*). |
| **Escolher imagem...** | Escolhe uma imagem JPEG ou PNG (até 20 MB). Nenhum arquivo é alterado ainda. |
| **Redefinir imagem** | Esquece a imagem escolhida. As linhas que já a receberam continuam com ela esperando. |
| **Aplicar a todos os selecionados** | Marca a imagem como a nova capa (frente) só das linhas **selecionadas** (arquivos WMA são pulados). É gravada quando você salva. Veja [Imagens de capa](#pt-cover). |

### Arquivo selecionado

| Controle | O que faz |
|---|---|
| **Título**, **Artista(s)**, **Álbum**, **Artista do álbum** | Editam o arquivo destacado. As mudanças aparecem na lista na hora. Com várias linhas selecionadas as caixas ficam desativadas - use os botões abaixo ou o painel do álbum. |
| **Trocar título / artista** | Troca os dois valores em todas as linhas selecionadas. Linhas sem artista são puladas (e avisadas no registro). |
| **Adivinhar de novo pelo nome** | Relê o nome do arquivo das linhas selecionadas e troca Título/Artista(s) pela nova sugestão (também preenche um Álbum vazio se o nome tiver padrão Disc/Track). |
| **Reverter** | Volta as linhas selecionadas ao que está no arquivo, mais sugestões novas para os campos vazios. Também descarta uma capa que esperava para ser gravada. |
| **Caixa da capa** | À direita das caixas: a capa do arquivo selecionado e seu tamanho em pixels. Passar o mouse sobre qualquer linha continua mostrando a prévia maior sem precisar selecioná-la. |

### Salvar

| Controle | O que faz |
|---|---|
| **Salvar todas as alterações** | Grava todo arquivo que tenha algo a gravar (após uma confirmação). |
| **Salvar selecionados** | O mesmo, mas só para as linhas selecionadas. |
| **Barra de progresso / Registro** | Progresso do carregamento ou gravação atual e um histórico dos resultados. |

---

<a id="pt-saving"></a>

## 9. Salvando com segurança

Ao confirmar, cada arquivo passa pela mesma sequência:

| # | O que acontece |
|---|---|
| 1 | O programa confere se o arquivo existe, se pode ser gravado e se o disco tem espaço para uma cópia temporária. |
| 2 | Anota duração, taxa de amostragem, canais, quantidade de capas e (MP3 / FLAC / M4A) uma **impressão digital SHA-256 dos dados brutos de áudio**. |
| 3 | Copia o arquivo para um arquivo temporário oculto na mesma pasta (`.<nome>.mtz<numero>.tmp<ext>`). |
| 4 | As novas tags são gravadas na **cópia**. |
| 5 | A cópia é verificada: precisa abrir como o mesmo formato; duração, taxa de amostragem, canais e quantidade de capas precisam bater; a impressão digital do áudio precisa ser **idêntica**; e as tags precisam ser lidas de volta exatamente como pedido. |
| 6 | Se o backup estiver ligado, o original é copiado para `_tag_backups/<data_hora>/` e a cópia é conferida. |
| 7 | A cópia verificada substitui o original em uma única renomeação atômica. |
| 8 | O arquivo temporário é removido. |

Se **qualquer** etapa falhar, as seguintes não são executadas, o arquivo temporário é apagado, o original fica intacto e a linha mostra **Erro** com o motivo.

**Ogg, Opus e WMA** não têm impressão digital de áudio em nível de byte; são verificados por duração, taxa de amostragem, canais e releitura das tags.

**Quando uma capa faz parte da gravação**, espera-se que a quantidade de imagens mude, e a capa (frente) relida da cópia precisa ser, byte a byte, a imagem que você escolheu; caso contrário o arquivo não é substituído.

**Durante a gravação** a janela não pode ser fechada, para que o próprio programa nunca interrompa uma gravação pela metade.

### Backups e como restaurar

Os backups ficam em `_tag_backups/<AAAAMMDD_HHMMSS>/` dentro de cada pasta de músicas, uma subpasta por gravação. Para restaurar um arquivo, copie-o de lá por cima do atual. Quando não precisar mais deles, apague a pasta `_tag_backups`. Pastas de backup e arquivos ocultos são ignorados ao carregar pastas.

---

<a id="pt-settings"></a>

## 10. Arquivo de configurações, idioma e tema

O programa lembra suas escolhas em um arquivo `.ini` **ao lado do programa** (assim a pasta do programa pode ser levada de um lugar para outro):

- Linux: `music_tagger_z_config_linux.ini`
- Windows: `music_tagger_z_config_windows.ini`

| Chave | Valores | Significado |
|---|---|---|
| `lang` | `en`, `pt` | Idioma da interface (muda na hora). |
| `theme` | `dark`, `light` | Tema de cores (aplicado **na próxima vez que abrir** o programa). |
| `pattern` | `auto`, `artist_title`, `title_artist`, `title_only` | Padrão do nome do arquivo. |
| `last_folder` | caminho | Última pasta usada. |
| `recursive` | `True` / `False` | *Incluir subpastas*. |
| `backup` | `True` / `False` | *Guardar um backup...* |
| `clean_junk` | `True` / `False` | *Remover lixo...* |
| `use_first_artist_if_album_artist_empty` | `True` / `False` | *Se o artista do álbum estiver vazio...* (versões antigas usavam `aa_fallback`; esse nome ainda é entendido). |
| `new_mp3_tag_version` | `ID3v2.3`, `ID3v2.4` | Versão da tag para MP3 sem tags (versões antigas usavam `id3_new` = `3` / `4`; ainda é entendido). |
| `column_order` | `play,file,title,artists,album,albumartist,cover,status` | Ordem das colunas da lista. `play` precisa ficar em primeiro e cada coluna deve aparecer exatamente uma vez, senão a ordem padrão é usada. |
| `column_widths` | `play:40,file:230,title:220,...` | Largura de cada coluna em pixels (20 a 3000). Uma coluna ausente ou inválida mantém a largura padrão. |
| `cover_image` | caminho | A imagem escolhida em *Imagem de capa* (vazio = nenhuma). |

A ordem das colunas é salva assim que você termina de mover um título; as larguras, quando você termina de arrastar uma borda e quando fecha o programa. Para voltar ao layout padrão, apague as linhas `column_order` e `column_widths`.

Você pode editar o arquivo com qualquer editor de texto com o programa fechado, ou apagá-lo para voltar aos padrões.

---

<a id="pt-cli"></a>

## 11. Linha de comando

```text
python music_tagger_z.py                       # abre a interface
python music_tagger_z.py --version             # mostra a versão e sai
python music_tagger_z.py --extract-icons DIR   # grava music_tagger_z.svg / .ico / .png em DIR
```

O `--extract-icons` é o que os scripts de compilação usam para obter o ícone embutido; normalmente você nunca precisa dele.

---

<a id="pt-trouble"></a>

## 12. Solução de problemas

| Problema | Causa e solução |
|---|---|
| *"A biblioteca 'mutagen' não está instalada"* | Rode `pip install mutagen` (ou rode o `build.sh` de novo). |
| O programa não abre no Linux e cita o `tkinter` | Instale o Tk: `sudo pacman -S tk` (Arch/BigLinux), `sudo apt install python3-tk` (Debian/Ubuntu) ou `sudo dnf install python3-tkinter` (Fedora). |
| A lista fica vazia depois de carregar | A pasta não tem arquivos suportados (`.mp3 .flac .ogg .oga .opus .m4a .mp4 .wma`), ou eles estão em subpastas - marque **Incluir subpastas**. |
| Um arquivo aparece no registro como *Ignorado (ilegível)* | O arquivo está danificado ou não é realmente do formato que a extensão diz. Ele fica fora da lista. |
| Erro: *permission denied (is the file open in a player?)* | Outro programa está com o arquivo aberto (comum no Windows). Feche o player e salve de novo. O original não foi alterado. |
| Erro: *file is read-only* | Remova o atributo somente leitura (Windows: Propriedades, desmarque *Somente leitura*; Linux: `chmod u+w arquivo`). |
| Erro: *not enough free disk space* | Uma cópia temporária (e um backup, se ligado) precisa de espaço no disco: libere pelo menos o tamanho do arquivo mais 2 MB. |
| Erro: *audio data would have changed - aborted* | A verificação de segurança barrou uma gravação que alteraria o áudio. O original está intacto. Por favor, informe o problema com o formato do arquivo. |
| Vários artistas aparecem como `A/B` depois de salvar um MP3 | O arquivo usa ID3v2.3, que os guarda como um texto único `A/B`. É normal. Para valores separados use ID3v2.4 (para tags novas: ajuste *Versão da tag para MP3 sem tags* para v2.4). |
| Mudei o tema e nada aconteceu | O tema é aplicado na próxima vez que você abrir o programa. |
| Depois de mover a pasta do projeto no Linux o atalho não faz nada | Os atalhos guardam o caminho da pasta. Rode o `build.sh` de novo no novo local. |
| Há um arquivo oculto como `.musica.mtz1234.tmp.mp3` na minha pasta | É a cópia temporária de uma gravação interrompida (por exemplo, o computador perdeu energia). Pode apagar; o original está intacto. |
| Ao passar o mouse aparece *Instale o Pillow para ver esta capa* | A capa não é PNG nem GIF e a biblioteca opcional Pillow não está instalada. Rode `pip install pillow` (ou rode o `build.sh` de novo; no Windows, compile de novo com o `build.bat`). |
| Ao passar o mouse aparece *Não foi possível mostrar a imagem de capa* | A imagem guardada no arquivo está danificada ou em um formato incomum. O arquivo em si não é afetado. |
| A janelinha de prévia não aparece | Deixe o ponteiro parado sobre a linha por um instante, e não sobre o botão de tocar (esse mostra *Clique para tocar*). A prévia também é ignorada enquanto uma gravação está em andamento. |
| *Imagem inválida* ao escolher uma capa | Só imagens JPEG e PNG de até 20 MB são aceitas. |
| O registro diz *Capa não aplicada a ...: arquivos WMA não suportam* | Arquivos WMA não aceitam imagem de capa. Os outros arquivos selecionados foram tratados normalmente. |
| As colunas voltaram à ordem ou largura padrão | As linhas `column_order` / `column_widths` do arquivo de configurações estavam ausentes ou inválidas (por exemplo, editadas à mão). Arrume as colunas de novo; elas são salvas automaticamente. |
| Um atalho não foi criado | Leia as últimas linhas mostradas pelo `build.sh` / `build.bat`: elas indicam a pasta exata usada ou o motivo de não ter sido possível criar. |

---

<a id="pt-tips"></a>

## 13. Dicas

- **Comece pelo padrão.** Se artista/título da primeira linha parecem invertidos, mude o *Padrão do nome do arquivo* (ou use *Detectar automaticamente*), selecione todas as linhas (`Ctrl+A`) e use **Adivinhar de novo pelo nome**.
- **Selecione várias linhas rápido** com `Ctrl+A`, `Shift+clique` e `Ctrl+clique`, e use **Aplicar aos selecionados**, **Trocar título / artista** ou **Salvar selecionados**.
- **Trilhas sonoras e coletâneas:** coloque o nome do jogo ou filme em *Álbum* e o compositor ou `Various Artists` em *Artista do álbum*; deixe os intérpretes de cada faixa em *Artista(s)*.
- **Nomes Disc/Track** como `Nome_Disc_2_Track_5.mp3` já rendem o álbum, mas o título fica só `Track 5` - cole os nomes reais na caixa Título (ou a lista de faixas do lugar de onde veio a música).
- **O player não atualizou?** A maioria dos players guarda as tags em cache. Atualize ou reescaneie a biblioteca depois de salvar.
- **Uma capa para o álbum inteiro:** escolha a imagem uma vez, use `Ctrl+A` na lista e clique em **Aplicar a todos os selecionados**. Depois deixe o mouse parado sobre algumas linhas para conferir as capas antes de salvar.
- **Deixe a lista do seu jeito:** arraste as bordas e os títulos das colunas - o layout é lembrado da próxima vez.
- **Teste em uma cópia primeiro** se estiver inseguro - ou mantenha *Guardar um backup...* marcado (o padrão).

---

<a id="pt-limits"></a>

## 14. Limitações

- Edita **somente Título, Artista(s), Álbum, Artista do álbum** e a **imagem de capa (frente)**. Não edita número de faixa/disco, ano, gênero nem comentários, e não renomeia arquivos.
- As imagens de capa precisam ser JPEG ou PNG, de até 20 MB, e arquivos WMA não aceitam capa.
- A prévia ao passar o mouse para capas JPEG precisa da biblioteca opcional Pillow.
- Arquivos WAV, AIFF, AAC puro e APE não são suportados.
- Arquivos Ogg, Opus e WMA são verificados por duração, taxa de amostragem, canais e releitura das tags, e não por uma impressão digital do áudio em nível de byte.
- O ID3v2.3 guarda vários artistas como `A/B` (veja a [seção 5](#pt-fields)).
- A interpretação do nome do arquivo é uma heurística. Sempre revise os valores dourados.

---

<a id="pt-uninstall"></a>

## 15. Desinstalação

**Linux**

```bash
rm -f ~/.local/bin/Music_Tagger_Z
rm -f ~/.local/share/applications/Music_Tagger_Z.desktop
rm -f ~/.local/share/icons/Music_Tagger_Z.svg
rm -f ~/Desktop/Music_Tagger_Z.desktop        # ou a sua pasta da Área de Trabalho traduzida
```

Depois apague a pasta do projeto. Para remover também o `mutagen` e o Pillow (só se nada mais os usar):

```bash
python3 -m pip uninstall mutagen pillow --break-system-packages
```

(tire o `--break-system-packages` se o seu sistema não exigir).

**Windows**

Apague o `Music_Tagger_Z.exe` (e a pasta do projeto), o atalho **Music Tagger Z** da Área de Trabalho e o do Menu Iniciar (`%APPDATA%\Microsoft\Windows\Start Menu\Programs`). Nada mais é instalado no sistema.

---

<div align="center"><sub><a href="#en">English</a> &nbsp;|&nbsp; <a href="#pt">Português (BR)</a> &nbsp;|&nbsp; Feito por Ium101</sub></div>
