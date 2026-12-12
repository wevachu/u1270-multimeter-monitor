@echo off
setlocal

REM Build 32-bit (x86) Windows package for U1270 Multimeter Monitor.
REM Requires a 32-bit Python (3.8-3.11 recommended) with the "py" launcher.
REM Uses --onedir (not --onefile) to avoid temp-directory failures on some machines.

cd /d "%~dp0"

set PY=py -3.11-32

%PY% -m pip install --upgrade pip
%PY% -m pip install -r requirements.txt pyinstaller
if errorlevel 1 exit /b %errorlevel%

%PY% -m PyInstaller --noconfirm --clean --onedir --windowed ^
  --name U1270_Monitor_x86 ^
  src\U1270_Monitor.py
if errorlevel 1 exit /b %errorlevel%

echo.
echo Build complete: dist\U1270_Monitor_x86\
echo Package suggestion: U1270-Monitor-vX.Y.Z-win32.zip
