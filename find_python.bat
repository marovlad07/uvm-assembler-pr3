@echo off
set "PYTHON_EXE="
set "PYTHON_ARGS="
if exist "%~dp0.tools\python-path.txt" (
    set /p PYTHON_EXE=<"%~dp0.tools\python-path.txt"
)
if not defined PYTHON_EXE goto launcher
if not exist "%PYTHON_EXE%" goto launcher
"%PYTHON_EXE%" -c "import sys; required=(3,10); sys.exit(sys.version_info < required)" >nul 2>nul
if not errorlevel 1 exit /b 0
:launcher
py -3 -c "import sys; required=(3,10); sys.exit(sys.version_info < required)" >nul 2>nul
if not errorlevel 1 (
    set "PYTHON_EXE=py"
    set "PYTHON_ARGS=-3"
    exit /b 0
)
for /f "delims=" %%P in ('where python.exe 2^>nul') do (
    if /I not "%%~dpP"=="%LOCALAPPDATA%\Microsoft\WindowsApps\" (
        "%%P" -c "import sys; required=(3,10); sys.exit(sys.version_info < required)" >nul 2>nul
        if not errorlevel 1 (
            set "PYTHON_EXE=%%P"
            exit /b 0
        )
    )
)
echo Python 3.10+ was not found. Install Python from https://www.python.org/downloads/
echo Then reopen PowerShell and run this command again.
exit /b 2
