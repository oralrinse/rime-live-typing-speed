# Rime Live Typing Speed 安装说明

本分支基于 [hyuan42/Rime-words-counter](https://github.com/hyuan42/Rime-words-counter)，在 Windows 版加入随小狼毫中英文模式切换的托盘字速、每日速度统计和历史趋势。原项目采用 [MIT 许可证](../LICENSE)。

## 安装 Windows EXE

1. 安装 Windows x64 小狼毫。本项目在小狼毫 0.17.4 上验证。
2. 从 [最新 Release](https://github.com/oralrinse/rime-live-typing-speed/releases/latest) 下载 `Rime-Live-Typing-Speed.exe`、`words_counter.lua` 和 `typing_clock.dll`。EXE 已内置 Python 运行时。
3. 把 `words_counter.lua` 和 `typing_clock.dll` 复制到小狼毫用户目录的 `lua` 子目录，默认是 `%APPDATA%\Rime\lua`。
4. 在使用的输入方案的自定义补丁中加入下面的处理器。已有同一条补丁时无需重复添加。保存并重新部署小狼毫。

```yaml
patch:
  "engine/processors/@before 0": lua_processor@*words_counter
```

5. 双击 EXE。任务栏通知区域的图标会显示实时速度，点击可打开统计页。若 Windows 将图标折叠，可将它从隐藏图标区拖到时钟旁。

## 从源码运行

安装 Python 3.11 或更新版本。在 `Win-Weasel-1.1` 目录运行 `python -m pip install -r requirements.txt`，完成上述小狼毫配置后运行 `pythonw.exe words_counter.py`。如需自己生成 EXE，在同一目录安装 PyInstaller 6.x 后运行 `python -m PyInstaller build.spec`。

## 速度口径

- 英文模式只计通过小狼毫英文直通输入的英文字母。任务栏显示 CPM。历史页英文速度用 WPM，每 5 个字母折算为 1 个标准词。
- 中文模式按小狼毫实际提交的汉字数计算字/分。至少两次上屏才能测出速度。
- 托盘随输入法模式切换，取当前模式最近 10 秒的样本。空闲超过 10 秒后显示短横线。
- 每日统计的活跃间隔默认 4 秒，可在统计页修改。峰速段至少持续 1 秒，且中文至少两次含汉字的上屏，英文至少两个字母。
- 测速日志只保存时间、数量和模式。速度历史保存在 `%APPDATA%\RimeWordsCounter\typing_rates.sqlite3`。

## 自行构建毫秒时钟

在 64 位 MinGW-w64 的命令行中运行：

```sh
gcc -shared -O2 -Wall -o typing_clock.dll typing_clock.c
```

DLL 使用 Windows 的精确系统时钟，向小狼毫内置 Lua 返回 Unix 毫秒时间戳。未安装 DLL 时会回退到秒级计时。
