@echo off
chcp 65001 >nul
cd /d "%~dp0"
title 手动推送 · 期末救急
echo ================================================================
echo   手动推送到 GitHub
echo ================================================================
echo.
echo [1/4] 与远端对齐...
git pull --rebase --autostash origin main
if errorlevel 1 (
  echo      拉取有问题，继续尝试。
)
echo [2/4] 重建手机版单文件...
python build_mobile.py
if errorlevel 1 goto :err
echo [3/4] 提交改动...
git add -A
git diff --cached --quiet
if errorlevel 1 (
  git commit -m "update %date% %time%"
) else (
  echo      没有新改动。
)
echo [4/4] 推送到 GitHub...
git push origin main
if errorlevel 1 goto :err
echo.
echo ================================================================
echo   推送成功！约 1 分钟后线上生效
echo   电脑  https://b1syyyy.github.io/26-/
echo   手机  https://b1syyyy.github.io/26-/mobile.html
echo ================================================================
pause
exit /b 0

:err
echo.
echo [失败] 把上面的报错发给助手。
pause
exit /b 1