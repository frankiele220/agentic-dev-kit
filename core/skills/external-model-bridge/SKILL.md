---
name: external-model-bridge
description: Hand a role's main work (for example design drafting) to a non-Claude model through the Codex CLI or the OpenRouter API, and fall back to Claude when none is available. Use when an agent's instructions say "external model first", or when the human asks to run a role on another model such as GPT-6.3 Astra.
---

# External model bridge

A Claude agent cannot be switched to a non-Claude model, so it stays in charge and calls the other
model as a tool: write a brief, run one script, get a draft back, check it, then write the files.

## When to use
- The agent's own file says to try an external model first (today: `ui-designer`).
- The bridge runs only when `.claude/app-profile.md` says `External models: allowed`. A missing
  line, `off` or any other value means off: do the work yourself. The script enforces this (exit 6).

## What may go out, and what never does
| May go out | Never goes out |
|---|---|
| The brief, design tokens, component specs | Real records, patient or customer data |
| Contract field names and types | Database output or query results |
| Short code or markup excerpts the task needs | Screenshots that show real data |
| | Secrets, keys, `.env` files |

The script refuses attachments named like `.env*`, `*.pem`, `*.key`, `id_*`, `*credential*`,
`*secret*`, and any prompt that contains key-like text. It is a safety net, not a review: you decide
what goes into the brief.

## Command
```
python3 -I <config>/skills/external-model-bridge/scripts/ask_external.py \
  --role <role> --prompt-file <brief.md> --out <answer.md> [--attach <file> ...] \
  [--provider auto|codex|openrouter] [--timeout 600] [--profile <app-profile.md>]
```
`<config>` is `$CLAUDE_CONFIG_DIR` or `~/.claude`. The script finds the profile by walking up from the
current directory; `--profile` points at one explicitly. Put the brief and the answer in a temp folder, not
in the repo. Codex runs in an empty temp folder so it cannot read the project; everything it needs
must be in the brief or `--attach`. Provider order for `auto`: Codex CLI on PATH, else OpenRouter when `OPENROUTER_API_KEY`
is set, else exit 3. Model: env `EXTERNAL_MODEL_<ROLE>` (for example `EXTERNAL_MODEL_UI_DESIGNER`),
else the user's `<config>/external-models.json`, else this skill's `models.json`.

| Exit | Meaning | What you do |
|---|---|---|
| 0 | Answer written to `--out` (one stderr line names provider, model, seconds) | Review it, see below |
| 2 | Config problem (unknown role with no `default`, bad models file, missing input) | Fix it or do the work on Claude; report it |
| 3 | No external provider available | Do the work on Claude; say so in your report |
| 4 | Provider failed (log next to `--out`, last lines on stderr) | Do the work on Claude; report the reason |
| 5 | A guard refused the request | Remove the file or text it names; never bypass it |
| 6 | Not allowed for this project (profile missing, line missing, or not `allowed`) | Do the work on Claude; never edit the profile yourself to get around it |

## After exit 0
The external answer is a **draft**. Check it against your own rules before anything is written, fix
or drop what fails, and write the files yourself. Report which provider and model produced the draft
and what you changed.

## Codex skills
Codex can use skills installed on the Codex side. Name one in the brief as `$skill-name` (for
example `$build-awwwards-quality-sites` for a marketing site) and only when that skill is installed
there; otherwise leave it out.
