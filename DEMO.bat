@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >nul
call "%~dp0scripts\launch.bat" scripts.offline
if errorlevel 1 (
  if exist "%~dp0DASHBOARD.html" (
    echo Could not rebuild. Opening the saved results instead.
    start "" "%~dp0DASHBOARD.html"
    exit /b 1
  )
  echo The saved report is missing. Extract the full project archive.
  pause
  exit /b 1
)
start "" "%~dp0runs\demo.html"
