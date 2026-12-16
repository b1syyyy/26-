@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not exist _auto_push.pid (
  echo 没在运行。
  pause
  exit /b 0
)
set /p PID=<_auto_push.pid
echo 正在停止自动推送 PID=%PID% ...
taskkill /PID %PID% /F >nul 2>&1
if errorlevel 1 (
  echo 可能已经停了。
) else (
  echo 已停止。
)
del _auto_push.pid >nul 2>&1
pause