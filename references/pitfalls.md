# 踩过的坑

| 坑 | 现象 | 解法 |
|---|---|---|
| TTS 专用 Key 被覆盖 | 报"专用 Key"错误 | 命令前加 `env -u ARK_API_KEY` |
| 台词比时间窗长 | 尾音被截、字幕糊 | 提前起点或缩短台词，不要硬塞 |
| 字幕被浅色背景吃掉 | 白字描边发虚 | 移动位置，不要加底带（用户明确不要） |
| 开场画面抖 | 慢推时一帧一顿 | 不用 zoompan，改静止 + 淡入 |
| 中文名配 11 位美国号码 | 数据不自洽 | 全英文姓名、美国地址、10 位号码 |
| "知识卡片"与实际产出不符 | 台词图和内容对不上 | 写稿前先确认真实产出是什么 |
| 台词说 Codex 但画面是 WorkBuddy | 音画不一致 | 台词必须跟实际画面一致 |
| 浏览器开着时截 HTML 图失败 | 命令成功但无文件 | 直接用 Seedream 生图，不要截图 |
| 手机 11 位号码填美式表单 | `Mobile(10 Digits)` 校验失败 | 美式表单用 10 位号码 |
| 收藏条目说成勾选 | 只能选目录 | 按真实交互写"点开一个目录" |
| 场景四说"四个尺寸" | 实际产出是完整拆解 | 按真实产出写"六类收入、收入占比、启动顺序" |
| ffmpeg PATH | PowerShell 找不到 ffmpeg | 把 `bin` 目录加进 PATH；或由 agent 调用绝对路径 |
| Python 3.9 安装包 | 3.9.25 无安装包 | 用 3.9.13；新人直接装最新版 |
| `av 19` 与 faster-whisper 不兼容 | `TypeError: open() got an unexpected keyword argument 'metadata_errors'` | 脚本已用 ffmpeg 自己解码成 numpy，绕开 av |
| faster-whisper 报 `cublas64_12.dll is not found` | `device="auto"` 误选 CUDA，但没装 CUDA | 加 `--device cpu`（脚本默认已是 cpu） |
| HuggingFace 下载模型 502 | 国内直连 hf 失败 | 设 `HF_ENDPOINT=https://hf-mirror.com` |
| 双 Python 环境错位 | `pip install` 装到 A，`python` 跑的是 B | 统一 `python -m pip install`；用 config.md 记录的 Python 绝对路径 |
