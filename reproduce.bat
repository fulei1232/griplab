@echo off
setlocal
cd /d "%~dp0"
set "K=env"
set "R=requirements.txt"
set "V=3.10"
set "ARGS=%*"
if "%~1"=="" set "ARGS=quick"
if "%~1"=="cad" (
 set "K=cad"
 set "R=cad\requirements.txt"
)
if "%~1"=="ts" (
 set "K=ts"
 set "R=hand\requirements.txt"
 set "V=3.8"
)
if not exist ".venv-%K%\Scripts\python.exe" (
 py -%V% -m venv ".venv-%K%" || exit /b 1
 ".venv-%K%\Scripts\python.exe" -m pip install -r "%R%" || exit /b 1
)
".venv-%K%\Scripts\python.exe" run.py %ARGS%
if "%~1"=="" pause
