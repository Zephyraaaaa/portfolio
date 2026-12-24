# 鼠标集群视频

完成四联作品时，`collection.py`、`suite.py` 和 `Project.export()` 默认都生成一条视频。由 Codex 执行导出和核对，用户只需给主题和参考图。使用该项目最后一次导出的 `scene.json` 与 `assets/`，无需抖音链接、录屏或另一个项目的动画。保留可编辑的 AI 和 SVG。

## 默认交付

- `video/cursor-swarm.mp4` 为 30 秒横屏动画，1920 × 1080，30 fps，H.264 和 AAC。4 个带标签的光标和 32 个小光标从空白画板开始，按当前展板的对象位置放置主图、排字、编排角色与周边，结尾展示四张成稿。声音使用本地合成的配乐和操作拟音。
- `video/contact.jpg` 是从最终 MP4 解码的九帧预览。查看画面，核对四张展板的主图、文字、色彩、操作范围和末帧。比较 `video/report.json` 中的项目名、板名、图片数及视频规格与本次导出结果。每个导出片段应为 900 帧。文字、组数和底色从当前场景读取。
- `video/project/index.html` 和同目录脚本、音频是本地动画工程。浏览器打开后默认静音循环，点击画面有声重播，空格暂停或继续。若先用方向键或 Home 定位，首次播放会保留当前预览位置。交付时同时链接视频与分层稿，并说明模拟的编辑器动画与真实屏幕录制的区别。

只在用户要求透明图层时加 `--overlay`，另存带 Alpha 和操作音的 `cursor-overlay.mov`。仅制作静态稿或中间校样时加 `--no-video`。Python 接口对应 `p.export(dest, ai=True, overlay=True)` 和 `p.export(dest, video=False)`。`--skip-browser` 仅关闭静态 PNG 预览，视频仍需要浏览器。

## 已有四联展板与失败恢复

先确认成稿目录属于目标项目。已有分层源文件时补视频无需再次启动 Illustrator。缺少 `scene.json` 时从同项目构建脚本恢复场景，勿用其他成品代替。Illustrator 中手工改动不会自动写回场景，若校样与场景不符，先在项目中同步改动。旧项目缺少片名时指定 `--title`。

```powershell
$skill = Join-Path $HOME '.agents/skills/ip-exhibition-boards'
python -B "$skill/scripts/cursor_video.py" "./成品" --title "实际项目名"
```

已有视频保留，新的结果按 `video-02`、`video-03` 顺序另存。以命令输出的路径为准。若生成失败，保留静态作品，定位并解决错误后使用上面的单独命令重试。不要把过往版本当作本次导出。

本机用 Python、Pillow、NumPy、imageio-ffmpeg、Node.js、playwright-core 和已安装的 Chrome 或 Edge。渲染用独立的离线浏览器上下文。检查 `python -c "import PIL, numpy, imageio_ffmpeg"` 和 `node -v`。可用环境变量 `PLAYWRIGHT_CORE` 指向本机模块目录，或复用已安装的 douyin-reader 中的该模块。只有缺包时才需要配置依赖，优先用现有本地环境。临时帧随导出完成自动清理。
