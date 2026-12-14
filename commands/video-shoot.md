---
description: "把文章做成视频 · 第3步 素材体检（对照分镜表判 ok/warn/fail）"
argument-hint: "[录屏目录，默认 01-素材/录屏]"
---

使用 `screen-demo-video` 技能，执行**第 3 步：素材体检**。

先读 `references/commands/video-shoot.md` 与 `references/shotlist.md`，按里面执行。

要点：
1. 按 `01-素材/产出/分镜表.md` 的「存成」列核对文件是否齐全（目录：$ARGUMENTS）。
2. 跑体检：
   ```
   python <skill>/scripts/check_footage.py --dir "01-素材/录屏" --spec "01-素材/产出/shotlist.json" --aspect 16:9
   ```
3. 按判定处理：
   - 全 ok → 进 `/video-edit`
   - warn（关键画面停留 1–3s / 时长略短）→ 可定格救，记一条修改记录
   - fail（停留 <1s / 时长差 >20% / 分辨率低）→ **出补录单，不进下一步**
4. 有 fail 时把补录单写到 `01-素材/产出/补录单.md`，写清：多停几秒、要拍到哪个画面、文件名不变。

**素材不合格不要硬剪**；fail 段数 >2 必须补录。
