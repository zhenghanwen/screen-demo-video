# 常见问题

[← 返回总览](../README.md)

---

**Q：要充钱吗？要积分吗？**

不要。唯一外部花费是 C 档用你自己的火山方舟额度。

**Q：能不能只给个主题让它自己写？**

不建议。它就是靠真实素材写稿的，凭空编出来的台词和画面对不上。

**Q：改一版会不会把上一版冲掉？**

不会。用 `-v2`、`-v3` 命名，旧版都在。

**Q：我只有一条录好的视频，能用吗？**

能。有人声走 A 档（转写加字幕）；没人声走 B 档（AI 配音）。

**Q：跟剪映 / Pireel 比怎么样？**

剪映要手动剪，网页工具按积分收费；这个 skill 在你本地用 ffmpeg 跑，不按次扣钱。代价是没有可视化时间线。

**Q：装了之后怎么更新？**

```bash
cd screen-demo-video
git pull
python install_windows.py --force   # Windows
# 或 ./install.sh --force           # macOS/Linux
```

**Q：为什么我的 Python 有 3.13 和 3.14 两个？**

Agent（如 WorkBuddy）自带一个，你自己又装了一个。skill 会自动选装了 edge-tts 的那个，详见 [安装](install.md#关于多个-python重要)。

**Q：删语气词必须装 faster-whisper 吗？**

不必。不装也能用 `--srt` 或 `--cut`，只是没那么自动。详见 [能做什么](features.md#删语气词)。

**Q：字幕样式能改吗？**

默认白字 + 2px 黑描边、无底带。要改在 `scripts/mux_subtitle.py` 的样式参数里调。
