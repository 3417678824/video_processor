#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Windows 发布构建脚本。

构建结果：
- release/video-processor-vX.Y.Z-portable.zip
- release/video-processor-vX.Y.Z-setup.exe（需要本机安装 Inno Setup）
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path


APP_NAME = "音视频分离工具"
APP_ARTIFACT_NAME = "video-processor"
APP_ID = "C0D34B8E-8D49-4BC3-BE64-7A57507C6E41"
DEFAULT_VERSION = "0.1.0"

PROJECT_ROOT = Path(__file__).resolve().parent
BUILD_DIR = PROJECT_ROOT / "build"
DIST_DIR = PROJECT_ROOT / "dist"
INSTALLER_DIR = PROJECT_ROOT / "installer"
RELEASE_DIR = PROJECT_ROOT / "release"


def run_command(command: list[str], cwd: Path = PROJECT_ROOT) -> subprocess.CompletedProcess:
    """运行命令并在失败时抛出异常。"""
    print(f"\n> {' '.join(command)}")
    return subprocess.run(command, cwd=str(cwd), check=True)


def remove_dir(path: Path) -> None:
    """删除生成目录。"""
    if path.exists():
        print(f"清理目录: {path}")
        shutil.rmtree(path)


def ensure_clean_dirs() -> None:
    """清理并创建发布目录。"""
    for path in (BUILD_DIR, DIST_DIR, INSTALLER_DIR, RELEASE_DIR):
        remove_dir(path)

    INSTALLER_DIR.mkdir(parents=True, exist_ok=True)
    RELEASE_DIR.mkdir(parents=True, exist_ok=True)


def check_pyinstaller() -> None:
    """确认 PyInstaller 可用。"""
    result = subprocess.run(
        [sys.executable, "-m", "PyInstaller", "--version"],
        capture_output=True,
        text=True,
    )

    if result.returncode != 0:
        raise RuntimeError(
            "未检测到 PyInstaller。\n"
            "请先运行：python -m pip install -r requirements-build.txt"
        )

    print(f"PyInstaller: {result.stdout.strip()}")


def find_executable(name: str) -> Path | None:
    """从 PATH 和常见 winget 目录中查找可执行文件。"""
    found = shutil.which(name)
    if found:
        return Path(found)

    user_profile = Path(os.environ.get("USERPROFILE", ""))
    winget_root = user_profile / "AppData" / "Local" / "Microsoft" / "WinGet" / "Packages"
    if winget_root.exists():
        matches = sorted(winget_root.glob(f"**/{name}"))
        if matches:
            return matches[0]

    return None


def locate_ffmpeg() -> tuple[Path, Path]:
    """定位构建机器上的 ffmpeg.exe 和 ffprobe.exe。"""
    ffmpeg_path = find_executable("ffmpeg.exe") or find_executable("ffmpeg")
    ffprobe_path = find_executable("ffprobe.exe") or find_executable("ffprobe")

    if not ffprobe_path and ffmpeg_path:
        sibling = ffmpeg_path.parent / "ffprobe.exe"
        if sibling.exists():
            ffprobe_path = sibling

    if not ffmpeg_path or not ffmpeg_path.exists():
        raise RuntimeError("未找到 ffmpeg.exe，请先安装 FFmpeg 并加入 PATH。")

    if not ffprobe_path or not ffprobe_path.exists():
        raise RuntimeError("未找到 ffprobe.exe，请确认 FFmpeg 安装完整。")

    print(f"FFmpeg: {ffmpeg_path}")
    print(f"FFprobe: {ffprobe_path}")
    return ffmpeg_path, ffprobe_path


def build_app() -> Path:
    """使用 PyInstaller 构建 one-folder 应用。"""
    command = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--windowed",
        "--onedir",
        "--name",
        APP_NAME,
        "--distpath",
        str(DIST_DIR),
        "--workpath",
        str(BUILD_DIR / "pyinstaller"),
        "--specpath",
        str(BUILD_DIR / "spec"),
        "--paths",
        str(PROJECT_ROOT),
        "--hidden-import",
        "ffmpeg",
        "--hidden-import",
        "aiofiles",
        "--hidden-import",
        "psutil",
        "--hidden-import",
        "tkinter",
        "--hidden-import",
        "tkinter.ttk",
        "--hidden-import",
        "tkinter.filedialog",
        "--hidden-import",
        "tkinter.messagebox",
        str(PROJECT_ROOT / "main.py"),
    ]

    run_command(command)

    app_dir = DIST_DIR / APP_NAME
    app_exe = app_dir / f"{APP_NAME}.exe"
    if not app_exe.exists():
        raise RuntimeError(f"PyInstaller 构建完成，但未找到主程序: {app_exe}")

    return app_dir


def copy_ffmpeg(app_dir: Path, ffmpeg_path: Path, ffprobe_path: Path) -> None:
    """把 FFmpeg 二进制文件复制到应用目录。"""
    ffmpeg_dir = app_dir / "ffmpeg"
    ffmpeg_dir.mkdir(parents=True, exist_ok=True)

    shutil.copy2(ffmpeg_path, ffmpeg_dir / "ffmpeg.exe")
    shutil.copy2(ffprobe_path, ffmpeg_dir / "ffprobe.exe")
    print(f"已内置 FFmpeg: {ffmpeg_dir}")


def write_usage_file(app_dir: Path) -> None:
    """写入绿色版使用说明。"""
    content = f"""# {APP_NAME}

使用方法：
1. 双击运行 {APP_NAME}.exe。
2. 选择包含视频文件的输入文件夹。
3. 选择输出文件夹。
4. 配置保存音频、保存视频、字幕处理、分辨率等选项。
5. 点击“开始处理”。

说明：
- 本版本已内置 FFmpeg，普通用户无需安装 Python 或 FFmpeg。
- 如果 Windows 弹出安全提示，请确认文件来自项目 GitHub Releases 后选择继续运行。
- 输出目录会按类型生成 audio、video、subtitles 等子目录。
"""

    (app_dir / "使用说明.txt").write_text(content, encoding="utf-8")


def create_portable_zip(app_dir: Path, version: str) -> Path:
    """创建绿色版 zip。"""
    zip_path = RELEASE_DIR / f"{APP_ARTIFACT_NAME}-v{version}-portable.zip"
    root_name = f"{APP_ARTIFACT_NAME}-v{version}"

    print(f"创建绿色版压缩包: {zip_path}")
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as archive:
        for file_path in app_dir.rglob("*"):
            if file_path.is_file():
                relative_path = file_path.relative_to(app_dir)
                archive.write(file_path, Path(root_name) / relative_path)

    return zip_path


def find_inno_setup() -> Path | None:
    """查找 Inno Setup 编译器。"""
    found = shutil.which("ISCC.exe") or shutil.which("iscc.exe")
    if found:
        return Path(found)

    candidates = [
        Path(r"C:\Program Files (x86)\Inno Setup 6\ISCC.exe"),
        Path(r"C:\Program Files\Inno Setup 6\ISCC.exe"),
        Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Inno Setup 6" / "ISCC.exe",
        Path(r"C:\Program Files (x86)\Inno Setup 5\ISCC.exe"),
        Path(r"C:\Program Files\Inno Setup 5\ISCC.exe"),
    ]

    for candidate in candidates:
        if candidate.exists():
            return candidate

    return None


def escape_inno_path(path: Path) -> str:
    """转换为 Inno Setup 可读路径。"""
    return str(path)


def get_inno_language_section(iscc_path: Path | None) -> str:
    """生成 Inno Setup 语言配置；缺少中文语言文件时使用默认语言。"""
    if not iscc_path:
        return ""

    chinese_language_file = iscc_path.parent / "Languages" / "ChineseSimplified.isl"
    if chinese_language_file.exists():
        return """
[Languages]
Name: "chinesesimp"; MessagesFile: "compiler:Languages\\ChineseSimplified.isl"
"""

    return ""


def write_inno_script(app_dir: Path, version: str, iscc_path: Path | None = None) -> Path:
    """生成 Inno Setup 脚本。"""
    script_path = INSTALLER_DIR / "video_processor.iss"
    output_base = f"{APP_ARTIFACT_NAME}-v{version}-setup"
    source_dir = escape_inno_path(app_dir)
    release_dir = escape_inno_path(RELEASE_DIR)
    language_section = get_inno_language_section(iscc_path)

    content = f"""#define MyAppName "{APP_NAME}"
#define MyAppVersion "{version}"
#define MyAppExeName "{APP_NAME}.exe"

[Setup]
AppId={{{{{APP_ID}}}}}
AppName={{#MyAppName}}
AppVersion={{#MyAppVersion}}
AppPublisher=Open Source Contributors
DefaultDirName={{localappdata}}\\Programs\\{{#MyAppName}}
DefaultGroupName={{#MyAppName}}
DisableProgramGroupPage=yes
OutputDir={release_dir}
OutputBaseFilename={output_base}
Compression=lzma
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
UninstallDisplayIcon={{app}}\\{{#MyAppExeName}}
{language_section}

[Tasks]
Name: "desktopicon"; Description: "创建桌面快捷方式"; GroupDescription: "附加任务："

[Files]
Source: "{source_dir}\\*"; DestDir: "{{app}}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{{group}}\\{{#MyAppName}}"; Filename: "{{app}}\\{{#MyAppExeName}}"
Name: "{{autodesktop}}\\{{#MyAppName}}"; Filename: "{{app}}\\{{#MyAppExeName}}"; Tasks: desktopicon

[Run]
Filename: "{{app}}\\{{#MyAppExeName}}"; Description: "运行 {{#MyAppName}}"; Flags: nowait postinstall skipifsilent
"""

    script_path.write_text(content, encoding="utf-8-sig")
    print(f"已生成 Inno Setup 脚本: {script_path}")
    return script_path


def build_installer(app_dir: Path, version: str) -> Path | None:
    """使用 Inno Setup 构建安装包；如果未安装则跳过。"""
    iscc_path = find_inno_setup()
    script_path = write_inno_script(app_dir, version, iscc_path)

    if not iscc_path:
        print("\n未检测到 Inno Setup，已跳过安装包 EXE 构建。")
        print("如需生成安装包，请安装 Inno Setup 6：https://jrsoftware.org/isinfo.php")
        print(f"安装后可运行：ISCC.exe {script_path}")
        return None

    print(f"Inno Setup: {iscc_path}")
    run_command([str(iscc_path), str(script_path)])

    installer_path = RELEASE_DIR / f"{APP_ARTIFACT_NAME}-v{version}-setup.exe"
    if not installer_path.exists():
        raise RuntimeError(f"Inno Setup 执行完成，但未找到安装包: {installer_path}")

    return installer_path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="构建 Windows 发布包")
    parser.add_argument(
        "--version",
        default=DEFAULT_VERSION,
        help=f"发布版本号，默认 {DEFAULT_VERSION}",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    version = args.version.strip().lstrip("v")

    print("=" * 60)
    print(f"{APP_NAME} Windows 发布构建")
    print("=" * 60)
    print(f"项目目录: {PROJECT_ROOT}")
    print(f"发布版本: v{version}")

    try:
        check_pyinstaller()
        ffmpeg_path, ffprobe_path = locate_ffmpeg()
        ensure_clean_dirs()

        app_dir = build_app()
        copy_ffmpeg(app_dir, ffmpeg_path, ffprobe_path)
        write_usage_file(app_dir)

        portable_zip = create_portable_zip(app_dir, version)
        installer_exe = build_installer(app_dir, version)

        print("\n" + "=" * 60)
        print("构建完成")
        print("=" * 60)
        print(f"绿色版: {portable_zip}")
        if installer_exe:
            print(f"安装包: {installer_exe}")
        else:
            print("安装包: 已跳过（未安装 Inno Setup）")
        print(f"打包目录: {app_dir}")
        return 0
    except Exception as exc:
        print("\n构建失败：")
        print(exc)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
