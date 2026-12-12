@echo off
setlocal
cd /d "%~dp0"
title LOOPBACK

rem Prefer the "py" launcher, fall back to python on PATH
set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY ( where python >nul 2>nul && set "PY=python" )
if not defined PY (
    echo Python 3 was not found. Install it from https://www.python.org/downloads/
    echo and tick "Add python.exe to PATH" during setup, then run this file again.
    pause
    exit /b 1
)

%PY% -c "import pygame, numpy" >nul 2>nul
if errorlevel 1 (
    echo Required packages are missing - installing them now...
    call "%~dp0install_dependencies.bat" nopause
    if errorlevel 1 exit /b 1
)

%PY% main.py
if errorlevel 1 (
    echo.
    echo LOOPBACK stopped with an error. See README.md - Troubleshooting.
    pause
)
endlocal
