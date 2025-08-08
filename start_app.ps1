# 音视频分离桌面应用启动脚本
Write-Host "启动音视频分离桌面应用..." -ForegroundColor Green
Write-Host ""

# 重新加载环境变量
$env:PATH = [System.Environment]::GetEnvironmentVariable("PATH","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("PATH","User")

# 检查Python
Write-Host "检查Python..." -ForegroundColor Cyan
python --version

# 检查ffmpeg
Write-Host "检查FFmpeg..." -ForegroundColor Cyan
ffmpeg -version

# 启动应用程序
Write-Host "正在启动应用程序..." -ForegroundColor Green
python main.py
