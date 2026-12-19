# 02 — progress-band mod: live task-list card above the prompt

Ticket: GH-25 in the original private tracker. Story: a live card above the prompt that shows the plan's steps,
who does each one and what is running now.

## Context
- In long sessions the only progress view is the app's pinned task list under the latest message; it scrolls away
  and does not show running subagents, background shells or what each step did.
- A Claude Code mod (function hooks, `claude-code` API) can draw an `AbovePrompt` card and observe every
  `tool.call`, including `mcp__ccd_turn__update_plan`, so it can mirror the plan and the work under it.
- The mod was built and used in Frankie's own sessions first (December 17, 2026, installed from a local
  marketplace); this change moves it into the kit so the team installs it from here.

## Files
| File | Change | Why |
|---|---|---|
| `core/mods/progress-band/.claude-plugin/plugin.json` | new | Manifest; `humanName` option (default `Frankie`) |
| `core/mods/progress-band/hooks/hooks.json` | new | Names the hooks module |
| `core/mods/progress-band/hooks/register.tsx` | new | Tracks the plan, tool calls, subagents, background shells; draws the card |
| `core/mods/progress-band/hooks/agent-icons.ts` | new | 16 Duotone role icons (light and dark in one SVG), terminal glyphs |
| `core/mods/progress-band/hooks/progress-band.test.tsx` | new | 6 tests: steps, folding, details, icons per role and theme, rebuild, no truncation |
| `core/mods/progress-band/types/index.d.ts` | new | `$.state` contract |
| `.claude-plugin/marketplace.json` | new | Lets `claude plugin install progress-band@agentic-dev-kit` find it |
| `README.md` | Mods section, tree line | Discoverability and the install line |
| `install.sh` | unchanged | Mods install through the plugin system, not by copying files |
No migration.

## Decisions needing sign-off
- Mods live in `core/mods/` and install through the repo's marketplace rather than `install.sh`.
- The human's name is a mod option (`humanName`), default `Frankie`; roles are matched exactly, never guessed from task titles.
- No license field in the manifest: the repo has no license file yet.

## Verification
| Check | Result |
|---|---|
| `claude plugin validate core/mods/progress-band` | passed |
| `claude plugin test core/mods/progress-band` | 6 pass, 0 fail |
| Live in the desktop app (Frankie's sessions, local copy before the `humanName` option) | Frankie confirmed it works |
| Install from this repo's marketplace after merge | not checked yet |
| `humanName` set to another name in a live session | not checked (covered by code path, not by a test) |

## Not in scope
Changing what agents write into their plans; terminal-only polish beyond text glyphs.
