@echo off
setlocal
cd /d "%~dp0"
set PYTHONPATH=
set PYTHONHOME=
set PYTHONUTF8=1
set "V=%LOCALAPPDATA%\NonaryIntegrator\0.29\venv"
if exist "%V%\Scripts\python.exe" goto deps
py -3.12 -c "import sys; assert sys.maxsize>2**32" >nul 2>&1
if errorlevel 1 goto python
py -3.12 -m venv "%V%"
if errorlevel 1 goto failed
goto deps
:python
python -c "import sys; assert sys.version_info[:2]==(3,12) and sys.maxsize>2**32" >nul 2>&1
if errorlevel 1 goto missing
python -m venv "%V%"
if errorlevel 1 goto failed
:deps
if exist "%V%\ready.txt" goto run
echo Installing Python packages for first use...
"%V%\Scripts\python.exe" -m pip install --disable-pip-version-check --only-binary=:all: -r requirements.txt
if errorlevel 1 goto failed
>"%V%\ready.txt" echo 0.29
:run
"%V%\Scripts\python.exe" patcher.py %*
if errorlevel 1 goto failed
exit /b 0
:missing
echo Install Python 3.12 x64 with tkinter and pip from python.org first.
:failed
pause
exit /b 1
