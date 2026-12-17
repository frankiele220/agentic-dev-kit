---
task: NN
title: <imperative, specific — "Implement the getattrlistbulk walker">
wave: N
depends_on: NN, NN          # or: none
requirements: R1, R4, A2    # IDs from docs/PRD.md this task satisfies
files:
  - <every file this task creates or edits>
  - <exact paths; this drives conflict detection>
---

# Task NN — <Title>

**Wave N** · depends on <NN (reason), NN (reason)> · blocks <NN, NN>

## Why this exists

<2-4 sentences. What in the plan this implements, and why it's a separate task
rather than part of a neighbour. Cite the plan section: "plan §C".>

**Satisfies:** <R1 (one clause on how), R4 (…)> — if this task cites no
requirement, say here why it is nonetheless needed (usually: it declares
contracts other tasks depend on).>

## What to do

1. <Concrete step.>
2. <...>

<Include the specific technical detail from the plan — the syscall, the struct,
the rule — so whoever picks this up doesn't have to re-derive it or re-read the
whole plan.>

## Contract

<If this task declares types or interfaces others depend on, write the exact
declaration here. This is what makes the dependent tasks able to start in the
same wave, so it needs to be precise, not paraphrased.>

## Acceptance criteria

- [ ] <Observable. A file exists, a command exits 0, a value comes out right.>
- [ ] <...>

## Verification

```bash
<A command someone can actually run. Not "check it works".>
```

## Out of scope

- <What this task must not touch — especially files owned by another task in the
  same wave. Name the task that owns them.>
