from __future__ import annotations
import html
import json
import shutil
import subprocess
from pathlib import Path
from typing import Any
from .utils import read_json, run_checked, write_json
from .timeline import validate_plan
import re


def generate_hyperframes_project(plan_path: str | Path, out_dir: str | Path) -> Path:
    plan = read_json(plan_path)
    errors = validate_plan(plan)
    if errors:
        raise ValueError("Invalid edit plan: " + "; ".join(errors))
    out_dir = Path(out_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    width = int(plan["format"]["width"]); height = int(plan["format"]["height"])
    duration = float(plan["format"]["duration_seconds"]); fps = int(round(float(plan["format"]["fps"])))
    graphics_tracks = [t for t in plan.get("tracks", []) if t.get("kind") == "graphics"]
    clips = []
    for track_index, track in enumerate(graphics_tracks):
        for clip in track.get("clips", []):
            clips.append({**clip, "_track_id": track.get("id", f"G{track_index+1}"), "_track_index": track_index})
    elements = []
    scripts = []
    styles = []
    seen_ids: set[str] = set()
    for i, clip in enumerate(clips):
        raw_id = f"{clip.get('_track_id', 'G1')}-{clip.get('id', f'clip-{i}')}"
        cid = "mf-" + "".join(c if c.isalnum() or c in "-_" else "-" for c in str(raw_id))
        if cid in seen_ids:
            raise ValueError(f"Duplicate graphics clip id after sanitization: {cid}")
        seen_ids.add(cid)
        start = float(clip.get("timeline_in", 0))
        dur = float(clip.get("duration", 2))
        if start < 0 or dur <= 0 or start + dur > duration + 0.0001:
            raise ValueError(f"Invalid clip timing for {cid}: start={start}, duration={dur}, project={duration}")
        text = html.escape(str(clip.get("text", ""))).replace("\n", "<br>")
        color = str(clip.get("color", "#f4f1ea"))
        accent = str(clip.get("accent", "#e3262e"))
        if not re.fullmatch(r"#[0-9A-Fa-f]{3,8}", color):
            color = "#f4f1ea"
        if not re.fullmatch(r"#[0-9A-Fa-f]{3,8}", accent):
            accent = "#e3262e"
        color = html.escape(color)
        accent = html.escape(accent)
        enter = clip.get("enter", "slam")
        elements.append(f'''<section id="{cid}" class="clip mf-card {html.escape(str(clip.get('style','editorial')))}" data-start="{start:.4f}" data-duration="{dur:.4f}" data-track-index="{int(clip.get('_track_index', 0))}"><div class="mf-rule"></div><h1>{text}</h1><p>{html.escape(str(clip.get('eyebrow','')))}</p></section>''')
        styles.append(f"#{cid}{{z-index:{int(clip.get('_track_index', 0))+1}}} #{cid} h1{{color:{color};text-shadow:0 2px 16px rgba(0,0,0,.18)}} #{cid} .mf-rule{{background:{accent}}}")
        if enter == "fade":
            from_vars = "{opacity:0,y:24,filter:'blur(8px)'}"; to_vars = "{opacity:1,y:0,filter:'blur(0px)',duration:0.55,ease:'power3.out'}"
        elif enter == "slide":
            from_vars = "{opacity:0,x:-110,skewX:-8}"; to_vars = "{opacity:1,x:0,skewX:0,duration:0.62,ease:'power4.out'}"
        else:
            from_vars = "{opacity:0,scale:1.22,y:36,rotation:-3}"; to_vars = "{opacity:1,scale:1,y:0,rotation:0,duration:0.58,ease:'back.out(1.35)'}"
        enter_at = start + min(0.05, dur * 0.05)
        exit_duration = min(0.28, dur * 0.25)
        exit_at = start + dur - exit_duration
        scripts.append(f"tl.fromTo('#{cid}',{from_vars},{to_vars},{enter_at:.4f}); tl.to('#{cid}',{{opacity:0,y:-18,duration:{exit_duration:.4f},ease:'power2.in'}},{exit_at:.4f});")
    markup = "\n".join(elements)
    anim = "\n".join(scripts)
    css = "\n".join(styles)
    page = f'''<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>
*{{box-sizing:border-box}}html,body{{margin:0;width:100%;height:100%;overflow:hidden;background:transparent;color:#f4f1ea;font-family:Arial,Helvetica,sans-serif}}#root{{position:relative;width:{width}px;height:{height}px;overflow:hidden;background:transparent}}.clip{{position:absolute;inset:0;display:flex;flex-direction:column;justify-content:center;padding:7.5%;opacity:0}}.mf-card h1{{font-size:clamp(64px,{width/7.3:.1f}px,260px);line-height:.86;letter-spacing:-.065em;font-weight:900;text-transform:uppercase;max-width:90%;margin:0}}.mf-rule{{height:9px;width:22%;margin-bottom:2.5%;transform-origin:left;}}.mf-card p{{font-size:clamp(20px,{width/42:.1f}px,54px);letter-spacing:.12em;text-transform:uppercase;margin:2.8% 0 0 0;color:#f4f1ea}}{css}
</style><script src="./node_modules/gsap/dist/gsap.min.js"></script></head><body><div id="root" data-composition-id="main" data-start="0" data-duration="{duration:.4f}" data-width="{width}" data-height="{height}" data-fps="{fps}">{markup}</div><script>window.__timelines=window.__timelines||{{}};const tl=gsap.timeline({{paused:true}});{anim}window.__timelines.main=tl;</script></body></html>'''
    (out_dir / "index.html").write_text(page, encoding="utf-8")
    write_json(out_dir / "package.json", {"name": "motionforge-overlay", "private": True, "version": "1.0.0", "dependencies": {"gsap": "3.12.5", "hyperframes": "0.9.104"}})
    write_json(out_dir / "motion_plan.json", plan)
    (out_dir / "README_AR.md").write_text("""# HyperFrames Overlay Project\n\nهذا مشروع Overlay مستقل وشفاف؛ لا يضع الفيديو الأصلي كخلفية.\n\n1. راجع `index.html` وتأكد من العناصر والتوقيتات.\n2. نفّذ `npm install` (إصدار HyperFrames مثبت في package.json).\n3. نفّذ `npm exec -- hyperframes lint` ثم `npm exec -- hyperframes inspect --json`.\n4. الرندر الشفاف: `npm exec -- hyperframes render --format webm --output overlay.webm --fps FPS`.\n5. ادمج الناتج مع المصدر عبر `motionforge composite`.\n\nGSAP وHyperFrames مثبتان بإصدارات محددة في package.json؛ احتفظ package-lock.json عند أول تثبيت إنتاجي.\n""", encoding="utf-8")
    return out_dir


def render_hyperframes(out_dir: str | Path, output: str | Path, fps: int = 24) -> Path:
    out_dir = Path(out_dir).resolve(); output = Path(output).resolve()
    if not shutil.which("npx") or not shutil.which("npm"):
        raise RuntimeError("Node.js/npm/npx is required for HyperFrames rendering")
    output.parent.mkdir(parents=True, exist_ok=True)
    node_version = subprocess.run(["node", "--version"], text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True).stdout.strip()
    major = int(node_version.lstrip("v").split(".", 1)[0])
    if major < 22:
        raise RuntimeError(f"HyperFrames 0.9.104 requires Node.js 22+. Found {node_version}")
    if not (out_dir / "node_modules" / "hyperframes").exists() or not (out_dir / "node_modules" / "gsap").exists():
        run_checked(["npm", "install", "--no-audit", "--no-fund"], cwd=out_dir, timeout=2400)
    run_checked(["npm", "exec", "--", "hyperframes", "lint"], cwd=out_dir, timeout=1200)
    run_checked(["npm", "exec", "--", "hyperframes", "inspect", "--json"], cwd=out_dir, timeout=2400)
    run_checked(["npm", "exec", "--", "hyperframes", "render", "--format", "webm", "--fps", str(fps), "--output", str(output)], cwd=out_dir, timeout=7200)
    return output
