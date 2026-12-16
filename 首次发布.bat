@echo off
chcp 65001 >nul
cd /d "%~dp0"
title 首次发布到 GitHub
echo ================================================================
echo   期末救急 - 首次发布到 GitHub
echo ================================================================
echo.
echo 前置条件（先去做完再回来按回车）：
echo.
echo   1. 打开 https://github.com/signup 注册账号（有账号就跳过）
echo   2. 打开 https://github.com/new 建一个空仓库
echo        仓库名建议填：kaoshi
echo        类型选 Public（免费版 Pages 必须公开）
echo        下面三个选项【都不要勾】（Add README / .gitignore / license）
echo   3. 建好后回到这里
echo.
pause
echo.
echo ----------------------------------------------------------------
set /p GHUSER=请输入你的 GitHub 用户名（英文/数字）：
if "%GHUSER%"=="" goto nouser
set /p GHREPO=仓库名（直接回车 = kaoshi）：
if "%GHREPO%"=="" set GHREPO=kaoshi
echo ----------------------------------------------------------------
echo.
echo 将推送到： https://github.com/%GHUSER%/%GHREPO%
echo.
pause
echo.
echo [1/3] 清理旧的远程地址...
git remote remove origin 2>nul
echo [2/3] 关联新仓库...
git remote add origin https://github.com/%GHUSER%/%GHREPO%.git
if errorlevel 1 goto err
echo [3/3] 推送（可能会弹浏览器让你登录 GitHub，登录一次就好）...
git push -u origin main
if errorlevel 1 goto err
echo.
echo ================================================================
echo   推送成功！
echo ================================================================
echo.
echo 最后一步（必须做，否则网站不显示）：
echo.
echo   打开 https://github.com/%GHUSER%/%GHREPO%/settings/pages
echo   Build and deployment - Source 选【GitHub Actions】
echo.
echo 大约 1 分钟后，你的网址是：
echo   电脑  https://%GHUSER%.github.io/%GHREPO%/
echo   手机  https://%GHUSER%.github.io/%GHREPO%/mobile.html
echo.
echo 以后更新只要双击 push.bat 就行。
echo ================================================================
pause
exit /b 0

:nouser
echo.
echo 用户名不能为空。
pause
exit /b 1

:err
echo.
echo [失败] 看上面的报错。
echo 常见原因：
echo   - 仓库名拼错，或还没在 GitHub 上建好这个仓库
echo   - 没登录 GitHub（浏览器弹窗里点授权即可）
echo   - 用户名写错
pause
exit /b 1