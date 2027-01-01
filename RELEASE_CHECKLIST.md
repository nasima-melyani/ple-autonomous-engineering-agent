# Release checklist

## Harness
- [ ] Restore and inspect engineering_core.py.
- [ ] Wire engineering_calculate, engineering_verify, and engineering_units.
- [ ] Worker has calculation/unit tools; Verifier has verification/unit tools only.
- [ ] Planner remains read-only.
- [ ] MCP direct and search modes pass regression tests.
- [ ] Preserve official taskbridge.py, requirements.txt, and valid submission.yaml.
- [ ] Compile all Python files and remove secrets/caches.

## Official PLE evaluation
- [ ] uv run python -m kit check ../ple-agent
- [ ] uv run python eval/run.py ../ple-agent
- [ ] uv run python -m kit artifacts ../ple-agent
- [ ] Inspect and commit the unpacked artifacts/ directory.

## Kaggle writeup
- [ ] Add repository URL and full 40-character commit SHA.
- [ ] Include required cover image and three figures.
- [ ] Address all five rubric criteria within the word limit.
- [ ] Report only actually executed results.
