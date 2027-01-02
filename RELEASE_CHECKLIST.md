# Release checklist

## Harness source (committed; execution still required)
- [x] Import the official PLE `plan-verify` starter files and preserve upstream TaskBridge.
- [x] Add deterministic SI engineering calculations and unit conversions.
- [x] Add independent calculation verification for the verifier role.
- [x] Add lazy MCP discovery and dispatch restricted to task-declared MCP servers.
- [x] Add local unit tests for the engineering calculation registry.
- [ ] Execute `python -m compileall -q .` in the Kaggle/runtime checkout.
- [ ] Execute `pytest -q` and inspect the complete output.
- [ ] Execute `uv run python -m kit validate ../ple-agent`.

## Official PLE evaluation (not yet run)
- [ ] Confirm Docker daemon and required resource capacity.
- [ ] Confirm gated Hugging Face dataset access and `HF_TOKEN`.
- [ ] Configure the permitted Google model proxy and judge access.
- [ ] Run `uv run python eval/run.py ../ple-agent` (all 29 public dev tasks).
- [ ] Inspect run results, exported files, and `artifacts/manifest.json`.
- [ ] Run `uv run python -m kit artifacts ../ple-agent`.
- [ ] Commit the unpacked `artifacts/` directory with the harness.
- [ ] Run `uv run python -m kit check ../ple-agent` and confirm exact final line: `ready to submit`.

## Kaggle submission
- [ ] Use the full 40-character GitHub commit SHA from the submission branch.
- [ ] Submit that commit through the official Kaggle competition page.
- [ ] Report only actually executed checks and benchmark results.
