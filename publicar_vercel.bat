@echo off
cd /d "%~dp0"
echo Este comando publica esta pasta diretamente na Vercel, sem GitHub.
npx vercel --prod
pause
