# 安装

[← 返回总览](../README.md)

三种装法，**推荐第一种**：把仓库地址发给 Agent，它自己装。

---

## 方式一：让 Agent 自己装（推荐）

把你的 Agent（WorkBuddy / Claude Code / Codex / Cursor…）打开，整段复制下面这段话给它：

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

## 方式二：一键脚本

```bash
git clone https://github.com/zhenghanwen/screen-demo-video.git
cd screen-demo-video

# macOS / Linux / Git Bash
./install.sh

# Windows
python install_windows.py
```

默认装到 WorkBuddy 的 `~/.workbuddy/skills/screen-demo-video/`。用别的 Agent 时加 `--dest <目录>`：

```bash
python install_windows.py --dest ~/.claude/skills/screen-demo-video
```

目标已存在时默认拒绝覆盖，加 `--force` 才会先备份再覆盖。

---

## 方式三：手动复制

把整个仓库文件夹复制到下表对应目录（目录下要**直接能看到 `SKILL.md`**），然后重启 Agent。

| Agent | skill 目录 |
|---|---|
| WorkBuddy | `~/.workbuddy/skills/screen-demo-video/`（Windows：`C:\Users\<用户名>\.workbuddy\skills\...`） |
| Claude Code | `~/.claude/skills/screen-demo-video/` |
| Codex | 项目内 `skills/screen-demo-video/`，或你的 Codex skill 目录 |
| Cursor | 项目内 `.cursor/rules/`（或作为 `AGENTS.md` 引用） |
| 其他 | 放到该 Agent 约定的 skill / rules 目录 |

> 不认 skill 机制的 Agent 也能用：把 `SKILL.md` 内容并入项目根的 `AGENTS.md`，或直接让 Agent 读 `SKILL.md` 作为工作流说明书。

---

## 依赖安装

| 组件 | 哪些档要 | 怎么装 | 验证 |
|---|---|---|---|
| ffmpeg | A/B/C | [gyan.dev](https://www.gyan.dev/ffmpeg/builds/) 下载解压，`bin` 加进 PATH | `ffmpeg -version` |
| Python | B | [python.org](https://www.python.org/downloads/) 装，勾选 Add to PATH | `python --version` |
| edge-tts | B | 一般不用手动装，skill 会自动 `python -m pip install edge-tts` | `edge-tts --version` |
| arkcli + 凭证 | C | 按火山方舟 Agent Plan 指引 | `arkcli --version` |
| faster-whisper | 可选（删语气词全自动） | `python -m pip install faster-whisper -i https://pypi.tuna.tsinghua.edu.cn/simple` | `python -c "import faster_whisper"` |

**不想配 PATH 也行**：把 `ffmpeg.exe` 所在目录发给 AI 一次即可。

### 关于 faster-whisper（可选）

- 不装也能删语气词，用 `--srt`（Agent 转写字幕）或 `--cut`（手动时间）。
- 装了才能 `--auto` 全自动。
- 首次运行会下载模型（small 约 460MB），国内需设镜像：
  - PowerShell：`$env:HF_ENDPOINT="https://hf-mirror.com"`
  - macOS/Linux：`HF_ENDPOINT=https://hf-mirror.com python scripts/remove_fillers.py ...`
- 默认 `--device cpu`，没装 CUDA 也能跑。

---

## 关于多个 Python（重要）

一台机器上常有两个 Python：Agent 自带的（如 WorkBuddy 内置 3.13）和你自己装的（如 3.14）。**skill 会自动选"装了 edge-tts 的那个"**，并把绝对路径记进 `.screen-demo-video/config.md`，后续都用它。

手动装包时，**统一用 `python -m pip install xxx`**（不是裸 `pip install`）——保证装进和运行同一个解释器，避免"装到了 A、跑的是 B"。

验证是否错位：

```bash
python -c "import sys; print(sys.executable)"
python -m pip --version
```

两条路径前缀一致，就没问题。

---

## 装完检查

```bash
# 看依赖是否齐（--tier A/B/C 按你选的档）
python scripts/check_deps.py --tier B
```

全绿就可以开项目了：`/video-init`。
