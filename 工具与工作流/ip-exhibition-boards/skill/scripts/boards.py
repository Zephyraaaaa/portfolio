"""Small display list for Illustrator + standalone SVG. No network or global state."""
from __future__ import annotations
import base64
import json
import os
import re
import shutil
import subprocess
import tempfile
from html import escape
from collections import Counter
from functools import lru_cache
from pathlib import Path
from xml.etree import ElementTree as ET
from PIL import Image, ImageFont

HERE = Path(__file__).resolve().parent
PARTS = frozenset(("posters", "characters", "views", "expressions", "cards",
                   "stickers", "straps", "notebooks", "covers", "magnets",
                   "charms", "shakers", "rockers"))
PART_LABELS = dict(posters="海报", characters="角色造型", views="三视图", expressions="表情",
                   cards="收藏卡", stickers="贴纸", straps="织带", notebooks="口袋本",
                   covers="封面", magnets="冰箱贴", charms="挂件", shakers="摇摇乐", rockers="不倒翁")
LAYERS = ["01 底色", "02 版式与色块", "03 场景与样机", "04 辅助图形",
          "05 角色与配饰", "06 标题", "07 正文与图注", "08 页眉与页码"]
BG, BLOCK, PHOTO, ART, CAST, HEAD, COPY, FOLIO = LAYERS
CN, CNB, EN, DISPLAY = "MicrosoftYaHei", "MicrosoftYaHei-Bold", "Arial-BoldMT", "Impact"
FONTS = {CN: ("Microsoft YaHei", "400", "msyh.ttc"),
         CNB: ("Microsoft YaHei", "700", "msyhbd.ttc"),
         EN: ("Arial", "700", "arialbd.ttf"),
         DISPLAY: ("Impact", "400", "impact.ttf")}
FONTS.update({
    "HarmonyOS_Sans_SC_Bold": ("HarmonyOS Sans SC", "700", "HarmonyOS_Sans_SC_Bold.ttf"),
    "MiSans-Regular": ("MiSans", "400", "MiSans-Regular.ttf"),
    "KaiTi": ("KaiTi", "400", "simkai.ttf"),
    "Georgia-Bold": ("Georgia", "700", "georgiab.ttf"),
    "DengXian-Bold": ("DengXian", "700", "Dengb.ttf"),
})
STYLES = {
    "classic": {},
    "playful": {CNB:"HarmonyOS_Sans_SC_Bold", CN:"MiSans-Regular"},
    "editorial": {CNB:"DengXian-Bold", CN:"MiSans-Regular", DISPLAY:"Georgia-Bold"},
    "heritage": {CNB:"KaiTi", CN:"MiSans-Regular", DISPLAY:"Georgia-Bold"},
}
XLINK = 'http://www.w3.org/1999/xlink'
INK = 'http://www.inkscape.org/namespaces/inkscape'
ET.register_namespace("xlink", XLINK)
ET.register_namespace("inkscape", INK)


def color(value):
    if value != "none" and not re.fullmatch(r"#[0-9a-fA-F]{6}", value):
        raise ValueError("Expected a #RRGGBB color: " + str(value))
    return value


@lru_cache(None)
def metrics(ps):
    return ImageFont.truetype(FONTS[ps][2], 256)


def measure(text, ps, size):
    return metrics(ps).getlength(text) * size / 256


def rnd(x):
    return round(x, 3)


def safe_image(root, name):
    p = (root / name).resolve(strict=True)
    if not p.is_relative_to(root) or not p.is_file() or p.suffix.lower() not in (".png", ".jpg", ".jpeg"):
        raise ValueError("Expected PNG/JPEG inside project: " + str(name))
    with Image.open(p) as pic:
        if pic.format != ("PNG" if p.suffix.lower() == ".png" else "JPEG"):
            raise ValueError(f"Image extension does not match content: {name}")
        if pic.getexif().get(274, 1) != 1:
            raise ValueError(f"Use an upright export without EXIF rotation: {name}")
        width, height = pic.size
        pic.load()
    return p, width, height


class Board:
    def __init__(self, project, name):
        self.p, self.name, self.items = project, name, []

    def _add(self, layer, group, name, kind, **props):
        if layer not in self.p.layers or not name:
            raise ValueError(f"Unknown layer / missing name in {self.name}: {layer} {name}")
        self.items.append(dict(layer=layer, group=group, name=name, type=kind, **props))

    def box(self, layer, group, name, x, y, w, h, fill, r=0, stroke="none", sw=1, oval=False):
        if w <= 0 or h <= 0 or r < 0 or sw < 0:
            raise ValueError("Bad geometry: " + name)
        self._add(layer, group, name, "ellipse" if oval else "rect", x=rnd(x), y=rnd(y),
                  w=rnd(w), h=rnd(h), r=rnd(min(r,w/2,h/2)), fill=color(fill), stroke=color(stroke), sw=rnd(sw))

    def dot(self, layer, group, name, cx, cy, rx, ry, fill, stroke="none", sw=1):
        self.box(layer, group, name, cx-rx, cy-ry, 2*rx, 2*ry, fill, 0, stroke, sw, True)

    def poly(self, layer, group, name, points, fill="none", stroke="none", sw=1, closed=True):
        pts = [[rnd(x), rnd(y)] for x,y in points]
        if len(pts) < (3 if closed else 2) or sw < 0:
            raise ValueError("Invalid path: " + name)
        self._add(layer, group, name, "poly", points=pts, fill=color(fill), stroke=color(stroke),
                  sw=rnd(sw), closed=closed)

    def text(self, layer, group, x, y, text, size, fill, font=CNB, width=None, align="left"):
        if not isinstance(text, str) or not text.strip() or re.search(r"[\x00-\x1f]",text):
            raise ValueError("Use one nonempty line per live text object: " + repr(text))
        if font in (EN, DISPLAY) and re.search(r"[\u3000-\u9fff\uff00-\uffef]", text):
            font = CNB
        if layer == HEAD or (layer == COPY and font == CN):
            font = self.p.faces.get(font, font)
        length = measure(text, font, size)
        if width is not None and length > width:
            fitted = size * width / length
            if fitted < 0.68*size or fitted < 17:
                raise ValueError(f"Shorten or reflow '{text}' in {self.name} (needs {length:.0f}, slot {width})")
            size, length = fitted, width
        x -= {"left": 0, "center": .5, "right": 1}[align] * length
        if x < -1 or x + length > self.p.width+1 or y-size*.82 < -2 or y > self.p.height:
            raise ValueError(f"Text off canvas in {self.name}: {text}")
        if size <= 0 or self.p.scale*size > 1296 or fill == "none":
            raise ValueError("Invalid text style: "+text)
        self._add(layer, group, text[:38], "text", x=rnd(x), y=rnd(y), size=rnd(size),
                  text=text, fill=color(fill), font=font)

    def image(self, layer, group, name, path, x, y, w, h):
        if min(w,h) <= 0:
            raise ValueError("Bad image slot: " + name)
        entry, iw, ih = self.p.asset(path)
        k = min(w/iw, h/ih)
        self._add(layer, group, name, "image", file=entry, x=rnd(x+(w-iw*k)/2),
                  y=rnd(y+(h-ih*k)/2), w=rnd(iw*k), h=rnd(ih*k))
        self.p.notes.append(f"{self.name} / {name} ({entry}): {iw} x {ih} px, "
                            f"{72/(k*self.p.scale):.0f} ppi at AI document size")

    def collect(self, start, name, x, y, w, h, category="posters"):
        """Save the most recent items as an independent SVG without duplicating layout logic."""
        if category not in PARTS or not 0 <= start < len(self.items) or min(w,h) <= 0:
            raise ValueError("Missing component or unknown category")
        part = Board(self.p, name)
        for original in self.items[start:]:
            a = original.copy()
            if a["type"] == "poly":
                a["points"] = [(rnd(px-x),rnd(py-y)) for px,py in a["points"]]
            else:
                a["x"], a["y"] = rnd(a["x"]-x), rnd(a["y"]-y)
            part.items.append(a)
        self.p.parts.append((category, part, w, h))

    def svg(self, dest, *, size=None, asset_root=None):
        width, height = size or (self.p.width, self.p.height)
        root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", version="1.1",
                          width=str(width), height=str(height),
                          viewBox=f"0 0 {width} {height}")
        ET.SubElement(root,"title").text = self.name
        for l, layer in enumerate(self.p.layers):
            items = [a for a in self.items if a["layer"] == layer]
            if not items:
                continue
            base = ET.SubElement(root, "g", id=f"layer-{l+1:02}")
            base.set(f"{{{INK}}}groupmode","layer")
            base.set(f"{{{INK}}}label", layer)
            ET.SubElement(base,"title").text = layer
            old, parent = None, base
            for i, a in enumerate(items):
                if a["group"] != old:
                    old = a["group"]
                    parent = ET.SubElement(base,"g",id=f"section-{l+1}-{i+1}") if old else base
                    if old:
                        ET.SubElement(parent,"title").text = old
                kind = a["type"]
                attrs = {"id":f"object-{l+1}-{i+1}", "data-name":a["name"]}
                if kind == "poly":
                    kind = "polygon" if a["closed"] else "polyline"
                    attrs["points"] = " ".join(f"{x},{y}" for x,y in a["points"])
                elif kind == "ellipse":
                    attrs.update(cx=str(a["x"]+a["w"]/2), cy=str(a["y"]+a["h"]/2),
                                 rx=str(a["w"]/2), ry=str(a["h"]/2))
                else:
                    attrs.update(x=str(a["x"]), y=str(a["y"]))
                    if kind in ("rect","image"):
                        attrs.update(width=str(a["w"]),height=str(a["h"]))
                    if kind == "rect":
                        attrs["rx"] = str(a["r"])
                if kind == "text":
                    family, weight, _ = FONTS[a["font"]]
                    attrs.update({"font-family":family, "font-weight":weight, "font-size":str(a["size"]),
                                  "xml:space":"preserve","style":"white-space:pre"})
                if kind == "image":
                    file = (asset_root or dest.parent) / a["file"]
                    mime = "png" if file.suffix == ".png" else "jpeg"
                    attrs[f"{{{XLINK}}}href"] = f"data:image/{mime};base64,"+base64.b64encode(file.read_bytes()).decode("ascii")
                else:
                    attrs["fill"] = a["fill"]
                    if a.get("stroke","none") != "none":
                        attrs.update({"stroke":a["stroke"], "stroke-width":str(a["sw"])})
                obj = ET.SubElement(parent,kind,attrs)
                if kind == "text":
                    obj.text = a["text"]
        ET.ElementTree(root).write(dest, encoding="utf-8", xml_declaration=True)


def export_args(parser):
    parser.add_argument("--ai", action="store_true", help="export native Illustrator boards before video")
    parser.add_argument("--skip-browser", action="store_true", help="skip static browser previews only")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--no-video", action="store_true", help="static export, e.g. an intermediate proof")
    group.add_argument("--overlay", action="store_true", help="also make a transparent MOV with cursor sounds")


class Project:
    def __init__(self, root, width=1600, height=2256, scale=1, layers=LAYERS, *, title=None, type_style="classic"):
        self.root = Path(root).resolve(strict=True)
        self.title = title or self.root.name or "IP 展板"
        self.width, self.height, self.scale = width, height, scale
        if min(width,height,scale)<=0 or (4*width*scale+108) >= 16348 or height*scale >= 16348:
            raise ValueError("Check artboard dimensions or scale in points per layout unit")
        if not layers or len(set(layers)) != len(layers):
            raise ValueError("Use unique layer names")
        self.layers, self.boards, self.assets, self.notes = list(layers), [], {}, []
        self.parts = []
        if type_style not in STYLES:
            raise ValueError(f"Unknown type_style. Choose from {list(STYLES)}")
        self.faces = {}
        for old,new in STYLES[type_style].items():
            try:
                metrics(new)
                self.faces[old] = new
            except OSError:
                self.notes.append(f"Font unavailable: {new}, using {old}")
        self.notes.append(f"Typography: {type_style}")

    def asset(self, name):
        if name not in self.assets:
            p, w, h = safe_image(self.root, name)
            self.assets[name] = (p, f"assets/image-{len(self.assets)+1:02}"+p.suffix.lower(), w, h)
        return self.assets[name][1:]

    def board(self, name):
        board = Board(self, name)
        self.boards.append(board)
        return board

    def export(self, dest, previews=True, *, ai=False, video=True, overlay=False):
        if overlay and not video:
            raise ValueError("The cursor overlay requires video export")
        if len(self.boards)!=4 or len(set(b.name for b in self.boards))!=4:
            raise ValueError("Provide exactly four uniquely named boards")
        data = dict(version=1,title=self.title,width=self.width,height=self.height,scale=self.scale,
                    layers=self.layers,fonts={name: spec[:2] for name,spec in FONTS.items()},boards=[])
        audit = []
        for b in self.boards:
            counts = Counter(a["type"] for a in b.items)
            if not counts["text"] or not (counts["poly"]+counts["ellipse"]+counts["rect"]):
                raise ValueError(f"{b.name} requires live text and vectors")
            for a in b.items:
                if a["type"] == "text":
                    continue
                points = a["points"] if a["type"]=="poly" else [(a["x"],a["y"]),(a["x"]+a["w"],a["y"]+a["h"])]
                if any(x < -.01 or y < -.01 or x > self.width+.01 or y > self.height+.01 for x,y in points):
                    raise ValueError(f"Geometry off canvas: {b.name} / {a['group']} / {a['name']}")
            data["boards"].append(dict(name=b.name, items=b.items))
            audit.append(f"{b.name}  {dict(counts)}")
        encoded = json.dumps(data, ensure_ascii=False, allow_nan=False, indent=1)
        dest = Path(dest).resolve()
        dest.mkdir(parents=True,exist_ok=False)
        (dest/"assets").mkdir()
        for p, entry, _, _ in self.assets.values():
            shutil.copyfile(p, dest / entry)
        for file in ("illustrator.jsx","export-ai.ps1"):
            shutil.copyfile(HERE/file,dest/file)
        (dest/"scene.json").write_text(encoded,encoding="utf-8")
        for i,b in enumerate(self.boards,1):
            b.svg(dest/f"board-{i:02}.svg")
        part_numbers, catalog = Counter(), []
        for category, part, w, h in self.parts:
            folder = dest/category
            folder.mkdir(exist_ok=True)
            part_numbers[category] += 1
            filename = f"{category}-{part_numbers[category]:02}.svg"
            part.svg(folder/filename, size=(w,h), asset_root=dest)
            catalog.append(dict(name=part.name, file=f"{category}/{filename}", width=w, height=h,
                                images=sum(a["type"]=="image" for a in part.items),
                                texts=sum(a["type"]=="text" for a in part.items)))
        (dest/"catalog.json").write_text(json.dumps(dict(counts=part_numbers,assets=catalog),
                                                 ensure_ascii=False,indent=2),encoding="utf-8")
        if catalog:
            gallery = []
            for item in catalog:
                category = item["file"].split("/")[0]
                kind = PART_LABELS[category]
                name = escape(item["name"])
                url = escape(item["file"])
                label = "含位图" if item["images"] else "矢量"
                gallery.append(f'<a href="{url}" data-group="{kind}" target="_blank" rel="noopener">'
                               f'<img loading="lazy" alt="{name}" src="{url}">'
                               f'<span>{kind} · {label}</span><strong>{name}</strong></a>')
            index=(HERE/"gallery.html").read_text(encoding="utf-8")
            (dest/"index.html").write_text(index.replace("<!-- COLLECTION -->","\n".join(gallery)),encoding="utf-8")
        report = [f"{self.width} x {self.height} layout units, {self.scale} pt/unit",
                  "RGB screen document. Check raster resolution, color profile and bleed before printing.", *audit,
                  "Fonts: "+", ".join(sorted({a["font"] for b in self.boards for a in b.items if a["type"]=="text"})),
                  *self.notes]
        (dest/"preflight.txt").write_text("\n".join(report),encoding="utf-8-sig")
        print(f"4 boards, {len(catalog)} assets. Details: {dest/'preflight.txt'}")
        if previews:
            render(dest, self.width, self.height)
        # A native export failure must remain visible, but the complete scene
        # still supports the movie even on machines without Illustrator.
        def make_video():
            if __package__:
                from .cursor_video import export_video
            else:
                from cursor_video import export_video
            export_video(dest, self.title, overlay=overlay)

        if ai:
            try:
                native(dest, overview=previews)
            except Exception as native_error:
                if video:
                    try:
                        make_video()
                    except Exception as video_error:
                        raise RuntimeError(f"Illustrator: {native_error}\nVideo: {video_error}") from video_error
                raise
        if video:
            make_video()
        return dest


def render(dest, width, height, proof=False):
    """Headless browser exports. No remote resources, browser sign-in or personal profile."""
    browsers = [Path(os.environ.get(env,"."))/tail for env in ("ProgramFiles","ProgramFiles(x86)","LOCALAPPDATA")
                for tail in ("Google/Chrome/Application/chrome.exe","Microsoft/Edge/Application/msedge.exe")]
    browser = next((p for p in browsers if p.is_file()), None) or shutil.which("chromium") or shutil.which("google-chrome")
    if not browser:
        raise RuntimeError("SVGs and scene ready. Use Illustrator proofs or install a local Chromium browser.")
    with tempfile.TemporaryDirectory(prefix="ip-board-render-",ignore_cleanup_errors=True) as profile:
        def snap(url, path, w,h):
            if path.exists():
                raise FileExistsError(path)
            subprocess.run([str(browser),"--headless","--disable-gpu","--disable-background-networking",
                            "--no-first-run","--no-default-browser-check","--hide-scrollbars","--force-device-scale-factor=1",
                            "--user-data-dir="+profile,"--window-size=%d,%d"%(w,h),"--screenshot="+str(path),
                            "--virtual-time-budget=1200",url], check=True, timeout=65,
                            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
            with Image.open(path) as pic:
                if pic.size != (w,h) or all(lo==hi for lo,hi in pic.convert("RGB").getextrema()):
                    raise ValueError("Unexpected preview: "+str(path))
        if not proof:
            for i in range(1,5):
                svg = dest/f"board-{i:02}.svg"
                snap(svg.as_uri(), svg.with_suffix(".png"),width,height)
        prefix = "ai-proof" if proof else "board"
        images = [dest/f"{prefix}-{i:02}.png" for i in range(1,5)]
        if not all(p.is_file() for p in images):
            raise ValueError("Missing previews")
        page = Path(profile)/"index.html"
        thumb = 540
        page.write_text('<!doctype html><body style="margin:24px;background:#22252a;display:flex;gap:16px">'+
                        "".join(f'<img width="{thumb}" src="{p.as_uri()}">' for p in images), encoding="utf-8")
        snap(page.as_uri(), dest/("ai-overview.png" if proof else "overview.png"),
             4*thumb+96, round(thumb*height/width)+48)


def native(dest, overview=True):
    dest = Path(dest).resolve()
    shell = shutil.which("pwsh") or shutil.which("powershell")
    if not shell:
        raise RuntimeError("Use File > Scripts > Other Script in Illustrator to run illustrator.jsx")
    subprocess.run([shell,"-NoProfile","-File",str(dest/"export-ai.ps1")],check=True)
    if overview and all((dest/f"ai-proof-{i:02}.png").is_file() for i in range(1,5)):
        scene = json.loads((dest/"scene.json").read_text(encoding="utf-8"))
        render(dest,scene["width"],scene["height"],proof=True)


