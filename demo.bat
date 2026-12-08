@echo off
setlocal
cd /d "%~dp0"
for %%E in (vector_mixed vector_negative vector_nonnegative) do (
    echo ==== %%E ====
    call run.bat assemble --input examples/%%E.json ^
        --output generated/%%E.bin
    if errorlevel 1 goto failed
    call run.bat interpret --input generated/%%E.bin ^
        --dump generated/%%E.csv --range 512:542
    if errorlevel 1 goto failed
    type generated\%%E.csv
    echo.
)
exit /b 0
:failed
echo Execution failed. See the error above.
exit /b 2
