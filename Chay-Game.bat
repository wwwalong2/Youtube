@echo off
chcp 65001 >nul
title Tu Quoc Tranh Hung
cd /d "%~dp0"
where node >nul 2>nul
if errorlevel 1 (
  echo.
  echo  May chua co Node.js. Trang tai se mo ra, hay bam tai ban LTS,
  echo  cai dat xong roi mo lai file nay.
  echo.
  start https://nodejs.org/
  pause
  exit /b
)
if not exist node_modules\ws (
  echo  Lan dau chay, dang cai thu vien, cho khoang 1 phut...
  call npm install --omit=dev --no-fund --no-audit
  if errorlevel 1 (
    echo  Cai dat loi. Kiem tra mang roi thu lai.
    pause
    exit /b
  )
)
start "" cmd /c "timeout /t 3 >nul & start http://localhost:3000"
node server\server.js
pause
