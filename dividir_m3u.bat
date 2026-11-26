@echo off
chcp 65001 >nul
cd /d "%~dp0"
if "%~1"=="" (
  echo.
  echo Nenhum arquivo foi arrastado. Cole abaixo o caminho da sua lista .m3u.
  set /p ARQUIVO=Caminho do arquivo: 
  python "%~dp0dividir_m3u.py" "%ARQUIVO%"
) else (
  python "%~dp0dividir_m3u.py" "%~1"
)
echo.
echo Se apareceram lista-001.m3u e lista-manifest.json, deu certo.
echo Remova a lista original grande antes de enviar ao Cloudflare.
pause
