"""Build a local cursor animation from one completed four-board export."""
from __future__ import annotations

import argparse
import base64
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from PIL import Image

TEMPLATE = Path(__file__).resolve().parent / "swarm"
SAMPLES = (63, 195, 324, 429, 501, 594, 717, 795, 879)


def load_scene(root, title):
    path = (root / "scene.json").resolve(strict=True)
    if path.parent != root:
        raise ValueError("scene.json must belong to this export")
    scene = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(scene, dict):
        raise ValueError("Expected a scene object")
    boards = scene.get("boards")
    if scene.get("version") != 1 or not isinstance(boards, list) or len(boards) != 4:
        raise ValueError("Expected a v1 scene with four boards")
    scene.setdefault("scale", 1)
    for field in ("width", "height", "scale"):
        value = scene.get(field)
        if type(value) not in (int, float) or not math.isfinite(value) or value <= 0:
            raise ValueError(f"Invalid scene {field}")
    layers = scene.get("layers")
    if (not isinstance(layers, list) or not layers or not all(isinstance(s, str) and s.strip() for s in layers)
            or len(layers) != len(set(layers))):
        raise ValueError("Expected unique named layers")
    if not all(isinstance(b, dict) and isinstance(b.get("items"), list) and b["items"] and b.get("name") for b in boards):
        raise ValueError("Each board needs a name and at least one object")
    scene["title"] = title or scene.get("title") or root.parent.name or root.name
    images = {}
    for board in boards:
        for item in board["items"]:
            if (not isinstance(item, dict) or item.get("type") not in ("ellipse", "poly", "rect", "text", "image")
                    or item.get("layer") not in layers):
                raise ValueError(f"Unknown item type or layer in {board['name']}")
            if item["type"] != "image":
                continue
            name = item["file"]
            if name in images:
                continue
            parts = Path(name).parts
            if len(parts) != 2 or parts[0] != "assets" or ":" in name:
                raise ValueError(f"Expected assets/<image>: {name}")
            file = (root / name).resolve(strict=True)
            if file.parent != root / "assets" or file.suffix.lower() not in (".png", ".jpg", ".jpeg"):
                raise ValueError(f"Expected a local PNG or JPEG: {name}")
            with Image.open(file) as image:
                if image.format not in ("PNG", "JPEG"):
                    raise ValueError(f"Unexpected image type: {name}")
                mime = Image.MIME[image.format]
                image.verify()
            images[name] = f"data:{mime};base64," + base64.b64encode(file.read_bytes()).decode("ascii")
    return scene, images


def prepare(project, scene, images):
    (project / "audio").mkdir(parents=True)
    for name in ("index.html", "movie.js", "editor.js", "motion.js", "composite.js",
                 "render.cjs", "audio/compose.py"):
        shutil.copyfile(TEMPLATE / name, project / name)
    with (project / "art.js").open("w", encoding="utf-8") as out:
        for key, value in (("ART", scene), ("RASTERS", images)):
            out.write(f"window.{key}=")
            json.dump(value, out, ensure_ascii=True, allow_nan=False, separators=(",", ":"))
            out.write(";\n")
    subprocess.run([sys.executable, "-B", "audio/compose.py"], cwd=project, check=True, timeout=120)


def render(project, scratch, output, ffmpeg, alpha):
    mode = "alpha" if alpha else "full"
    seq = scratch / mode
    result = subprocess.run(["node", "render.cjs", mode], cwd=project,
                            env={**os.environ, "FRAME_ROOT": str(scratch)},
                            stdout=subprocess.PIPE, check=True, timeout=900)
    stats = json.loads(result.stdout.decode("utf-8"))
    if not all((seq / f"{i:04}.png").is_file() for i in range(900)):
        raise RuntimeError(f"Incomplete {mode} sequence")
    track = project / "audio" / ("sfx.wav" if alpha else "mix.wav")
    opts = (["-c:v", "qtrle", "-pix_fmt", "argb", "-c:a", "pcm_s16le"] if alpha else
            ["-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264",
             "-threads", "10", "-preset", "fast", "-crf", "15", "-colorspace", "bt709",
             "-color_trc", "bt709", "-color_primaries", "bt709", "-c:a", "aac", "-b:a", "256k"])
    subprocess.run([ffmpeg, "-n", "-v", "error", "-xerror", "-framerate", "30", "-start_number", "0",
                    "-i", "%04d.png", "-i", str(track), "-map", "0:v:0", "-map", "1:a:0",
                    *opts, "-movflags", "+faststart", str(output)], cwd=seq, check=True, timeout=900)
    return stats


def check_movie(movie, alpha):
    import imageio_ffmpeg as ff
    frames = ff.read_frames(str(movie))
    try:
        info = next(frames)
    finally:
        frames.close()
    count, seconds = ff.count_frames_and_secs(str(movie))
    codecs = ("qtrle", "pcm_s16le") if alpha else ("h264", "aac")
    if (info["size"] != (1920, 1080) or info["fps"] != 30 or count != 900
            or abs(seconds - 30) > .05 or abs(info["duration"] - 30) > .05
            or (info["codec"], info["audio_codec"]) != codecs
            or (alpha and not info["pix_fmt"].startswith("argb"))):
        raise RuntimeError(f"Unexpected video format or duration: {movie.name}: {info}, {count} frames")
    return dict(file=movie.name, frames=count, **{k: info[k] for k in
                ("size", "fps", "duration", "codec", "audio_codec", "pix_fmt")})


def contact_sheet(movie, ffmpeg):
    select = "+".join(f"eq(n,{frame})" for frame in SAMPLES)
    subprocess.run([ffmpeg, "-n", "-v", "error", "-xerror", "-i", str(movie), "-vf",
                    f"select='{select}',scale=640:360,tile=3x3", "-frames:v", "1", "-q:v", "2",
                    "contact.jpg"], cwd=movie.parent, timeout=120, check=True)
    with Image.open(movie.parent / "contact.jpg") as img:
        img.load()
        if img.size != (1920, 1080):
            raise RuntimeError("Contact sheet has incorrect dimensions")
        for i in range(9):
            x, y = (i % 3) * 640, (i // 3) * 360
            lo, hi = img.crop((x, y, x+640, y+360)).convert("L").getextrema()
            if hi - lo < 10:
                raise RuntimeError(f"Blank frame at {SAMPLES[i]/30:.1f}s")


def export_video(dest, title=None, *, overlay=False):
    root = Path(dest).resolve(strict=True)
    try:
        scene, images = load_scene(root, title)
        import imageio_ffmpeg as ff
        ffmpeg = ff.get_ffmpeg_exe()
        if not shutil.which("node"):
            raise RuntimeError("Node.js is required to render the cursor animation")
        with tempfile.TemporaryDirectory(prefix=".swarm-", dir=root) as temp:
            scratch = Path(temp)
            package = scratch / "deliver"
            project = package / "project"
            prepare(project, scene, images)
            report = dict(title=scene["title"], boards=[b["name"] for b in scene["boards"]],
                          images=len(images), sample_frames=SAMPLES, videos=[])
            for alpha in ([False, True] if overlay else [False]):
                movie = package / ("cursor-overlay.mov" if alpha else "cursor-swarm.mp4")
                print(f"Rendering {movie.name}...", flush=True)
                stats = render(project, scratch, movie, ffmpeg, alpha)
                report["videos"].append(check_movie(movie, alpha))
                if not alpha:
                    report["animation"] = stats
                    contact_sheet(movie, ffmpeg)
            (package / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
            folder, n = root / "video", 1
            while folder.exists() or folder.is_symlink():
                n += 1
                folder = root / f"video-{n:02}"
            package.rename(folder)
    except Exception:
        print(f'Boards retained. After fixing the error, retry: python "{Path(__file__).resolve()}" "{root}"'
              + (" --overlay" if overlay else ""), file=sys.stderr)
        raise
    print("Video:", folder / "cursor-swarm.mp4")
    return folder / "cursor-swarm.mp4"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Render an existing four-board scene as a cursor-swarm animation")
    parser.add_argument("dest", type=Path)
    parser.add_argument("--title", help="Override the title in scene.json")
    parser.add_argument("--overlay", action="store_true", help="Also create a transparent QuickTime overlay")
    args = parser.parse_args()
    export_video(args.dest, args.title, overlay=args.overlay)
