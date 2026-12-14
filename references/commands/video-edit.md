# /video-edit —— 剪辑出片

> 触发：素材体检全绿后输入 `/video-edit`。
> 顺序固定：配音 → 时间轴 → 画面 → 字幕 → 合成 → 封面 → 自检。

## 1. 配音

```bash
python <skill>/scripts/tts_batch.py --items 02-配音/items.json --out 02-配音 \
  --speaker <音色> --timeout 120s
```

- `items.json` 是 `[{"id":"S01","text":"台词"}]`，从口播稿抽，**不含括号里的动作提示**。
- Windows 下 arkcli 是 `.CMD`，脚本内若报 WinError 2，改用 Git Bash 循环：
  `env -u ARK_API_KEY arkcli +gen "..." --modality audio --saveer ...`
- 生成后看 `durations.json`，纯语音总长 = 各段之和。

## 2. 时间轴

```
段起点 = 片头 0.5s + 前序语音累计 + 0.35s × 段序
成片总长 = 语音总长 + 0.35 × (段数−1) + 1.0
```

写入 `01-素材/产出/剪辑方案.md`：每段的语音起止、画面时长、取用点。

## 3. 画面

### 图文页
用代码渲染（PIL 或 HTML 截图），一页一句话。
**静止 + 0.2s 淡入**，禁止 zoompan（会抖）。

### 录屏
1. 裁掉外框（`editing.md` 第二节的坐标表）。
2. 等待段 2 倍速：`trim=0:X,setpts=(PTS-STARTPTS)/2`
3. 结果段定型：`tpad=stop_mode=clone:stop_duration=N`（N ≤ 6）
4. 统一 `scale=1920:1080,fps=30,format=yuv420p`

### 拼接
`concat` demuxer，所有片段编码参数一致（H.264 / CRF 18 / yuv420p / 30fps）。

## 4. 字幕

- 按标点切句，按字数比例分配时间（无强制对齐时）。
- **只烧在录屏段**；图文页不叠字幕。
- 样式：白字 + 纯黑描边 `&H00000000`、`Outline=1.2`、`MarginV=42`、无底带。

## 5. 合成

```bash
ffmpeg -i video-track.mp4 -i voice.wav \
  -vf "subtitles=字幕.srt:force_style='FontName=Microsoft YaHei,FontSize=14,\
PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=1.2,\
Shadow=0,Alignment=2,MarginV=42'" \
  -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest 成片-v1.mp4
```

## 6. 封面

按画幅生成 `05-封面/封面.png`：标题 ≤12 字、无小字、留 15% 边距。

## 7. 自检（必做）

- [ ] 时长与时间轴一致（误差 <0.2s）
- [ ] 抽 5 帧：图文页不抖、录屏无外框、字幕不出安全区
- [ ] 音量均值 −20dB±2、峰值 −3～−5dB
- [ ] 字幕后段不早于语音
- [ ] 片尾无黑帧断音

## 8. 本步产物（缺一即未完成）

| 产物 | 位置 | 说明 |
|---|---|---|
| 配音 | `02-配音/S01..Sxx.mp3` + `durations.json` | 每段语音与实测时长 |
| 字幕 | `03-字幕/成片-v1.srt` | 只含录屏段 |
| 成片 | `04-成片/成片-v1.mp4` | 1920×1080 或 1080×1920 |
| 封面 | `05-封面/封面.png` | 按画幅 |
| 剪辑方案 | `01-素材/产出/剪辑方案.md` | 每段语音起止、取用点 |

## 9. 输出 REVIEW

```
[REVIEW · STEP 4/4 · v1]
本版产出：04-成片/成片-v1.mp4、05-封面/封面.png
请检查：节奏 / 画面 / 字幕 / 音量
 A 通过，出发布文案
 B 提修改建议（我记入修改记录再改）
 C 补素材重做（画面相关走这条）
```

## 常见返工点

| 现象 | 原因 | 改法 |
|---|---|---|
| 画面抖 | 用了 zoompan 推近 | 改静止 + 淡入 |
| 字幕灰糊 | 描边半透明 | 改 `&H00000000` |
| 字幕压住正文 | 图文页也烧了字幕 | 只烧录屏段 |
| 关键画面一闪而过 | 素材停留不足 | 定格补时；超过 2 段就补录 |
| 画面比声音早结束 | 素材短于语音 | 慢放或延长停留，不砍台词 |
