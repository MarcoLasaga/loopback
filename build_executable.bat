@echo off
setlocal
cd /d "%~dp0"
set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY ( where python >nul 2>nul && set "PY=python" )
if not defined PY (
    echo Python 3 was not found. Install it first - see README.md
    pause
    exit /b 1
)
echo [1/3] Installing build dependencies...
%PY% -m pip install -r requirements.txt pyinstaller
if errorlevel 1 ( echo Dependency install failed. & pause & exit /b 1 )
echo [2/3] Building LOOPBACK.exe (this takes a few minutes)...
%PY% -m PyInstaller --noconfirm --clean --onedir --windowed --name LOOPBACK ^
    --paths . ^
    --add-data "assets;assets" --add-data "data;data" ^
    main.py
if errorlevel 1 ( echo Build failed. & pause & exit /b 1 )
echo [3/3] Done.
echo   Game folder: dist\LOOPBACK\   (run dist\LOOPBACK\LOOPBACK.exe)
echo   Copy the whole LOOPBACK folder to share it - the .exe needs the files next to it.
pause
endlocal
