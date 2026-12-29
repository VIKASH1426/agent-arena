# Agent Arena • Windows setup

Open this folder by itself. Do not change the two workflow installations, account settings or existing repositories. This pilot uses both CLIs directly. No provider credentials are collected by Arena. The CLIs use their current account and environment. Confirm the intended account type with the owner before live use. Do not assume that API billing is disabled.

Doctor also checks Claude subscription and Codex ChatGPT status and refuses common API overrides. It cannot check remaining quotas, paid overages or every custom configuration. For the separate workflow track see [WORKFLOWS.md](WORKFLOWS.md). Its local integration tests use the installed Claude scripts, Git, Studio 6 and an offline uv Python 3.12+ in disposable work folders. Run .\.venv\Scripts\python.exe verify_workflows.py after setup.

1. Run py -3 --version (Python 3.11+). If needed use an existing supported python.exe. Run py -3 verify.py. If the launcher cannot find Python, use the venv below.
2. In this folder run these commands in PowerShell. Reuse an existing working local venv. No administrator permissions or policy changes are needed.

    py -3 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install "playwright>=1.48,<2"
    .\.venv\Scripts\python.exe arena.py doctor
    .\.venv\Scripts\python.exe smoke.py

3. Browser checks prefer installed Edge on Windows. If needed run .\.venv\Scripts\python.exe -m playwright install chromium and retry. Keep browser sandboxing enabled. smoke.py uses an isolated internal HTML fixture and verifies success and failure detection without AI calls.
4. Check that the official claude and codex CLIs are on PATH. Use claude --version, codex --version and local help to confirm flags in arena.py. If missing, prefer official user-scope installations when authorized. Restart the terminal after PATH changes. Let the owner handle sign-in. Never read auth files, expose tokens or bypass permissions. IDE extensions alone may not put either command on PATH. Run doctor again.
5. Run .\.venv\Scripts\python.exe arena.py simulate --open and confirm the report is labelled SIMULATION. Do not initiate a paid or live match during setup. Report readiness, failures and exact location of Start.cmd. Fix local compatibility errors without weakening isolation or assertions.
