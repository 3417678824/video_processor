# Video Processor Release Packaging Design

## Goal

Package the Tkinter-based video processor as a Windows desktop application that can be published on GitHub for users who do not have Python installed. Each GitHub Release should include both a portable ZIP and a setup installer EXE.

## Release Artifacts

- Portable package: `release/音视频分离工具-vX.Y.Z-portable.zip`
- Installer package: `release/音视频分离工具-vX.Y.Z-setup.exe`
- Both artifacts are built from the same PyInstaller one-folder output so behavior stays consistent.

## Recommended Packaging Approach

Use PyInstaller in one-folder mode for the application runtime and Inno Setup for the installer.

This is preferred over a PyInstaller one-file executable because one-folder builds are easier to debug, start faster, and make the bundled FFmpeg binaries explicit. The portable ZIP will contain the generated application folder. The installer will install that same folder and add shortcuts through Inno Setup.

## Runtime Dependency Strategy

The application should resolve FFmpeg in this order:

1. Bundled FFmpeg beside the packaged app, under `ffmpeg/ffmpeg.exe` and `ffmpeg/ffprobe.exe`.
2. System `PATH` fallback for developer/source runs.

The source workflow may still require FFmpeg on the developer machine. Release packages should include FFmpeg binaries so ordinary users do not need to install FFmpeg separately.

## Build Components

- `build.py`: unified release build script.
- `video_processor.spec`: generated or maintained PyInstaller configuration.
- `installer/video_processor.iss`: generated Inno Setup script.
- `release/`: final release output folder, ignored by git.
- `README.md`: GitHub-facing project introduction, usage guide, developer guide, packaging guide, and FAQ.
- `.gitignore`: excludes virtual environments, build output, release output, caches, logs, and local artifacts.

## Build Flow

1. Clean generated build folders: `build/`, `dist/`, `installer/`, and `release/`.
2. Verify Python dependencies and PyInstaller.
3. Locate FFmpeg and FFprobe on the build machine.
4. Build the app with PyInstaller one-folder mode.
5. Copy FFmpeg binaries into the packaged app folder.
6. Create the portable ZIP from the packaged app folder.
7. If Inno Setup is installed, generate the setup EXE.
8. Print a release summary with artifact paths and any skipped steps.

## Error Handling

- If PyInstaller is missing, the build script should explain how to install dependencies.
- If FFmpeg is missing, the script should stop before building release artifacts because the public package must be self-contained.
- If Inno Setup is missing, portable ZIP creation should still succeed, and the script should print installation instructions for Inno Setup.
- Runtime dependency checks should display clear messages when neither bundled nor system FFmpeg is available.

## Testing

- Run the application from source using the project virtual environment.
- Build the portable package.
- Launch the packaged EXE from the portable folder and confirm the GUI opens.
- Confirm `ffmpeg -version` and `ffprobe` calls work through the bundled binaries.
- If Inno Setup is available, install the generated setup EXE and launch from the installed shortcut.

## GitHub README Scope

The README should act as the GitHub landing page and include:

- Project overview and key features.
- Download instructions for both portable ZIP and setup EXE.
- Basic usage steps for non-technical users.
- Developer setup instructions.
- Release build instructions.
- FFmpeg bundling explanation.
- FAQ for Windows security warnings, missing FFmpeg, failed processing, and large file performance.
- License and contribution notes.

## Out of Scope

- macOS and Linux packages.
- Code signing certificates.
- Automatic GitHub Actions release builds.
- Custom installer artwork or advanced update mechanisms.
