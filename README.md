# 音视频分离工具

一个 Windows 桌面端批量视频处理工具，用于从视频文件中提取音频、导出无声视频、提取字幕，并可按需调整输出分辨率。

这个项目面向两类用户：

- 普通用户：从 GitHub Releases 下载绿色版或安装包，双击即可使用，不需要安装 Python。
- 开发者：从源码运行、修改和重新打包发布。

## 主要功能

- 图形界面操作，支持文件夹批量扫描。
- 支持常见视频格式：MP4、AVI、MOV、MKV、WMV、FLV、WEBM、M4V、3GP、TS 等。
- 可单独保存音频、视频、字幕。
- 可移除内嵌字幕，并提供硬编码字幕处理选项。
- 支持原分辨率输出，也支持 4K、2K、1080p、720p、480p 等预设分辨率。
- 支持并行处理、视频信息缓存和处理日志。
- 发布包内置 FFmpeg，普通用户无需单独安装视频处理环境。

## 下载使用

请到 GitHub Releases 页面下载最新版本。每个版本建议提供两个文件：

- `video-processor-vX.Y.Z-portable.zip`：绿色版，解压后直接运行。
- `video-processor-vX.Y.Z-setup.exe`：安装版，按安装向导完成安装后运行。

绿色版使用方式：

1. 下载 `portable.zip`。
2. 解压到任意目录。
3. 双击 `音视频分离工具.exe`。

安装版使用方式：

1. 下载 `setup.exe`。
2. 双击安装包。
3. 按向导安装，可选择创建桌面快捷方式。
4. 从开始菜单、桌面快捷方式或安装目录启动程序。

## 基本操作

1. 点击“浏览”，选择包含视频文件的输入文件夹。
2. 点击“浏览”，选择输出文件夹。
3. 配置保存选项：音频、视频、字幕。
4. 如需改变视频尺寸，勾选“修改视频分辨率”并选择目标分辨率。
5. 设置并行数量。
6. 点击“开始处理”，等待进度完成。

处理完成后，输出目录通常会包含：

- `audio/`：提取出的音频文件。
- `video/`：处理后的视频文件。
- `subtitles/`：提取出的字幕文件。

## 从源码运行

开发环境建议：

- Windows 10/11
- Python 3.8 或更高版本
- FFmpeg

安装依赖：

```powershell
python -m pip install -r requirements.txt
```

安装 FFmpeg：

```powershell
winget install ffmpeg
```

验证 FFmpeg：

```powershell
ffmpeg -version
ffprobe -version
```

启动应用：

```powershell
python main.py
```

也可以使用项目中的启动脚本：

```powershell
.\start_app.ps1
```

## 构建发布包

构建依赖：

```powershell
python -m pip install -r requirements-build.txt
```

构建绿色版和安装包：

```powershell
python build.py --version 0.1.0
```

构建脚本会生成：

- `release/video-processor-v0.1.0-portable.zip`
- `release/video-processor-v0.1.0-setup.exe`

说明：

- 绿色版 ZIP 由 PyInstaller one-folder 构建结果生成。
- 安装包 EXE 使用 Inno Setup 生成。
- 如果本机未安装 Inno Setup，脚本会跳过安装包构建，但绿色版仍会生成。
- 构建机器必须能找到 `ffmpeg.exe` 和 `ffprobe.exe`，发布包会把它们复制到应用目录的 `ffmpeg/` 文件夹。

安装 Inno Setup：

```powershell
winget install JRSoftware.InnoSetup
```

## FFmpeg 策略

程序运行时会按以下顺序查找 FFmpeg：

1. 优先使用应用目录中的 `ffmpeg/ffmpeg.exe` 和 `ffmpeg/ffprobe.exe`。
2. 如果没有内置 FFmpeg，则使用系统 `PATH` 中的 FFmpeg。

因此，GitHub Release 中的绿色版和安装版可以直接给普通用户使用；从源码运行时，开发者需要自行安装 FFmpeg。

## 常见问题

### Windows 提示“已保护你的电脑”

这是未签名开源程序常见提示。确认文件来自项目 GitHub Releases 后，可以点击“更多信息”并继续运行。正式商用分发建议购买代码签名证书。

### 杀毒软件提示风险

PyInstaller 打包的程序偶尔会被误报。建议只从 GitHub Releases 下载，并保留源码和构建脚本方便用户自行验证或构建。

### 程序提示找不到 FFmpeg

如果使用 Release 包，请确认应用目录下存在 `ffmpeg/ffmpeg.exe` 和 `ffmpeg/ffprobe.exe`。如果从源码运行，请安装 FFmpeg 并加入系统 PATH。

### 处理速度较慢

视频处理耗时受文件大小、分辨率、磁盘速度和 CPU/GPU 性能影响。可以尝试降低并行数量、使用 SSD 输出目录，或关闭其他占用资源的程序。

### 输出文件在哪里

输出文件会写入你选择的输出文件夹，并按类型放入 `audio/`、`video/`、`subtitles/` 等子目录。

## 项目结构

```text
video_processor/
├── core/                  # 视频处理、文件管理、进程管理等核心逻辑
├── gui/                   # Tkinter 图形界面
├── utils/                 # 通用工具函数
├── docs/                  # 项目设计文档
├── main.py                # 程序入口
├── build.py               # Windows 发布构建脚本
├── requirements.txt       # 运行依赖
├── requirements-build.txt # 构建依赖
└── README.md
```

## 贡献

欢迎提交 Issue 和 Pull Request。建议在提交改动前至少运行：

```powershell
python -m py_compile main.py core\video_processor.py gui\main_window.py
```

## 许可证

本项目采用 MIT License。详见 [LICENSE](LICENSE)。
