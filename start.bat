@echo off
setlocal
pushd "%~dp0" || exit /b 1

if /I "%~1"=="--help" goto :help

set "VENV_PYTHON=%CD%\.venv\Scripts\python.exe"
if exist "%VENV_PYTHON%" goto :venv_ready

echo Creating Python virtual environment...
where py >nul 2>nul
if errorlevel 1 goto :use_python
py -3 -m venv .venv
if errorlevel 1 goto :fail
goto :venv_ready

:use_python
where python >nul 2>nul
if errorlevel 1 goto :no_python
python -m venv .venv
if errorlevel 1 goto :fail

:venv_ready
if /I "%~1"=="--setup-hooks" goto :install_hooks
if /I "%~1"=="--remove-hooks" goto :remove_hooks

"%VENV_PYTHON%" -c "import serial" >nul 2>nul
if not errorlevel 1 goto :start_bridge
echo Installing Python dependencies...
"%VENV_PYTHON%" -m pip install -r "bridge\requirements.txt"
if errorlevel 1 goto :fail

:start_bridge
echo Starting Codex indicator bridge. Press Ctrl+C to stop.
if "%~1"=="" goto :auto_port
"%VENV_PYTHON%" "bridge\bridge.py" --port "%~1"
goto :bridge_finished

:auto_port
"%VENV_PYTHON%" "bridge\bridge.py"

:bridge_finished
if errorlevel 1 goto :fail
popd
exit /b 0

:install_hooks
"%VENV_PYTHON%" "bridge\install_hooks.py" --install
if errorlevel 1 goto :fail
echo Review and trust the hooks in Codex Settings ^> Hooks.
popd
exit /b 0

:remove_hooks
"%VENV_PYTHON%" "bridge\install_hooks.py" --remove
if errorlevel 1 goto :fail
popd
exit /b 0

:help
echo start.bat                 Start bridge with automatic CP210x detection
echo start.bat COM3            Start bridge on COM3
echo start.bat --setup-hooks   Install Codex hooks
echo start.bat --remove-hooks  Remove this project's Codex hooks
popd
exit /b 0

:no_python
echo Python was not found. Install Python 3.10 or newer, then try again.
goto :fail

:fail
echo Startup failed. Check the messages above.
pause
popd
exit /b 1
