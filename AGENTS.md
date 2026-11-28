# Instructions for coding agents in this repository

1. Read `SYSTEM_PROMPT_AR.md` and all Arabic docs before changing architecture.
2. Treat the input video as immutable. Never write outputs to the source path.
3. Use `src/motionforge` as the Python package; keep new integrations behind adapters.
4. Do not download/clone/execute arbitrary GitHub projects without an explicit license/dependency/security review.
5. Keep model code, model weights, datasets and assets as separate license records.
6. Pin versions/commit SHAs for every integration used by a production render.
7. Add unit tests for new parsers, timeline math, cache invalidation and path handling.
8. Never expose API keys in logs, code, examples or commits.
9. Do not claim object tracking, semantic video understanding, LUFS compliance or selective frame rendering unless that exact feature ran and passed a test.
10. Prefer deterministic outputs and JSON manifests. Keep random seeds where applicable.
11. Do not auto-generate people, mascots, or visual elements that the creative brief did not request.
12. For each task, create a preview, run QC, and summarize limitations honestly.
