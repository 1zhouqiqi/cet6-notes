@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo.
echo   六级翻译笔记 · 勾选收录
echo   浏览器将自动打开 http://127.0.0.1:8765
echo   关闭本窗口即停止服务。
echo.
start "" "http://127.0.0.1:8765/"

where python >nul 2>nul
if %errorlevel%==0 (
    python app.py
    goto end
)

set "PY=C:\Users\ROG\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe"
if exist "%PY%" (
    "%PY%" app.py
    goto end
)

echo 未找到 Python，请先安装 Python 3 或修改本文件中的路径。
pause

:end
pause
