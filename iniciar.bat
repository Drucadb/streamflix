@echo off
cd /d "%~dp0"
where python >nul 2>nul
if %errorlevel%==0 (
  python servidor.py
  goto :fim
)
where py >nul 2>nul
if %errorlevel%==0 (
  py servidor.py
  goto :fim
)
echo Python nao encontrado.
echo Instale em python.org (marque "Add Python to PATH") ou abra o arquivo index.html direto no Chrome.
:fim
pause
