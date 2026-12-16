@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\pythonw.exe" goto setup
if not exist ".venv\Lib\site-packages\av\__init__.py" goto setup
if not exist "build\Capture.exe" goto setup
if not exist ".cache\voices\kitten-nano-en-v0_8-fp32\.installed" goto setup
start "" ".venv\Scripts\pythonw.exe" -m reader
exit /b
:setup
echo Run Setup.cmd once before starting Talk to Me.
pause
exit /b 1
