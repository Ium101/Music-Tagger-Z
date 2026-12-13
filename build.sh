#!/usr/bin/env bash
# =============================================================
#  build.sh - Sets up Music_Tagger_Z to run from source
#  AND installs a desktop/menu shortcut on Linux
#
#  No compiling, no venv. This script installs Music_Tagger_Z's
#  runtime dependencies (mutagen, plus Pillow for the cover preview
#  shown when hovering a row - tkinter comes from the system Python)
#  directly into your regular Python installation
#  with `pip install --user`, and points every shortcut at:
#
#      python3  music_tagger_z.py
#
#  Nothing is left behind in this folder afterwards - no .venv,
#  no build/, no .spec file. If an older run of this script left
#  any of those behind, this run cleans them up.
#
#  Single-file edition: music_tagger_z.py contains the tagging
#  engine and the Tkinter GUI, and carries its own built-in icon
#  (embedded as base64 inside the script - no separate icon asset
#  file is needed). This script extracts that icon via
#  `music_tagger_z.py --extract-icons` so the desktop entry has
#  something to point Icon= at.
#
#  Music files are never touched by this script.
# =============================================================

set -euo pipefail

BOLD="\033[1m"; GREEN="\033[32m"; CYAN="\033[36m"
YELLOW="\033[33m"; RED="\033[31m"; RESET="\033[0m"

banner() { echo -e "\n${CYAN}${BOLD} $* ${RESET}"; }
ok()     { echo -e " ${GREEN}[OK]${RESET}  $*"; }
info()   { echo -e " ${CYAN}[..]${RESET}  $*"; }
warn()   { echo -e " ${YELLOW}[!!]${RESET}  $*"; }
err()    { echo -e " ${RED}[ERR]${RESET} $*" >&2; exit 1; }

EXEC_DISPLAY="Music Tagger Z"
EXEC_NAME="Music_Tagger_Z"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"   # all relative paths below (source check, cleanup) are relative to this folder
BIN_DIR="$HOME/.local/bin"
APP_DIR="$HOME/.local/share/applications"
ICON_DIR="$HOME/.local/share/icons"
# Real Desktop folder. xdg-user-dir answers with $HOME itself when no Desktop folder
# is configured - a launcher dropped straight into the home folder is just clutter,
# so in that case look for the usual (localised) Desktop folders instead.
DESKTOP_DIR="$(xdg-user-dir DESKTOP 2>/dev/null || true)"
if [[ -z "$DESKTOP_DIR" || "${DESKTOP_DIR%/}" == "${HOME%/}" ]]; then
    DESKTOP_DIR=""
    for d in "$HOME/Desktop" "$HOME/Área de Trabalho" "$HOME/Área de trabalho" "$HOME/Escritorio"; do
        if [[ -d "$d" ]]; then DESKTOP_DIR="$d"; break; fi
    done
fi
DESKTOP_FILE_NAME="Music_Tagger_Z.desktop"

banner "Music_Tagger_Z | Linux Setup Script"

# ── 1. Find Python 3.10+ ──────────────────────────────────────────────────────
PYTHON=""
try_python() {
    local cmd="$1"
    if command -v "$cmd" &>/dev/null; then
        local major minor
        major=$("$cmd" -c "import sys; print(sys.version_info.major)" 2>/dev/null) || return 1
        minor=$("$cmd" -c "import sys; print(sys.version_info.minor)" 2>/dev/null) || return 1
        if [[ "$major" -eq 3 && "$minor" -ge 10 ]]; then
            PYTHON="$cmd"; return 0
        fi
    fi
    return 1
}
for cmd in python3 python python3.14 python3.13 python3.12 python3.11 python3.10; do
    if try_python "$cmd"; then
        ok "Found $("$PYTHON" --version) → $PYTHON"; break
    fi
done
[[ -z "$PYTHON" ]] && err "Python 3.10+ not found."

# Resolve to an absolute path so the shortcuts don't depend on PATH later.
PYTHON_ABS="$("$PYTHON" -c "import sys; print(sys.executable)")"
ok "Using interpreter: $PYTHON_ABS"

# ── 2. Check tkinter ───────────────────────────────────────────────────────────
banner "Checking tkinter"
if ! "$PYTHON_ABS" -c "import tkinter" 2>/dev/null; then
    warn "tkinter not found — installing..."
    if   command -v pacman  &>/dev/null; then sudo pacman -S --noconfirm tk
    elif command -v apt-get &>/dev/null; then sudo apt-get install -y python3-tk
    elif command -v dnf     &>/dev/null; then sudo dnf install -y python3-tkinter
    else err "Cannot install tkinter automatically."; fi
fi
ok "tkinter available"

# ── 3. Check source file ──────────────────────────────────────────────────────
[[ -f "music_tagger_z.py" ]] || err "music_tagger_z.py not found."
ok "Source file found"

# ── 4. Install dependencies directly into the system Python (no venv) ─────────
banner "Step 1/3 — Installing dependencies"
"$PYTHON_ABS" -m pip --version &>/dev/null || err "pip not available for $PYTHON_ABS — install it first (e.g. sudo apt-get install python3-pip)."

# pip_install <package>  ->  0 = installed, 1 = failed (message left in $PIP_ERR)
PIP_ERR="$(mktemp)"
pip_install() {
    if "$PYTHON_ABS" -m pip install --user --quiet --upgrade "$1" 2>"$PIP_ERR"; then
        return 0
    fi
    if grep -qi "externally-managed-environment" "$PIP_ERR"; then
        warn "System Python blocks direct installs (PEP 668) — retrying with --break-system-packages"
        "$PYTHON_ABS" -m pip install --user --quiet --break-system-packages --upgrade "$1" 2>"$PIP_ERR" && return 0
    fi
    return 1
}

info "Installing mutagen for $PYTHON_ABS (--user, no venv)"
if ! pip_install mutagen; then
    cat "$PIP_ERR" >&2
    rm -f "$PIP_ERR"
    err "pip install mutagen failed."
fi
ok "mutagen installed for $PYTHON_ABS"

# Pillow is optional: it only powers the cover preview that pops up when the mouse
# rests on a row (JPEG covers need it). A failure here must not stop the setup.
info "Installing Pillow (optional - cover preview on hover)"
if pip_install pillow; then
    ok "Pillow installed for $PYTHON_ABS"
else
    warn "Pillow could not be installed - the app works, but JPEG cover previews will be unavailable (install later with: $PYTHON_ABS -m pip install --user pillow)"
fi
rm -f "$PIP_ERR"

# ── 5. Extract built-in icon ───────────────────────────────────────────────────
banner "Step 2/3 — Extracting built-in icon"
"$PYTHON_ABS" "music_tagger_z.py" --extract-icons "$ICON_DIR/.mtz-tmp" \
    || err "Icon extraction failed (music_tagger_z.py --extract-icons)."
[[ -f "$ICON_DIR/.mtz-tmp/music_tagger_z.svg" ]] || err "Extracted SVG icon missing."
ok "Icon extracted"

# ── 6. Clean up leftovers from any older build ─────────────────────────────────
# Removes anything left behind by the old PyInstaller-based build.sh (compiled
# binary, .spec, build/, dist/) AND anything left behind by an earlier run of
# THIS version, back when it still created a persistent .venv — that's gone
# now too, so if one exists here it's stale and safe to remove.
banner "Step 3/3 — Cleaning up old build leftovers"
[[ -f "Music_Tagger_Z" ]]       && rm -f  "Music_Tagger_Z"       && info "Removed old compiled binary"
[[ -f "Music_Tagger_Z.spec" ]]  && rm -f  "Music_Tagger_Z.spec"  && info "Removed old .spec file (no longer used)"
[[ -d "build" ]]                  && rm -rf "build"                  && info "Removed old build/"
[[ -d "dist" ]]                   && rm -rf "dist"                   && info "Removed old dist/"
[[ -d ".venv" ]]                  && rm -rf ".venv"                  && info "Removed old .venv/ (no longer used)"
[[ -d "__pycache__" ]]            && rm -rf "__pycache__"            && info "Removed __pycache__/"
ok "Clean — nothing left behind in this folder"

# ── 7. Install launcher, icon, and desktop/menu shortcut ──────────────────────
banner "Installing launcher, icon, and shortcuts"

mkdir -p "$BIN_DIR" "$APP_DIR" "$ICON_DIR"
if [[ -n "$DESKTOP_DIR" ]]; then mkdir -p "$DESKTOP_DIR"; fi

# Small wrapper so "Music_Tagger_Z" also works from a terminal on PATH.
cat > "$BIN_DIR/$EXEC_NAME" << LAUNCHEREOF
#!/usr/bin/env bash
exec "$PYTHON_ABS" "$SCRIPT_DIR/music_tagger_z.py" "\$@"
LAUNCHEREOF
chmod +x "$BIN_DIR/$EXEC_NAME"
ok "Installed launcher to $BIN_DIR/$EXEC_NAME"

# Icon — vector SVG, extracted from the script's own embedded data (Step 2/3)
cp "$ICON_DIR/.mtz-tmp/music_tagger_z.svg" "$ICON_DIR/$EXEC_NAME.svg"
ok "Icon installed to $ICON_DIR/$EXEC_NAME.svg"
rm -rf "$ICON_DIR/.mtz-tmp"

# Desktop + menu entry — Exec runs the system python3 directly on the .py
# file in THIS folder, so it always reflects whatever's currently there.
cat > "$APP_DIR/$DESKTOP_FILE_NAME" << DESKTOPEOF
[Desktop Entry]
Name=$EXEC_DISPLAY
Comment=Write title, album and artist tags to music files safely
Exec="$PYTHON_ABS" "$SCRIPT_DIR/music_tagger_z.py"
Path=$SCRIPT_DIR
Icon=$ICON_DIR/$EXEC_NAME.svg
Terminal=false
Type=Application
Categories=AudioVideo;Audio;Utility;
DESKTOPEOF
chmod +x "$APP_DIR/$DESKTOP_FILE_NAME"

# Desktop shortcut (user's Desktop folder)
DESKTOP_COPY=""
if [[ -n "$DESKTOP_DIR" ]]; then
    cp "$APP_DIR/$DESKTOP_FILE_NAME" "$DESKTOP_DIR/$DESKTOP_FILE_NAME"
    chmod 755 "$DESKTOP_DIR/$DESKTOP_FILE_NAME"
    DESKTOP_COPY="$DESKTOP_DIR/$DESKTOP_FILE_NAME"
    command -v gio &>/dev/null && { gio set "$DESKTOP_COPY" metadata::trusted true 2>/dev/null || true; }
else
    warn "No Desktop folder found - skipped the Desktop shortcut (the menu entry still works)."
fi

command -v update-desktop-database &>/dev/null && { update-desktop-database "$APP_DIR" &>/dev/null || true; }

# Refresh KDE's application menu cache so the entry shows up in the launcher right away
if   command -v kbuildsycoca6 &>/dev/null; then kbuildsycoca6 --noincremental &>/dev/null || true
elif command -v kbuildsycoca5 &>/dev/null; then kbuildsycoca5 --noincremental &>/dev/null || true
fi

# Verify instead of assuming - say exactly what exists and where
if [[ -f "$APP_DIR/$DESKTOP_FILE_NAME" ]]; then
    ok "Application menu entry : $APP_DIR/$DESKTOP_FILE_NAME"
    info "Look for \"$EXEC_DISPLAY\" in the app launcher (Multimedia / Sound & Video) or just search for it"
else
    warn "Application menu entry was NOT created"
fi
if [[ -n "$DESKTOP_COPY" && -f "$DESKTOP_COPY" ]]; then
    ok "Desktop shortcut       : $DESKTOP_COPY"
elif [[ -n "$DESKTOP_DIR" ]]; then
    warn "Desktop shortcut was NOT created in $DESKTOP_DIR"
fi
if command -v desktop-file-validate &>/dev/null; then
    desktop-file-validate "$APP_DIR/$DESKTOP_FILE_NAME" 2>&1 | grep -iv "hint:" | sed 's/^/        /' || true
fi

echo ""
echo -e "${GREEN}${BOLD} ============================================"
echo "  SETUP SUCCESSFUL"
echo -e " ============================================${RESET}"
echo ""
echo -e "  Runs via  : ${CYAN}$PYTHON_ABS $SCRIPT_DIR/music_tagger_z.py${RESET}"
echo -e "  Installed : ${CYAN}$BIN_DIR/$EXEC_NAME${RESET} (launchable from PATH)"
echo ""
echo "  mutagen (and Pillow) were installed into your regular Python"
echo "  install (--user), not a project-local venv — nothing lingers"
echo "  in this folder. Re-run this script if you move the project"
echo "  folder (the shortcuts hardcode the current path)."
echo ""
