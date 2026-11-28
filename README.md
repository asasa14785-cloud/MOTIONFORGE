# MOTIONFORGE

Agent-first, modular post-production orchestration for video editing, motion graphics, audio, compositing, asset research and quality control.

This repository is an initial working foundation, not a claim of a fully autonomous professional editor. It includes a Python CLI, optional MCP server, live research adapters, a license-aware source registry, an immutable-media project model, an edit-plan schema, an HTML/HyperFrames overlay generator, FFmpeg compositing, and a dependency-cache prototype.

See **[README_AR.md](README_AR.md)** and **[SYSTEM_PROMPT_AR.md](SYSTEM_PROMPT_AR.md)** for the full Arabic setup and agent instructions.

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\Activate.ps1
pip install -e ".[mcp,scene,otio]"
motionforge doctor
motionforge analyze input.mp4 --out projects/demo
motionforge plan projects/demo
motionforge research all "video editing motion graphics" --limit 8
```

Node.js 22+ and npm are required only for the optional HyperFrames overlay renderer.

## Safety

Source media is read-only. Tools and assets are not automatically cloned, executed or downloaded from unreviewed sources. Verify the license of each codebase, model checkpoint, sound, font and stock asset independently.
