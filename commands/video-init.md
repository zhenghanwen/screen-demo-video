---
description: "把文章做成视频 · 第1步 初始化（档位/画幅/环境/目录）"
argument-hint: "[档位 A|B|C] [画幅 16:9|9:16]"
---

使用 `screen-demo-video` 技能，执行**第 1 步：初始化**。

先读该技能的 `references/commands/video-init.md`，严格按里面执行。

要点：
1. 问档位与画幅（参数里已给的不要重复问）：$ARGUMENTS
2. 跑 `scripts/check_deps.py --tier <A|B|C> --ensure --json`，缺依赖就停下给安装指引，配齐再走。
3. 跑 `scripts/init_project.py "<项目根目录>" --tier <X> --aspect <horizontal|vertical>` 建目录、写 `config.md`/`state.md`、复制 `AGENTS.md`。
4. 收口只说一句：**把文章放进 `01-素材/文档/`，放好回 `/video-script`**。

**这一步不读文章、不出拆本子方案**——那是第 2 步的事。

产物必须落盘：`.screen-demo-video/config.md`、`.screen-demo-video/state.md`、`AGENTS.md`、目录树。
