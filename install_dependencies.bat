@echo off
setlocal
cd /d "%~dp0"
set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY ( where python >nul 2>nul && set "PY=python" )
if not defined PY (
    echo Python 3 was not found. Install it from https://www.python.org/downloads/
    echo and tick "Add python.exe to PATH" during setup.
    pause
    exit /b 1
)
echo Installing LOOPBACK dependencies (pygame, numpy, Pillow)...
%PY% -m pip install --upgrade pip
%PY% -m pip install -r requirements.txt
if errorlevel 1 (
    echo.
    echo Installation failed. Check your internet connection and try again.
    if /i not "%1"=="nopause" pause
    exit /b 1
)
echo.
echo Done. Start the game with run_game.bat
if /i not "%1"=="nopause" pause
endlocal
