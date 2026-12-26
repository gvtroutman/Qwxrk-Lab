@echo off
setlocal
cd /d "%~dp0" || exit /b 1
if exist ".venv\Scripts\python.exe" (
  ".venv\Scripts\python.exe" launch.py %*
) else (
  py -3.12 -c "import sys" >nul 2>nul
  if errorlevel 1 (
    python launch.py %*
  ) else (
    py -3.12 launch.py %*
  )
)
set "result=%errorlevel%"
if "%~1"=="" (
  if not "%result%"=="0" echo If Python cannot start, install Python 3.12 x64 and extract the lab into a writable folder.
  pause
)
exit /b %result%
