# PLE Autonomous Engineering Agent

Development repository for an agent harness targeting Google's Physical-Engineering's Last Exam (PLE).

## Current release status

This repository is being assembled. The latest inspected Kaggle working copy has a working MCP manager and serve.py, but the Engineering module engineering_core.py was absent and the native Engineering tools were not wired into solve(). Therefore, Engineering is not yet release-ready.

Local simulated tests reported during development:
- MCP V8: 29/29
- V9.9 dispatch: 8/8
- V9.11 agent/MCP cycle: 8/8
- V9.12.8 manager regression: 13/13
- V9.12.9 MCP error recovery: 3/3

These are local simulations, not official PLE benchmark results.

## Development notebook

See [PLE_Autonomous_Agent_Development.ipynb](PLE_Autonomous_Agent_Development.ipynb) for environment inspection, starter comparison, static audit, compile checks, and gated official evaluation steps.

## Expected release contents

- Official starter-compatible serve.py and taskbridge.py
- requirements.txt and submission.yaml
- Engineering calculation and independent verification module
- MCP discovery/dispatch manager
- LICENSE
- Officially generated and validated artifacts/ directory

## Official validation

Run from the root of the official PLE repository, after the harness is complete:

    uv run python -m kit check ../ple-agent
    uv run python eval/run.py ../ple-agent
    uv run python -m kit artifacts ../ple-agent

Commit the complete harness and the generated, unpacked artifacts/ directory together. Do not describe simulated tests as official evaluation.

## Safety and reproducibility

- Preserve official TaskBridge code unless a compatibility issue is demonstrated.
- Never commit API keys, credentials, private task data, or local environment files.
- Keep a clear distinction between unit/simulation tests and official benchmark evaluation.
- Engineering outputs require qualified human review before real-world use.
