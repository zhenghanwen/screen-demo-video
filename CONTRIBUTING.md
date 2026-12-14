# 贡献指南

感谢你想改进这个 skill。它是给真实用户用的，所以「可预测」比「聪明」更重要。

## 怎么提改动

1. Fork 本仓库，新建分支：`feat/xxx` 或 `fix/xxx`。
2. 改完先本地自测（见下）。
3. 提交 PR，说明改了什么、为什么。

## 本地自测

```bash
# 1. 语法检查
python -m py_compile scripts/*.py

# 2. 跑一次初始化，确认目录/配置正常
python scripts/init_project.py /tmp/_test --tier A --aspect vertical

# 3. 检查依赖检测
python scripts/check_deps.py --tier B --json
```

## 改文档的约定

- **单一真相源**：目录结构、状态机、状态卡只在 `references/layout.md` 定义，其他文件指向它，不要复制。
- **命令流程**：改某条命令，只改 `references/commands/<命令>.md`。
- **硬规则**：写在 `SKILL.md` 和 `AGENTS.md`，用正向表述（写「要做到的事」，不写「不要做 X」）。
- **完成判据**：每个动作命令都要有可勾选的「完成判据」。
- **不新增重复**：同一句话只在一处出现。

## 开发循环（改这个 skill 就按这个走）

**改源码 → commit → 同步安装目录。** 三件事，缺一不可。

```bash
# 1. 改源码（就在本仓库里改，不要直接改 ~/.workbuddy/skills/ 下的安装产物）
#    安装目录只是产物，改它不会进版本库，下次同步就丢

# 2. 自测 + 提交
python -m py_compile scripts/*.py
git add -A && git commit -m "feat: xxx"

# 3. 同步到 Agent 的 skill 目录（原地覆盖，清理已删文件，不留备份）
python install_windows.py --sync
```

### 为什么必须这样

| 做法 | 后果 |
|---|---|
| 只改 `~/.workbuddy/skills/...` | 不进版本库，换机器/重装就丢，且和仓库不一致 |
| 改了源码忘了同步 | 仓库是新的，Agent 跑的还是旧的 |
| 用 `--force` 反复同步 | 每同步一次多一个 `.bak.<时间戳>` 目录，很快堆满 |

`--sync` 的行为：原地覆盖源码里的文件 → 删掉目标中源码已不存在的文件 → 不动 `*.bak*`、`__pycache__`、素材目录。

> macOS / Linux：用 `install.sh` 安装；开发循环可用
> `rsync -a --delete --exclude .git --exclude '01-素材' --exclude '0[2-6]-*' ./ ~/.claude/skills/screen-demo-video/`。

### 同步后自检

```bash
grep -m1 "^version:" "$HOME/.workbuddy/skills/screen-demo-video/SKILL.md"
diff -q SKILL.md "$HOME/.workbuddy/skills/screen-demo-video/SKILL.md" && echo 一致
```

版本号一致、关键文件 diff 无输出，才算同步成功。改了 skill 的说明/流程后，重启 Agent 再试命令。

## 提交信息

用祈使句、说清范围，例如：

```
feat!: v4.0 流水线重排为四步（文章→视频）
feat: 给 /video-edit 加封面尺寸校验
fix: 修复 check_deps 在无 Python 时崩溃
docs: 更新 README 安装章节
```

破坏性改动加 `!`，并在 `CHANGELOG.md` 里写清「为什么改」——不只是列改动项。

## 不要提交

- 视频/音频/字幕产物（已在 `.gitignore`）
- 个人路径、API Key、凭证
- 本地运行生成的 `01-素材/` 等目录
