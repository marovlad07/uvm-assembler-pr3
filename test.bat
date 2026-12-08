@echo off
setlocal
cd /d "%~dp0"
set "PYTHONPATH=%~dp0src"
set "PYTHONUTF8=1"
if not exist ".tools\test-temp" mkdir ".tools\test-temp"
set "TEMP=%~dp0.tools\test-temp"
set "TMP=%TEMP%"
call "%~dp0find_python.bat"
if errorlevel 1 exit /b 2
"%PYTHON_EXE%" %PYTHON_ARGS% -m unittest discover -s tests -v
exit /b %errorlevel%
