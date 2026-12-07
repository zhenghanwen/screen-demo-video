# 极简版流程（无 API Key）

适用于多人复用：Python + ffmpeg + edge-tts。

## 依赖

- Python 3.9+（推荐 3.12/3.13；3.9.13 是最后一个带安装包的 3.9）
- ffmpeg / ffprobe
- `pip install edge-tts`

**先自检，能装就装**：

```bash
python scripts/check_deps.py --tier B --ensure --json
```

- `ok` → 直接开做。
- `auto_installable` → `--ensure` 已尝试装 edge-tts；失败则让用户装 Python。
- `manual_required`（缺 ffmpeg）→ 停下，给下载地址，要 `bin` 目录，配齐再继续。

不需要火山方舟账号、API Key、arkcli、Seedream、Pillow、Playwright。

**注意 Python 环境**：用户安装版 Python 与 WorkBuddy 内置 Python 是两个环境。若 `edge-tts` 装在系统 Python（如 `C:\Users\zheng\AppData\Local\Programs\Python\Python314`），跑 `add_voice.py` 这类需要 `import edge_tts` 的脚本时，必须用该 Python 的绝对路径；命令行 `edge-tts` 命令本身可直接使用。两个办法二选一：

1. 用系统 Python 跑脚本：`"C:\Users\zheng\AppData\Local\Programs\Python\Python314\python.exe" add_voice.py`
2. 也给 WorkBuddy 内置 Python 装一份：`python -m pip install edge-tts`

## 音色

| 音色 | 特点 |
|---|---|
| `zh-CN-YunxiNeural` | 男声，年轻自然，默认 |
| `zh-CN-YunjianNeural` | 男声，成熟沉稳 |
| `zh-CN-XiaoxiaoNeural` | 女声 |

## 核心引擎

优先复用已安装的 `video-voiceover-pipeline` skill：

- 语速 = 每分钟字数。`CPM_1X = 250`，`SPEECH_SPEED` 是唯一倍速旋钮
- 每句时长 = 字数 / CPM × 60
- 断句按完整意群，用 `▽` 指定硬边界
- 只改语速时不要清配音缓存
- 出片前跑 `check_cues.py` 和 `check_pace.py`

脚本：`build_video.py`、`add_voice.py`、`prosody.py`、`make_covers.py`。

## 命令

```bash
pip install edge-tts
python build_video.py
python add_voice.py
python <skill>/scripts/check_cues.py --group build_video.py
python <skill>/scripts/check_pace.py 视频成片/subs.ass
```

## 字幕与拼片

沿用 SKILL.md 的硬规则：白字黑边、无底带、不用 zoompan。拼片用 `scripts/concat_segments.py`。

## 安装地址

| 依赖 | 官方 | 百度教程 |
|---|---|---|
| Python | https://www.python.org/downloads/release/python-3913/ | https://cloud.baidu.com/article/2803256 |
| ffmpeg | https://www.gyan.dev/ffmpeg/builds/ | https://developer.baidu.com/article/details/3304684 |
| edge-tts | https://github.com/rany2/edge-tts | https://cloud.baidu.com/article/6322395 |

ffmpeg 教程纠错：PATH 里要加 `bin` 目录，不是安装根目录。
