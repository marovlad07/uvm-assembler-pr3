@echo off
setlocal
cd /d "%~dp0"
set "PYTHONPATH=%~dp0src"
set "PYTHONUTF8=1"
call "%~dp0find_python.bat"
if errorlevel 1 exit /b 2
"%PYTHON_EXE%" %PYTHON_ARGS% -m uvm %*
exit /b %errorlevel%
