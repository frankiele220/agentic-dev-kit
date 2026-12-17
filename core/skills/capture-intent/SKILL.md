---
name: capture-intent
description: >-
  Stage 1 of the user's build pipeline. Turns a conversation, a rough idea, or a
  half-formed request into a durable requirements package — docs/intent.md (the
  short why-are-we-doing-this page), docs/PRD.md (the full requirements), and
  docs/PRD.html (a polished, brand-styled page fit to send a stakeholder) — for
  work that has NO prototype yet. This skill is an orchestrator: it drives
  `grill-me` to run the interview relentlessly, one question at a time, and then
  drives `generate-prd` to produce the requirements package from those answers
  instead of from prototype screenshots. It owns intent.md itself, since nothing
  else produces it. Trigger whenever the user wants to "capture the intent", "write the
  intent doc", "what are we building", "spec this idea", "write a PRD from
  scratch", "turn this conversation into requirements", "write it up before we
  build", "define done for this", or pastes a raw feature idea and asks what it
  should become. Also trigger on casual phrasing like "let's pin down what this
  actually is", "write this up properly", "before we code what are we even
  building", or "I need something to send my stakeholder". The pipeline is
  capture-intent (docs/) then a plan (plans/NN-kebab-title.md) then
  break-down-build-tasks (tasks/), and break-down-build-tasks now REQUIRES
  docs/intent.md and docs/PRD.md as inputs — so this stage is not optional, and
  after writing the PRD always offer the plan as the next step. Disambiguation: if
  the user supplies a prototype URL or screenshot to reverse-engineer, hand off to
  design-system-architecture (full 7-stage doc set) or invoke generate-prd
  directly. If the user wants the PRD pushed straight into an issue tracker rather than
  written to files, use to-prd.
---

# Capture Intent

Most software gets built before anyone writes down what it was for. Six weeks
later nobody can say whether it worked, because "done" was never defined. This
skill front-loads that.

**This skill composes two existing skills rather than reimplementing them.**
`grill-me` already knows how to interview relentlessly; `generate-prd` already
knows what a good requirements package looks like. What was missing was the
no-prototype path into them, plus the short intent doc neither produces. That's
what this skill is.

## What this produces

| File | Length | Purpose | Audience |
| --- | --- | --- | --- |
| `docs/intent.md` | ~1 page | Why this exists, what done looks like, what we're deliberately not doing | Anyone, in six months, including the user |
| `docs/PRD.md` | as long as needed | Numbered requirements, journeys, acceptance criteria, open questions | Whoever builds it |
| `docs/PRD.html` | — | Same content, brand-styled, self-contained, shareable | Stakeholders |

Write all three. The short one is the one that survives — resist collapsing
`intent.md` into a PRD summary section. A reader who opens `intent.md` should not
need anything else to judge whether the project is worth doing.

Downstream, `break-down-build-tasks` reads `docs/PRD.md` and requires every task
to cite the requirement IDs it satisfies. So **number requirements `R1, R2…` and
acceptance criteria `A1, A2…`** — those IDs become the traceability spine of the
whole project, and renumbering them later breaks task citations.

## Am I the right skill?

| Situation | Skill |
| --- | --- |
| An idea, a conversation, a feature request. **No prototype.** | **capture-intent** (this one) |
| A prototype URL or screenshot to reverse-engineer | `generate-prd` directly |
| A vibe-coded prototype needing the full doc set (LEXICON, ARCHITECTURE, SERVICES…) | `design-system-architecture` |
| A PRD that should land in the issue tracker, not in files | `to-prd` |

If the request is ambiguous — a prototype mentioned *and* local files wanted — ask
rather than picking silently. Producing the wrong doc set wastes the user's review
time, which is the expensive resource here.

## Phase 1 — Harvest what the conversation already decided

Before asking anything, mine the conversation. Re-asking what the user just told you
reads as not listening, and it burns the goodwill you need for the interview.

Extract and confirm:

1. **The problem** — a condition in the world, not a missing feature. "I can't
   tell where my disk space went" is a problem. "We need a treemap" is a solution
   wearing a problem's clothes.
2. **Who has it** — the user, a team, a client, end users.
3. **What done looks like** — the observable state that means it worked.
4. **Constraints** — platform, deadline, existing systems, compliance.
5. **Explicit non-goals** — usually the highest-value part of the document,
   because a written non-goal is the cheapest defence against scope creep.

Then draft a rough open-questions list. This is what you hand `grill-me` as
starting context, exactly as `design-system-architecture` does — an interviewer
with a starting list goes deeper than one starting cold.

## Phase 2 — Invoke `grill-me` for the interview

Invoke the `grill-me` skill and brief it. Suggested briefing, adapted to the
project:

> "I'm capturing the intent for something the user wants to build. There is **no
> prototype** — only an idea and this conversation, so every requirement has to
> come from the user rather than from a screenshot. I have a draft open-questions list
> from the conversation; use it as a starting point and go deeper. Walk the
> decision tree in dependency order — answers that constrain other answers first.
> One question per turn, each with your recommended answer, because a wall of six
> questions gets one answered and five ignored. Push back on vague answers: ask
> what happens when it fails, what the empty state is, what they are deliberately
> not doing, and how they would know it worked. Stop when the answers stop changing the
> document."

Share the draft open-questions list with it as context.

Two things to hold onto while `grill-me` runs, because they are what makes the
resulting document trustworthy:

- **Capture the user's verbatim words** for every decision. Quotes are what let the reader
  trust the document at a glance later, and they settle arguments about what was
  agreed.
- **Anything the user declines to decide stays an open question.** Do not let the
  interview's momentum convert a shrug into a requirement.

Interviewing typically converges in six to ten questions. At fifteen you're
asking about implementation, which belongs in the plan stage, not here.

## Phase 3 — Write `docs/intent.md`

You own this file; neither sibling skill produces it. One page. If it spills over,
the extra belongs in the PRD.

```markdown
# Intent — <Project Name>

<One sentence: what this is, in language a non-participant understands.>

## The problem
<2-4 sentences on the condition in the world that's bad.>
> "<the user's own words>"

## What done looks like
- <Observable outcome, not an activity.>

## Who this is for
<And what they can do afterwards that they can't do now.>

## Constraints
| Constraint | Detail |
| --- | --- |

## Explicitly not doing
- <Non-goal, and one clause on why — a non-goal without a reason gets
  re-litigated in three weeks.>

## Open questions
- <Genuinely unresolved items. An empty list is a red flag, not a clean bill of
  health — it usually means something got invented.>

---
*Captured <YYYY-MM-DD>. Next stage: a plan in `plans/`.*
```

## Phase 4 — Invoke `generate-prd` for the requirements package

`generate-prd` gates on inputs: it will not start until it has at least one
document and a confirmed prototype. **You satisfy that gate with documents instead
of a prototype.** Invoke it and brief it explicitly:

> "There is **no prototype** for this — no URL, no screenshots. Treat
> `docs/intent.md` plus the interview answers below as the input documents that
> satisfy your Step 1 gate. **Skip Step 2 (prototype exploration) and the
> screenshot annotation entirely** — there is nothing to explore or annotate. Keep
> Step 2f's system-design review, applying it to the described system rather than
> to screens. Skip your Step 3 interview: `grill-me` has already run and its
> answers are below. Go straight to reconciling and writing the files. Number
> requirements R1, R2… and acceptance criteria A1, A2… because the downstream
> task-breakdown skill cites those IDs."

Pass it: `docs/intent.md`, the full interview answers, and the brand.

**Ask "Which brand — the neutral Default kit, or your own (name, colors, logo)?"** at
invocation, since `generate-prd` requires it. Default to the **Default** kit if the user
doesn't answer, and say so in your reply so the user can correct it cheaply.

### Reconciling its output to this pipeline's file names

`generate-prd` writes a richer set than this stage needs, and names its web page
`index.html`. Normalise:

| `generate-prd` output | What to do |
| --- | --- |
| its PRD document | becomes `docs/PRD.md` |
| `index.html` | source for `docs/PRD.html` (see Phase 5) |
| `OPEN_QUESTIONS.md` | fold into `docs/PRD.md` §Open questions **and** `docs/intent.md` |
| `LEXICON.md`, `ARCHITECTURE.md`, `ROADMAP.md` | keep only if the project warrants them; for a small or personal project they're overhead, and the plan stage covers architecture |

Use judgement on that last row. For a solo tool, three extra documents nobody
reads is worse than none. For client work with several contributors, keep them.

`docs/PRD.md` must end up with, at minimum: summary, problem and context, goals
and non-goals, users and jobs, numbered requirements with `must/should/could`
priorities, the primary journey, edge cases and failure modes, numbered
acceptance criteria mapped to requirement IDs, constraints and dependencies, and
open questions.

## Phase 5 — Render `docs/PRD.html`

If `generate-prd` produced a satisfactory `index.html`, adapt it. Otherwise start
from `assets/prd-template.html` in this skill and substitute the placeholders.

Palette, matching the other document skills:

| Brand | `HERO1` | `HERO2` | `HEROTEXT` | `HEROSUB` | `ACCENT` |
| --- | --- | --- | --- | --- | --- |
| Default | `#0F172A` | `#1E293B` | `#ffffff` | `#CBD5E1` | `#38BDF8` |
| Your brand | _(hex)_ | _(hex)_ | _(hex)_ | _(hex)_ | _(hex)_ |

For your own brand, pass these as `--hero1 --hero2 --herotext --herosub --accent --brand-name`
to `scripts/render_prd.py`. Logos (optional): `logo-<slug>-on-<light|dark>.png` in
`~/.claude/skills/create-workflow-document/branding/logos/` (or any folder via `--logo-dir`).
The canonical brand reference is
`~/.claude/skills/create-workflow-document/branding/brands.md` — read it rather
than guessing, and treat it as the source of truth over the table above.

Embed logos as base64 so the file survives being emailed:

```python
import base64, pathlib
def b64(p):
    return "data:image/png;base64," + base64.b64encode(pathlib.Path(p).read_bytes()).decode()
```

The HTML must render the **same content** as `PRD.md`, not a summary of it. A
stakeholder reading the page and an engineer reading the markdown must not come
away with different understandings.

**Offer `protect-html`** if the PRD contains client names, commercial terms, or
anything unreleased.

## Phase 6 — Hand off

```
docs/intent.md   — 1 page, the durable why
docs/PRD.md      — R1-R20, A1-A14, 3 open questions
docs/PRD.html    — brand-styled, self-contained

Next: a plan in plans/01-<slug>.md, then break-down-build-tasks,
      which reads docs/intent.md + docs/PRD.md and makes every task
      cite the R-numbers it satisfies.
```

List any remaining open questions explicitly in your reply, not just in the file.
An open question nobody reads is the same as an invented answer.

## Rules that keep these documents honest

**Never invent a metric.** "Reduce onboarding time by 30%" is fabrication unless
the user said 30%. If a goal needs a number and hasn't got one, that's an open
question. A PRD that quietly invents its own success criteria is worse than one
admitting it has none, because the invented number gets cited later as though it
were a decision.

**Never invent a requirement to fill a template section.** "None identified —
needs review" is honest. A plausible-sounding requirement the user never asked for
will get built, and now it's in the traceability spine.

**Separate decided from assumed.** If you assumed something to keep moving, mark
it as an assumption in the text, not as a requirement.

**Prefer observable over aspirational.** "Reports a sparse 50 GB file as its
120 MB on-disk size" is checkable. "Fast and accurate" is not.

**Keep requirement IDs stable.** Tasks, commits and branches cite them.
