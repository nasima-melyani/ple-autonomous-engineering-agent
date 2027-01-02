# PLE Autonomous Engineering Agent

A plan–work–verify harness for Google's Physical-Engineering's Last Exam (PLE), based on the official `plan-verify` starter.

## Current release status

**Harness source assembled; official submission readiness is not yet established.** This branch contains the official starter files, a deterministic engineering calculation module, and a task-scoped MCP discovery/dispatch layer. It does not yet contain official PLE `artifacts/` from the 29 public development tasks.

Do not describe local unit tests or static checks as official PLE evaluation. The submission is ready only after the official evaluation runner has generated the required artifacts and `kit check` reports `ready to submit`.

## Architecture

- `serve.py`: official plan–work–verify loop, with engineering tools available to the worker and independent calculation verification available to the verifier.
- `taskbridge.py`: copied unchanged from the official PLE `plan-verify` starter; provides the evaluator protocol and MCP client.
- `engineering_core.py`: explicit-SI unit conversions and a small registry of transparent equations (force, pressure, kinetic energy, power, density, volumetric flow, Ohm's law, electrical power).
- `mcp/manager.py`: lazy discovery and dispatch through only the MCP servers declared by the evaluator in `session.mcp_servers`. No arbitrary MCP URLs are accepted.
- `tests/test_engineering_core.py`: local unit tests; these are not benchmark scores.
- `kaggle/PLE_Autonomous_Engineering_Agent_Submission.ipynb`: Kaggle build, audit, and official-evaluation workflow.
- `submission.yaml`, `requirements.txt`: official harness configuration and runtime dependencies.

## Engineering scope and limitations

The calculation registry is intentionally small and returns its equation, SI inputs, output unit, and assumptions. It does not implement building codes, load combinations, material design, safety factors, or professional sign-off. Treat it as a transparent arithmetic aid, not a certified engineering design system.

MCP calls are restricted to tools advertised by the selected task-provided MCP server. The worker discovers tools before calling them; planner and verifier remain read-only apart from the verifier's independent calculation tool.

## Local checks

From the harness root:

```bash
python -m compileall -q .
pip install -r requirements-dev.txt
pytest -q
```

These checks validate source syntax and the local calculation module only.

## Official PLE workflow

Use the official repository and its gated development set:

```bash
git clone https://github.com/google-research/ple.git
uv tool install harbor==0.20.0 --with websockets
# Accept the gated dataset terms and set HF_TOKEN.
# Configure the Google Cloud model proxy and the required environment variables.
uv run python -m kit check ../ple-agent
uv run python eval/run.py ../ple-agent
uv run python -m kit check ../ple-agent
```

The evaluation runner produces `artifacts/` for the 29 public dev tasks. Commit the harness and the generated, unpacked `artifacts/` directory together. The final readiness check must report `ready to submit`. Then push the commit and submit it through the Kaggle competition page.

See the official [PLE repository](https://github.com/google-research/ple) and its README for current requirements and model configuration.

## Source provenance

The following baseline files were copied from the official `google-research/ple` repository's `sample_submissions/plan-verify` directory:

| File | Upstream Git blob |
|---|---|
| `serve.py` | `926eaf50452a74804aed8c5a658bd6ec91f44601` |
| `taskbridge.py` | `26cc3d6cf8dbcaed859731ce9a6881f4ca8bfe40` |
| `requirements.txt` | `13ba6dbe5a230d71da63dd42ee49e86f580056dc` |
| `submission.yaml` | `7c501cac7d9517e725bae9471237e9ed5cf1fed0` |

The upstream files retain their Apache-2.0 notices. This project also includes original additions; see the repository license.

## Security

Never commit API keys, Hugging Face tokens, Google Cloud credentials, private task data, or local environment files. The harness relies on evaluator-provided model environment variables.
