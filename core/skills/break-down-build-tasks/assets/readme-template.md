# Tasks — <Project Name>

Derived from [`plans/NN-<slug>.md`](../plans/NN-<slug>.md) on <YYYY-MM-DD>.

| | |
| --- | --- |
| Tasks | N |
| Waves | N |
| **Critical path** | **NN → NN → NN (N waves)** |
| Max parallelism | N (wave N) |
| Serial ratio | N.NN |

## Waves

Tasks in the same wave own disjoint file sets and can run concurrently.

### Wave 1 — N parallel

| # | Task | Owns | Depends on |
| --- | --- | --- | --- |
| 01 | [<title>](./01-<slug>.md) | `<dir>/` | — |

### Wave 2 — N parallel

| # | Task | Owns | Depends on |
| --- | --- | --- | --- |
| 02 | [<title>](./02-<slug>.md) | `<dir>/` | 01 (contract) |

## Dependency graph

```
wave 1        wave 2           wave 3
  01 ─┬─────→ 02 ─────────┬──→ 07
      ├─────→ 03 ─────────┤
      └─────→ 04          └──→ 08
  05 ─────────────────────────→ 09
```

## Critical path

```
NN <title>  →  NN <title>  →  NN <title>
```

<One line per edge on this path saying why it is a true dependency — interface,
data, or file. Every edge here costs a full wave, so each one should be
defensible.>

## Single-task waves

<Justify each, or remove it. This is where false dependencies hide.>

## Won't parallelise

<Sequential work that genuinely can't be widened, and what forces it. Better
stated plainly than hidden behind a fake-wide wave.>

## Validate

```bash
python3 ~/.claude/skills/break-down-build-tasks/scripts/validate_waves.py tasks/
```
