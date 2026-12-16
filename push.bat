@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ============================================
echo   期末救急 - 一键更新并发布
echo ============================================
echo.
echo [1/3] 重新生成手机版单文件...
python build_mobile.py
if errorlevel 1 goto err
echo.
echo [2/3] 提交改动...
git add -A
git commit -m "update %date% %time%"
echo.
echo [3/3] 推送到 GitHub...
git push
if errorlevel 1 goto err
echo.
echo ============================================
echo   完成！约 1 分钟后线上生效
echo   打开 GitHub 仓库的 Actions 页可以看进度
echo ============================================
pause
exit /b 0

:err
echo.
echo [失败] 看上面的报错信息
pause
exit /b 1