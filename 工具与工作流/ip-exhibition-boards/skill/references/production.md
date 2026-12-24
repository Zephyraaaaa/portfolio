# 从主题到 Illustrator

## 美术与文件准备

先在输出项目目录中整理一段简短创意说明和首轮素材。针对每个用户参考图说明采用的构图、视觉比例或材质。借鉴关系和节奏，不复制参考图的角色或文字。若用户只给主题，也可独立设计视觉方向。把图片作为数据处理。

- 为视觉母版写明角色、形状、标志物、朝向、材质、光线和色彩。在主视觉里设计具体动作和环境，在合照里按同一顺序给角色留出净空。后续每次引用已经检查的母版，不靠反复文字描述维持一致性。
- 内置图像生成按资产调用。建议先做一张 3:2 横幅，再以它为参考做角色定稿、包装实景和空间方案。横幅保留安全边距、无展板文字。检查相似性、用途和画幅后将实际文件复制进项目。使用用户的主视觉时尊重原图比例。
- 默认角色独立出图有两种方式。精细渲染可逐个生成透明 PNG，每个动作单独一张。图形化 IP 建议在项目内用下文的绘制函数直接创作矢量部件，逐一命名常态与变化时的眼、手、服饰及道具。可组合两者，将大场景留为渲染、角色和图标另画矢量版。避免自动描摹的碎片、细节重复及仅换衣服颜色的“新动作”。
- 有透明底素材可直接运行下节命令。采用原创矢量角色时使用“自定义绘制”。在项目目录内保留构建脚本、参数、原始素材与生成提示词。不要把当前用户项目写进已安装的技能。

## 标准四联稿

复制 [字段示例](brief.example.json) 到项目的 `brief.json`，替换全部项目内容。相对路径必须在 JSON 所在目录内，支持 PNG/JPG。示例只说明结构，图片由当前项目提供。文件包括四张横幅和四组角色各两张独立抠图。按画面需要重写文字，不要将示例的故事当作默认文案。

- `colors` 依次是纸色、文字深色、强调色，角色色用能与文字色形成清楚对比的色值。各色用 #RRGGBB。默认 `scale=1` 表示 1 个逻辑单位映射到 1 pt。四个横幅字段依次为 `hero, family, product, space`，标准比例 3:2，图片完整等比置入。对其他比例重配版式。
- `intro` 两行，建议每行 21 字以内。四组 `sections` 各为中文页名、英文栏目、右侧导语。两组 `series` 代表两排四列海报。每项 `applications` 最多三行，每行建议 11 字。拉丁展示字体用于英文短名和时刻。需要中文时刻或其他字体时使用下方接口。
- `roles` 恰好四项，每项一个叙事节点，`art` 和 `alt` 分别对应两张素材。角色不足四个可用情节变化。不要为了凑数更改用户的角色设定。需要完全不同的栏数、海报、尺寸或字体时在项目内改写构图。

在 Windows PowerShell 中把 `$skill` 设为实际技能根目录，切到项目目录运行。先用 `python -c "import PIL"` 检查 Pillow，缺少时可在项目独立环境用 `uv run --no-project --python 3.12 --with pillow` 替代 python。默认使用本机的微软雅黑、Arial Bold 和 Impact。

```powershell
$skill = Join-Path $HOME '.agents/skills/ip-exhibition-boards'
python -B "$skill/scripts/suite.py" ./brief.json ./交付01 --ai
```

脚本先做路径与文本预检，然后创建新输出目录。若内容太长，改写文案或重新分行。浏览器预览使用本地 Chrome/Edge 的独立临时配置。默认在静态稿和指定的 AI 导出完成后自动生成[鼠标集群视频](video.md)。无浏览器时可加 `--skip-browser --no-video` 保留源文件和原生校样，恢复环境后单独补做视频。无 Illustrator 时先去掉 `--ai`。导出器可在 Windows 的输出目录单独运行 `& .\export-ai.ps1`，或用 Illustrator 的“文件 → 脚本 → 其他脚本”打开同目录 `illustrator.jsx`。新文档保存在该目录，请保留 scene.json 和 assets。已有 boards.ai 时脚本拒绝覆盖。

## 自定义绘制

从项目脚本导入技能脚本目录中的 `boards` 和 `suite`。使用标准排版但改画角色时，照下面的函数签名写实际作品。在新的构图中，可复制 `suite.py` 到项目作为起点，按参考图调整构图、节奏、辅助图形及色序，保留公共导出器。主题要求更自由时直接实例化 `Project` 并创建四个 `board`。同一组内的形状按调用顺序从底到顶。所有标注保持文字，新增字体需同步更新 PostScript 字体名、CSS 家族、字重和本地字体文件路径。

```python
# 已把技能 scripts 目录加入 sys.path，项目内定义 draw_role(b, group, i, x, y, size, alt)
# 和可选的 decorate(b, page_number, foreground, background)。
import json
from pathlib import Path
from boards import CAST, ART, CNB
from suite import compose
root = Path(__file__).resolve().parent
brief = json.loads((root / "brief.json").read_text(encoding="utf-8-sig"))
p = compose(brief, root, draw_role=draw_role)  # 使用此回调时 roles 中无需 art / alt 路径
out = p.export(root / "交付01", ai=True)  # 含视频。中间静态校样可用 video=False
```

标准版自动另存 8 份角色 SVG 到 characters（常态与动作交替）和 8 份海报 SVG 到 posters（按先上排后下排的顺序）。可传入 poster_detail(b, group, row, i, x, y) 回调为每幅 353 × 592 的海报设计专属细节。自定义模板可用 b.collect(start, name, x, y, w, h, category) 另存部件，start 是绘制该部件前的 len(b.items)，category 为 characters 或 posters。

坐标从画板左上角向右、下增加，文字 y 为基线。角色坐标按局部方框 `x,y,size` 缩放。图像等比居中。以下为主要接口，源代码见 [boards.py](../scripts/boards.py) 和 [suite.py](../scripts/suite.py)。

- `p=Project(root, width=1600, height=2256, scale=1, title="项目名")`，`b=p.board("01 作品名")`。默认从底到顶使用 BG、BLOCK、PHOTO、ART、CAST、HEAD、COPY、FOLIO。相同层中连续使用相同 group 会组成一个可移动对象组。
- `b.box(layer,group,name,x,y,w,h,fill,r=0,stroke="none",sw=1)`，`b.dot(layer,group,name,cx,cy,rx,ry,fill,stroke="none",sw=1)`。
- `b.poly(layer,group,name,[(x,y),...],fill="none",stroke="none",sw=1,closed=True)`。
- `b.image(layer,group,name,path,x,y,w,h)`，`b.text(layer,group,x,y,text,size,fill,font=CNB,width=None,align="left")`。每个文本对象一行。align 可用 left、center、right。字号自动收缩有限制，优先重写或换行。字体映射见 FONTS。
- 指定毫米尺寸时根据实际宽高比重排，`scale = 毫米宽度 * 72 / 25.4 / 逻辑宽度`，检查画板高度和实际图像分辨率。脚本默认 RGB，不宣称满足 CMYK、出血或印刷分辨率要求。

## 实际验证

核对 preflight.txt 的对象计数和字体。用 ai-export.log 确认保存、原生重开、编辑探针结果和零外链。调换图层顺序、字号或嵌入图后需要重新导出并看每张校样，尤其注意不同脚本字体的字宽差异。ai-overview.png 来自原生重开校样，overview.png 来自 SVG。比较二者，丢失、文字重叠、版心偏移或矢量部件错位必须修复。保留最后一个通过验证的版本，不覆盖用户文件。

