# screen-demo-video

<p align="center">
  <strong>AI 剪视频流水线</strong><br>
  录屏丢进去，成片、字幕、封面、文案出来。
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="License"></a>
  <a href="CHANGELOG.md"><img src="https://img.shields.io/badge/version-v4.0.0-orange" alt="Version"></a>
  <img src="https://img.shields.io/badge/platform-WorkBuddy%20%7C%20Claude%20Code%20%7C%20Codex%20%7C%20Cursor-6e40c9" alt="Platform">
  <img src="https://img.shields.io/badge/lang-中文-red" alt="Language">
</p>

---

```
/video-init → 放文章 → /video-script → /video-shoot → /video-edit → 改
```

**输入一篇写好的文章，输出一条片子。** 像把小说改编成电影：先拆本子，再开一张拍摄清单（每段录什么、结果要停几秒），你照着拍，AI 照着剪。每一步等你确认才往下走。适用于 WorkBuddy、Claude Code、Codex、Cursor 等支持 skill 的 Agent。

---

## ⚡ 一键安装

**不用下载代码。** 把下面这段话整段复制给你的 Agent：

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

Agent 会自己克隆、放对位置、检查依赖。装完直接用 `/video-init`。

其他装法（脚本 / 手动 / 依赖表）见 **[安装](docs/install.md)**。

---

## 能做什么

从"随手录的素材"到"成片 + 字幕 + 封面 + 文案"，全流程：

| 能力 | 一句话 |
|---|---|
| 加字幕 / 转竖版 | 白字黑边无底带；横屏转 9:16 不留黑边 |
| 拼片 / 变速 / 音量归一 | 多场景拼接，音画同步变速，-16 LUFS 统一响度 |
| 删语气词（嗯/啊） | 零安装可用；装 faster-whisper 可全自动 |
| 封面 / 发布文案 | C 档 AI 生图；标题、简介、话题、AI 声明 |
| 拆本子 / 口播稿 / 素材清单 | 从文章拆出讲法，一次给出分镜与拍摄单 |
| 素材体检 | 自动判素材能不能剪，不合格给补录单 |
| AI 配音 | edge-tts 免费，或 arkcli 固定音色 |

完整能力、命令细节、边界（做不到什么）见 **[能做什么](docs/features.md)**。

---

## 三个案例

| 档 | 场景 | 一句话流程 |
|---|---|---|
| **A** | 手机随手录的竖屏，想发抖音 | 转竖 + 烧字幕 + 去静音 + 归一 |
| **B** | 录屏静音，不想自己配音 | edge-tts 自动配音，0 元无 Key |
| **C** | 要固定男声，和系列视频一致 | arkcli 固定音色 + Seedream 封面 |

完整步骤见 **[三个案例](docs/cases.md)**。

---

## 四个命令

| 命令 | 作用 |
|---|---|
| `/video-init` | 定档位、画幅，查环境、建目录（不读文章） |
| `/video-script` | 先拆本子，再出「口播稿＋分镜＋素材清单」 |
| `/video-shoot` | 收素材、体检、出补录单 |
| `/video-edit` | 配音、字幕、图文页、合成、封面 |

卡住随时 `/ask-help`。

原理、目录结构、流水线细节见 **[怎么工作](docs/workflow.md)**。

---

## 文档

| 想了解 | 看这里 |
|---|---|
| 怎么装、依赖、多 Python | [docs/install.md](docs/install.md) |
| 能做什么、删语气词、边界 | [docs/features.md](docs/features.md) |
| A/B/C 三个案例 | [docs/cases.md](docs/cases.md) |
| 命令原理、目录结构 | [docs/workflow.md](docs/workflow.md) |
| 常见问题 | [docs/faq.md](docs/faq.md) |
| 版本变更 | [CHANGELOG.md](CHANGELOG.md) |
| 贡献 | [CONTRIBUTING.md](CONTRIBUTING.md) |

---

## 视频教程

> 待更新：作者会发布「从 0 到 1 做一条产品演示视频」的实操视频，链接放在这里。

---

## 许可

[MIT](LICENSE)
