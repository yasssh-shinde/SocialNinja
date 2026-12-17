@echo off
setlocal
cd /d "%~dp0"
title SocialNinja

where python >nul 2>nul
if errorlevel 1 (
  echo.
  echo  Python is needed once. Install it from https://www.python.org/downloads/
  echo  and tick "Add python.exe to PATH" in the installer. Then double-click start.bat again.
  echo.
  pause
  exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
  echo  First start: getting things ready. This takes a minute, only once.
  python -m venv .venv || goto fail
)
if not exist ".venv\.installed-local" (
  ".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -q -r requirements-local.txt || goto fail
  echo ok> ".venv\.installed-local"
)

if not exist "frontend\dist\index.html" (
  where npm >nul 2>nul && (pushd frontend & call npm install --silent & call npm run build & popd)
)

".venv\Scripts\python.exe" run.py
goto end

:fail
echo.
echo  Something went wrong while setting up. Check your internet connection and try again.
pause
:end
