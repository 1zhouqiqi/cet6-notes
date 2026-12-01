@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo.
echo   正在推送到 GitHub ...
echo.
git push origin main
echo.
if %errorlevel%==0 (
  echo   [成功] 已推送。等 1 分钟 GitHub Pages 会自动更新。
) else (
  echo   [失败] 看上面的报错。如果是认证问题，会弹出登录窗口。
)
echo.
pause
