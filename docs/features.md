# 能做什么

[← 返回总览](../README.md)

一句话：**从"一条随手录的素材"到"能发布的成片 + 字幕 + 封面 + 文案"，全流程都能做。**

---

## 剪辑与后期

| 能做什么 | 怎么用 | 说明 |
|---|---|---|
| **加字幕** | 内置，`/video-edit` 自动烧 | 白字 + 2px 黑描边，无底带；横竖版都支持 |
| **转竖版** | 内置 | 横屏素材 → 9:16，缩小置中 + 背景模糊填充，不留黑边 |
| **拼片** | `scripts/concat_segments.py` | 多个场景片段拼成整片，自动统一音频采样率 |
| **变速** | `scripts/post_process.py --speed 1.2` | 音画同步加速/放慢，0.1–10 倍都能处理 |
| **音量归一** | `scripts/post_process.py --normalize` | 统一到 -16 LUFS，告别忽大忽小 |
| **去首尾静音** | `scripts/post_process.py --trim-edges` | 剪掉开头结尾的空场 |
| **删语气词** | `scripts/remove_fillers.py` | 见下方专节 |
| **封面** | C 档 Seedream 生图 | 竖版 3:4 / 横版 4:3，可指定画面文字 |
| **发布文案** | 内置 | 标题、简介、话题、AI 声明提醒 |

## 内容与配音

| 能做什么 | 怎么用 |
|---|---|
| **把"讲什么"拆清楚** | `/video-script` 先出拆本子：讲哪几段、砍哪几段 |
| **写口播稿+开拍摄单** | 一次产出 口播稿／分镜表／素材清单，每段写明必须停留几秒 |
| **AI 配音** | B 档 edge-tts（免费）/ C 档 arkcli 固定男声 |
| **你自己录口播** | A 档，Agent 内置转写自动生成带时间戳的字幕 |
| **时长对齐** | `scripts/check_timing.py`，语音超槽位会报警 |

---

## 删语气词

删语气词 = **定位**（哪一秒）+ **剪切**（脚本已会）。定位有三条路：

| 方式 | 要不要装 | 精度 | 说明 |
|---|---|---|---|
| `--srt` | **零安装** | 行级 | Agent 转写出字幕，脚本读字幕时间戳 |
| `--cut` | **零安装** | 取决于你 | 手动标时间段 |
| `--auto` | 装 `faster-whisper` | 词级，最准 | 可选增强，非必需 |

### 零安装（推荐）

```bash
# 方式一：让 Agent 先把音频转成字幕，再删"整行都是语气词"的行
python scripts/remove_fillers.py --input in.mp4 --output out.mp4 --srt subs.srt

# 方式二：你看着视频，手动指定要删的时间段
python scripts/remove_fillers.py --input in.mp4 --output out.mp4 --cut "1.2-1.8,5.0-5.4"
```

### 全自动（装了 faster-whisper）

```bash
python -m pip install faster-whisper -i https://pypi.tuna.tsinghua.edu.cn/simple

# 国内首次下载模型需镜像（PowerShell）
$env:HF_ENDPOINT="https://hf-mirror.com"

python scripts/remove_fillers.py --input in.mp4 --output out.mp4 --auto --model small

# 指定词表（默认偏保守，不含"那个/这个"这类可能当实词的）
python scripts/remove_fillers.py --input in.mp4 --output out.mp4 --auto --words "那个,就是说"
```

> 脚本默认 `--device cpu`，没装 CUDA 也能跑。模型有缓存，下载一次即可。

---

## 做不到的（如实说）

- **不做智能卡点、不自动配乐、不做复杂转场特效。** 它是"干净利落的产品演示"路线，不是花哨剪辑。
- **不生成画面内容**——画面来自你的录屏/截图，封面才用 AI 生图。
- **删语气词的 `--auto` 需要 `faster-whisper`**；不装也能用 `--srt` / `--cut`。
