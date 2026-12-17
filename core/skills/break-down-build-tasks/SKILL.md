---
name: break-down-build-tasks
description: >-
  Stage 3 of the user's build pipeline. Slices a project into numbered, independently
  buildable tasks (01, 02, 03…) arranged into dependency WAVES so as much work as
  possible runs in parallel, then groups those waves into PHASES that match the
  schedule the user actually has. REQUIRES docs/intent.md and docs/PRD.md as inputs
  (run capture-intent first if they are missing) and reads plans/NN-*.md when one
  exists; every task cites the PRD requirement IDs it satisfies, so coverage is
  provable rather than assumed. Before slicing anything it asks about shape — how
  many phases, the time budget, any hard date, and crucially how many people or
  agents will actually work in parallel, since a seven-wide wave is worth nothing
  to one person working alone. Writes tasks/README.md (wave map, phase schedule,
  dependency graph, critical path, requirement coverage) plus one tasks/NN-slug.md
  per task carrying its own context, owned files, cited requirements, acceptance
  criteria and verification command. The real work of this skill is aggressively
  attacking false dependencies: most ordering implied by a plan is narrative
  convenience, not a real interface or data dependency, and cutting it turns a
  serial chain into a wide wave. Trigger whenever the user says "break this down into
  tasks", "break down the plan", "split this into tasks", "turn the plan into
  tasks", "what can run in parallel", "parallelise this work", "number these
  tasks", "make me a task list", "what should I build first", "how do I schedule
  this", or points at a plan, PRD or design doc and asks how to actually execute
  it. Also trigger on casual phrasing like "chunk this up", "how do I attack
  this", "carve this into pieces", or "what can I do at the same time". Always
  report the critical path, because with unlimited hands that is what determines
  how long the work takes — and report the realistic duration for the number of
  hands the user actually has.
---

# Break Down Build Tasks

A PRD says what to build. A plan says how. Neither says what to build *first*,
what can be built *at the same time*, or how you'd know a piece was finished.

Two numbers matter, and they're different:

- **Critical path** — the longest chain of genuinely dependent tasks. How long the
  work takes with unlimited hands.
- **Realistic duration** — what it takes with the hands the user actually has. Ten
  parallel tasks and one person is ten sequential tasks.

Report both. Optimising the first while ignoring the second produces a beautiful
wave map that predicts nothing.

## Inputs

| Input | Required? | Used for |
| --- | --- | --- |
| `docs/PRD.md` | **required** | Requirement IDs (`R1…`) and acceptance criteria (`A1…`) that every task must cite |
| `docs/intent.md` | **required** | Non-goals and "what done looks like" — stops you generating tasks for work that was explicitly excluded |
| `plans/NN-*.md` | optional, strongly preferred | Technical decisions: the actual interfaces, data model and algorithms tasks get built against |

**If `docs/PRD.md` or `docs/intent.md` is missing, stop.** Breaking work down
without them means inventing requirements, and invented requirements become
invented tasks that someone then builds. Say what's missing and offer
`capture-intent`, which produces both.

**If no plan exists**, you can proceed — but say plainly that tasks will be
coarser, because without the plan there are no settled interfaces to extract
contracts from, and contract extraction is where most parallelism comes from.
Offer to write the plan first.

Read all inputs fully before slicing. You cannot spot a shared interface one
section at a time, and shared interfaces are the entire source of parallelism.

## Step 1 — Ask about shape

Before slicing, ask about the schedule the breakdown has to fit. Use
`AskUserQuestion`, and ask about the things that actually change the output:

1. **How many people or agents will work in parallel?** The single most important
   answer. It caps how much width is worth creating: if the answer is one, a wave
   of seven is seven sequential tasks and you should optimise for a clean
   dependency order and early demonstrable value instead of maximum width.
2. **How many phases or milestones?** A phase is a point where something is
   demonstrable, not an arbitrary grouping. Default to one phase per coherent
   deliverable.
3. **Time budget, and any hard date.** Determines task granularity — a two-week
   budget wants half-day tasks, a quarter tolerates multi-day ones.
4. **Is anything needed first for a demo or a stakeholder?** This can justify
   deliberately lengthening the critical path to get something visible sooner,
   which is a legitimate trade you should surface rather than make silently.

Then **propose a breakdown shaped to those answers** and say how the shape
changed because of them. If the user works alone, say so explicitly: "max parallelism
7, but with one worker the realistic sequence is 13 tasks in dependency order;
here it is."

## Step 2 — Slice by owned artifact, not by document section

The tempting move is one task per plan or PRD section. Resist it. Those sections
are organised by *topic* — "size semantics", "presentation" — while a task has to
be organised by *deliverable*. "Size semantics" isn't a task; it's a set of rules
implemented inside the walker.

**A task owns a set of files.** That's the unit, and it pays for itself:

- **Conflicts become visible** — two tasks editing one file cannot run in
  parallel, and you see it mechanically instead of at merge time.
- **Verification becomes obvious** — the files either exist and pass, or don't.
- **It matches how work lands** — one task, one branch, one PR.

Prefer **vertical slices**: one task owning a module end-to-end (types,
implementation, test). Layer-split tasks — all the models, then all the views —
look tidy but every one touches the same files, so they serialise regardless of
what wave you assign.

## Step 3 — Trace every task to the PRD

Each task declares a `requirements:` list citing the `R`/`A` IDs it satisfies.
This is what makes coverage provable instead of asserted, and it works both ways:

- **Forward** — a task citing nothing is suspect. Either it's infrastructure
  serving other tasks (fine, say so), or it's work nobody asked for.
- **Backward** — a `must` requirement no task cites will not get built. The
  validator reports these, and it is the single most valuable check here.

When a requirement is too big for one task, split it and let several tasks cite
it. When a task cites eight requirements, it's probably too big.

**Cross-check against `intent.md`'s non-goals.** If a candidate task implements
something the intent doc explicitly excluded, drop it and say why — that's the
cheapest scope defence available.

## Step 4 — The parallelism pass

Do this deliberately, as its own pass, after you have candidate tasks and before
assigning waves.

### 4a. Separate true dependencies from false ones

For every edge "A before B", ask what would actually break if they ran together.
Only three kinds are real:

| Kind | Test |
| --- | --- |
| **Interface** | B references a type, function or protocol A declares |
| **Data** | B needs an artifact A produces (a file, schema, build output) |
| **File** | B edits a file A creates |

Everything else is false. These phrases signal a false dependency, and all are
common in plans:

- "A is the foundation" — foundations are usually interfaces, see 4b
- "you'd naturally do A first" — narrative order, not causal order
- "B doesn't make sense without A" — true for *shipping*, not for *building*
- "A is listed earlier" — that's prose sequencing

**Cut every false edge.** Being wrong is cheap and recoverable; being timid
silently doubles the critical path.

### 4b. Extract contracts into wave 1

The highest-leverage move available. When several tasks depend on one type or
protocol, split out **just the declaration** — no implementation — as its own tiny
wave-1 task. Consumers then depend on the declaration and all move to wave 2
together. This converts a chain into a fan:

```
BEFORE — contract buried in the implementation
  01 walker(+Node type) -> 02 aggregate -> 03 reconcile -> 04 list -> 05 treemap
  critical path 5, max parallelism 1

AFTER — contract extracted
  01 Node type + protocol + fixture              [wave 1]
        +-- 02 walker    +-- 03 aggregate
        +-- 04 list UI   +-- 05 treemap          [wave 2, 4 parallel]
        +-- 06 wire real scan in                 [wave 3]
  critical path 3, max parallelism 4
```

A contract task is small and feels unsatisfying to write. Write it anyway — it's
usually worth more than any other single task in the set.

### 4c. Inject fixtures so consumers don't wait for producers

A consumer rarely needs the producer's *code*; it needs plausible *data*. Have the
contract task commit a small fixture and point consumers at it. UI work then
proceeds while the engine is unwritten, and the later "wire the real thing in"
task stays small because both sides already conform to the contract.

State this in the task file: **the fixture must be honest.** A fixture of tidy
values produces UI that breaks on the first real edge case. Include the awkward
rows — the 400-character path, the zero-byte file, the permission-denied entry.

### 4d. Enforce file-disjointness within a wave

Any two tasks in the same wave must own non-overlapping file sets. This is the
invariant that makes a wave genuinely rather than nominally parallel.

When two same-wave tasks both need a shared file — a package manifest, a barrel
file, a route table — you have two honest options:

1. Have the **contract task pre-create it** with every entry stubbed, so each
   consumer fills only its own line. Usually better.
2. Move one task to the **next wave**.

What you must not do is put both in one wave and hope. That's how "parallel work"
becomes an afternoon of merge conflicts. `scripts/validate_waves.py` checks this
mechanically — run it rather than eyeballing it.

### 4e. Attack the critical path

Trace the longest chain and re-interrogate **every edge on it** with 4a–4c. An
edge off the critical path is free; an edge on it costs a whole wave. It's worth
restructuring several tasks to remove one critical-path edge.

## Step 5 — Assign waves, then group into phases

A task's wave is `1 + max(wave of its dependencies)`, or 1 if it has none.

**Phases group work into demonstrable milestones**, using Step 1's answers. A
phase boundary should be a point where something can be shown or verified —
"engine verified headlessly via the CLI", "app renders a real scan" — not an
arbitrary cut.

One phase may span several waves. A **wide wave may also split across phases**,
and this is expected when the worker count is low: with a single worker the wave
map is advisory ordering rather than a set of parallel batches, so grouping by
deliverable beats preserving wave boundaries. Keep waves intact inside a phase
only when waves genuinely execute as parallel batches — otherwise you are
protecting a boundary that has no execution meaning.

Report:

- **Critical path** — longest dependency chain. Duration with unlimited hands.
- **Max parallelism** — widest wave. How many hands can be useful at once.
- **Realistic duration** — with the user's actual worker count. If workers < max
  parallelism, waves execute in batches, so give the honest arithmetic.
- **Serial ratio** — tasks ÷ waves. Above ~2.5 is healthy; near 1.0 means a queue,
  not a plan, so go back to 4a.

**Justify any single-task wave in the README.** That's where false dependencies
hide, and writing the justification is what catches them.

## Step 6 — Write the files

Number **sequentially from 01**, zero-padded, wave-1 tasks first so numbers
roughly track build order.

**Numbers are permanent.** On a re-run against a changed plan, *append* new
numbers and mark removed tasks obsolete in place. Never renumber: task IDs get
cited in branch names, commits and PR titles, and renumbering invalidates them
all.

Use `assets/task-template.md` and `assets/readme-template.md`. The fields
carrying the most weight:

- **`files`** — the owned set. Drives conflict detection; be exact and complete.
- **`requirements`** — the `R`/`A` IDs from `docs/PRD.md` this task satisfies.
- **`depends_on`** — only true dependencies, each with a one-clause reason.
  Writing the reason is what stops false edges creeping back.
- **Verification** — a command someone can run, not "check it works".
- **Out of scope** — what this task must not touch, especially files owned by
  another same-wave task.

## Step 7 — Validate, then hand off

```bash
python3 ~/.claude/skills/break-down-build-tasks/scripts/validate_waves.py tasks/ --prd docs/PRD.md
```

It checks dependency cycles, dependencies pointing at an equal or later wave,
same-wave file collisions, missing task references, accidental serialisation,
cited requirements that don't exist in the PRD, and **`must` requirements no task
covers**. It recomputes the critical path and parallelism, so if the README
disagrees with the validator, the README is wrong.

Fix everything it reports before showing the user. A wave map with a file collision in
it is worse than a serial list, because he'll trust it.

## Sizing

Aim for **half a day to two days** of focused work, adjusted by Step 1's time
budget.

Too small and coordination overhead exceeds the work — if a task is "add one enum
case", fold it into a neighbour. Too big and it can't be verified or parallelised
internally. A useful tell: if the acceptance criteria need the word "and" three
times, split it.

## Anti-patterns

| Anti-pattern | Why it hurts | Fix |
| --- | --- | --- |
| Nominally-wide wave with file collisions | Parallel work conflicts; the day goes to merges | 4d — pre-create shared files in the contract task |
| Chain of single-task waves | A queue wearing a wave map's clothes | 4a — most of those edges are false |
| Layer-split tasks (all models, all views) | Every task touches the same files, so they serialise | Slice vertically |
| Maximising width for a solo worker | Optimises a number nobody can use | Step 1 — ask the worker count first |
| "Works correctly" as acceptance criteria | Nobody can tell when it's done, so it never is | Name an observable output or a command |
| Task citing no requirements | Either infrastructure (say so) or work nobody asked for | Step 3 |
| `must` requirement no task cites | It will not get built | Step 3, and the validator catches it |
| Renumbering on re-run | Invalidates every branch and commit citing an ID | Append; mark removed tasks obsolete in place |

## Be honest about what won't parallelise

Push hard on false dependencies — then tell the truth about the ones that survive.
Some work is genuinely sequential: a schema migration before the code reading it,
an auth layer before anything behind it, a build system before anything it builds.

A fake-wide wave is strictly worse than an honest narrow one: it converts an
understood constraint into a surprise, usually at merge. If the critical path is 6
waves and there's no way around it, say "6 waves, and here's the chain that forces
it". Inventing width to look good is not an answer.
