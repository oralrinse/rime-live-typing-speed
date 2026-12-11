# PyInstaller 打包配置 (Windows)
#
# 用法（在 Windows 上执行）：
#     pip install pyinstaller pystray pillow pywin32 portalocker watchdog
#     cd Win-Weasel-1.1\
#     pyinstaller build.spec
#
# 产物：
#     dist\Rime Live Typing Speed.exe   ← 单文件可执行，双击运行
#     build\               ← 中间产物，可删
#
# 注意：
# 1. 必须在 Windows 上执行，不能在 Mac/Linux 上交叉打包。
# 2. --windowed 模式下双击不弹黑色控制台；调试时可以临时改成 console=True。
# 3. 首次启动用户的配置文件会自动生成在
#    %APPDATA%\RimeWordsCounter\config.json
# 4. 此构建不包含代码签名。
# 5. exe 体积约 30-40 MB（带完整 Python + Tk + PIL + pystray + watchdog）。

# -*- mode: python ; coding: utf-8 -*-

a = Analysis(
    ["words_counter.py"],
    pathex=[],
    binaries=[],
    datas=[
        # 把 Lua 脚本一起带上，方便用户在 exe 同级目录看到它
        ("words_counter.lua", "."),
        ("../LICENSE", "."),
    ],
    hiddenimports=[
        "pystray._win32",
        "PIL._tkinter_finder",
        "watchdog.observers.read_directory_changes",
        "watchdog.observers.polling",
        "win32timezone",  # pywin32 内部依赖
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        "matplotlib", "numpy", "pandas", "scipy",  # 不需要
        "PyQt5", "PyQt6", "PySide2", "PySide6",
    ],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="Rime Live Typing Speed",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,        # 无控制台窗口
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon="icon.ico",
)
