@echo off
setlocal
cd /d "%~dp0"
set "PY=py -3"
if exist ".venv\Scripts\python.exe" set "PY=.venv\Scripts\python.exe"
echo   AGENT ARENA   /   SIGNAL DESK
echo   1. Offline simulation - no model or browser calls
echo   2. Check dependencies
echo   3. Direct Claude Code vs direct Codex - uses both accounts
echo   4. Resume a live run
echo   5. Optional repair round - uses both accounts again
echo   6. Workflow competition instructions - no calls
choice /C 123456 /M "Choose"
if errorlevel 7 goto end
if errorlevel 6 goto workflows
if errorlevel 5 goto fix
if errorlevel 4 goto resume
if errorlevel 3 goto live
if errorlevel 2 goto doctor
%PY% arena.py simulate --open
goto end
:doctor
%PY% arena.py doctor
goto end
:live
%PY% arena.py start --open
goto end
:resume
%PY% -c "import subprocess,sys;sys.exit(subprocess.call([sys.executable,'arena.py','resume',input('Run ID: '),'--open']))"
goto end
:fix
%PY% -c "import subprocess,sys;sys.exit(subprocess.call([sys.executable,'arena.py','repair',input('Run ID: '),'--open']))"
goto end
:workflows
type WORKFLOWS.md
:end
pause
