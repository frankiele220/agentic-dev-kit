# Agent development workflow

Project-agnostic conventions for working on this codebase with Claude Code (or any
agentic coding tool that reads `AGENTS.md`). Copy this file into a new project and adapt
the placeholders (marked `<...>`) to that project's stack, repos and task tracker.

## Write a plan before implementing medium-to-major changes

Before implementing any **medium or larger** change, write a plan document into the
project's `plans/` folder, then implement against it.

- **When:** multi-file changes, new components/features, refactors, schema/data changes,
  anything touching shared components or several pages. Skip it for trivial one-liners,
  copy tweaks, and pure bug-fixes.
- **Where:** a **folder per plan** inside `plans/`, containing `plan.md`. Diagrams,
  exports and any other supporting files go in that same folder.
- **Naming:** `YYMMDD-<task-id>-kebab-title/` when the work has a ticket. When there is
  **no** ticket, use `YYMMDD-NN-kebab-title/`, where `NN` continues the highest existing
  `NN` in that `plans/` folder. On a collision (parallel sessions), split the number —
  rename to `NN.1`, `NN.2`, … (earliest to land on the default branch takes `.1`) rather
  than renumbering into a free slot, since that would invalidate commit messages, PR
  bodies and code comments already pointing at the old number.
- **Format — story first, technical notes last.** Link the ticket at the top. In this order:
  1. **User Story** — As a / I want / So that.
  2. **Acceptance Criteria** — a table: `AC Name` | `Given` | `When` | `Then`, `AC Name`
     formatted `AC1 - <AC Name>`.
  3. **Not in scope** — including anything consciously deferred.
  4. **Only when needed:** **Business Rules** (judgement calls stated explicitly, so they
     can be accepted or overruled before code is written: these are the decisions
     needing sign-off), **Design**, **User Flow**, **Data Requirements**.
  5. **Technical Notes** —
     - **Context:** exact `file:line` citations, not narrative.
     - **Files:** every file touched: the change and *why*. Include files deliberately
       left **unchanged** and the reason — that's usually the riskiest judgement call.
       Note whether a migration is needed.
     - **Verification:** a table of checks, stating plainly which ones **actually ran**
       and which are still pending. Never imply a check passed when it wasn't run.
  - **Write it in the ticket's language, labels included.** A Vietnamese plan uses Câu
    chuyện người dùng (Ai / Muốn gì / Để làm gì), Tiêu chí nghiệm thu (`Tên tiêu chí` |
    `Cho trước` | `Khi` | `Thì`, rows `TC1 - …`), Ngoài phạm vi, Quy tắc nghiệp vụ, Thiết
    kế, Luồng người dùng, Dữ liệu cần, Ghi chú kỹ thuật.
  - **Keep it short — around 80 lines.** Long investigation narrative belongs in its own
    plan folder, linked from this one.
- **Flow:** present the plan and get the user's go-ahead before (or alongside) starting
  implementation, unless they've already said to proceed.
- **Ship the plan with the branch it describes** (adapt if your project instead wants
  plans committed to the default branch immediately as low-risk doc-only PRs — pick one
  convention and state it here, don't leave it ambiguous).

## Division of labor: orchestrator vs. implementation agents

For a project with backend/frontend code (not a static deliverable), once work moves past
the plan stage:

- **The orchestrator stays hands-off application code.** Design the approach, write the
  plan, dispatch a subagent for every file edit — however small — review each diff, and
  independently re-run typecheck/lint/build/tests yourself rather than trusting an
  agent's self-report. Reserve direct edits in the main session for memory, plan docs,
  and orchestration itself.
- **Pick the agent that fits the work.** A role that inherits the current conversation
  context is for research/prep genuinely needing that context; dedicated implementation
  roles (e.g. `product-manager` → `business-analyst` → `system-architect` →
  `ui-designer` → `api-engineer`/`backend-engineer`/`frontend-engineer`/`mobile-engineer` →
  `test-engineer` → `code-reviewer` → `qc-engineer` → `devops-engineer` →
  `release-manager`, adapt names to what's actually configured) start
  with zero context — a dispatch must name exact files, line numbers, and the reasoning,
  not just "fix the bug in the screenshot."
- **Design gets its own stage** when there's a UI: a visual mockup pass between the plan
  and task breakdown, sign-off on the look before tasks get sliced.
- **Ship every change the same way**, however small: branch → commit → push → open a PR
  → watch CI → merge and delete the branch on green → pull the default branch → watch
  the deploy → verify the live app/output.
- **Branch names**: pick one prefix convention (e.g. `feat/<task-id>-<kebab-name>`) and
  use it for everything, including doc-only changes — don't invent per-type prefixes.
  Get the name right **before the first push**: renaming a branch that already has an
  open PR closes the PR on most hosts instead of retargeting it.
- **Database writes are operator-only.** Agents may write and verify migration/import
  scripts, but only against a disposable scratch copy of the database — never real data,
  local dev or production. The human runs the real migration by hand: stop the app, back
  up with a timestamp, run it, check row counts and foreign keys, restart.
- **Verify independently, always.** Re-read every diff and re-run the checks yourself
  rather than taking a subagent's report at face value.

## Task-tracker status transitions

If the project's task tracker has a staged pipeline (e.g. `To Do → In Progress → In
Review → Ready for QC → Verified → Ready for Production → In Production → Done`), when
updating a task's status:

- **Set `In Progress` as soon as active work starts** — don't leave a task at `To Do`
  while work is actually happening.
- **Move through every intermediate stage in order**, one update per stage, rather than
  jumping straight from the current status to the target. The activity/history log
  should read as a sensible progression, not a single jump.
- **Stop before the terminal "done" status until there is real evidence the change is
  live.** Code merged to the default branch (and config synced, if applicable) is not
  the same as verified-in-the-running-app. A task closes with a comment carrying the
  update plus attached evidence (a screenshot of the real result, not a description of
  it) — not a status flip alone.
- If a task's real state doesn't map cleanly onto the pipeline (explicitly deferred,
  blocked, never started), leave it at whatever status is accurate rather than forcing
  it through stages it hasn't reached.

Adapt the exact pipeline stages and the tracker's API details to whatever tool the
project actually uses; this section documents the *shape* of the rule, not a specific
tool's schema.

## Git worktrees for parallel work

When asked to work on something while other work is in progress in the main checkout (or
when explicitly told to use a worktree), create an isolated worktree rather than touching
the shared checkout — the user's local dev stack may be pointed at whatever's checked out
there. Ask before assuming a worktree is wanted; default to no worktree unless there's a
genuine parallel-work need.

## Verify claims, don't inherit assumptions

Before building on a "fact" from earlier research (yours or a subagent's) that a real
production entity (a record, a config resolution path, a running behavior) works a
certain way, **verify it directly against the real system** if the cost of being wrong is
high — a read-only query against a couple of real examples is cheap insurance against
building an entire feature on a wrong premise inferred from static file reading alone.
