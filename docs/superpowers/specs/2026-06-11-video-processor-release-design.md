# 视频处理工具发布打包设计

## 目标

把这个基于 Tkinter 的视频处理工具打包成 Windows 桌面应用，并发布到 GitHub。普通用户不需要安装 Python，就可以下载绿色版压缩包或安装向导直接使用。

## 发布产物

- 绿色版压缩包：`release/音视频分离工具-vX.Y.Z-portable.zip`
- 安装向导：`release/音视频分离工具-vX.Y.Z-setup.exe`
- 两个产物都基于同一份 PyInstaller one-folder 构建结果，保证行为一致。

## 推荐打包方案

使用 PyInstaller 的 one-folder 模式构建应用运行目录，再使用 Inno Setup 生成安装向导。

相比 PyInstaller one-file 单文件模式，one-folder 模式更容易排查问题、启动更快，也能清楚地展示随包携带的 FFmpeg 文件。绿色版直接压缩这个运行目录；安装版则用 Inno Setup 把同一份运行目录安装到用户电脑，并创建快捷方式。

## 运行时依赖策略

程序查找 FFmpeg 的顺序如下：

1. 优先使用打包目录中的 `ffmpeg/ffmpeg.exe` 和 `ffmpeg/ffprobe.exe`。
2. 如果没有随包携带的 FFmpeg，则回退到系统 `PATH` 中的 FFmpeg，方便开发者从源码运行。

源码运行时可以继续要求开发者自行安装 FFmpeg；正式 Release 包必须内置 FFmpeg，避免普通用户手动安装环境。

## 构建组件

- `build.py`：统一的发布构建脚本。
- `video_processor.spec`：PyInstaller 配置文件，可以由脚本生成或维护。
- `installer/video_processor.iss`：Inno Setup 安装脚本，由构建脚本生成。
- `release/`：最终发布产物目录，应该被 git 忽略。
- `README.md`：面向 GitHub 的项目介绍、使用说明、开发说明、打包说明和常见问题。
- `.gitignore`：排除虚拟环境、构建输出、发布产物、缓存、日志和本地临时文件。

## 构建流程

1. 清理生成目录：`build/`、`dist/`、`installer/`、`release/`。
2. 检查 Python 依赖和 PyInstaller。
3. 在构建机器上定位 `ffmpeg.exe` 和 `ffprobe.exe`。
4. 使用 PyInstaller one-folder 模式构建应用。
5. 把 FFmpeg 二进制文件复制到打包后的应用目录。
6. 从应用目录生成绿色版 ZIP。
7. 如果安装了 Inno Setup，则生成安装向导 EXE。
8. 输出构建摘要，列出产物路径和被跳过的步骤。

## 错误处理

- 如果缺少 PyInstaller，构建脚本应提示如何安装依赖。
- 如果缺少 FFmpeg，构建脚本应停止生成正式发布产物，因为公开发布包必须自包含。
- 如果缺少 Inno Setup，绿色版 ZIP 仍然应该构建成功，同时提示如何安装 Inno Setup。
- 程序运行时如果既找不到内置 FFmpeg，也找不到系统 FFmpeg，应显示清晰错误信息。

## 测试方式

- 使用项目虚拟环境从源码启动应用。
- 构建绿色版压缩包。
- 从绿色版目录直接启动打包后的 EXE，确认 GUI 能打开。
- 确认程序可以通过内置 FFmpeg 调用 `ffmpeg -version` 和 `ffprobe`。
- 如果安装了 Inno Setup，则安装生成的 setup EXE，并从安装目录或快捷方式启动应用。

## GitHub README 范围

README 应作为 GitHub 项目首页，包含：

- 项目简介和主要功能。
- 绿色版 ZIP 和安装向导 EXE 的下载说明。
- 面向普通用户的基础使用步骤。
- 面向开发者的源码运行说明。
- 发布构建说明。
- FFmpeg 内置策略说明。
- 常见问题：Windows 安全提示、杀毒误报、FFmpeg 缺失、处理失败、大文件性能等。
- License 和贡献说明。

## 暂不处理的范围

- macOS 和 Linux 安装包。
- 代码签名证书。
- GitHub Actions 自动构建 Release。
- 自定义安装器美术资源或自动更新机制。
