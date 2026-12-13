@echo off
setlocal enabledelayedexpansion
title Music_Tagger_Z - Build (Windows)

:: ============================================================
::  build.bat - Builds Music_Tagger_Z.exe with PyInstaller
::
::  Single-file edition: music_tagger_z.py contains the tagging
::  engine and the Tkinter GUI, and carries its own built-in icon
::  (embedded as base64 inside the script - no separate .ico asset
::  file is needed). This script extracts that icon at build time
::  via "music_tagger_z.py --extract-icons" and feeds it to
::  PyInstaller's --icon flag, so the icon is compiled directly
::  into the .exe.
::
::  Dependencies: PyInstaller + mutagen + Pillow (Pillow powers the
::  cover preview shown when hovering a row; all installed into a
::  temporary .venv that is removed after a successful build).
::
::  Notes carried over from the Z-suite build scripts
::  --------------------------------------------------
::  1. Python path resolution uses a TEMP FILE instead of for/f
::     backtick expansion (avoids the trailing-CR "py " problem).
::  2. An existing .venv is health-checked by actually running its
::     python.exe; a stale one is deleted and recreated.
::  3. pip and pyinstaller are always called via the venv's
::     concrete python.exe - never via PATH aliases.
::  4. Safe clean: only build\, dist\, __pycache__\ and *.spec are
::     removed before building. music_tagger_z.py and the build
::     scripts are never touched. .venv is removed only AFTER a
::     successful build.
::  5. Icon embedded into the .exe (taskbar/title-bar/Explorer),
::     extracted from music_tagger_z.py's own built-in icon data.
::  6. Desktop shortcut, Start Menu shortcut and a Start Menu
::     "Programs" entry are created automatically, all pointing at
::     the .exe in this same folder.
::
::  Music files are never touched by this script.
::
::  Output: Music_Tagger_Z.exe (same folder as this script)
:: ============================================================

echo.
echo  ============================================
echo   Music_Tagger_Z  ^|  Windows Build Script
echo  ============================================
echo.

set "SCRIPT_DIR=%~dp0"
if "%SCRIPT_DIR:~-1%"=="\" set "SCRIPT_DIR=%SCRIPT_DIR:~0,-1%"

:: -- 1. Find Python and resolve its full absolute path ---------
::
:: Strategy: try each launcher/alias; for the one that works,
:: ask Python itself to print sys.executable into a temp file,
:: then read that file back.  Temp-file approach avoids the
:: for/f backtick \r problem entirely.
::
set PYTHON_EXE=
set _TMPFILE=%TEMP%\mtz_python_path_%RANDOM%.txt

:: Helper macro - writes sys.executable to temp file
:: Usage:  call :resolve_python <cmd>
goto :skip_resolve_sub

:resolve_python
    %1 -c "import sys,os; f=open(r'%_TMPFILE%','w'); f.write(os.path.abspath(sys.executable)); f.close()" >nul 2>&1
    if errorlevel 1 goto :eof
    if not exist "%_TMPFILE%" goto :eof
    set /p PYTHON_EXE=<"%_TMPFILE%"
    del /q "%_TMPFILE%" >nul 2>&1
    :: Strip any stray whitespace / CR from the value
    for /f "tokens=* delims= " %%X in ("!PYTHON_EXE!") do set PYTHON_EXE=%%X
    goto :eof

:skip_resolve_sub

:: Try py launcher
where py >nul 2>&1
if not errorlevel 1 (
    call :resolve_python py
    if defined PYTHON_EXE if exist "!PYTHON_EXE!" goto :found_python
    set PYTHON_EXE=
)

:: Try python
where python >nul 2>&1
if not errorlevel 1 (
    call :resolve_python python
    if defined PYTHON_EXE if exist "!PYTHON_EXE!" goto :found_python
    set PYTHON_EXE=
)

:: Try python3
where python3 >nul 2>&1
if not errorlevel 1 (
    call :resolve_python python3
    if defined PYTHON_EXE if exist "!PYTHON_EXE!" goto :found_python
    set PYTHON_EXE=
)

:: Try common installation directories directly
for %%D in (
    "%LOCALAPPDATA%\Programs\Python\Python314\python.exe"
    "%LOCALAPPDATA%\Programs\Python\Python313\python.exe"
    "%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
    "%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
    "%LOCALAPPDATA%\Programs\Python\Python310\python.exe"
    "C:\Python314\python.exe"
    "C:\Python313\python.exe"
    "C:\Python312\python.exe"
    "C:\Python311\python.exe"
    "C:\Python310\python.exe"
    "%ProgramFiles%\Python314\python.exe"
    "%ProgramFiles%\Python313\python.exe"
    "%ProgramFiles%\Python312\python.exe"
    "%ProgramFiles%\Python311\python.exe"
    "%ProgramFiles%\Python310\python.exe"
) do (
    if exist %%D (
        set PYTHON_EXE=%%~D
        goto :found_python
    )
)

echo  [ERROR] Python 3.10+ not found.
echo.
echo          Please install Python from https://python.org/downloads
echo          During install check "Add Python to PATH".
echo.
del /q "%_TMPFILE%" >nul 2>&1
pause & exit /b 1

:found_python
del /q "%_TMPFILE%" >nul 2>&1

if not defined PYTHON_EXE (
    echo  [ERROR] PYTHON_EXE is empty after resolution.
    pause & exit /b 1
)
if not exist "%PYTHON_EXE%" (
    echo  [ERROR] Resolved Python path does not exist: %PYTHON_EXE%
    pause & exit /b 1
)

:: Verify it actually runs
"%PYTHON_EXE%" -c "print(1)" >nul 2>&1
if errorlevel 1 (
    echo  [ERROR] Python executable found but fails to run: %PYTHON_EXE%
    pause & exit /b 1
)

for /f "tokens=*" %%v in ('"%PYTHON_EXE%" --version 2^>^&1') do set PY_VER=%%v
echo  [OK] %PY_VER%
echo  [OK] Executable: %PYTHON_EXE%
echo.

:: -- 2. Check source file -------------------------------------
:: music_tagger_z.py is a single file containing the tagging engine, the
:: GUI, and the built-in icon data - no other source file is required.
if not exist "music_tagger_z.py" (
    echo  [ERROR] music_tagger_z.py not found in current directory.
    echo          Run this script from the folder containing your .py file.
    pause & exit /b 1
)
echo  [OK] Source file found.
echo.

:: -- 3. Virtual environment ------------------------------------
echo  [STEP 1/6] Virtual environment...

:: If .venv exists, HEALTH-CHECK it by actually running its python.exe.
:: File-existence alone is not enough - a stale venv (created by a different
:: Python install, or with a \r-corrupted pyvenv.cfg) passes the existence
:: check but fails at runtime with "system cannot find the path specified".
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" -c "print(1)" >nul 2>&1
    if errorlevel 1 (
        echo  [!!] Existing .venv is broken ^(health-check failed^) - recreating...
        rmdir /s /q ".venv" >nul 2>&1
        goto :create_venv
    ) else (
        echo  [OK] Reusing healthy .venv
        goto :venv_ready
    )
)

:create_venv
echo  [..] Creating .venv with: %PYTHON_EXE%
"%PYTHON_EXE%" -m venv .venv
if errorlevel 1 (
    echo  [ERROR] venv creation failed.
    pause & exit /b 1
)

:: Health-check the freshly created venv
".venv\Scripts\python.exe" -c "print(1)" >nul 2>&1
if errorlevel 1 (
    echo  [ERROR] Newly created .venv\Scripts\python.exe fails to run.
    echo          Your Python installation may be incomplete.
    pause & exit /b 1
)
echo  [OK] Created .venv

:venv_ready
:: All pip/pyinstaller calls use this explicit path - not PATH, not aliases
set VENV_PY=.venv\Scripts\python.exe
echo  [OK] Using: %VENV_PY%
echo.

:: -- 4. Install dependencies -----------------------------------
echo  [STEP 2/6] Installing PyInstaller and dependencies...

"%VENV_PY%" -m pip install --quiet --upgrade pip
if errorlevel 1 (
    echo  [ERROR] pip upgrade failed.
    pause & exit /b 1
)

"%VENV_PY%" -m pip install --quiet --upgrade pyinstaller mutagen pillow
if errorlevel 1 (
    echo  [ERROR] Failed to install dependencies.
    pause & exit /b 1
)

:: Locate pyinstaller via the venv - never rely on PATH
set PYINST=.venv\Scripts\pyinstaller.exe
if not exist "%PYINST%" (
    echo  [ERROR] .venv\Scripts\pyinstaller.exe not found after install.
    pause & exit /b 1
)

for /f "tokens=*" %%v in ('"%PYINST%" --version 2^>^&1') do set PYINST_VER=%%v
echo  [OK] PyInstaller %PYINST_VER% ready.
echo.

:: -- 5. Extract built-in icon -----------------------------------
echo  [STEP 3/6] Extracting built-in icon...

set "ICON_DIR=%TEMP%\mtz_icon_%RANDOM%"
"%VENV_PY%" "music_tagger_z.py" --extract-icons "%ICON_DIR%"
if errorlevel 1 (
    echo  [ERROR] Icon extraction failed.
    pause & exit /b 1
)
if not exist "%ICON_DIR%\music_tagger_z.ico" (
    echo  [ERROR] Extracted .ico icon not found.
    pause & exit /b 1
)
echo  [OK] Icon extracted to: %ICON_DIR%
echo.

:: -- 6. Safe clean ---------------------------------------------
echo  [STEP 4/6] Cleaning previous build artefacts...
::
::  ONLY these are removed here:
::    build\                 PyInstaller temp files
::    dist\                  leftover from older script versions (no longer created)
::    __pycache__\           Python bytecode cache
::    Music_Tagger_Z.spec  generated spec
::
::  NEVER removed here:
::    music_tagger_z.py    source file
::    build.bat / build.sh   build scripts
::
::  .venv\ is intentionally NOT removed here - it's still needed for the
::  build below. It gets deleted at the very end, after the exe exists.
::
if exist "build"              rmdir /s /q "build"
if exist "dist"               rmdir /s /q "dist"
if exist "__pycache__"        rmdir /s /q "__pycache__"
if exist "Music_Tagger_Z.spec" del /q "Music_Tagger_Z.spec"
echo  [OK] Clean done. (source file untouched)
echo.

:: -- 7. Build executable ---------------------------------------
echo  [STEP 5/6] Compiling executable...
echo.

"%PYINST%" ^
    --onefile ^
    --windowed ^
    --distpath . ^
    --name "Music_Tagger_Z" ^
    --icon "%ICON_DIR%\music_tagger_z.ico" ^
    --hidden-import "mutagen" ^
    --hidden-import "mutagen.mp3" ^
    --hidden-import "mutagen.id3" ^
    --hidden-import "mutagen.flac" ^
    --hidden-import "mutagen.oggvorbis" ^
    --hidden-import "mutagen.oggopus" ^
    --hidden-import "mutagen.mp4" ^
    --hidden-import "mutagen.asf" ^
    --hidden-import "PIL" ^
    --hidden-import "PIL.Image" ^
    music_tagger_z.py

if errorlevel 1 (
    echo.
    echo  [ERROR] PyInstaller failed. Check the output above.
    pause & exit /b 1
)

:: -- 8. Verify output ------------------------------------------
echo  [STEP 6/6] Verifying output...
if exist "Music_Tagger_Z.exe" (
    echo  [OK] Music_Tagger_Z.exe created.
) else (
    echo  [ERROR] Music_Tagger_Z.exe not found after build.
    pause & exit /b 1
)
echo.

set "EXE_PATH=%SCRIPT_DIR%\Music_Tagger_Z.exe"
:: Shortcuts point their icon at the .exe itself (icon index 0) - the exe
:: already has the icon compiled in from Step 5, so this stays valid even
:: after the temporary extraction folder below is cleaned up at the end.

:: -- 9. Create shortcuts (Desktop + Start Menu) -----------------
echo  [..] Creating shortcuts...

:: Resolve the REAL Desktop and Start Menu "Programs" folders by asking Windows
:: itself (PowerShell's GetFolderPath). This matters because the Desktop is very
:: often REDIRECTED - e.g. to %USERPROFILE%\OneDrive\Desktop - and a shortcut
:: written to the plain %USERPROFILE%\Desktop would then land in a folder that
:: nobody ever looks at (and no error is shown). If PowerShell is missing or
:: blocked, fall back to the classic per-user locations.
set "DESKTOP_DIR="
set "STARTMENU_DIR="
for /f "usebackq delims=" %%D in (`powershell -NoProfile -NonInteractive -Command "[Environment]::GetFolderPath('Desktop')" 2^>nul`) do set "DESKTOP_DIR=%%D"
for /f "usebackq delims=" %%D in (`powershell -NoProfile -NonInteractive -Command "[Environment]::GetFolderPath('Programs')" 2^>nul`) do set "STARTMENU_DIR=%%D"
if defined DESKTOP_DIR if not exist "!DESKTOP_DIR!\" set "DESKTOP_DIR="
if defined STARTMENU_DIR if not exist "!STARTMENU_DIR!\" set "STARTMENU_DIR="
if not defined DESKTOP_DIR set "DESKTOP_DIR=%USERPROFILE%\Desktop"
if not defined STARTMENU_DIR set "STARTMENU_DIR=%APPDATA%\Microsoft\Windows\Start Menu\Programs"
echo  [..] Desktop folder    : !DESKTOP_DIR!
echo  [..] Start Menu folder : !STARTMENU_DIR!

call :make_shortcut "%DESKTOP_DIR%" "Desktop shortcut"
call :make_shortcut "%STARTMENU_DIR%" "Start Menu shortcut"
echo.

goto :after_shortcuts

:: -------------------------------------------------------------------------
::  make_shortcut <destination folder> <label for messages>
::
::  Creates Music_Tagger_Z.lnk inside the given destination folder (e.g.
::  the Desktop or the per-user Start Menu Programs folder). After running
::  the VBScript, the .lnk is verified to actually exist - cscript can
::  return errorlevel 0 even when nothing was written (e.g. WSH disabled
::  by policy, or its shell-link COM provider unavailable). If verification
::  fails, falls back to a plain .bat launcher in the same location, which
::  needs no COM/VBS support at all and always works as a functional
::  (if plainer) shortcut.
:: -------------------------------------------------------------------------
:make_shortcut
setlocal enabledelayedexpansion
set "DEST_DIR=%~1"
set "LABEL=%~2"

:: The shortcut's own file name (minus extension) is what Windows displays
:: as its label on the Desktop / Start Menu - use spaces here, not
:: underscores. This is independent of Music_Tagger_Z.exe's own file
:: name, which keeps its underscores.
set "SHORTCUT_NAME=Music Tagger Z"

if not exist "%DEST_DIR%" mkdir "%DEST_DIR%" >nul 2>&1

:: Delete any existing shortcut first so Windows can't reuse its cached icon.
:: Overwriting an existing .lnk in-place leaves the old icon entry in
:: Windows' icon cache (IconCache.db / thumbcache_*.db) because the cache
:: key is the file path - a same-path overwrite doesn't invalidate it.
:: Deleting first forces a brand-new cache entry to be created.
if exist "%DEST_DIR%\%SHORTCUT_NAME%.lnk" del /q "%DEST_DIR%\%SHORTCUT_NAME%.lnk" >nul 2>&1

set "VBS=%TEMP%\mtz_mkshortcut_%RANDOM%.vbs"
del /q "%VBS%" >nul 2>&1
echo Set oWS = WScript.CreateObject("WScript.Shell")>"%VBS%"
echo Set oLink = oWS.CreateShortcut("%DEST_DIR%\%SHORTCUT_NAME%.lnk")>>"%VBS%"
echo oLink.TargetPath = "%EXE_PATH%">>"%VBS%"
echo oLink.WorkingDirectory = "%SCRIPT_DIR%">>"%VBS%"
echo oLink.IconLocation = "%EXE_PATH%,0">>"%VBS%"
echo oLink.Description = "Write title, album and artist tags to music files safely">>"%VBS%"
echo oLink.Save>>"%VBS%"

cscript //nologo "%VBS%" >nul 2>&1
del /q "%VBS%" >nul 2>&1

if exist "%DEST_DIR%\%SHORTCUT_NAME%.lnk" (
    echo  [OK] !LABEL! created: !DEST_DIR!\!SHORTCUT_NAME!.lnk
    endlocal
    exit /b 0
)

:: .lnk creation didn't actually produce a file (cscript may be blocked by
:: policy, or WSH's shell-link COM provider may be unavailable) - fall back
:: to a simple double-clickable .bat launcher in the same location, which
:: requires no COM/VBS support.
set "FALLBACK_BAT=%DEST_DIR%\%SHORTCUT_NAME%.bat"
del /q "%FALLBACK_BAT%" >nul 2>&1
echo @echo off>"%FALLBACK_BAT%"
echo cd /d "%SCRIPT_DIR%">>"%FALLBACK_BAT%"
echo start "" "%EXE_PATH%">>"%FALLBACK_BAT%"

if exist "%FALLBACK_BAT%" (
    echo  [OK] %LABEL% created ^(as a launcher .bat - .lnk creation was
    echo       unavailable on this system^).
) else (
    echo  [!!] Could not create %LABEL% ^(non-fatal^). You can still run
    echo       "%EXE_PATH%" directly.
)
endlocal
exit /b 0

:after_shortcuts

:: -- 9b. Flush the Windows Search / AppResolver icon cache --------
:: Windows Search (the taskbar search bar) stores app icons in its own
:: AppResolver cache - separate from Explorer's IconCache.db - under:
::   %LOCALAPPDATA%\Microsoft\Windows\Caches\*.db
::
:: These .db files are built by indexing the .lnk files in the Start Menu
:: folder. Simply rebuilding the .exe at the same path does NOT re-trigger
:: indexing, so Search keeps showing the old (Python) icon indefinitely.
::
:: The fix: kill the Start Menu host process (which holds a lock on those
:: .db files), delete the cache, then let it auto-restart. It rebuilds
:: the cache from the .lnk files on startup - picking up the new icon.
::
::   Windows 10 host : SearchUI.exe
::   Windows 11 host : StartMenuExperienceHost.exe
::
:: No admin rights required. Both processes restart themselves within ~2s.
:: The ie4uinit call below also refreshes Explorer's own icon cache so
:: Desktop / File Explorer views update too.

echo  [..] Flushing Windows Search icon cache...

:: Kill the Start Menu host (whichever version is running)
taskkill /f /im "StartMenuExperienceHost.exe" >nul 2>&1
taskkill /f /im "SearchUI.exe"                >nul 2>&1

:: Give it a moment to fully release file locks
ping -n 2 127.0.0.1 >nul

:: Delete the AppResolver cache databases
del /f /q "%LOCALAPPDATA%\Microsoft\Windows\Caches\*.db" >nul 2>&1

:: Also flush Explorer's icon thumbnail cache (Desktop / File Explorer)
ie4uinit.exe -show >nul 2>&1

echo  [OK] Search icon cache flushed - Start Menu will rebuild it automatically.
echo.

:: -- 10. Remove .venv, build\, __pycache__\, and temp icon dir --
:: The exe is fully self-contained now (icon included), so the build
:: environment and PyInstaller's intermediate caches are no longer
:: needed. Removing them keeps the project folder clean.
::
:: NOTE: right after PyInstaller exits, Windows (often Defender's
:: real-time scanner) can briefly keep a lock on files inside .venv\
:: -- especially the freshly-written python.exe / DLLs under
:: .venv\Scripts and .venv\Lib\site-packages. A plain
:: "rmdir /s /q .venv" issued immediately can sit there for a long
:: time waiting on that lock, which looks like the script "got stuck".
:: To avoid ever blocking the script, deletion is attempted with a
:: few short, bounded retries; if it still hasn't finished after
:: that, the rest of the folder cleanup (and the rest of the script)
:: continues anyway, and a final retry is kicked off in a separate
:: detached window so it can keep trying without holding this script up.

call :safe_rmdir ".venv" "Removed .venv"
call :safe_rmdir "build" "Removed build\"
call :safe_rmdir "__pycache__" "Removed __pycache__\"
call :safe_rmdir "%ICON_DIR%" "Removed temp icon folder"
echo.

goto :after_cleanup

:safe_rmdir
:: %1 = path to remove (quoted), %2 = success message (quoted)
setlocal
set "TARGET=%~1"
set "MSG=%~2"
set "REMOVED="
if not exist "%TARGET%" goto :safe_rmdir_done

echo  [..] Removing %TARGET% ...
for /l %%i in (1,1,5) do (
    if not defined REMOVED (
        rmdir /s /q "%TARGET%" >nul 2>&1
        if not exist "%TARGET%" (
            set "REMOVED=1"
        ) else (
            ping -n 2 127.0.0.1 >nul
        )
    )
)

if defined REMOVED (
    echo  [OK] %MSG%
    goto :safe_rmdir_done
)

echo  [!!] %TARGET% is still locked by another process ^(e.g. antivirus
echo       scanning it^) -- retrying it in the background for a bit.
echo       It is safe to delete it yourself later if it remains.
set "RETRY_BAT=%TEMP%\mtz_rmretry_%RANDOM%.bat"
del /q "%RETRY_BAT%" >nul 2>&1
echo @echo off>"%RETRY_BAT%"
echo for /l %%%%i in (1,1,20) do (>>"%RETRY_BAT%"
echo     rmdir /s /q "%TARGET%" ^>nul 2^>^&1>>"%RETRY_BAT%"
echo     if not exist "%TARGET%" goto :rmretry_done>>"%RETRY_BAT%"
echo     ping -n 3 127.0.0.1 ^>nul>>"%RETRY_BAT%"
echo )>>"%RETRY_BAT%"
echo :rmretry_done>>"%RETRY_BAT%"
echo del /q "%%~f0">>"%RETRY_BAT%"
start "" /min cmd /c "%RETRY_BAT%"

:safe_rmdir_done
endlocal
exit /b 0

:after_cleanup

:: -- 11. Done ---------------------------------------------------
echo  ============================================
echo   BUILD SUCCESSFUL
echo  ============================================
echo.
echo   Executable: Music_Tagger_Z.exe
echo   Shortcuts : Desktop and Start Menu (both linked to the
echo               .exe in this folder)
echo     Desktop    : !DESKTOP_DIR!\Music Tagger Z.lnk
echo     Start Menu : !STARTMENU_DIR!\Music Tagger Z.lnk
echo               (press the Windows key and type "Music Tagger Z" to find it)
echo.
echo   The Windows Search icon cache has been flushed. The purple music-note icon
echo   should appear in Search results within a few seconds once the
echo   Start Menu host process restarts automatically.
echo.
echo   Single self-contained .exe -- no extra folders needed.
echo   Copy "Music_Tagger_Z.exe" anywhere and run it directly
echo   (re-run this script if you move it, so shortcuts stay in sync).
echo   No Python installation needed on the target machine.
echo.

pause

