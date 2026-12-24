# IP 四联展板与鼠标集群视频工作流

将角色设定、系列故事与文创应用编排成四张展板，保留可编辑矢量和文字，并用当前场景制作模拟多光标排版动画。

**[浏览作品页](https://zephyraaaaa.github.io/portfolio/工具与工作流/ip-exhibition-boards/) · [94 项样例素材索引](examples/cloud-cinema/export/index.html) · [下载演示视频](examples/cloud-cinema/export/video/cursor-swarm.mp4) · [Illustrator 四联源文件](examples/cloud-cinema/export/boards.ai)**

![云朵放映社四联展板](examples/cloud-cinema/export/overview.png)

## 能做什么

- 通过 JSON 资料、图片与自定义 Python 绘制函数组织角色、三视图、表情、换装、故事海报和文创产品。
- 导出四张 SVG、PNG、结构化场景与可检索的独立素材；在 Windows 与 Illustrator 环境中生成原生多画板 AI。
- 用本次展板中的对象制作鼠标集群排版动画，保留浏览器动画工程和渲染脚本。

动画中的鼠标协作为模拟编辑过程，不是多人协作软件或真实屏幕录制。渲染效果图仍为嵌入位图；角色、文字与可编辑矢量部件分别保留。

## 云朵放映社样例

柠团和莓卷扛着放映机上山，邀请山里的观众看一场关于自己的电影。四张展板分别介绍角色、十幕山野故事、纸品收藏与玩具概念。

| 内容 | 本仓库文件 |
| --- | --- |
| 四联总览与单板 | `examples/cloud-cinema/export/overview.png`、`board-01` 至 `board-04` 的 PNG / SVG |
| 94 份独立 SVG 与检索页 | `examples/cloud-cinema/export/index.html`、`catalog.json` 及分类目录 |
| 分层 Illustrator 源文件 | `examples/cloud-cinema/export/boards.ai` |
| 可检索场景与图像素材 | `examples/cloud-cinema/export/scene.json`、`assets/` |
| 30 秒演示与九帧预览 | `examples/cloud-cinema/export/video/cursor-swarm.mp4`、`contact.jpg` |
| 浏览器动画工程 | `examples/cloud-cinema/export/video/project/` |
| 样例参数与角色绘制 | `examples/cloud-cinema/brief.json`、`build.py`、`羊演员.py`、`场景.py`、`art/` |

视频为既有成片，报告记录 1920 × 1080、30 fps、900 帧、H.264 / AAC。仓库中的图像、动画和音轨均取自本机已有工程，本次发布没有重新生成音频。

## 查看与运行

查看现有成品无需安装 Python、Node.js 或 Illustrator。下载仓库后，用浏览器打开本目录的 `index.html` 或样例素材索引；视频可用播放器直接打开。请保留相关图片、SVG 和视频的目录结构。

修改与重建需要 Python 和 Pillow。静态预览需要本机 Chrome / Edge；原生 AI 导出需要 Windows 与 Illustrator。视频渲染另外使用 Node.js、playwright-core、NumPy 与 imageio-ffmpeg。本样例默认字体为微软雅黑、Arial Bold 和 Impact；其他系统需要准备字体并调整字体映射。

在本项目目录准备依赖：

```powershell
python -m pip install -r requirements.txt
npm install
```

先只重建静态稿，在新的输出目录检查内容：

```powershell
cd examples/cloud-cinema
python -B build.py brief.json rebuild-01 --no-video
```

不需要浏览器 PNG 时添加 `--skip-browser`。有 Illustrator 时可添加 `--ai`。已有输出目录不会被覆盖；再次构建请更换目录名称。样例构建脚本从本仓库的 `skill/scripts/` 导入工作流，不依赖原作者电脑中的安装路径。

完整的两套模板、绘制接口与视频参数见 [制作说明](skill/references/production.md)、[系列与文创说明](skill/references/collection.md) 和 [视频说明](skill/references/video.md)。这些文档保留原工作流的默认导出行为；静态构建请显式保留 `--no-video`。

## 源码结构

```text
skill/
  SKILL.md                 Codex 技能入口
  references/              两套模板、参数示例与交付说明
  scripts/boards.py        场景、矢量、素材目录与原生导出
  scripts/collection.py    双主角、系列故事与文创布局
  scripts/suite.py         标准四联布局
  scripts/swarm/           浏览器动画与渲染模板
examples/cloud-cinema/     参数、绘制代码、素材和完整成品
```

若作为 Codex 技能使用，将 `skill/` 的内容放入你的 `~/.agents/skills/ip-exhibition-boards/`，再按 `SKILL.md` 使用；仅浏览作品无需安装技能。

## 使用边界

本样例是原创概念设计与 RGB 屏幕展示稿。玩具、纸品和场景效果不代表实物已生产；送印前还需按实际尺寸检查分辨率、出血与色彩。字体文件未随仓库分发。

本次发布检查覆盖源码语法、样例静态重建、场景和资源链接、作品页浏览与现有视频元数据。没有重新执行原生 AI 导出、摄像头功能或音乐合成；已有 AI 文件按原样保留。
