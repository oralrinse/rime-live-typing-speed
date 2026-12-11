# Rime Live Typing Speed

**在 Windows 任务栏实时查看小狼毫打字速度。** 日常打字就会更新读数。按 Shift 切换小狼毫的中英文模式，托盘会随之切换测速口径。

| 小狼毫模式 | 托盘实时读数 | 统计来源 |
| --- | --- | --- |
| 中文 | 字/分 | 实际上屏的汉字 |
| 英文 | CPM（字符/分钟） | 切到小狼毫英文模式后直接输入的英文字母 |

任务栏图标采用透明背景和白字。实时读数使用 **10 秒窗口**，停止输入超过 10 秒后显示 `—`。点开图标可以同时查看中文和英文的每日均速、峰速及历史趋势，英文历史用 **WPM** 显示。

## 下载与安装

需要 Windows x64 和小狼毫。已在小狼毫 **0.17.4** 上验证。下载 EXE 无需单独安装 Python。

1. 从 [最新 Release](https://github.com/oralrinse/rime-live-typing-speed/releases/latest) 下载并解压 `Rime-Live-Typing-Speed-win-x64.zip`，其中包含 EXE、Lua 脚本和毫秒时钟 DLL。
2. 按 [Windows 安装说明](Win-Weasel-1.1/README-speed.md) 安装 Lua 脚本和毫秒时钟 DLL，然后重新部署小狼毫。
3. 双击 EXE，在 Windows 通知区域查看读数。

## 统计与数据

- 中文速度至少需要两次上屏。英文直接输入时逐字母计数，英文候选上屏不参与英文测速。
- 每日活跃间隔默认 **4 秒**，可在统计页调整。每日峰速段至少持续 **1 秒**，中文至少两次含汉字的上屏，英文至少两个字母。英文 WPM 每 5 个字母折算 1 个标准词。
- 测速记录只保存时间、数量和输入模式，速度历史存在本地 SQLite 数据库。

## 来源与许可

基于 [hyuan42/Rime-words-counter](https://github.com/hyuan42/Rime-words-counter) 的 Windows 版，沿用原有字数统计、历史记录和设置。原版的跨平台说明见 [上游 README](https://github.com/hyuan42/Rime-words-counter#readme)。本仓库采用 [MIT 许可证](LICENSE)。
