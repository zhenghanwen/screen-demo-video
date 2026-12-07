# AGENTS.md — 项目上下文

> 给 **Agent** 读的。用户看 `使用说明.md`。
> 本文件随 `/video-init` 复制到项目根目录，Agent 在该目录工作时先读它。
> **目录结构、状态机、状态卡、state.md 格式只在 skill 的 `references/layout.md` 定义**，本文件不重复。

---

## 0. 一句话原则

**`/video-init` 只问档位和画幅；用户的一切都在 `01-素材/`（含 `产出/`），其余目录是 AI 工作区。**

流水线：

```
/video-init → 放素材到 01-素材/ → /brainstorming-with-docs（对齐→定稿）
→ /next（口播稿→确认）→ /make（制作）→ 修改建议记入修改记录 → 迭代
```

---

## 1. 启动：`/video-init`

用户第一句话（"做个视频"、"/video-init"、"/init"）→ 先跑 `/video-init`，完成初始化后再写稿。详细步骤见 `references/commands/video-init.md`。

只问两件，一次一件：

```
[INIT 1/2 · 依赖档位]
 A 只剪视频：装 ffmpeg 即可
 B 剪视频+配音：ffmpeg + edge-tts
 C 更好配音：ffmpeg + arkcli + 火山方舟 Agent Plan 凭证
```

```
[INIT 2/2 · 平台画幅]
 抖音/视频号 → 9:16 竖版
 公众号/B站 → 16:9 横版
```

### 选完档位必须环境自检

```bash
python scripts/check_deps.py --tier <A/B/C> --ensure --json
```

- `ok` → 记路径，进画幅。
- `manual_required`（缺 ffmpeg/arkcli）→ **停**，输出环境不全卡，给安装命令 + 要目录。
- `auto_installable` 且 `--ensure` 失败 → 让用户装 Python 重试。

环境不全卡：

```
[环境不全 · 档位 <A/B/C>]
当前缺：<ffmpeg / arkcli …>
不装就没法做：<缺它导致什么>
你需要（任选其一）：
 1. 自己装：<下载地址/命令>，装好把目录发我：<如 D:\ffmpeg\bin>
 2. 换档位：<当前档做不了可选哪档>
装好/发我目录后回复「继续」，我重新检测再往下走。
```

要目录：ffmpeg/ffprobe 要 `bin` 目录；**edge-tts 没有独立目录**（在 Python Scripts 里），有 Python 就自动装，没 Python 才要 `python.exe` 路径；arkcli 要可执行文件目录或完整路径。能 `which` 命中的不问用户。

### Python 统一（重要）

一台机器可能有两个 Python（如 WorkBuddy 内置 + 用户自装）。**本项目统一用 config.md 里记录的那个 Python**，调用脚本时用它的绝对路径，避免"装到了 A、跑的是 B"。

- 装包一律用 `python -m pip install xxx`（用同一个解释器），不要裸 `pip install`。
- 探测逻辑在 `scripts/env_utils.py`，`check_deps.py` 会输出 `python_for_edge_tts`。

### 建目录

```bash
python scripts/init_project.py "<项目根目录>" --tier <A/B/C> --aspect <vertical/horizontal>
```

脚本按 `references/layout.md` 建目录、写 config.md 和 state.md、复制本文件。已有文件不覆盖。

然后输出：

```
[INIT DONE]
已记录：档位 A · 抖音 9:16 竖版。
环境已就绪：ffmpeg <版本/路径>；<edge-tts …>。
已建好项目目录：<绝对路径>。
请你把素材放进 01-素材/ 对应子目录。
放好回复「/brainstorming-with-docs」，我们先把这条视频讲什么对齐。
约定在 .screen-demo-video/config.md，上下文在 AGENTS.md。
```

---

## 2. 后续四步（细节见各命令文件）

| 命令 | 做什么 | 读哪份 |
|---|---|---|
| `/brainstorming-with-docs` | 逐轮追问对齐"讲什么"，写定稿 | `references/commands/brainstorming-with-docs.md` |
| `/next` | 基于定稿写口播稿 | `references/commands/next.md` |
| `/make` | 配音、字幕、合成、拼片、封面 | `references/commands/make.md` |
| `/ask-help` | 告诉用户现在该做什么 | `references/commands/ask-help.md` |

关键约束：

- 写稿前先确认 `01-素材/` 有真实素材；缺素材就 NEED INPUT，指明放进哪个子目录。
- 定稿前逐轮追问对齐，每个决定都请用户确认。
- 定稿确认后再 `/next`，口播稿确认后再 `/make`。
- 每条修改建议先记入 `01-素材/产出/修改记录.md`，再动手改。

---

## 3. 谁负责什么

| 阶段 | 用户提供 | Agent 负责 |
|---|---|---|
| 初始化 | 答档位、画幅；缺依赖时给目录 | 环境自检（能装就装）、建目录、写约定 |
| 放素材 | 把素材放进 `01-素材/` | 检查素材是否够用 |
| 对齐定稿 | 回答追问，确认定稿 | 逐轮 brainstorm，写定稿 |
| 口播稿 | 确认台词 | 基于定稿写口播稿 |
| 制作 | 确认成片 | 配音、字幕、合成、拼片、封面 |
| 修改 | 提建议 | 记入修改记录，改版不覆盖旧版 |

---

## 4. 状态卡

模板见 `references/layout.md`。常用：`[INIT n/2]`、`[INIT DONE]`、`[环境不全]`、`[NEED INPUT]`、`[STEP DONE]`、`[REVIEW · STEP n/6 · vN]`、`[ASK HELP]`、`[BLOCKED]`。

两个万能回复：**`继续`**（我给好了/同意）和 **`/ask-help`**（我不知道干嘛）。

---

## 5. 硬规则（写成要做到的事）

1. 动手前先跑 `/video-init`；后续每步以 config.md 为准。
2. 初始化只问档位和画幅；其余按默认处理。
3. 选了档位先跑环境自检；配齐再往下走。
4. 写稿前先确认 `01-素材/` 有真实素材；缺素材就输出 NEED INPUT，指明放进哪个子目录。
5. 定稿前逐轮对齐，每个决定都请用户确认。
6. 定稿经用户确认后再 `/next`，口播稿确认后再 `/make`。
7. 字幕用白字 + 2px 黑描边（纯描边）；片头片尾用静止画面 + 0.5s 淡入。
8. 语音超槽位时挪起点或缩句，让时长落进槽位。
9. 调用 arkcli 时用 `env -u ARK_API_KEY`。
10. 改版另存为 `-v2`；每条修改建议先写进修改记录再动手。
11. 抖音发布勾选"内容由 AI 生成"并保留 AI 标识；文案首行写正文，链接放末尾。
12. 竖版字幕放在安全区内：避开顶部 150px、底部 400px、右侧 120px。
13. 无法验证的项目标"待人工确认"。
