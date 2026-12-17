# Engineering rules

Eleven rules for every project and every session. Project-specific rules live in the repo's `AGENTS.md`.

## 1. Write a plan before any medium-or-larger change
**Write `plans/YYMMDD-<task-id>-<kebab-title>/plan.md` before you implement; get a go-ahead first.**
Medium or larger means multi-file, new feature, refactor, schema change, or shared components. Skip it for one-liners, copy tweaks and pure bug fixes. With no ticket, use `YYMMDD-NN-<kebab-title>`. Link the ticket at the top. Keep it near 80 lines, story first and technical notes last, in this order:
1. User story: As a / I want / So that.
2. Acceptance criteria table: `AC Name` | `Given` | `When` | `Then`, rows named `AC1 - <AC Name>`.
3. Not in scope.
4. Only when needed: Business Rules (these hold the decisions needing sign-off), Design, User Flow, Data Requirements.
5. Technical Notes: context with exact `file:line`; a files table (each file touched, the change, and why, including files left unchanged on purpose and whether a migration is needed); a verification table (which checks ran, which are pending).
When the change reproduces a sample (a paper form, an existing report), preview it on a local copy of real data before writing code, and settle every difference with the human in one table, one proposal per row. A small change (one screen or output, no schema change) carries its plan in the code PR, not a plan-only PR.
A plan written in the ticket's language uses that language's labels throughout, e.g. Vietnamese: Câu chuyện người dùng (Ai / Muốn gì / Để làm gì), Tiêu chí nghiệm thu (`Tên tiêu chí` | `Cho trước` | `Khi` | `Thì`, `TC1 - …`), Ngoài phạm vi, Quy tắc nghiệp vụ, Thiết kế, Luồng người dùng, Dữ liệu cần, Ghi chú kỹ thuật.

## 2. Write American English everywhere
**Code comments, commits, PR text, docs, tickets and UI copy use American English.**
A plan or ticket written in the team's own language (rule 1) stays in that language; any English in it is American.
-ize/-yze (organize, analyze), -or (color, behavior), -er (center), single l (labeled, canceled, modeling), plus defense, license, catalog, fulfill, gray; while not whilst, toward not towards. Dates in prose: October 14, 2026. Grep outward-facing drafts for `labelled|behaviour|organis|colour|centre|cancelled|whilst|licence` before posting; comments on many trackers cannot be edited.

## 3. Branch as `feat/<task-id>-<name>`; ask before every push
**Use `feat/<task-id>-<kebab-name>` and only `feat/`; never push to the default branch.**
Take the task id from the ticket; ask if there is none. Get the name right before the first push, because renaming a branch with an open PR closes the PR. Open a PR for every change. Commit locally freely; ask the human before each `git push`. For a change that can run, that ask is gate 1 of rule 11: the approved local release note.

## 4. The orchestrator delegates code edits and verifies for itself
**The orchestrating agent designs, plans, dispatches and reviews; a subagent makes every application-code edit.**
Direct edits in the main session are for plan docs, memory and orchestration. Brief each subagent with exact files, line numbers and the reasoning, since it starts with no context. Review each diff, and re-run typecheck, lint, build and tests yourself; an agent's self-report is not evidence.

## 5. Propose the model per task and wait for OK
**Before dispatching work, state which model each task will run on and why, then wait for the human's go-ahead.**
Reserve the strongest model for risky parts (migrations, security, cross-cutting design); routine edits, searches and data pulls go to a cheaper one.
Name the role and model on every task-list step; none is left blank. A delegated step names the agent type (`Code + tests: backend-engineer (Sonnet)`). A step the orchestrator does itself names the role it plays and says so (`Re-run tests: qc-engineer (main session, Opus)`), so a label never implies a subagent did the work. "Orchestrator" is never a step's role: push, PR, CI, merge, deploy and live checks are `devops-engineer`. The human's approval gates (rule 11) are never task-list steps: ask for each one in the end-of-turn question (in the Claude desktop app, `wrap_up`'s question and buttons), so the list never holds a step waiting on the human.
Pin the whole pipeline as the task list from the first dispatch, future stages included, and keep it current while subagents run, so the human sees at a glance what is running and on which model; what waits on them is the end-of-turn question.
Close the list in the same turn the work ends, every turn, even a one-line reply to a background event: before the closing message, mark every remaining step done explicitly (in the Claude desktop app, `update_plan` with `done`, then `wrap_up`; `wrap_up` alone does not close a step), so no step is left in progress. A step left open keeps its timer running and looks like a hung session; this happened across many sessions before the rule (December 17, 2026: a finished step showed 2h48m, and the same day a human approval step was left open after the merge it approved).

## 6. Real database writes are operator-only
**Agents write and test migration or import scripts only against a disposable copy; a human runs the real one.**
Copy SQLite with `sqlite3 db ".backup copy"`, never `cp` (it can drop data still in the WAL file). Never point a test runner at the real dev or production database; check which DB a command targets before running it. The operator's run: stop the app, back up with a timestamp, run, check row counts and foreign keys, restart.

## 7. Check memory before heavy jobs
**Before a large build, test suite, image build or several agents at once, check memory; do not start above ~4 GB used swap.**
macOS: `sysctl vm.swapusage` and `memory_pressure`. Linux: `free -h`. Run one heavy build at a time across all sessions, using the project's build lock if it has one. Prefer the lighter build (no minify, capped heap) and run the type check separately. Never bypass a memory gate or raise its thresholds unless the human asks for that run; after an out-of-memory abort, free memory and run once, not blindly again.

## 8. Worktrees live inside the repo
**Create worktrees at `<repo>/.claude/worktrees/<name>`, list that path in `.git/info/exclude`, and run `git worktree remove` once the branch is merged.**
One task, one worktree; never switch branches in the main checkout.

## 9. Report honestly; keep PHI and secrets out
**State what actually ran and what did not; never imply a check passed when it was not run.**
Use a verification table with a "not checked" line. Keep personal health information, credentials and tokens out of files, logs, screenshots, commits and tickets. Blur sensitive regions in screenshots (gaussian blur, then inspect the result by eye) before sharing anywhere, and check that env files are git-ignored before staging.

## 10. Consult the advisor at three checkpoints
**When an advisor model is configured, consult it before locking a plan, after the same error twice, and before calling a task done.**
Make the deliverable durable (saved, committed) before the final consult.

## 11. Ship through two approval gates, with a release note at each end
**Show the change running locally before any push, and get a separate approval before merge and deploy.**
A release note is a slide-style PDF: a cover page, then screenshots with numbered red boxes and short callouts.
1. When code and tests are done, run the app on localhost against a local copy of the data, never real data (rule 6).
2. Click through the change at localhost and take screenshots (blur sensitive data, rule 9).
3. Build the **local** release-note PDF from those screenshots. For a small change (rule 1), skip the PDF and send 2–3 annotated screenshots in chat instead.
4. Send it and **wait for approval**. Do not push before that.
5. Push, open the PR, and **wait for approval** to merge and deploy; a push approval never covers merge or deploy.
6. Merge, deploy, and verify the live app.
7. Take screenshots on production and build the **production** release-note PDF.
Name any step you could not run in the note itself. A change with nothing to run (docs, plans, rules) skips steps 1–3 and 7 but keeps both approvals.
