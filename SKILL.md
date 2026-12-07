---
name: screen-demo-video
description: 制作产品演示短视频。把录屏/截图/文档做成可发布的演示视频。通用 Agent skill，适用于 WorkBuddy、Claude Code、Codex、Cursor 等支持 skill 的 Agent。一条命令流水线：/video-init 初始化 → 用户放素材到 01-素材/ → /brainstorming-with-docs 对齐定稿 → /next 出口播稿 → /make 制作。用户侧产出（定稿、口播稿、修改记录）都在 01-素材/产出/；写稿依据真实素材，不凭空编；每出一版进 REVIEW，修改记入修改记录再迭代。卡住用 /ask-help。
version: 3.3.0
agent_created: true
---

# 产品演示视频制作

## 定位

把「素材」变成一条可发布的产品演示视频。借鉴 Matt Pocock：**先对齐，再执行；像写代码一样出版本、收反馈、再改。**

## 目录哲学（一句话）

**`01-素材/` 是用户领地（含 `产出/` 放定稿类），其余目录是 AI 工作区。没有"视频原稿"概念。**
完整目录结构、状态机、状态卡、state.md 格式，**只在 `references/layout.md` 定义**，本文件不重复。

## 命令路由

| 命令 | 什么时候用 | 读哪份 |
|---|---|---|
| `/video-init` | 每个新项目第一件事 | `references/commands/video-init.md` |
| `/brainstorming-with-docs` | 素材放好后，对齐"这条视频讲什么" | `references/commands/brainstorming-with-docs.md` |
| `/next` | 定稿确认后，生成口播稿 | `references/commands/next.md` |
| `/make` | 口播稿确认后，开始制作 | `references/commands/make.md` |
| `/ask-help` | 任何一步不知道干嘛 | `references/commands/ask-help.md` |

**流水线**：`/video-init` → 放素材 → `/brainstorming-with-docs` → `/next` → `/make` → 修改迭代。

用户没输 `/video-init` 就要求做视频 → 先提醒："先输入 /video-init 做一次初始化，我再动手。" 输 `/init` 也认。

## 触发规则（谁开始、谁推进）

- 用户输入 `/video-init` 才开始；只泛泛说"做个视频"时，回一句"先输入 /video-init 做一次初始化"，然后等。
- 五个命令都由用户显式输入；模型一次只推进到下一个阻塞点，等用户确认再往下。
- 说明：这里的 `/video-init` 等是 skill 内部识别的文本命令，不是独立注册技能，因此不用 `disable-model-invocation` 字段（加了会导致 skill 不加载、命令失效），改用上面的"显式触发"规则达到同样效果。

## 硬规则（写成要做到的事）

1. 动手前先跑 `/video-init`；后续每步都以 `.screen-demo-video/config.md` 为准。
2. 选了档位先跑环境自检：能自动装的直接装好；装不了的给安装地址和目录要求，配齐再走。
3. 写稿前先确认 `01-素材/` 有真实素材；缺素材就输出 NEED INPUT，指明放进哪个子目录。
4. 定稿前逐轮对齐，每个决定都请用户确认。
5. 定稿经用户确认后再 `/next`，口播稿确认后再 `/make`。
6. 字幕用白字 + 2px 黑描边（纯描边）；片头片尾用静止画面 + 0.5s 淡入。
7. 语音超槽位时挪起点或缩句，让时长落进槽位。
8. 调用 arkcli 时用 `env -u ARK_API_KEY`。
9. 改版另存为 `-v2`；每条修改建议先写进 `01-素材/产出/修改记录.md` 再动手。
10. 抖音发布勾选"内容由 AI 生成"并保留 AI 标识；文案首行写正文，链接放末尾。
11. 竖版字幕放在安全区内：避开顶部 150px、底部 400px、右侧 120px。
12. 无法验证的项目标"待人工确认"。
13. **Python 统一用 config.md 记录的那个**（通常是系统 Python，如 3.14）；调用脚本用其绝对路径，装包用 `python -m pip`，避免双环境错位。

## 读取指引

| 要看什么 | 读哪份 |
|---|---|
| **目录结构 / 状态机 / 状态卡 / state.md** | `references/layout.md`（唯一真相源） |
| 项目上下文（启动、默认处理、何时要素材） | `AGENTS.md` |
| 各命令细节 | `references/commands/*.md` |
| 路线流程 | `references/full-workflow.md` / `minimal-workflow.md` / `vertical-workflow.md` |
| 排查问题 | `references/pitfalls.md` |
| 常用命令 | `references/command-recipes.md` |
| 借鉴外部 skill | `references/lessons-from-skills.md` |
| 模板（定稿/口播稿/修改记录/项目约定等） | `assets/*.md` |

## 脚本

| 脚本 | 用途 |
|---|---|
| `scripts/init_project.py` | 初始化项目目录、约定、状态、AGENTS.md |
| `scripts/check_deps.py` | 按档位检测依赖、自动装 edge-tts（`--tier --ensure --json`） |
| `scripts/tts_batch.py` | 批量 TTS + 时长表 |
| `scripts/check_timing.py` | 语音时长超槽位报警 |
| `scripts/mux_subtitle.py` | 混音 + 烧字幕 |
| `scripts/concat_segments.py` | 音频归一化 + 拼片 |
| `scripts/post_process.py` | 变速 / 音量归一 / 去首尾静音 |
| `scripts/remove_fillers.py` | 删语气词（`--auto` 词级时间戳 / `--srt` / `--cut`），音画同步 |
