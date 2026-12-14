---
name: screen-demo-video
description: 把一篇现成的公众号文章做成一条可发布的视频——像"拿一本小说改编成片子"。四步流水线：/video-init 初始化 → /video-script 出「口播稿＋分镜＋素材需求清单」→ /video-shoot 收素材并体检 → /video-edit 剪辑出片。核心是把"要录什么"在录之前就写死（每条写明必须出现的画面与停留时长），避免录完才发现结果只闪 1 秒。适用于 WorkBuddy、Claude Code、Codex、Cursor。
version: 4.0.0
agent_created: true
---

# 文章 → 视频

## 一句话定位

**输入一篇写好的文章（底稿），输出一条能发布的视频。** 你不是从零创作，你是把已经成立的内容"改编"成片子——所以 AI 不该反复跟你讨论"讲什么"，而该干三件事：**拆本子、开素材清单、按清单剪。**

## 四步流水线（唯一主干）

| 步 | 你做什么 | AI 做什么 | 命令 | 完成判据 |
|---|---|---|---|---|
| 1 | 把文章放进 `01-素材/文档/` | 只做初始化：档位、画幅、依赖、建目录。**不读文章** | `/video-init` | 文章已在目录里、档位画幅齐、依赖 ok |
| 2 | 确认"讲哪几段、砍哪几段" | 读文章 → 出拆本子 → **一次出：口播稿＋分镜表（含录制列）＋shotlist.json** | `/video-script` | 三份齐、你确认 |
| 3 | **照分镜表录**，放进 `01-素材/录屏/` | **素材体检**：时长够不够、关键画面有没有出现、出现得晚不晚 | `/video-shoot` | 体检全绿，或按补录单补完 |
| 4 | 看成片提意见 | 配音、字幕、图文页、裁切、变速、合成、封面 | `/video-edit` | 成片出、REVIEW |

`/ask-help` 随时问"我该干嘛"。

**这一步为什么这样切**：第 2 步把"要录什么"写死，第 3 步才有得对照。素材需求不提前定，录出来的东西十有八九不能用——这是本 skill 上一版最大的问题。

## 命令怎么输入

四个命令**两种进入方式**：

**1. 斜杠补全（推荐）**——输入 `/video` 会补全 `/video-init`、`/video-script`、`/video-shoot`、`/video-edit`。
这四个是仓库 `commands/*.md` 定义、由 `install_windows.py` 装到 `~/.codebuddy/commands/` 的**用户级斜杠命令**。

> WorkBuddy 的 `/` 下拉只补全**注册过的命令**（内置 / 用户级 / 项目级）。写在 SKILL.md 里的 `/xxx` 只是文字约定，不会自动出现在下拉里——这就是"技能已装好但斜杠找不到命令"的原因。

**2. 自然语言**——`用 screen-demo-video 初始化`、`用 screen-demo-video 出剧本`。

**斜杠里补不出来怎么办**：说明命令没装到位，跑一次

```bash
python install_windows.py --sync
```

它会同时更新技能目录和 `~/.codebuddy/commands/`。装完重开任务，`/` 里就能看到。

---

## 三条硬规矩

1. **素材清单必须写在录制之前**，每条要有：必须出现的画面、最短停留时长、必须避免的内容。没清单不许开录。
2. **素材不合格就补录，不要硬剪**。结果只闪 1 秒的素材，靠定格能救一次，救不了整条片子。
3. **画面服从口播**，时长按配音定，不按秒表定。等待段快进、结果段定格。

## 命令路由

| 命令 | 用途 | 读哪份 |
|---|---|---|
| `/video-init` | 初始化：档位、画幅、依赖、目录 | `references/commands/video-init.md` |
| `/video-script` | 文章 → 口播稿＋分镜表（含录制要求） | `references/commands/video-script.md` |
| `/video-shoot` | 照分镜表收素材、体检、补录单 | `references/commands/video-shoot.md` |
| `/video-edit` | 配音、字幕、图文页、合成、封面 | `references/commands/video-edit.md` |
| `/ask-help` | 不知道下一步干嘛 | `references/commands/ask-help.md` |

**四个命令统一带 `video-` 前缀**，输入 `/video` 就能列全，不会和别的 skill 的 `/edit`、`/script` 撞车。
不带前缀的旧写法（`/script`、`/shoot`、`/edit`）仍作别名识别，但推荐带前缀。

旧命令 `/brainstorming-with-docs`、`/next`、`/make` 已合并：要"对齐讲什么"走 `/video-script` 的第一段；要"出口播稿"就是 `/video-script` 的产出；要"制作"拆成 `/video-shoot` + `/video-edit`。老项目照旧能用，新项目按四步走。

## 读取指引

| 要看什么 | 读哪份 |
|---|---|
| 四步详细流程与门禁 | `references/pipeline.md`（主干真相源） |
| **素材需求清单怎么写、怎么判合格** | `references/shotlist.md`（本 skill 的核心） |
| **剪辑规范与已知的坑** | `references/editing.md` |
| 目录结构 / 状态机 / 状态卡 | `references/layout.md` |
| 项目上下文模板 | `AGENTS.md` |
| 排查问题 | `references/pitfalls.md` |

## 脚本

| 脚本 | 用途 |
|---|---|
| `scripts/init_project.py` | 建目录、写 config/state/AGENTS |
| `scripts/check_deps.py` | 档位依赖检测与自动安装 |
| `scripts/check_footage.py` | **素材体检**：时长、分辨率、关键画面出现时刻、补录建议 |
| `scripts/tts_batch.py` | 批量配音 + 时长表 |
| `scripts/check_timing.py` | 配音超槽位报警 |
| `scripts/mux_subtitle.py` | 混音 + 烧字幕 |
| `scripts/concat_segments.py` | 片段归一化 + 拼接 |

## 硬规则

1. 动手前先 `/video-init`；后续每步以 `.screen-demo-video/config.md` 为准。
2. 第 2 步必须**同时**产出 `口播稿.md`、`分镜表.md`（含录制列）、`shotlist.json`，缺一不进第 3 步。**不再单独产素材清单**——分镜表就是拍摄单。
3. 素材进 `01-素材/{录屏,截图,文档}/`；AI 不动用户原文件。
4. 每条修改建议先写进 `01-素材/产出/修改记录.md`，再动手；改版另存 `-v2`。
5. 字幕：白字 + 纯黑描边（`&H00000000`，Outline≈1.2），**不要半透明描边**（浅底会糊成灰）。
6. 图文页**只做静止画面 + 0.2s 淡入**，禁止缓慢推近/缩放（逐帧取整会抖）。
7. 图文页不叠字幕；字幕只出现在实拍/录屏段。
8. 录屏必须裁掉桌面外框（侧栏、任务栏、浏览器工具栏、推广位）。
9. 等待段 2 倍速、结果段定格，**不砍台词**。
10. 调用 arkcli 用 `env -u ARK_API_KEY`。
11. Python 用 config.md 记录的那个，脚本用绝对路径调用。
12. 无法验证的内容标"待人工确认"。
13. **每一步必须落一个能打开的文件**；只在对话里说"好了"不算完成。产物清单见 `使用说明.md`「每一步的产物和下一步」。
