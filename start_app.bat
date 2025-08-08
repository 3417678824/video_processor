@echo off
echo 启动音视频分离桌面应用...
echo.

REM 设置环境变量
set PATH=%PATH%;%USERPROFILE%\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-7.1.1-full_build\bin

REM 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误: 未找到Python，请确保Python已安装并添加到PATH
    pause
    exit /b 1
)

REM 检查ffmpeg
ffmpeg -version >nul 2>&1
if errorlevel 1 (
    echo 警告: 未找到ffmpeg，尝试使用系统PATH...
    echo 如果仍然失败，请手动安装ffmpeg
)

REM 启动应用程序
echo 正在启动应用程序...
python main.py

pause 