---
name: scaffold-agent-workflow
description: Set up the AI-agent development workflow conventions (plan-before-implementing, orchestrator/implementation-agent division of labor, git worktree usage, task-tracker status-transition rules, verify-claims-against-real-system rule) in a project by copying/merging a project-agnostic AGENTS.md scaffold plus plans/ and docs/agent-workflow/ folders. Use this whenever starting a brand-new project that will involve agentic coding, or when the user asks to "set up the agent workflow", "add the dev process conventions", "scaffold AGENTS.md", "bring in the plan/worktree/status rules", or wants an existing project to follow the same agent-development conventions used elsewhere (plans/ folder, orchestrator-stays-hands-off, task status stepping, etc.) — even if they don't name this skill directly, e.g. "can you set this repo up the way we do things over in <other project>" or "I'm starting a new project, get the usual scaffolding in place first."
---

# Scaffold agent workflow

Copies a project-agnostic set of AI-agent development conventions into the current
project: `AGENTS.md` (plan-before-implementing, orchestrator/implementation-agent
division of labor, git worktree usage, task-tracker status-transition rules, and a
verify-claims-against-real-system rule), a `plans/` folder, and a `docs/agent-workflow/`
folder.

The source content lives in `assets/` next to this file:
- `assets/AGENTS.md` — the full conventions doc.
- `assets/plans-README.md` — placeholder for a fresh `plans/` folder.
- `assets/docs-agent-workflow-README.md` — placeholder for a fresh `docs/agent-workflow/`
  folder.

## Steps

1. **Check what the target project already has.** Look for an existing `AGENTS.md` or
   `CLAUDE.md` at the project root, and check whether `plans/` and `docs/agent-workflow/`
   already exist.

2. **AGENTS.md / CLAUDE.md:**
   - **Nothing exists yet:** copy `assets/AGENTS.md` straight to the project root as
     `AGENTS.md`.
   - **One already exists:** don't overwrite it. Read it first, then append the
     scaffold's sections under new headings at the end of the file (or merge a
     section-by-section if the existing file already covers some of the same ground,
     e.g. it already has its own plan-doc convention — don't create a duplicate,
     conflicting rule; note the overlap to the user and ask which one should win if
     they meaningfully disagree). The goal is additive: the project's existing
     conventions stay intact, this just brings in whatever's missing.

3. **`plans/` and `docs/agent-workflow/`:** create each folder if it doesn't exist yet,
   with its README placeholder from `assets/`. If a project already has its own
   `docs/agent-workflow/` structure (e.g. it already has routing docs such as
   `orchestration.md`/`feature-workflow.md`), don't clobber anything in
   there — just confirm the folder exists and move on, the placeholder README isn't
   needed once real docs are already present.

4. **Ask about placeholders.** The copied `AGENTS.md` has generic language for things
   that vary per project: the branch-name prefix convention, the implementation-agent
   role names (it uses generic placeholders like `backend-engineer`/`frontend-engineer`
   — adjust to whatever roles are actually configured, if any), and the task-tracker
   pipeline stages (it gives a generic example pipeline). Ask the user whether they want
   to fill these in now (quick — a couple of questions) or leave them as-is for later
   editing. Don't guess these silently; they're genuinely project-specific and wrong
   guesses are worse than an explicit placeholder someone edits later.

5. **Report back** what was created vs. merged vs. left alone, and the final file paths.

## Notes

- This is a doc-scaffolding operation, not a code change — no need to write a plan doc
  for doing this itself (the irony of writing a plan to set up the plan-writing
  convention isn't lost on anyone, but it's genuinely not needed here).
- Don't commit anything to git automatically — leave that to the user's normal git flow
  for this repo, same as any other change.
- If the project is part of a multi-repo container workspace (several git repos under
  one non-git root, or similar), ask where `AGENTS.md`/`plans/`/`docs/` should actually
  live — the container root, or a specific sub-repo — rather than assuming the root.
