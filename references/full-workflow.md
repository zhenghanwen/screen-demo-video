# 完整版流程（火山方舟）

适用于单人深度定制：固定男声、Seedream 封面、与既有视频一致。

## 依赖

- ffmpeg / ffprobe
- arkcli（火山方舟 CLI）
- 微软雅黑字体（系统自带）

不需要 edge-tts、Pillow、Playwright。

**先自检**：

```bash
python scripts/check_deps.py --tier C --ensure --json
```

缺 ffmpeg/arkcli 会返回 `manual_required`：停下，给安装指引并要目录（arkcli 要可执行文件目录或完整路径），配齐再继续。

## 语音

音色：`zh_male_shaonianzixin_uranus_bigtts`

调用 arkcli 必须绕开 `ARK_API_KEY`：

```bash
env -u ARK_API_KEY arkcli +gen "台词" \
  --modality audio \
  --speaker zh_male_shaonianzixin_uranus_bigtts \
  --save-to "配音-男声/场景N" \
  --timeout 120s
```

用 `scripts/tts_batch.py` 批量生成，并输出 `durations.json`。

## 时间对齐

用 `scripts/check_timing.py` 比对实际语音时长与用户给的时间槽。

规则：

- 语音时长 > 槽位：往前挪起点或缩短台词，不要硬塞
- 夹英文的词（WorkBuddy、产品名）多留 1–2 秒
- 最后一句必须满足 `起点 + 时长 < 视频总长 - 0.3s`

## 混音烧字幕

白字 + 2px 黑描边，无底带：

```
FontName=Microsoft YaHei,FontSize=13,PrimaryColour=&H00FFFFFF,
OutlineColour=&H90000000,BorderStyle=1,Outline=2,Shadow=0,
Alignment=2,MarginV=38
```

用 `scripts/mux_subtitle.py`。音量目标：均值 -20dB，峰值 -3～-5dB。

## 拼片

场景片常是 24kHz 单声道，先归一化到 48kHz 立体声（不动视频），再 concat：

```bash
ffmpeg -i 场景.mp4 -c:v copy -c:a aac -ar 48000 -ac 2 归一化.mp4
ffmpeg -f concat -safe 0 -i list.txt -c copy 成片.mp4
```

用 `scripts/concat_segments.py` 自动完成。

## 封面

用 Seedream 生图，提示词里逐字写明要出现的中文：

```bash
env -u ARK_API_KEY arkcli +gen "封面提示词" \
  --modality image --model doubao-seedream-5.0-pro \
  --size 1080x1440 --save-to .
```

- 竖版 3:4：`1080x1440`
- 横版 4:3：`1440x1080`

生成后逐字核对文字；右下角「AI生成」标识不要裁掉。

## 交付

口播稿、拍摄脚本、SRT、配音时长表、场景成片、完整成片、封面、发布文案、AI 声明提醒。
