"""Optional local MCP server. Install with: pip install 'motionforge[mcp]'"""
from pathlib import Path
from motionforge.core.probe import probe_media
from motionforge.core.project import create_project
from motionforge.core.scenes import detect_candidate_changes
from motionforge.core.frames import extract_contact_sheet
from motionforge.core.audio import analyze_audio
from motionforge.core.timeline import create_starter_plan, load_and_validate
from motionforge.core.hyperframes import generate_hyperframes_project
from motionforge.core.composite import composite_alpha
from motionforge.core.quality import quality_report
from motionforge.core.scoring import rank_shots, select_diverse_shots
from motionforge.core.rhythm import rank_edit_points
from motionforge.core.rights import validate_rights_ledger
from motionforge.core.state import create_workflow_state, transition_workflow
from motionforge.core.motion import analyze_global_motion
from motionforge.core.beats import analyze_beats
from motionforge.core.transcribe import transcribe_with_whisperx
from motionforge.research.papers import search_arxiv
from motionforge.research.bundle import research_everywhere
from motionforge.research.github import search_repositories, inspect_repository
from motionforge.research.gitlab import search_gitlab
from motionforge.research.codeberg import search_codeberg
from motionforge.research.stock import search_pexels, search_pixabay
from motionforge.research.huggingface import search_hub
from motionforge.research.assets import search_openverse, search_polyhaven
from motionforge.research.patents import build_google_patents_search

try:
    from mcp.server.fastmcp import FastMCP
except ImportError as exc:
    raise SystemExit("MCP SDK missing. Install: pip install 'motionforge[mcp]'") from exc

mcp = FastMCP("MOTIONFORGE Local Post-Production")

@mcp.tool()
def media_probe(path: str) -> dict:
    """Read media metadata using ffprobe without changing the source."""
    return probe_media(path)

@mcp.tool()
def create_editing_project(source: str, output_dir: str) -> dict:
    """Create a read-only-source project workspace."""
    return create_project(source, output_dir)

@mcp.tool()
def analyze_footage(source: str, output_dir: str, sample_interval: float = 2.0) -> dict:
    """Run scene-change candidates, contact-sheet extraction and basic audio analysis."""
    project = create_project(source, output_dir)
    candidates = detect_candidate_changes(source)
    from motionforge.core.utils import write_json
    write_json(Path(output_dir) / "analysis" / "scene_candidates.json", {"candidates": candidates, "warning": "Review; these are not definitive cuts."})
    sheet = extract_contact_sheet(source, Path(output_dir) / "analysis" / "contact_sheet.jpg", sample_interval)
    audio = analyze_audio(source, project["media"]["has_audio"])
    write_json(Path(output_dir) / "analysis" / "audio_report.json", audio)
    return {"project": project, "change_candidates": candidates, "contact_sheet": sheet, "audio": audio}

@mcp.tool()
def draft_edit_plan(project_dir: str, style: str = "editorial-premium") -> dict:
    """Create a draft plan. It is not approved for rendering until the director agent fills it."""
    plan = create_starter_plan(project_dir, style)
    return {"plan": plan, "validation_errors": []}

@mcp.tool()
def validate_edit_plan(plan_path: str) -> dict:
    """Validate timeline ranges, track IDs and asset license status."""
    plan, errors = load_and_validate(plan_path)
    return {"valid": not errors, "errors": errors, "project_id": plan.get("project_id")}

@mcp.tool()
def create_overlay_project(plan_path: str, output_dir: str) -> dict:
    """Generate HTML/CSS/GSAP project for transparent overlay rendering."""
    path = generate_hyperframes_project(plan_path, output_dir)
    return {"project_dir": str(path), "next_command": "npm exec -- hyperframes lint && npm exec -- hyperframes inspect --json && npm exec -- hyperframes render --format webm --output overlay.webm"}

@mcp.tool()
def composite_overlay(source: str, overlay: str, output: str) -> dict:
    """Composite alpha overlay on the original; final video will be encoded."""
    path = composite_alpha(source, overlay, output)
    return {"output": str(path), "source_preserved": True}

@mcp.tool()
def quality_check(path: str, expected_profile: dict | None = None) -> dict:
    """Check output metadata against the expected format and duration."""
    return quality_report(path, expected_profile)

@mcp.tool()
def research_repositories(query: str, limit: int = 10) -> list[dict]:
    """Search GitHub repositories; never auto-clones or executes results."""
    return search_repositories(query, limit)

@mcp.tool()
def research_models(query: str, kind: str = "models", limit: int = 10) -> list[dict]:
    """Search Hugging Face models/datasets/spaces and return license tags."""
    return search_hub(query, kind, limit)

@mcp.tool()
def research_assets(query: str, provider: str = "openverse-images", limit: int = 10) -> list[dict]:
    """Search rights-aware asset metadata; final license clearance is per item."""
    if provider == "polyhaven": return search_polyhaven(query, limit)
    return search_openverse(query, "audio" if provider == "openverse-audio" else "images", limit)

@mcp.tool()
def research_patents(query: str, topic: str | None = None) -> dict:
    """Build Google Patents research query. Results require jurisdiction-specific review."""
    return build_google_patents_search(query, topic)

if __name__ == "__main__":
    mcp.run()


@mcp.tool()
def analyze_global_motion_vectors(source: str, interval_seconds: float = 0.5, max_width: int = 640) -> dict:
    """Estimate global optical-flow activity with OpenCV; not object tracking."""
    return analyze_global_motion(source, interval_seconds, max_width)

@mcp.tool()
def analyze_music_beats(source: str, max_seconds: float | None = None) -> dict:
    """Estimate beat and onset candidates with optional librosa; suggestions only."""
    return analyze_beats(source, max_seconds)

@mcp.tool()
def transcribe_word_timed_audio(source: str, output_dir: str, model: str = "large-v3", language: str | None = None) -> dict:
    """Run installed WhisperX CLI for word-timed transcript; requires local setup."""
    return transcribe_with_whisperx(source, output_dir, model, language)

@mcp.tool()
def research_papers(query: str, limit: int = 10) -> list[dict]:
    """Search arXiv preprints; review evidence, code and license before adoption."""
    return search_arxiv(query, limit)

@mcp.tool()
def research_every_catalog(query: str, limit: int = 8) -> dict:
    """Search GitHub, Hugging Face, arXiv, Openverse, Poly Haven and patent portals in parallel. Results are not auto-installed."""
    return research_everywhere(query, limit=limit)


@mcp.tool()
def inspect_github_repository(repository: str) -> dict:
    """Inspect repository metadata and test/CI path hints without cloning or executing it."""
    return inspect_repository(repository)

@mcp.tool()
def search_gitlab_projects(query: str, limit: int = 10) -> list[dict]:
    """Search public GitLab projects and return metadata/license hints."""
    return search_gitlab(query, limit)

@mcp.tool()
def search_codeberg_repositories(query: str, limit: int = 10) -> list[dict]:
    """Search Codeberg public repositories; per-project license review remains required."""
    return search_codeberg(query, limit)


@mcp.tool()
def rank_editorial_shots(shots: list[dict], profile: str = "ad", shortlist: int = 0) -> dict:
    """Rank pre-analysed shot signals; this does not run visual perception."""
    result = {"ranked": rank_shots(shots, profile), "profile": profile}
    if shortlist > 0:
        result["diverse_selection"] = select_diverse_shots(shots, profile=profile, limit=shortlist)
    return result

@mcp.tool()
def rank_rhythm_edit_candidates(payload: dict, radius_seconds: float = 0.35) -> list[dict]:
    """Rank cut candidates using beats, speech boundaries and visual peaks; review required."""
    return rank_edit_points(payload.get("candidates", []), beats=payload.get("beats", []),
                            speech_boundaries=payload.get("speech_boundaries", []),
                            visual_peaks=payload.get("visual_peaks", []), radius_seconds=radius_seconds)

@mcp.tool()
def check_asset_rights_ledger(path: str) -> dict:
    """Check rights-ledger completeness and commercial-use review state; not legal clearance."""
    return validate_rights_ledger(path)


@mcp.tool()
def search_stock_footage(query: str, provider: str = "pexels", kind: str = "videos", limit: int = 10) -> list[dict]:
    """Search Pexels/Pixabay with user-provided API keys; no automatic downloads."""
    if provider == "pexels":
        return search_pexels(query, kind if kind in {"videos", "photos"} else "videos", limit)
    if provider == "pixabay":
        return search_pixabay(query, kind if kind in {"videos", "images"} else "videos", limit)
    raise ValueError("provider must be pexels or pixabay")


@mcp.tool()
def get_workflow_state(project_dir: str) -> dict:
    """Read or initialize the project's production state graph."""
    return create_workflow_state(project_dir)

@mcp.tool()
def advance_workflow_state(project_dir: str, target: str, actor: str = "agent", note: str = "", qc_critical_count: int | None = None, rights_commercial_ready: bool | None = None) -> dict:
    """Advance only through permitted workflow transitions and approval gates."""
    return transition_workflow(project_dir, target, actor=actor, note=note, qc_critical_count=qc_critical_count, rights_commercial_ready=rights_commercial_ready)
