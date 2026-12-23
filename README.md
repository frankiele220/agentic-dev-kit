<div align="center">

<img src="assets/readme/banner.svg" width="100%" alt="agentic-dev-kit: a full software crew for Claude Code">

<br>

[![License: MIT](https://img.shields.io/badge/license-MIT-6029b9?style=flat-square)](LICENSE) [![Claude Code](https://img.shields.io/badge/built%20for-Claude%20Code-d97757?style=flat-square)](https://code.claude.com) ![Agents](https://img.shields.io/badge/agents-18-2d63c1?style=flat-square) ![Skills](https://img.shields.io/badge/skills-38-008065?style=flat-square) ![Mods](https://img.shields.io/badge/mods-1-a55b05?style=flat-square)

**Specialist agents, battle-tested skills, eleven engineering rules and a live progress card,**<br>
**installed into Claude Code in one command, without touching what you already have.**

[Quick start](#quick-start) · [The crew](#the-crew) · [Skills](#skills) · [Mods](#mods) · [Rules](#rules) · [Safety](#safety-notes)

</div>

---

## Why

- **A crew, not a chatbot.** Eighteen specialist subagents, from `product-manager` to `release-manager`, each
  with a narrow job, the right tools and a model chosen for the risk. The main session orchestrates; it
  never edits application code itself and re-runs every check before it calls a task done.
- **Rules that hold the line.** Plans before medium changes, two approval gates before anything ships,
  operator-only database writes, honest verification tables. Written once, loaded into every session.
- **You can see it work.** The `progress-band` mod pins a live card above the prompt: every step, who is
  on it, which model, what is running in the background and for how long.

## Quick start

```bash
git clone https://github.com/frankiele220/agentic-dev-kit.git
cd agentic-dev-kit
./install.sh --dry-run   # see what would change; writes nothing
./install.sh             # agents, skills, rules, status line, settings (merged, never replaced)
```

Then add the live progress card:

```bash
claude plugin marketplace add frankiele220/agentic-dev-kit
claude plugin install progress-band@agentic-dev-kit --config humanName=<your name>
```

Restart Claude Code (or run `/reload-plugins` in open sessions). That's it.

## The crew

<img src="assets/readme/pipeline.svg" width="100%" alt="The agent pipeline: frame, understand, design, build, prove, ship">

`solution-architect` joins only when the work touches an existing system. Every role lives in
`core/agents/<role>.md`.

| Agent | What it does |
|---|---|
| <img src="assets/readme/icons/product-manager.svg" width="20" height="20" alt="">&nbsp;`product-manager` | Frames the problem, target users and outcome metrics; cuts the MVP, prioritizes the backlog (RICE or MoSCoW, reasoning shown), phases the roadmap and gives a go/no-go recommendation in `docs/product/`. Never invents user data or market facts, never publishes. |
| <img src="assets/readme/icons/business-analyst.svg" width="20" height="20" alt="">&nbsp;`business-analyst` | Turns interview answers and tickets into user stories, Given/When/Then acceptance criteria, PRDs and a ticket breakdown, using the requirement skills. The orchestrator runs the interview; this agent never invents an answer or publishes. |
| <img src="assets/readme/icons/solution-architect.svg" width="20" height="20" alt="">&nbsp;`solution-architect` | Establishes ground truth about an existing system: data map, ERD, integration or migration handover. |
| <img src="assets/readme/icons/system-architect.svg" width="20" height="20" alt="">&nbsp;`system-architect` | Designs the data model, service boundaries and frozen API contract; slices the build into parallel-safe tasks. Runs alone, before any code is written. |
| <img src="assets/readme/icons/ui-designer.svg" width="20" height="20" alt="">&nbsp;`ui-designer` | Owns design tokens, the component inventory, and every state and breakpoint. Drafts through an external model first (Codex with GPT-6.3 Astra by default, via `external-model-bridge`) and falls back to Claude. |
| <img src="assets/readme/icons/api-engineer.svg" width="20" height="20" alt="">&nbsp;`api-engineer` | Implements HTTP handlers, validation, auth and error mapping that match the frozen contract. |
| <img src="assets/readme/icons/backend-engineer.svg" width="20" height="20" alt="">&nbsp;`backend-engineer` | Builds domain logic, persistence and migrations behind the contract, and owns backend performance review (N+1 queries, indexes, pagination, caching) with measured before/after numbers. |
| <img src="assets/readme/icons/frontend-engineer.svg" width="20" height="20" alt="">&nbsp;`frontend-engineer` | Builds UI components and screens against the contract and the designer's spec. |
| <img src="assets/readme/icons/mobile-engineer.svg" width="20" height="20" alt="">&nbsp;`mobile-engineer` | Builds mobile screens and features (Flutter, React Native/Expo, native) against the contract and the designer's spec, with a mobile checklist: safe areas, platform conventions, offline, lifecycle, permissions, deep links, push, accessibility. Never handles signing keys or store credentials. |
| <img src="assets/readme/icons/test-engineer.svg" width="20" height="20" alt="">&nbsp;`test-engineer` | Writes and maintains automated unit, integration, contract and end-to-end tests for a slice, fixes flaky tests and reports coverage gaps. Edits only test files; a product bug gets a marked failing test and an owner, never an app-code fix. |
| <img src="assets/readme/icons/code-reviewer.svg" width="20" height="20" alt="">&nbsp;`code-reviewer` | Independent, read-only review of a diff or PR before the push approval: correctness, acceptance criteria, conventions, tests, risky patterns. Findings ranked by severity, each with a failure scenario, and a verdict. |
| <img src="assets/readme/icons/qc-engineer.svg" width="20" height="20" alt="">&nbsp;`qc-engineer` | Runs acceptance criteria against the live app, captures screenshot evidence, writes a defect report. Has no Edit tool by design. |
| <img src="assets/readme/icons/devops-engineer.svg" width="20" height="20" alt="">&nbsp;`devops-engineer` | CI/CD, images, infrastructure as code, deploy and rollback runbooks, monitoring and backups, plus the security review (secrets, auth, scans, OWASP, headers, PHI/PII, runtime versions). Prepares every irreversible step; a human operator runs it. |
| <img src="assets/readme/icons/release-manager.svg" width="20" height="20" alt="">&nbsp;`release-manager` | Writes release notes, guides, PR and ticket text from real code, plans and QC evidence. |

**Read-only helpers**, callable at any stage:

| Agent | What it does |
|---|---|
| `data-engineer` | Read-only data pulls and exports (CSV/XLSX), reporting every data oddity. |
| `search` | Read-only repo mapper: structure, entry points, key modules. |
| `grep` | Read-only call-site finder for a symbol, endpoint or config key. |
| `docs` | Read-only fetcher of exact API reference facts from official documentation. |

### The everyday loop (from mattpocock/skills, MIT)

The everyday engineering loop, vendored and pinned (`third_party/mattpocock-skills/VENDORED.md`):

| Step | Skill | What it does |
|---|---|---|
| 0 | `/setup-matt-pocock-skills` | once per repo: issue tracker, triage labels, where the glossary and ADRs live |
| 1 | `/grill-with-docs` | relentless interview that sharpens the design and writes ADRs and the glossary as it goes |
| 2 | `/to-spec` | turns the conversation into a spec and publishes it to the tracker |
| 3 | `/to-tickets` | breaks the spec into vertical "tracer bullet" tickets with blocking edges |
| 4 | `/implement` | builds one ticket (test-first via `tdd`), then reviews it |
| 5 | `/review-standards-spec` | reviews a diff on two axes: the repo's standards and the spec (renamed from `code-review`) |
| 6 | `/retro` | after a session: improve checks, review rules and agent instructions |

Supporting skills they call: `grilling`, `domain-modeling`, `tdd`, `codebase-design`, `writing-for-agents`.

## Skills

Thirty-eight skills in `core/skills/`, one folder each.

**Requirements and planning**

| Skill | What it does |
|---|---|
| `grill-me` | Relentless one-question-at-a-time interview about a plan or idea. |
| `capture-intent` | Turns an idea into `docs/intent.md`, `docs/PRD.md` and a shareable `docs/PRD.html`. |
| `to-prd` | Synthesizes the current conversation into a PRD for the issue tracker. |
| `generate-prd` | Reverse-engineers a prototype into a full requirements package and review portal. |
| `write-user-story` | Writes structured user stories with a Given/When/Then acceptance table. |
| `break-down-build-tasks` | Slices a project into numbered tasks arranged in parallel dependency waves. |

**Design and UX**

| Skill | What it does |
|---|---|
| `impeccable` | Frontend design skill: shape, critique, audit, polish, harden, animate, and more. |
| `design-clickable-prototype` | Builds a clickable, Figma-style prototype with real reusable components. |
| `design-system-architecture` | Reverse-engineers a prototype into system documentation. |
| `review-prototype` | Adversarial UX/QA review of a live prototype with an interactive HTML report. |

**Diagrams**

| Skill | What it does |
|---|---|
| `create-architecture-diagram` | README-ready SVG architecture diagrams: style rules, layout lint and PNG crop review. |
| `create-drawio-diagram` | draw.io flow diagrams and ERDs with verification scripts. |
| `doodle-this-idea` / `doodle-this-idea-blackboard` | Hand-drawn whiteboard or chalkboard explainer graphics (SVG + PNG). |

**Docs, decks and guides**

| Skill | What it does |
|---|---|
| `create-html-slide-deck` | Themed single-file HTML slide decks with animations. |
| `create-sketch-presentation` | Hand-drawn sketch-style HTML presentation. |
| `create-guideline-slide` | Branded training slide: banner, screenshot, lettered callouts. |
| `create-screen-capture` | Branded how-to guide slide from a screenshot and steps. |
| `create-user-manual` | Branded user-manual deck with numbered badges, plus optional captioned walkthrough video. |
| `create-workflow-document` | Interactive swimlane workflow page with side nav, cards and lightbox. |
| `create-gap-analysis` | Side-by-side comparison page for two documents or folders. |
| `create-pdf-from-url` | Crawls a site, screenshots every page, builds a print-ready HTML/PDF. |

**Workflow and tooling**

| Skill | What it does |
|---|---|
| `scaffold-agent-workflow` | Copies agent-workflow conventions (plans, orchestrator rules, worktrees) into a project. |
| `external-model-bridge` | Lets an agent hand work to a non-Claude model through the Codex CLI or OpenRouter, with secret guards and a Claude fallback. |
| `protect-html` | Password-protects a finished HTML file with client-side AES-256-GCM encryption. |
| `skill-creator` | Create, improve and evaluate skills. |

Skills that style output (decks, manuals, workflow docs, gap analysis, PRD pages) ship with one
neutral **Default** brand kit and an empty **Your brand** slot. To add a brand, give the skill a
name, colors and a logo path; each skill's `branding/brands.md` (or its brand table) explains
where the values go.

## Mods

Mods change Claude Code's own interface. They install through Claude Code's plugin system from this
repository's marketplace (`.claude-plugin/marketplace.json`), not through `install.sh`.

### `progress-band`

<img src="assets/readme/progress-band.svg" width="100%" alt="The progress-band card above the Claude Code prompt">

A card above the prompt that follows the session live:

- **Every step** of the plan's task list with a done, running or pending icon, shown as **role · task**
  with the model as a tag and the role's Duotone icon (the 14 pipeline agents, data-engineer, the orchestrator, and you).
- **What is running now:** subagents and background shells, each with its elapsed time.
- **▸ Chi tiết** on a step lists the tool calls and hand-offs made during it; **▾ Thu gọn** folds the card to the current step.
- **Survives reloads:** after `/reload-plugins` or a resumed session it rebuilds the steps from the conversation.

It reads steps written as `<task>: <role> (<where>, <model>)`, the format rule 5 asks for, for example
`Code + tests: backend-engineer (Sonnet)`. The role picks the icon (an exact agent name, `orchestrator`,
or your `humanName`); a step written another way still shows, as plain text. The labels are in Vietnamese.

| Do | Command |
|---|---|
| Install | `claude plugin marketplace add frankiele220/agentic-dev-kit` then `claude plugin install progress-band@agentic-dev-kit --config humanName=<your name>` |
| Change your name | `/plugin configure progress-band@agentic-dev-kit` |
| Hide or show in one session | `/progress-band` |
| Update | `claude plugin marketplace update agentic-dev-kit` then `claude plugin update progress-band@agentic-dev-kit`, then `/reload-plugins` |
| Turn off everywhere | `claude plugin disable progress-band@agentic-dev-kit` (`enable` turns it back on) |
| Remove | `claude plugin uninstall progress-band@agentic-dev-kit` |

An update arrives only when the mod's `version` in its `plugin.json` goes up, so bump it with every
change. To develop a mod, edit it under `core/mods/<mod>/`, check it with
`claude plugin validate core/mods/<mod>` and `claude plugin test core/mods/<mod>`, and try the working
copy with `claude --plugin-dir core/mods/<mod>` (disable the installed copy first).

## Rules

`core/rules/engineering-rules.md` holds eleven short engineering rules for every project and session:
1. Write a plan before any medium-or-larger change
2. Write American English everywhere
3. Branch as `feat/<task-id>-<name>`; ask before every push
4. The orchestrator delegates code edits and verifies for itself
5. Propose the model per task and wait for OK
6. Real database writes are operator-only
7. Check memory before heavy jobs
8. Worktrees live inside the repo
9. Report honestly; keep PHI and secrets out
10. Consult the advisor at three checkpoints
11. Ship through two approval gates, with a release note at each end

- **Claude Code:** `install.sh` copies the file to `<config>/rules/` and adds one `@rules/engineering-rules.md` line to `<config>/CLAUDE.md` (backed up first, created if missing, added once, your other text untouched).
- **Kiro:** `mkdir -p ~/.kiro/steering && cp core/rules/engineering-rules.md ~/.kiro/steering/` (global steering, always included).
- Project-specific rules stay in each repo's `AGENTS.md`.

## Wiring it into a project

1. **Project instructions.** Put project rules in the repo's `AGENTS.md` or `CLAUDE.md`
   (conventions, test commands, safety rules). Every agent reads the nearest one first.
   `scaffold-agent-workflow` can seed a general `AGENTS.md`, `plans/` and `docs/agent-workflow/`.
2. **App profile (optional but recommended).** Copy `~/.claude/templates/app-profile.md` (installed
   from `core/app-profile.template.md`) to `<project>/.claude/app-profile.md` and fill it in: stack,
   conventions, glossary, contract paths, and a short "retrieval map" saying what each role reads.
   The pipeline agents stop with `BLOCKED` rather than guess when it is missing in slice mode.
3. **Dispatch.** Give each agent a brief that names exact files, line numbers and the reasoning;
   agents start with no context of your conversation.

## Safety notes

- **Database writes are operator-only.** Agents may write and verify migration or import scripts,
  but only against a disposable scratch copy of the database, never a real one (local dev or
  production). Copy a SQLite file with `sqlite3 db ".backup copy"`, never a plain `cp`, which can
  drop data still in the WAL file. A human runs the real migration.
- **Read-only means read-only.** `data-engineer`, `solution-architect`, `search`, `grep` and `docs`
  never write to a database or trigger side effects.
- **Never commit credentials.** Check that env files are git-ignored before staging anything.
- **Heavy builds one at a time.** Check memory and swap before a large frontend build or test run;
  do not run several in parallel on a laptop.
- **Check Node versions.** Use a patched Node release line for any service you ship; pinned image
  tags do not pick up fixes on rebuild.
- **Redact before sharing.** Blur personal data in screenshots before uploading them anywhere public.

## What the installer does

```
core/
  agents/                 specialist subagents
  skills/                 skills, one folder each
  mods/                   Claude Code mods, listed in .claude-plugin/marketplace.json
  rules/                  the eleven engineering rules
  settings.template.json  model, advisor, effort, status line and hook defaults, merged on install
  statusline-command.sh   two-line status line: model, project, branch, PR, context %, rate limits, cost
  app-profile.template.md per-project "retrieval map" the agents read first
  RTK.md                  notes for the optional rtk token-saving CLI proxy
scripts/merge_settings.py the non-destructive settings merge used by install.sh
install.sh                the installer
```

```bash
./install.sh --target ~/some/dir   # install into another config directory
```

Safety rules built into the installer:
- A file that already exists and differs is copied to `<target>/.harness-backup-<timestamp>/` before it is replaced. Identical files are skipped, so re-running changes nothing.
- `settings.json` is **merged**, never replaced: your existing values win (the installer prints `kept your model = ...`), missing keys are added, hooks are appended only if not already present, and the old file is backed up.
- Secrets are never installed. Set any API keys you need yourself (shell profile or the `env` block of `settings.json`).
- The `rtk hook claude` entry is added only when the `rtk` binary exists. The status line needs `jq`; the installer warns if it is missing.
- Restart Claude Code (or open `/hooks` once) after installing.

## Kiro and other tools

The agents and skills are plain Markdown, so other tools can use them too. Kiro: point your steering
files at them, for example `mkdir -p ~/.kiro/steering && cp core/rules/engineering-rules.md ~/.kiro/steering/`.

## Contributing

- **Skill:** create `core/skills/<name>/SKILL.md` starting with frontmatter that has `name` (the
  folder name) and `description` (what it does and when to trigger it), then the instructions.
  Put scripts in `scripts/`, templates in `assets/`, longer docs in `references/`. Run
  `./install.sh` again to install it.
- **Agent:** create `core/agents/<name>.md` with frontmatter (`name`, `description`, `model`,
  `tools`) followed by the instructions, then run `./install.sh` again.

Keep additions generic: no company, client or personal identifiers, and no absolute paths. Issues and
pull requests are welcome.

## Credits and license

MIT, see [`LICENSE`](LICENSE). Some skills come from other projects and keep their own license:
[mattpocock/skills](https://github.com/mattpocock/skills) (MIT),
[pbakaus/impeccable](https://github.com/pbakaus/impeccable) (Apache-2.0) and
[anthropics/skills](https://github.com/anthropics/skills) (`skill-creator`, Apache-2.0). Details in
[`third_party/NOTICES.md`](third_party/NOTICES.md).
