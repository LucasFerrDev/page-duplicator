@echo off
setlocal
py -m pip install -r requirements-build.txt
if errorlevel 1 exit /b %errorlevel%
py -m PyInstaller --clean --noconfirm CloneSites.spec
if errorlevel 1 exit /b %errorlevel%
echo.
echo Executavel criado em dist\CloneSites.exe
