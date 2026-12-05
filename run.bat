
@echo off
cd /d "%~dp0"

echo === Installing dependencies ===
py -m pip install -r requirements.txt
if errorlevel 1 goto error

echo === Running tests ===
py -m unittest discover -s tests -v
if errorlevel 1 goto error

echo === Running assembler ===
py -m src.assembler examples/vector1.yaml program.bin --test
if errorlevel 1 goto error

echo === Running interpreter ===
py -m src.interpreter program.bin result.csv 200 208
if errorlevel 1 goto error

echo === SUCCESS ===
echo Results saved to result.csv
pause
exit /b 0

:error
echo === ERROR ===
pause
exit /b 1
