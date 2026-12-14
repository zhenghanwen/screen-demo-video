# Changelog

本项目的所有重要变更都会记录在这里。
格式参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，版本号遵循 [语义化版本](https://semver.org/lang/zh-CN/)。

## [Unreleased]

### Added
- `commands/video-{init,script,shoot,edit}.md`：四个**用户级斜杠命令**，由安装脚本装到
  `~/.codebuddy/commands/`。原因：WorkBuddy 的 `/` 下拉只补全注册过的命令，
  写在 SKILL.md 里的 `/video-*` 只是文字约定，不会出现在下拉里。
- `install_windows.py` 新增 `--commands-dest`，安装时一并部署斜杠命令。

### Changed
- 四个命令统一加 `video-` 前缀：`/video-init`、`/video-script`、`/video-shoot`、`/video-edit`。
  理由：`/script`、`/edit` 太通用，容易与其它 skill 撞名或找不到；统一前缀后输入 `/video` 即可列全。
  命令文档同步改名（`references/commands/video-*.md`），旧写法保留为别名。

## [4.0.0] - 2026-12-14

### Changed（破坏性）
- **流水线重排为四步**，对齐"文章 → 视频"的改编心智：`/video-init` → `/video-script` → `/video-shoot` → `/video-edit`。
- `/video-init` **不再读文章**：只问档位画幅、查环境、建目录，然后让用户把文章放进 `01-素材/文档/`。
- 旧命令合并/拆分：`/brainstorming-with-docs` 与 `/next` 并入 `/video-script`；`/make` 拆成 `/video-shoot` + `/video-edit`。旧命令文件保留并标注「已被替代」，老项目仍可用。

### Added
- `references/shotlist.md`：**素材清单（拍摄单）六项规范**与合格判定——录什么 / 必须出现 / 必须停留 / 必须避免 / 时长要求 / 存成什么。
- `references/pipeline.md`：四步流程与门禁的唯一主干，含"为什么第①步不读文章"。
- `references/editing.md`：剪辑规格与已踩的坑（禁止 zoompan、字幕纯黑描边、只烧录屏段、录屏必裁外框）。
- `scripts/check_footage.py`：素材体检，按镜号判定 `ok/warn/fail` 并输出补录建议。
- 命令文件 `script.md`、`shoot.md`、`edit.md`。

### Fixed
- 图文页用 zoompan 缓慢推近导致逐帧抖动（实测相邻帧差异近 3000 像素）→ 改静止 + 淡入。
- 字幕描边半透明（`&H90000000`）在浅底糊成灰 → 改纯黑 `&H00000000`、Outline≈1.2。
- 图文页叠加字幕后与页面大字重复 → 字幕只烧在录屏段。

### Why
上一版是"先写稿、素材缺了再说"，实测录回来的关键结果只闪 0.3 秒，只能靠定格硬撑。v4 把「要录什么、结果要停几秒」写死在录制之前，并用脚本把关。

## [3.3.0] - 2026-12-07

### Added
- 四个动作命令（`/video-init`、`/brainstorming-with-docs`、`/next`、`/make`）各加「完成判据」清单，可勾选、可检查。
- 五个命令文件头部加「触发方式：用户显式输入，模型不自动开始」。
- `SKILL.md` 新增「触发规则」节。

### Changed
- 硬规则全部改为正向表述（「动手前先跑 /video-init」「每个决定都请用户确认」等）。
- 说明为何不用 `disable-model-invocation` 字段（命令是 skill 内文本命令，非独立技能）。

## [3.2.0] - 2026-12-07

### Added
- `references/layout.md`：目录结构、六步状态机、五类状态卡、state.md 格式的唯一真相源。
- `references/commands/` 下五个命令文件：`video-init`、`brainstorming-with-docs`、`next`、`make`、`ask-help`。

### Changed
- `SKILL.md` 从 430 行压到 70 行，改为纯路由。
- `AGENTS.md` 从 242 行精简到 140 行，目录/状态机改为指向 `layout.md`。
- 删除 `references/interaction-protocol.md`（已合并进 `layout.md`）。

## [3.1.0] - 2026-12-07

### Changed
- 命令 `/grill-me-with-docs` 重命名为 `/brainstorming-with-docs`。
- 相关措辞由「拷问/grill」改为「头脑风暴/brainstorm」。

## [3.0.0] - 2026-12-07

### Added
- 命令流水线：`/video-init` → `/brainstorming-with-docs` → `/next` → `/make`。
- `01-素材/产出/` 收纳定稿、口播稿、修改记录。
- `assets/定稿模板.md`、`assets/修改记录模板.md`。

### Changed
- 目录哲学改为「`01-素材/` 是用户领地，其余是 AI 工作区」。
- 去掉「视频原稿」概念，用户给的一切都算素材。

## [2.5.0] - 2026-12-07

### Added
- `/video-init` 强制环境自检：按档位检测依赖，能自动装的（edge-tts）直接装，装不了的给目录要求。

## [2.4.0] - 2026-12-07

### Added
- `/ask-help` 引导卡：告诉用户当前位置、现在该做什么、下一步怎么走。

## [2.3.0] - 2026-12-07

### Added
- `AGENTS.md` 上下文文件。
- `scripts/init_project.py` 自动建目录。

### Changed
- `/init` 从四问改为两问（档位、画幅），素材与输出目录改为默认处理。

## [2.2.0] - 2026-12-07

### Added
- `/init` 初始化入口。
- 素材门槛（无素材不写稿）。
- REVIEW 版本迭代。

## [2.1.0] - 2026-12-07

### Added
- 三档依赖（A/B/C）、七步状态机、四类状态卡。

## [2.0.0] - 2026-12-04

### Added
- 首个可用版本：初始化、写稿、配音、字幕、拼片、封面、发布文案。
