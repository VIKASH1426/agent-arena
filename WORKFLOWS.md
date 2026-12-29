# Workflow competition (optional)

Open a normal PowerShell window outside both agent sessions.

    cd "$HOME\AgentArena"
    $py = ".\.venv\Scripts\python.exe"
    & $py workflows.py prepare
    $id = Read-Host "Paste the printed match ID"
    & $py workflows.py claude $id
    & $py workflows.py studio $id
    & $py workflows.py score $id
    Start-Process ".\workflow-runs\$id\results.html"

Run one line at a time.

1. Prepare checks the CLI logins, creates a fresh local Git folder and provisions
   a managed Studio 6 project with one Build task. No model starts. Keep the ID.
2. Claude starts only after RUN. Use your normal interactive permissions.
   Answer planning questions within PROJECT.md, keep the single HTML deliverable,
   review the lane and handle approvals yourself. Local tests and workflow files
   can stay in the project. Require successful automated checks and wf.py close
   (local checkpoint). Exit Claude. If interrupted, use claude --resume from
   the Claude folder listed in match.json. Never bypass a refusal.
3. Studio opens an isolated dashboard. Select Arena Signal Desk, find the
   Build card and click Run once. This uses Codex. Keep the original goal,
   defaults and one-job cap. Wait for Review, inspect the result and use
   Details > Accept with genuine evidence. Syntax is partial for HTML.
   Never open submission HTML in your personal browser. Close the dashboard
   tab and press Enter in PowerShell after the worker finishes.
4. Score runs no models. It requires Claude's closed story, current passing
   checks and committed file plus Studio's accepted job and matching file
   hash. Both files are frozen before the same eight sandboxed browser checks.
   Private results and evidence are under workflow-runs\ID. No peer reviews
   or repair in this track. A failed or incomplete workflow stays incomplete.

The direct baseline is Start.cmd option 3. It uses restricted CLI builds and
cross-reviews. Existing local hooks or instructions may still affect it.
Workflow mode uses Claude Code interactively and Vikash Studio 6's actual
project manager and local worker. Studio 6 forbids delegation within a Build.
Studio 4's VS Code handoff is separate and is not automated here.
No automatic fallback. Claude may use many calls. Studio caps jobs, not tokens.
Check both plans and any paid extra usage settings before launching.

Workspace paths are recorded in workflow-runs\ID\match.json. The two private
work folders under your user folder stay available for inspection. Do not
point either provider at Arena, the other project, or the independent tests.
Use trusted configurations only. Workflow-native tools and local checks have
their normal permissions. Separate folders do not provide OS isolation.
