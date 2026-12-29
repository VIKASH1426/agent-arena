# Agent Arena | Pilot 01 • Signal Desk

Extract this ZIP in a separate local folder outside both projects. See SETUP.md. Start.cmd offers offline simulation, doctor, live start, resume and optional repair. You can explore simulation immediately with Python. A real match costs usage on both accounts. Run from a normal Windows terminal rather than from inside either AI session.

## Choose a track

Start.cmd option 3 uses direct Claude Code and direct Codex. Option 6 displays [the workflow guide](WORKFLOWS.md) for interactive Claude engineering and Vikash Studio 6 builds. Workflow builds use their own approval processes, fresh work folders and the same independent browser suite. They are scored separately without CLI peer reviews. The following sections describe the direct baseline.

## Scope

This pilot benchmarks two CLI-driven builds and reviews of the same small project. It does not control your separate dashboards, install your custom workflows, or guarantee that any global agent, skill or hook will activate. Builders start in disposable folders. They receive identical instructions and the exact same PROJECT.md. Claude uses a restricted built-in file tool list and acceptEdits for its disposable build. Codex uses its workspace-write sandbox. Both reviewers receive the other entry's source and independent observations via stdin. Claude review has no built-in tools, and Codex review uses read-only mode. The runner does not send author labels to reviewers. With only two entrants authorship can be guessed.

Local configuration, trust, plan, model defaults, tools, caches and provider limits can differ. This is a comparison of these runs. Do not infer universal model rankings or equal costs. For a second trial use --reverse. Independent test cases are kept outside the job folders. Workspace separation is procedural, not a security boundary. Use only trusted local configurations in a disposable environment. For stronger isolation use separate OS accounts or VMs. Code and test evidence are intentionally shared with both providers during review. Use synthetic, non-confidential briefs only. Do not submit private repositories. No submission shell commands or packages are executed by Arena. Untrusted application JavaScript runs only in fresh sandboxed browser contexts with CSP and request interception. Avoid manually opening submission HTML in your personal browser.

## How it works

1. Start.cmd option 3, type RUN. Jobs execute sequentially. Two builds finish before either review. Each entry is a single index.html frozen by hash. Changing a frozen file prevents normal resume. Snapshots are hash checked, not write-protected. Each CLI launch is limited to ten minutes. There are no automatic retries.
2. Eight equally weighted browser checks run identically on both entries. They verify blank title handling, creation, reopening, combined filters, reload persistence, duplicate names, literal text and a narrow viewport. Check quality manually with screenshots. These tests cover a subset of the requirements.
3. Claude inspects Codex's submission and vice versa. Each can propose up to two new tests using the limited operations in REVIEW.md. Python executes those steps via Playwright against the other app. It never executes reviewer-generated scripts. Invalid review JSON falls back to text only. A peer failure is a hypothesis until reproduced. Only common checks count toward the displayed pass total. Review quality, accessibility and aesthetics separately.
4. Read runs/<id>/results.html and state.json. The report displays build and review time and available token fields under each entry. Review stats belong to the peer. Local report text is escaped. Keep results private. Missing usage is unknown. The status Complete means orchestration finished, even when acceptance checks failed.
5. Optional repair creates a new pair from the original brief, original source and each competitor's feedback. It runs the tests and both reviews again. Four additional CLI launches can be used. Original results remain intact.

## Controls

Use .venv/Scripts/python.exe instead of python below when using the virtual environment.

    python arena.py doctor
    python arena.py simulate --open
    python arena.py start --open
    python arena.py start --reverse --open
    python arena.py resume RUN-ID --open
    python arena.py repair RUN-ID --open

Ctrl+C stops the foreground run. Confirm child processes stopped. The progress file saves each completed stage. An interrupted CLI call consumes a start, and restarting that stage can incur usage again. Default cumulative cap is 4 starts per run. Explicitly choose --cap 5 on resume to authorize an extra attempt if a launch failed. Maximum 8. If active.lock remains after a crash, verify its process and any children have exited before removing that specific lock. Don't edit the brief or runner during a trial. The report may require refreshing while a job runs. An isolated browser worker has a 120-second timeout.

## Tailoring the pilot

Edit PROJECT.md before a new run to add a style direction or change the theme. Preserve all data-testid and behavior contracts. Other applications need corresponding checks.py, smoke.py and REVIEW.md changes. The optional Studio adapter requires the shared task including its instructions to fit in 5,000 characters.
