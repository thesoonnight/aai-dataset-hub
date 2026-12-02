@echo off
setlocal
rem Set an SSH config alias and a Linux installation path without spaces.
if not defined AAI_HOST set "AAI_HOST=aai02"
if not defined AAI_ROOT set "AAI_ROOT=/data06/dataset-hub"
set /p "AAI_LOGIN=SSH username: "
if not defined AAI_LOGIN exit /b 1
set /a AAI_PORT=20000+%RANDOM%
echo Open the printed URL. Press Ctrl+C to finish.
ssh -t -o ExitOnForwardFailure=yes -o ServerAliveInterval=30 -L 127.0.0.1:%AAI_PORT%:127.0.0.1:%AAI_PORT% -l "%AAI_LOGIN%" "%AAI_HOST%" "cd %AAI_ROOT% && if test -x .venv/bin/python; then exec .venv/bin/python -I web %AAI_PORT%; else exec ./web %AAI_PORT%; fi"
pause
