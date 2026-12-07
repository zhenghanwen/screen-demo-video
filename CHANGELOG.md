# Changelog

本项目的所有重要变更都会记录在这里。
格式参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，版本号遵循 [语义化版本](https://semver.org/lang/zh-CN/)。

## [Unreleased]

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
