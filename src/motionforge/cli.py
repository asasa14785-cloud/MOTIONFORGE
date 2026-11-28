from __future__ import annotations
import argparse
import json
import os
import platform
import shutil
import sys
from pathlib import Path

from motionforge import __version__
from motionforge.core.utils import write_json, read_json, which
from motionforge.core.probe import probe_media
from motionforge.core.project import create_project
from motionforge.core.scenes import detect_candidate_changes
from motionforge.core.frames import extract_contact_sheet
from motionforge.core.audio import analyze_audio
from motionforge.core.timeline import create_starter_plan, load_and_validate, assign_clip_lanes
from motionforge.core.hyperframes import generate_hyperframes_project, render_hyperframes
from motionforge.core.composite import composite_alpha
from motionforge.core.quality import quality_report
from motionforge.core.cache import DependencyCache
from motionforge.core.motion import analyze_global_motion
from motionforge.core.beats import analyze_beats
from motionforge.core.transcribe import transcribe_with_whisperx
from motionforge.research.github import search_repositories, inspect_repository
from motionforge.research.gitlab import search_gitlab
from motionforge.research.codeberg import search_codeberg
from motionforge.research.stock import search_pexels, search_pixabay
from motionforge.research.huggingface import search_hub
from motionforge.research.assets import search_openverse, search_polyhaven
from motionforge.research.patents import build_google_patents_search
from motionforge.research.papers import search_arxiv
from motionforge.research.bundle import research_everywhere
from motionforge.core.scoring import rank_shots, select_diverse_shots
from motionforge.core.rhythm import rank_edit_points
from motionforge.core.rights import validate_rights_ledger
from motionforge.core.state import create_workflow_state, transition_workflow


def _print(data):
    print(json.dumps(data, ensure_ascii=False, indent=2))


def command_doctor(_args):
    checks = {}
    for cmd in ["ffmpeg", "ffprobe", "git", "node", "npm", "npx"]:
        checks[cmd] = {"available": bool(which(cmd)), "path": which(cmd)}
    checks["python"] = {"available": True, "version": platform.python_version(), "minimum": "3.11"}
    if checks["node"]["available"]:
        try:
            node_version = __import__("subprocess").run(["node", "--version"], text=True, capture_output=True, check=True).stdout.strip()
            node_major = int(node_version.lstrip("v").split(".", 1)[0])
            checks["node_runtime"] = {"version": node_version, "hyperframes_compatible": node_major >= 22, "required_by": "HyperFrames 0.9.104 overlay renderer"}
        except Exception as exc:
            checks["node_runtime"] = {"hyperframes_compatible": False, "error": str(exc)}
    else:
        checks["node_runtime"] = {"hyperframes_compatible": False, "note": "Optional; required only for HyperFrames rendering."}
    checks["motionforge"] = {"version": __version__}
    checks["optional_python"] = {}
    for module in ["scenedetect", "opentimelineio", "mcp", "whisperx", "cv2", "torch"]:
        try:
            m = __import__(module)
            checks["optional_python"][module] = {"available": True, "version": getattr(m, "__version__", "unknown")}
        except Exception:
            checks["optional_python"][module] = {"available": False}
    checks["environment"] = {"GITHUB_TOKEN": bool(os.getenv("GITHUB_TOKEN")), "GITLAB_TOKEN": bool(os.getenv("GITLAB_TOKEN")), "HF_TOKEN": bool(os.getenv("HF_TOKEN")), "PEXELS_API_KEY": bool(os.getenv("PEXELS_API_KEY")), "PIXABAY_API_KEY": bool(os.getenv("PIXABAY_API_KEY"))}
    checks["required_pass"] = checks["ffmpeg"]["available"] and checks["ffprobe"]["available"] and tuple(map(int, platform.python_version_tuple()[:2])) >= (3, 11)
    _print(checks)
    return 0 if checks["required_pass"] else 2


def command_analyze(args):
    source = Path(args.input).expanduser().resolve()
    out = Path(args.out).expanduser().resolve() if args.out else Path("projects") / source.stem
    project = create_project(source, out)
    analysis_dir = out / "analysis"
    candidates = detect_candidate_changes(source, args.scene_threshold)
    scenes_data = {
        "method": "ffmpeg-scene-score",
        "threshold": args.scene_threshold,
        "candidate_count": len(candidates),
        "candidates": candidates,
        "warning": "Candidates can include large graphic/lighting changes; they are not guaranteed editorial cuts. Review the contact sheet.",
    }
    write_json(analysis_dir / "scene_candidates.json", scenes_data)
    sheet = extract_contact_sheet(source, analysis_dir / "contact_sheet.jpg", args.sample_interval, args.thumb_width, args.columns)
    audio = analyze_audio(source, project["media"]["has_audio"])
    write_json(analysis_dir / "audio_report.json", audio)
    report = {"project": project, "scene_analysis": scenes_data, "contact_sheet": sheet, "audio_analysis": audio}
    write_json(analysis_dir / "analysis_report.json", report)
    try:
        state = read_json(out / "workflow_state.json")
        if state.get("state") == "INGESTED":
            transition_workflow(out, "ANALYZED", actor="motionforge-cli", note="Probe, scene candidates, contact sheet and audio analysis completed.")
    except FileNotFoundError:
        pass
    print(f"Project created: {out}")
    print(f"Contact sheet: {analysis_dir / 'contact_sheet.jpg'}")
    print(f"Candidate visual changes: {len(candidates)}")
    print(f"Source SHA-256: {project['source']['sha256']}")
    return 0


def command_motion(args):
    result = analyze_global_motion(args.input, args.interval, args.max_width)
    if args.out: write_json(args.out, result)
    _print(result)
    return 0


def command_beats(args):
    result = analyze_beats(args.input, args.max_seconds)
    if args.out: write_json(args.out, result)
    _print(result)
    return 0


def command_transcribe(args):
    result = transcribe_with_whisperx(args.input, args.out_dir, args.model, args.language)
    _print(result)
    return 0


def command_plan(args):
    plan = create_starter_plan(args.project, args.style)
    out = Path(args.project).resolve() / "plans" / "edit_plan.json"
    _print({"plan": str(out), "duration_seconds": plan["format"]["duration_seconds"], "markers": len(plan["candidate_markers"]), "tracks": [t["id"] for t in plan["tracks"]], "status": "DRAFT_REQUIRES_AGENT_REVIEW"})
    return 0


def command_validate(args):
    _plan, errors = load_and_validate(args.plan)
    _print({"valid": not errors, "errors": errors})
    return 0 if not errors else 3


def command_hf_project(args):
    output = generate_hyperframes_project(args.plan, args.out)
    print(f"HyperFrames overlay project: {output}")
    print("Next: cd to this directory, run `npm install`, `npm exec -- hyperframes lint`, `npm exec -- hyperframes inspect --json`, then `npm exec -- hyperframes render --format webm --output overlay.webm`.")
    return 0


def command_render(args):
    plan = read_json(args.plan)
    output = render_hyperframes(args.project, args.out, int(round(float(plan["format"]["fps"]))))
    print(f"Rendered alpha overlay: {output}")
    return 0


def command_composite(args):
    out = composite_alpha(args.source, args.overlay, args.out, args.crf, args.preset)
    print(f"Final composite: {out}")
    return 0


def command_qc(args):
    expected = read_json(args.expected) if args.expected else None
    result = quality_report(args.input, expected)
    if args.out:
        write_json(args.out, result)
    _print(result)
    return 0 if result["status"] == "PASS" else 4


def command_research(args):
    if args.provider == "all": result = research_everywhere(args.query, limit=args.limit, patent_topic=args.topic)
    elif args.provider == "github": result = search_repositories(args.query, args.limit)
    elif args.provider == "gitlab": result = search_gitlab(args.query, args.limit)
    elif args.provider == "codeberg": result = search_codeberg(args.query, args.limit)
    elif args.provider == "huggingface": result = search_hub(args.query, args.kind, args.limit)
    elif args.provider == "openverse": result = search_openverse(args.query, args.kind, args.limit)
    elif args.provider == "polyhaven": result = search_polyhaven(args.query, args.limit)
    elif args.provider == "pexels": result = search_pexels(args.query, args.kind if args.kind in {"videos", "photos"} else "videos", args.limit)
    elif args.provider == "pixabay": result = search_pixabay(args.query, args.kind if args.kind in {"videos", "images"} else "videos", args.limit)
    elif args.provider == "patents": result = build_google_patents_search(args.query, args.topic)
    elif args.provider == "arxiv": result = search_arxiv(args.query, args.limit)
    else: raise ValueError(args.provider)
    if args.out:
        write_json(args.out, result)
        print(f"Saved: {Path(args.out).resolve()}")
    _print(result)
    return 0


def command_state_show(args):
    state = create_workflow_state(args.project)
    _print(state)
    return 0


def command_state_transition(args):
    state = transition_workflow(args.project, args.target, actor=args.actor, note=args.note,
                                qc_critical_count=args.qc_critical_count,
                                rights_commercial_ready=args.rights_commercial_ready)
    _print(state)
    return 0


def command_rights_check(args):
    result = validate_rights_ledger(args.input)
    if args.out:
        write_json(args.out, result)
    _print(result)
    return 0 if result["commercial_ready"] else 5


def command_inspect_github(args):
    result = inspect_repository(args.repository)
    if args.out:
        write_json(args.out, result)
    _print(result)
    return 0


def command_score_shots(args):
    payload = read_json(args.input)
    shots = payload.get("shots", payload) if isinstance(payload, dict) else payload
    result = {"profile": args.profile, "ranked": rank_shots(shots, args.profile)}
    if args.select:
        result["diverse_selection"] = select_diverse_shots(shots, profile=args.profile, limit=args.select)
    if args.out:
        write_json(args.out, result)
    _print(result)
    return 0


def command_rhythm(args):
    payload = read_json(args.input)
    result = rank_edit_points(payload.get("candidates", []), beats=payload.get("beats", []),
                              speech_boundaries=payload.get("speech_boundaries", []),
                              visual_peaks=payload.get("visual_peaks", []),
                              radius_seconds=args.radius)
    if args.out:
        write_json(args.out, {"ranked_edit_points": result, "review_required": True})
    _print({"ranked_edit_points": result, "review_required": True})
    return 0


def command_cache(args):
    cache = DependencyCache(args.project)
    graph = read_json(args.graph)
    result = cache.update(graph)
    _print(result)
    return 0


def command_otio(args):
    try:
        import opentimelineio as otio
    except ImportError:
        raise RuntimeError("OpenTimelineIO is optional. Install: pip install 'motionforge[otio]'")
    plan, errors = load_and_validate(args.plan)
    if errors:
        raise ValueError("Invalid plan: " + "; ".join(errors))
    fps = float(plan["format"]["fps"])
    project_duration = float(plan["format"]["duration_seconds"])
    timeline = otio.schema.Timeline(name=plan.get("project_id", "MOTIONFORGE"))
    timeline.global_start_time = otio.opentime.RationalTime(0, fps)
    for track_spec in plan.get("tracks", []):
        kind = otio.schema.TrackKind.Audio if track_spec["kind"] in {"sound_effects", "music", "audio"} else otio.schema.TrackKind.Video
        lanes = assign_clip_lanes(track_spec.get("clips", [])) or [[]]
        for lane_index, lane in enumerate(lanes):
            track_name = track_spec["id"] if len(lanes) == 1 else f"{track_spec['id']}_L{lane_index+1:02d}"
            track = otio.schema.Track(name=track_name, kind=kind)
            cursor = 0.0
            for clip in lane:
                start = float(clip.get("timeline_in", 0))
                duration = float(clip["duration"])
                if start > cursor:
                    gap_duration = start - cursor
                    track.append(otio.schema.Gap(source_range=otio.opentime.TimeRange(
                        start_time=otio.opentime.RationalTime(0, fps),
                        duration=otio.opentime.RationalTime(gap_duration * fps, fps))))
                media_path = clip.get("source") or clip.get("asset_source") or track_spec.get("source") or plan.get("source", {}).get("path", "")
                media_ref = otio.schema.ExternalReference(target_url=str(media_path))
                otio_clip = otio.schema.Clip(
                    name=clip.get("id", "clip"), media_reference=media_ref,
                    source_range=otio.opentime.TimeRange(
                        start_time=otio.opentime.RationalTime(float(clip.get("source_in", 0)) * fps, fps),
                        duration=otio.opentime.RationalTime(duration * fps, fps)))
                otio_clip.metadata["motionforge"] = {k: v for k, v in clip.items() if k not in {"source", "asset_source"}}
                track.append(otio_clip)
                cursor = start + duration
            if cursor < project_duration:
                gap_duration = project_duration - cursor
                track.append(otio.schema.Gap(source_range=otio.opentime.TimeRange(
                    start_time=otio.opentime.RationalTime(0, fps),
                    duration=otio.opentime.RationalTime(gap_duration * fps, fps))))
            timeline.tracks.append(track)
    otio.adapters.write_to_file(timeline, args.out)
    print(f"OTIO exported: {args.out}")
    return 0


def build_parser():
    p = argparse.ArgumentParser(prog="motionforge", description="Agent-first post-production orchestration")
    p.add_argument("--version", action="version", version=f"MOTIONFORGE {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("doctor", help="Check local runtime dependencies")
    s.set_defaults(func=command_doctor)

    s = sub.add_parser("analyze", help="Probe and analyze source footage")
    s.add_argument("input"); s.add_argument("--out"); s.add_argument("--scene-threshold", type=float, default=0.28)
    s.add_argument("--sample-interval", type=float, default=2.0); s.add_argument("--thumb-width", type=int, default=320); s.add_argument("--columns", type=int, default=4)
    s.set_defaults(func=command_analyze)

    s = sub.add_parser("motion-analysis", help="Estimate global optical flow (optional OpenCV)")
    s.add_argument("input"); s.add_argument("--interval", type=float, default=0.5); s.add_argument("--max-width", type=int, default=640); s.add_argument("--out")
    s.set_defaults(func=command_motion)

    s = sub.add_parser("beat-analysis", help="Estimate musical beat candidates (optional librosa)")
    s.add_argument("input"); s.add_argument("--max-seconds", type=float); s.add_argument("--out")
    s.set_defaults(func=command_beats)

    s = sub.add_parser("transcribe", help="Generate a word-timed transcript via installed WhisperX")
    s.add_argument("input"); s.add_argument("--out-dir", required=True); s.add_argument("--model", default="large-v3"); s.add_argument("--language")
    s.set_defaults(func=command_transcribe)

    s = sub.add_parser("plan", help="Create a starter edit-plan from analysis markers")
    s.add_argument("project"); s.add_argument("--style", default="editorial-premium")
    s.set_defaults(func=command_plan)

    s = sub.add_parser("validate", help="Validate edit-plan structure and license metadata")
    s.add_argument("plan"); s.set_defaults(func=command_validate)

    s = sub.add_parser("build-overlay", help="Generate a transparent HyperFrames overlay project")
    s.add_argument("plan"); s.add_argument("--out", required=True); s.set_defaults(func=command_hf_project)

    s = sub.add_parser("render-overlay", help="Render transparent overlay with HyperFrames")
    s.add_argument("project"); s.add_argument("plan"); s.add_argument("--out", required=True); s.set_defaults(func=command_render)

    s = sub.add_parser("composite", help="Composite an alpha overlay over the original footage")
    s.add_argument("source"); s.add_argument("overlay"); s.add_argument("--out", required=True); s.add_argument("--crf", type=int, default=18); s.add_argument("--preset", default="medium")
    s.set_defaults(func=command_composite)

    s = sub.add_parser("qc", help="Probe an output and compare it with an expected profile")
    s.add_argument("input"); s.add_argument("--expected"); s.add_argument("--out"); s.set_defaults(func=command_qc)

    s = sub.add_parser("research", help="Search developer, model, asset, and patent catalogs")
    s.add_argument("provider", choices=["all", "github", "gitlab", "codeberg", "huggingface", "openverse", "polyhaven", "pexels", "pixabay", "patents", "arxiv"])
    s.add_argument("query"); s.add_argument("--limit", type=int, default=12); s.add_argument("--kind", choices=["models", "datasets", "spaces", "images", "audio", "videos", "photos"], default="models")
    s.add_argument("--topic", choices=["agentic_video_editing", "motion_event_effects", "audio_visual_sync", "transcript_graphics", "render_cache", "audio_ducking", "auto_reframing", "asset_retrieval", "motion_graphics"]); s.add_argument("--out")
    s.set_defaults(func=command_research)

    s = sub.add_parser("state-show", help="Show or initialize project workflow state")
    s.add_argument("project")
    s.set_defaults(func=command_state_show)

    s = sub.add_parser("state-transition", help="Advance project through its gated production state graph")
    s.add_argument("project")
    s.add_argument("target")
    s.add_argument("--actor", default="agent")
    s.add_argument("--note", default="")
    s.add_argument("--qc-critical-count", type=int)
    s.add_argument("--rights-commercial-ready", dest="rights_commercial_ready", action="store_const", const=True)
    s.add_argument("--rights-not-ready", dest="rights_commercial_ready", action="store_const", const=False)
    s.set_defaults(rights_commercial_ready=None, func=command_state_transition)

    s = sub.add_parser("rights-check", help="Check rights ledger completeness and commercial-use review state")
    s.add_argument("input", help="rights_ledger.json")
    s.add_argument("--out")
    s.set_defaults(func=command_rights_check)

    s = sub.add_parser("inspect-github", help="Inspect repository metadata/tree signals without cloning")
    s.add_argument("repository", help="OWNER/REPOSITORY")
    s.add_argument("--out")
    s.set_defaults(func=command_inspect_github)

    s = sub.add_parser("score-shots", help="Rank pre-analysed shots with profile-aware utility scoring")
    s.add_argument("input", help="JSON file with shots and normalized signals")
    s.add_argument("--profile", choices=["ad", "tutorial", "music_promo", "portfolio"], default="ad")
    s.add_argument("--select", type=int, default=0, help="Optional maximum diverse shortlist size")
    s.add_argument("--out")
    s.set_defaults(func=command_score_shots)

    s = sub.add_parser("rhythm-map", help="Rank proposed edit points against beats, speech and visual peaks")
    s.add_argument("input", help="JSON file with candidates/beats/speech_boundaries/visual_peaks")
    s.add_argument("--radius", type=float, default=0.35)
    s.add_argument("--out")
    s.set_defaults(func=command_rhythm)

    s = sub.add_parser("cache-update", help="Update dependency graph cache and report selective invalidation")
    s.add_argument("project"); s.add_argument("graph"); s.set_defaults(func=command_cache)

    s = sub.add_parser("export-otio", help="Export a plan to OpenTimelineIO")
    s.add_argument("plan"); s.add_argument("--out", required=True); s.set_defaults(func=command_otio)
    return p


def main():
    args = build_parser().parse_args()
    try:
        return args.func(args)
    except KeyboardInterrupt:
        print("Interrupted", file=sys.stderr); return 130
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr); return 1

if __name__ == "__main__":
    raise SystemExit(main())
