# 常用命令

## 检查依赖（按档位，能装就装）

```bash
# 人读：看缺什么、要哪个目录
python scripts/check_deps.py --tier B

# 机器读：Agent 用，判断 verdict
python scripts/check_deps.py --tier B --json

# 缺的自动装（edge-tts），装完再报
python scripts/check_deps.py --tier B --ensure --json
```

退出码：`0` 齐全；`2` 缺可自动装的；`3` 缺必须手动装的；`4` 参数错。

`verdict` 三种：`ok` / `auto_installable` / `manual_required`。`manual_required` 时按输出的 `install` 和 `ask_dir` 提示用户。

`edge_tts` 模块显示 MISSING 但 `edge-tts` CLI 为 OK 时，说明模块装在另一个 Python 里。跑需要 `import edge_tts` 的脚本时，用装有它的 Python 绝对路径，例如：

```bash
"C:/Users/zheng/AppData/Local/Programs/Python/Python314/python.exe" add_voice.py
```

## 批量 TTS（完整版）

`items.json`：

```json
[
  {"id": "S2-1", "text": "第二个场景，天天跟后台打交道的人最有感"},
  {"id": "S2-2", "text": "把数据贴给它，告诉它填哪些字段"}
]
```

```bash
python scripts/tts_batch.py --items items.json --out 配音-男声/场景二 --speaker zh_male_shaonianzixin_uranus_bigtts
```

## 时间对齐检查

`slots.json`：

```json
{
  "S2-1": [0, 3],
  "S2-2": [4, 8]
}
```

```bash
python scripts/check_timing.py --durations 配音-男声/场景二/durations.json --slots slots.json --video-duration 29.57
```

## 混音烧字幕

```bash
python scripts/mux_subtitle.py \
  --video 录制稿.mp4 \
  --audio-dir 配音-男声/场景二 \
  --ids S2-1,S2-2,S2-3 \
  --delays 0,4000,9000 \
  --srt 字幕.srt \
  --out 场景二-配音版.mp4
```

竖版加 `--font-size 52 --outline 3 --margin-v 420`。

## 拼片

```bash
python scripts/concat_segments.py \
  --segments "01-痛点.mp4,02-介绍.mp4,03-场景一.mp4" \
  --out 成片.mp4
```

## 音量检查

```bash
ffmpeg -i 成片.mp4 -af volumedetect -f null - 2>&1 | grep -E "mean_volume|max_volume"
```

目标：均值约 -20dB，峰值 -3～-5dB。

## 后期处理（变速 / 归一 / 去首尾静音）

```bash
# 1.2 倍速（音画同步）
python scripts/post_process.py --input in.mp4 --output out.mp4 --speed 1.2

# 音量归一（-16 LUFS）
python scripts/post_process.py --input in.mp4 --output out.mp4 --normalize

# 去首尾静音
python scripts/post_process.py --input in.mp4 --output out.mp4 --trim-edges

# 组合
python scripts/post_process.py --input in.mp4 --output out.mp4 --trim-edges --speed 1.15 --normalize
```

`--speed` 用 setpts + atempo，音画不会不同步。

## 删语气词

```bash
# 全自动（需 pip install faster-whisper）
python scripts/remove_fillers.py --input in.mp4 --output out.mp4 --auto

# 指定词表
python scripts/remove_fillers.py --input in.mp4 --output out.mp4 --auto --words "那个,就是说"

# 从 SRT 删纯语气词行
python scripts/remove_fillers.py --input in.mp4 --output out.mp4 --srt subs.srt

# 手动时间段
python scripts/remove_fillers.py --input in.mp4 --output out.mp4 --cut "1.2-1.8,5.0-5.4"
```

原理：求出要删的时间段并集 → 得到保留区间 → 每段 trim 视频+音频 → concat，音画一起切所以同步。
