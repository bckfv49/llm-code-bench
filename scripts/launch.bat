@echo off
setlocal
cd /d "%~dp0.."
set "PYTHONUTF8=1"
if exist "runtime\python.exe" goto portable
if exist ".venv\Scripts\python.exe" goto libraries
for %%V in (3.14 3.13 3.12) do (
  py -%%V -c "import sys" >nul 2>nul
  if not errorlevel 1 (
    py -%%V -m venv .venv
    if errorlevel 1 exit /b 1
    goto libraries
  )
)
echo No compatible Python found. Extract the complete Windows package including runtime.
exit /b 1
:libraries
if not exist ".venv\bench-ready" (
  ".venv\Scripts\python.exe" -m pip install -r requirements.txt
  if errorlevel 1 exit /b 1
  echo OK > ".venv\bench-ready"
)
".venv\Scripts\python.exe" -X utf8 -m %1
exit /b %errorlevel%
:portable
"runtime\python.exe" -X utf8 -B -m %1
exit /b %errorlevel%
