# Agent Arena

[![tests](https://github.com/VIKASH1426/agent-arena/actions/workflows/tests.yml/badge.svg)](https://github.com/VIKASH1426/agent-arena/actions/workflows/tests.yml)

A small benchmark that gives two AI coding agents the same brief, then tests both results with the same browser checks.

## How it works

1. Claude Code and Codex each build the same small app from [PROJECT.md](PROJECT.md), in separate folders.
2. Each result is frozen by hash.
3. Eight identical Playwright checks run on both.
4. Each agent reviews the other's app and may propose two extra tests. Arena runs those as limited, predefined steps, never as generated scripts.
5. A local report shows check results, time and available token counts.

Only the shared checks count towards the score, so a persuasive review cannot win on its own.

## Try it without using any AI

Needs Windows and Python 3.11+.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install "playwright>=1.48,<2"
.\.venv\Scripts\python.exe arena.py simulate --open
```

A real match uses your own Claude and Codex accounts: see [SETUP.md](SETUP.md) and the [full guide](GUIDE.md).

## Tests

`python verify.py` (7 tests) and `python smoke.py`, which confirms the browser checks catch both good and broken apps. `verify_workflows.py` also needs Vikash Studio and my private Claude workflow scripts, so it will not run from a fresh clone.

## Limits

- One small task and one run each is a comparison of those runs, not a ranking of models.
- Folder separation is a convention, not a security sandbox.

Built with AI coding agents. I set the requirements, made the design decisions and approved the results.

## Licence

[MIT](LICENSE).
