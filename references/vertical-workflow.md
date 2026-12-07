# 竖版流程（9:16，实时口播）

适用于抖音/视频号。核心：**边做边说，不等待 AI 跑完后补配音。**

## 依赖

- ffmpeg / ffprobe
- WorkBuddy 内置语音转写

不需要 TTS、edge-tts、API Key。

## 画布

尺寸：1080×1920。

安全区：

| 位置 | 预留 |
|---|---|
| 顶部 | 150px |
| 底部 | 400px |
| 右侧 | 120px |

字幕放画面 1/2 处，字号 48–60px。

## 五步

1. **AI 写「边做边说」稿**：每句 12–25 字，一句对应一个动作；执行空档明确写"不说话"。
2. **用户录屏 + 同时口播**：开麦克风，照稿做，说到哪做到哪；交付带人声的录屏。
3. **语音转写生成 SRT**：用 WorkBuddy 内置转写，自动带时间戳；校对专有名词（产品名、浏览器等）。
4. **转竖 + 烧字幕**：横屏素材用"缩小置中 + 背景模糊填充"，不要黑边；静止 + 淡入，不用 zoompan。
5. **拼片 + 3:4 封面 + 发布**：封面只做 3:4；简介前三行要抓人。

## ffmpeg 参考

```bash
ffmpeg -y -i 录屏.mp4 \
  -filter_complex "
  [0:v]scale=1080:-1[vfg];
  [0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=28[bg];
  [bg][vfg]overlay=(W-w)/2:(H-h)/2,
  subtitles=字幕.srt:force_style='FontName=Microsoft YaHei,FontSize=52,PrimaryColour=&H00FFFFFF,OutlineColour=&H90000000,BorderStyle=1,Outline=3,Shadow=0,Alignment=2,MarginV=420'[v]
  " -map "[v]" -map 0:a \
  -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a aac -ar 48000 -ac 2 竖版成片.mp4
```

原素材就是竖屏时，跳过转竖，只烧字幕。

## 为什么不用 AI 后期配音

AI 执行一个任务 10–30 秒。等它做完再配音：

```
操作 10 秒（静音） → 配音 4 秒 → 字幕 4 秒 → 下一个操作
```

观众在静音段划走。边做边说则全程有声音，节奏不断。
