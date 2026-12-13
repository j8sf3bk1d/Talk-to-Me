@echo off
setlocal
cd /d "%~dp0"
uv sync --frozen --no-build --python 3.12 || goto fail
.venv\Scripts\python.exe -m capture.build || goto fail
set "pack=--kokoro"
if /i "%~1"=="--kitten-only" set "pack="
.venv\Scripts\python.exe -m speech.setup %pack% || goto fail
echo Ready. Open Talk to Me.cmd to start listening.
exit /b 0
:fail
echo Setup failed. Check the error above and the README.
pause
exit /b 1
