from __future__ import annotations
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw
from .utils import run_checked


def extract_contact_sheet(video: str | Path, out_path: str | Path, interval: float = 2.0, thumb_width: int = 320, columns: int = 4) -> dict:
    video = Path(video).expanduser().resolve()
    out_path = Path(out_path)
    frame_dir = out_path.parent / (out_path.stem + "_frames")
    frame_dir.mkdir(parents=True, exist_ok=True)
    pattern = frame_dir / "frame_%05d.jpg"
    fps_expr = f"1/{max(interval, 0.1):.4f}"
    run_checked([
        "ffmpeg", "-hide_banner", "-y", "-i", str(video),
        "-vf", f"fps={fps_expr},scale={thumb_width}:-2",
        "-q:v", "3", str(pattern),
    ], timeout=3600)
    files = sorted(frame_dir.glob("frame_*.jpg"))
    if not files:
        raise RuntimeError("No frames extracted for contact sheet")
    thumbs = []
    for idx, file in enumerate(files):
        img = Image.open(file).convert("RGB")
        img.thumbnail((thumb_width, 220))
        canvas = Image.new("RGB", (thumb_width, 250), "#17191d")
        canvas.paste(img, ((thumb_width-img.width)//2, 0))
        draw = ImageDraw.Draw(canvas)
        draw.text((9, 228), f"sample {idx+1:03d}  |  {idx*interval:.2f}s", fill="#f4f4f4")
        thumbs.append(canvas)
    rows = (len(thumbs) + columns - 1) // columns
    sheet = Image.new("RGB", (columns*thumb_width, rows*250), "#090a0c")
    for i, img in enumerate(thumbs):
        sheet.paste(img, ((i % columns)*thumb_width, (i // columns)*250))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, quality=88)
    return {"path": str(out_path), "frame_count": len(files), "interval_seconds": interval, "columns": columns, "rows": rows}
