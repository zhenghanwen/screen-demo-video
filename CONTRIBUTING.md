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

## 提交信息

用祈使句、说清范围，例如：

```
feat: 给 /make 加封面尺寸校验
fix: 修复 check_deps 在无 Python 时崩溃
docs: 更新 README 安装章节
```

## 不要提交

- 视频/音频/字幕产物（已在 `.gitignore`）
- 个人路径、API Key、凭证
- 本地运行生成的 `01-素材/` 等目录
