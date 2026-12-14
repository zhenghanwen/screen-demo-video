# /video-init 初始化

> 每个项目只跑一次。对应 Matt 的 `setup-matt-pocock-skills`。
> 目录结构、状态机、状态卡见 `references/layout.md`（唯一真相源），本文件不重复。
> **触发方式：用户显式输入 `/video-init`（或 `/init`）。模型不自动开始。**

## 目标

把会影响后面所有步骤的约定固定下来：档位、画幅、环境。素材和输出目录不问，自动建好。

## 只问两件，一次问一件

### 1. 依赖档位

```
[INIT 1/2 · 依赖档位]
你要做哪一档？
 A 只剪视频：装 ffmpeg 即可（配音你自己录，走竖版）
 B 剪视频+配音：装 ffmpeg + edge-tts
 C 更好配音：装 ffmpeg + arkcli + 火山方舟 Agent Plan 凭证
回复 A / B / C。
```

### 1.5 环境自检（选完档位立刻做，不是提问，是动作）

```bash
python scripts/check_deps.py --tier <A/B/C> --ensure --json
```

`--ensure` 把能自动装的（edge-tts）直接装好，不问用户。按 JSON 的 `verdict` 处理：

| verdict | 含义 | 动作 |
|---|---|---|
| `ok` | 该档依赖齐全 | 记下各依赖路径，进画幅 |
| `auto_installable` | 只差可自动装的 | 已用 `--ensure` 装；仍失败则让用户装 Python |
| `manual_required` | 差必须手动装的（ffmpeg/arkcli） | **停止，输出环境不全卡** |

**能自动装的，不问用户，直接装。** 装不了的输出：

```
[环境不全 · 档位 <A/B/C>]
当前缺：<ffmpeg / ffprobe / arkcli …>
不装就没法做：<缺它会导致什么，如"不能烧字幕、不能拼片">
你需要（任选其一）：
 1. 自己装：<具体下载地址或命令>
    装好后把目录发我：<如 D:\ffmpeg\bin>
 2. 换档位：<若当前档做不了，可选哪一档>
装好/发我目录后回复「继续」，我会重新检测再往下走。
```

要目录规则：

- ffmpeg/ffprobe 要 `bin` 目录；arkcli 要可执行文件目录或完整路径；能 `shutil.which` 命中的直接用，定位不到才问。
- **edge-tts 没有独立目录**，在 Python 的 `Scripts` 里；有 Python 就自动 `pip install`，没 Python 才要 `python.exe` 路径。
- 环境配齐后才进入后续步骤。
- 用户说"不懂/装不了"→ 回 `/ask-help`，或建议换 A 档。

检测结果写进 `config.md` 的「依赖状态」，后续复用，不重复检测。

### 2. 平台画幅

```
[INIT 2/2 · 平台画幅]
发到哪里？
 抖音/视频号 → 9:16 竖版
 公众号/B站 → 16:9 横版
```

## 建目录（不再问用户）

1. 定项目根目录：当前工作目录；用户说"新建文件夹"时在指定位置新建。
2. 运行：
   ```bash
   python scripts/init_project.py "<项目根目录>" --tier <A/B/C> --aspect <vertical/horizontal>
   ```
   脚本按 `references/layout.md` 的目录结构建目录、写 config.md 和 state.md、复制 AGENTS.md。已有文件不覆盖，可重复运行。
3. 输出：

```
[INIT DONE]
已记录：档位 A · 抖音 9:16 竖版。
环境已就绪：ffmpeg <版本/路径>；<edge-tts …>。
已建好项目目录：<绝对路径>。
请你把文章放进 01-素材/文档/（md/txt/pdf 都行）。
放好回复「/video-script」，我来拆本子、写口播稿和分镜表。
约定在 .screen-demo-video/config.md，上下文在 AGENTS.md。
```

**初始化完成后，等用户把文章放进 `01-素材/文档/`，再进入 `/video-script`。这一步不读文章。** 档位/画幅要改，直接改 config.md，重发 STEP DONE。

## 本步产物（缺一即未完成）

| 产物 | 路径 | 内容 |
|---|---|---|
| 项目约定 | `.screen-demo-video/config.md` | 档位、画幅、依赖路径、当前版本 |
| 进度 | `.screen-demo-video/state.md` | 当前 1/4、等待用户放文章 |
| 上下文 | `<项目根>/AGENTS.md` | 从 skill 复制 |
| 目录 | `01-素材/{文档,录屏,截图,产出}`、`02-配音`…`05-封面` | 空目录即可 |

## 完成判据（全部满足才算 STEP 0 完成）

- [ ] 档位已确定（A/B/C 之一）
- [ ] `check_deps.py` 返回 `verdict == ok`（或用户已按环境不全卡补齐）
- [ ] 画幅已确定（9:16 或 16:9）
- [ ] 项目根目录已确定并建好
- [ ] `.screen-demo-video/config.md` 存在，含档位、画幅、依赖路径
- [ ] `.screen-demo-video/state.md` 存在
- [ ] 项目根 `AGENTS.md` 存在
- [ ] 已输出 STEP DONE 并告诉用户把文章放进 `01-素材/文档/`、下一步是 `/video-script`
