# screen-demo-video

<p align="center">
  <strong>把一段录屏，变成一条能发布的产品演示视频。</strong><br>
  不装剪映，不装 PR，不充平台积分。你给素材，AI 干活。
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="License"></a>
  <a href="CHANGELOG.md"><img src="https://img.shields.io/badge/version-v3.3.0-orange" alt="Version"></a>
  <img src="https://img.shields.io/badge/platform-WorkBuddy%20%7C%20Claude%20Code%20%7C%20Codex%20%7C%20Cursor-6e40c9" alt="Platform">
  <img src="https://img.shields.io/badge/lang-中文-red" alt="Language">
</p>

<p align="center">
  <a href="#-一键安装推荐">一键安装</a> ·
  <a href="#-它能做什么">能做什么</a> ·
  <a href="#-三个真实案例">案例</a> ·
  <a href="#-五条命令">五条命令</a> ·
  <a href="#-常见问题">FAQ</a>
</p>

---

## 这是什么

一个**通用 Agent skill**（工作流说明书），适用于 WorkBuddy、Claude Code、Codex、Cursor 等任何支持 skill / `AGENTS.md` 的 Agent。它不是软件，不需要编译。

它把"做一条产品演示视频"拆成一条命令流水线：

```
/video-init → 放素材 → /brainstorming-with-docs → /next → /make → 改
```

每一步都等你确认才往下走，不满意就说一句改——像写代码一样出版本、收反馈、再改。

**全程 0 积分、0 充值、0 平台账号。** 只用你自己的电脑，和（可选的）你自己的 API Key。

---

## ⚡ 一键安装（推荐）

**不用下载代码，不用手动复制。** 把你的 Agent（WorkBuddy / Claude Code / Codex / Cursor…）打开，把下面这段话整段复制给它：

```text
帮我安装这个 Agent skill：
https://github.com/zhenghanwen/screen-demo-video

请按这个顺序做：
1. 克隆仓库到你的 skill 目录（WorkBuddy 是 ~/.workbuddy/skills/，Claude Code 是 ~/.claude/skills/，其他 Agent 用它约定的 skill 目录），
   确保目录下能直接看到 SKILL.md。
2. 运行 python scripts/check_deps.py --tier B --ensure，检查依赖。
3. 如果有缺的依赖，告诉我装什么、把目录发给你。
4. 装好后告诉我，并提示我输入 /video-init 开始。
```

Agent 会自己克隆、放对位置、检查 ffmpeg/Python/edge-tts，缺什么再告诉你。**装完就能直接用 `/video-init`。**

> 原理：这本质是个"工作流说明书"，Agent 拿到仓库地址就能自己拉下来放到该放的地方。不需要你手动解压、找目录。

---

## 为什么做这个

大多数人做产品演示视频卡在三件事：

1. **不知道从哪下手**——录了屏，但不知道该怎么讲。
2. **剪不动**——剪映要学，PR 更重，网页工具按积分收费。
3. **AI 瞎编**——直接让 AI "写个脚本"，它编出一堆你产品里根本没有的功能。

这个 skill 针对这三点：
- 用 **`/brainstorming-with-docs`** 逼你和 AI 把"这条视频讲什么"聊清楚，再动手。
- 用 **ffmpeg 命令行** 完成剪辑、字幕、拼片，不打开任何剪辑软件。
- **只依据你给的真实素材写稿**，素材里没有的标 `【待补素材】`，绝不编。

---

## 它能做什么

一句话：**从"一条随手录的素材"到"能发布的成片 + 字幕 + 封面 + 文案"，全流程都能做。**

### 剪辑与后期

| 能做什么 | 怎么用 | 说明 |
|---|---|---|
| **加字幕** | 内置，`/make` 自动烧 | 白字 + 2px 黑描边，无底带；横竖版都支持 |
| **转竖版** | 内置 | 横屏素材 → 9:16，缩小置中 + 背景模糊填充，不留黑边 |
| **拼片** | `scripts/concat_segments.py` | 多个场景片段拼成整片，自动统一音频采样率 |
| **变速** | `scripts/post_process.py --speed 1.2` | 音画同步加速/放慢，0.1–10 倍都能处理 |
| **音量归一** | `scripts/post_process.py --normalize` | 统一到 -16 LUFS，告别忽大忽小 |
| **去首尾静音** | `scripts/post_process.py --trim-edges` | 剪掉开头结尾的空场 |
| **删语气词（嗯/啊/那个）** | `scripts/remove_fillers.py` | 零安装：用 Agent 转写的字幕删（`--srt`）或手动标时间（`--cut`）；装 `faster-whisper` 可全自动 |
| **封面** | C 档 Seedream 生图 | 竖版 3:4 / 横版 4:3，可指定画面文字 |
| **发布文案** | 内置 | 标题、简介、话题、AI 声明提醒 |

### 内容与配音

| 能做什么 | 怎么用 |
|---|---|
| **把"讲什么"聊清楚** | `/brainstorming-with-docs` 六层追问，产出定稿 |
| **写口播稿** | `/next`，一句一画面，标注时长 |
| **AI 配音** | B 档 edge-tts（免费）/ C 档 arkcli 固定男声 |
| **你自己录口播** | A 档，Agent 内置转写自动生成带时间戳的字幕 |
| **时长对齐** | `scripts/check_timing.py`，语音超槽位会报警 |

### 删语气词

**不需要额外安装**，两种零依赖方式：

```bash
# 方式一（推荐）：让 Agent 先把音频转成字幕，再删"整行都是语气词"的行
#   —— Agent 自带语音转写，转出 subs.srt 后：
python scripts/remove_fillers.py --input in.mp4 --output out.mp4 --srt subs.srt

# 方式二：你看着视频，手动指定要删的时间段
python scripts/remove_fillers.py --input in.mp4 --output out.mp4 --cut "1.2-1.8,5.0-5.4"
```

**可选增强**：装了 `faster-whisper` 就能全自动、词级定位（最准）：

```bash
# 安装（国内建议加清华镜像）
python -m pip install faster-whisper -i https://pypi.tuna.tsinghua.edu.cn/simple

# 首次运行会下载模型；国内建议用镜像
#   Windows PowerShell:  $env:HF_ENDPOINT="https://hf-mirror.com"
#   macOS/Linux:         HF_ENDPOINT=https://hf-mirror.com python scripts/remove_fillers.py ...
python scripts/remove_fillers.py --input in.mp4 --output out.mp4 --auto --model small

# 指定词表（默认偏保守，不含"那个/这个"这类可能当实词的）
python scripts/remove_fillers.py --input in.mp4 --output out.mp4 --auto --words "那个,就是说"
```

> 脚本默认 `--device cpu`，没装 CUDA 也能跑；首次下载 small 模型约 460MB，之后有缓存。

### 删语气词的三种"定位"方式

删语气词 = **定位**（哪一秒）+ **剪切**（脚本已会）。定位有三条路：

| 方式 | 要不要装 | 精度 | 说明 |
|---|---|---|---|
| `--srt` | **零安装** | 行级 | Agent 转写出字幕，脚本读字幕时间戳 |
| `--cut` | **零安装** | 取决于你 | 手动标时间段 |
| `--auto` | 装 `faster-whisper` | 词级，最准 | 可选增强，非必需 |

### 做不到的（如实说）

- **`--auto` 全自动模式需要 `faster-whisper`**；不装也能用 `--srt` / `--cut` 完成删语气词。
- **不做智能卡点、不自动配乐、不做复杂转场特效。** 它是"干净利落的产品演示"路线，不是花哨剪辑。
- **不生成画面内容**——画面来自你的录屏/截图，封面才用 AI 生图。

---

## 三个真实案例

### 案例 A：随手录了一条竖屏视频，想发抖音

> **场景**：你用手机录了一段自己讲产品的视频，但开头愣了 3 秒、中间有停顿、没有字幕。

```
/video-init → 档位 A，抖音竖版
```
把视频丢进 `01-素材/录屏/`，然后：

```
/brainstorming-with-docs → 聊清楚这条讲什么
/next → 出口播稿（A 档用于对齐你实际说了什么）
/make → 转竖、烧字幕、去首尾静音、音量归一
```

**产出**：1080×1920 竖版成片 + SRT 字幕 + 3:4 封面 + 抖音文案。

---

### 案例 B：录屏是静音的，不想自己配音

> **场景**：你录了一段产品操作录屏，但没开麦克风，想让 AI 配个音。

```
/video-init → 档位 B，公众号横版
```
把录屏丢进 `01-素材/录屏/`，然后：

```
/brainstorming-with-docs → 定稿
/next → 口播稿
/make → edge-tts 自动配音 + 字幕 + 拼片 + 封面
```

**产出**：1920×1080 横版成片（AI 配音）+ SRT + 封面 + 公众号文案。**全程 0 元，不需要任何 API Key。**

---

### 案例 C：要固定男声、和之前视频音色一致

> **场景**：你有一系列视频，想让新的一条听起来和之前一模一样。

```
/video-init → 档位 C，公众号横版
```
需要 arkcli + 火山方舟凭证。然后同样的流程，`/make` 时用固定音色 `zh_male_shaonianzixin_uranus_bigtts` 配音，Seedream 生封面。

**产出**：音色统一的横版成片 + Seedream 封面 + 发布文案。**用你自己的火山方舟额度。**

---

## 五条命令

| 命令 | 什么时候用 | 作用 |
|---|---|---|
| `/video-init` | 每个新项目第一件事 | 定档位、画幅，自动检查环境、建好目录 |
| `/brainstorming-with-docs` | 素材放好后 | 和你反复聊，对齐"这条视频到底讲什么"，产出定稿 |
| `/next` | 定稿确认后 | 基于定稿生成口播稿，等你确认 |
| `/make` | 口播稿确认后 | 配音、字幕、合成、拼片、封面 |
| `/ask-help` | 任何一步不知道干嘛 | 告诉你走到哪、现在该做什么、下一步怎么走 |

> 输 `/init` 也认，等同 `/video-init`。

---

## 目录哲学（一句话）

**`01-素材/` 是你的领地，其余目录是 AI 工作区。**

```
<项目文件夹>/
├── 01-素材/            ← 你的：录屏/截图/文档，加 产出/ 放定稿、口播稿、修改记录
├── 02-配音/            ← AI 的
├── 03-字幕/
├── 04-成片/
├── 05-封面/
├── 06-归档/
└── .screen-demo-video/ ← 项目约定 + 进度
```

**没有"视频原稿"这个概念**——你给的一切都算素材，AI 的中间产物不污染素材区。

---

## 它是怎么工作的

```
/video-init
   ↓ 选档位（A/B/C）+ 画幅（9:16 / 16:9），自动查环境、建目录
你放素材
   ↓ 把录屏、截图、文档丢进 01-素材/
/brainstorming-with-docs
   ↓ 六层追问：给谁看 → 只讲一件事 → 开头钩子 → 结尾 → 调性 → 不能说的
   ↓ 达成共识，写 01-素材/产出/定稿.md
/next
   ↓ 基于定稿写口播稿，一句一画面，写 01-素材/产出/口播稿.md
/make
   ↓ 配音 → 字幕 → 合成 → 拼片 → 封面，成片进 04-成片/
改
   ↓ 每条修改建议记进 01-素材/产出/修改记录.md，再改，改版不覆盖旧版
```

### 三档依赖

| 档 | 需要装 | 适合谁 | 花钱吗 |
|---|---|---|---|
| **A 只剪视频** | ffmpeg | 自己录口播，走竖版 | 0 元 |
| **B 剪视频+配音** | ffmpeg + edge-tts | 录屏静音，或不想自己讲 | 0 元 |
| **C 更好配音** | ffmpeg + arkcli + 火山方舟凭证 | 要固定男声、Seedream 封面 | 用自己额度 |

选完档位，skill 会**真的检查环境**：能自动装的（edge-tts）直接装；装不了的（ffmpeg/arkcli）给你安装地址、要目录，配齐才往下走。

---

## 快速开始

```text
/video-init
档位 A，发抖音竖版。
```

建好目录后：

```text
1. 把录屏放进 01-素材/录屏/
2. 输入 /brainstorming-with-docs
3. 按它的追问回答，直到定稿
4. /next 出口播稿，确认
5. /make 出成片
```

**不知道该干嘛时，永远可以输 `/ask-help`。**

---

## 手动安装（备选）

如果你不想让 Agent 自己装，或者 Agent 不认 skill 机制，可以手动来。

这是个通用 Agent skill，装法就是**把整个文件夹放到你的 Agent 读 skill 的目录**，然后重启 Agent。

### 方式一：一键脚本

```bash
# 先克隆仓库
git clone https://github.com/zhenghanwen/screen-demo-video.git
cd screen-demo-video

# macOS / Linux / Git Bash
./install.sh

# Windows
python install_windows.py
```

默认装到 WorkBuddy 的 `~/.workbuddy/skills/screen-demo-video/`。用别的 Agent 时，加 `--dest <目录>` 指向上表对应位置。

### 方式二：手动复制

1. 把整个仓库文件夹复制到下表对应目录（目录下要**直接能看到 `SKILL.md`**）。
2. 重启 Agent。

| Agent | skill 目录 |
|---|---|
| WorkBuddy | `~/.workbuddy/skills/screen-demo-video/`（Windows：`C:\Users\<用户名>\.workbuddy\skills\...`） |
| Claude Code | `~/.claude/skills/screen-demo-video/` |
| Codex | 项目内 `skills/screen-demo-video/`，或你的 Codex skill 目录 |
| Cursor | 项目内 `.cursor/rules/`（或作为 `AGENTS.md` 引用） |
| 其他 | 放到该 Agent 约定的 skill / rules 目录 |

> 不认 skill 机制的 Agent 也能用：把 `SKILL.md` 内容并入项目根的 `AGENTS.md`，或直接让 Agent 读 `SKILL.md` 作为工作流说明书。

### 依赖安装

| 组件 | 哪些档要 | 怎么装 | 验证 |
|---|---|---|---|
| ffmpeg | A/B/C | [gyan.dev](https://www.gyan.dev/ffmpeg/builds/) 下载解压，`bin` 加进 PATH | `ffmpeg -version` |
| Python | B | [python.org](https://www.python.org/downloads/) 装，勾选 Add to PATH | `python --version` |
| edge-tts | B | 一般不用手动装，skill 会自动 `python -m pip install edge-tts` | `edge-tts --version` |
| arkcli + 凭证 | C | 按火山方舟 Agent Plan 指引 | `arkcli --version` |
| **faster-whisper** | 可选（删语气词全自动） | `python -m pip install faster-whisper -i https://pypi.tuna.tsinghua.edu.cn/simple` | `python -c "import faster_whisper"` |

> **faster-whisper 是可选的**：不装也能用 `--srt` / `--cut` 删语气词。装了才能 `--auto` 全自动。
> 首次运行会下载模型（small 约 460MB），国内需设镜像：`$env:HF_ENDPOINT="https://hf-mirror.com"`（PowerShell）。

**不想配 PATH 也行**：把 `ffmpeg.exe` 所在目录发给 AI 一次即可。

### 关于多个 Python（重要）

一台机器上常有两个 Python：Agent 自带的（如 WorkBuddy 内置 3.13）和你自己装的（如 3.14）。**skill 会自动选"装了 edge-tts 的那个"**，并把绝对路径记进项目配置 `.screen-demo-video/config.md`，后续都用它。

如果你手动装包，**统一用 `python -m pip install xxx`**（而不是裸 `pip install`）——它保证装进和运行同一个解释器，避免"装到了 A、跑的是 B"。

验证是否错位：

```bash
python -c "import sys; print(sys.executable)"
python -m pip --version
```

两条路径前缀一致，就没问题。

---

## 视频教程

> 待更新：作者会发布「从 0 到 1 做一条产品演示视频」的实操视频，链接放在这里。

---

## 项目结构

```
screen-demo-video/
├── SKILL.md                    # 入口：路由到各命令
├── AGENTS.md                   # 项目上下文（初始化时复制到项目根）
├── 使用说明.md                  # 面向使用者的完整说明
├── references/
│   ├── layout.md               # 单一真相源：目录/状态机/状态卡
│   ├── commands/               # 五条命令的详细流程
│   ├── full-workflow.md        # 完整版路线（C 档）
│   ├── minimal-workflow.md     # 极简版路线（B 档）
│   ├── vertical-workflow.md    # 竖版路线（A 档）
│   ├── command-recipes.md      # 常用命令
│   ├── pitfalls.md             # 踩过的坑
│   └── lessons-from-skills.md  # 借鉴的外部经验
├── assets/                     # 模板：定稿/口播稿/修改记录/项目约定等
├── scripts/                    # init_project / check_deps / tts_batch / mux_subtitle / post_process ...
├── install.sh                  # 一键安装（macOS/Linux）
└── install_windows.py          # 一键安装（Windows）
```

---

## 常见问题

**Q：要充钱吗？要积分吗？**
不要。唯一外部花费是 C 档用你自己的火山方舟额度。

**Q：能不能只给个主题让它自己写？**
不建议。它就是靠真实素材写稿的，凭空编出来的台词和画面对不上。

**Q：改一版会不会把上一版冲掉？**
不会。用 `-v2`、`-v3` 命名，旧版都在。

**Q：我只有一条录好的视频，能用吗？**
能。有人声走 A 档（转写加字幕）；没人声走 B 档（AI 配音）。

**Q：跟剪映 / Pireel 比怎么样？**
剪映要手动剪，网页工具按积分收费；这个 skill 在你本地用 ffmpeg 跑，不按次扣钱。代价是没有可视化时间线。

---

## 贡献

见 [CONTRIBUTING.md](CONTRIBUTING.md)。欢迎提 issue、改流程、加路线。

## 许可

[MIT](LICENSE)
