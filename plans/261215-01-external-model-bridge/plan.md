# 01 — External model bridge for kit agents (first user: ui-designer)

## User story
As the human running the agent pipeline, I want a role such as `ui-designer` to hand its main work
to a non-Claude model (for example OpenAI GPT-6.3 Astra) when one is installed, and fall back to
Claude when none is, so each role runs on the model I think suits it best.

## Context
- A Claude Code agent's `model` field accepts only Claude models, and one session has one API base
  URL; Anthropic does not support routing Claude Code to non-Claude models through a gateway
  (code.claude.com/docs/en/sub-agents.md, /llm-gateway.md, read December 15, 2026).
- So the agent stays a Claude agent and calls the other model as a tool: Codex CLI
  (`codex exec`) or the OpenRouter HTTP API. The Claude agent writes the brief, checks the answer
  against its own rules (contrast, six states, contract gaps), and writes the files.
- `core/agents/ui-designer.md:7` has `tools: Read, Write, Glob, Grep`: no Bash today, so it cannot
  run anything.

## Files
| File | Change | Why |
|---|---|---|
| `core/skills/external-model-bridge/SKILL.md` | new | When and how an agent uses the bridge; data rules |
| `core/skills/external-model-bridge/scripts/ask_external.py` | new, stdlib Python | Picks a provider, sends the prompt, writes the answer to a file |
| `core/skills/external-model-bridge/models.json` | new | Default model per role and provider |
| `core/agents/ui-designer.md` | Bash (bridge only), a "Model" preflight step, `EXTERNAL MODEL:` report line | Wire the first role |
| `core/app-profile.template.md` | `External models:` line | Per-project opt-out |
| `README.md` | skill row, ui-designer note | Discoverability |
| `install.sh` | unchanged | The skills tree is already installed as a whole |
| Other agents | unchanged | Opt in later, one role at a time |
No migration.

## How the script works
`ask_external.py --role ui-designer --prompt-file brief.md --out answer.md [--attach file ...]`
1. Model: `$EXTERNAL_MODEL_<ROLE>` (e.g. `EXTERNAL_MODEL_UI_DESIGNER`), else
   `<config>/external-models.json` (the user's own, optional), else the skill's `models.json`.
2. Provider order: Codex if `codex` is on PATH (`codex exec -m <model> -C <empty temp dir> --sandbox
   read-only --skip-git-repo-check --ephemeral -o <out> -`, prompt on stdin, so Codex cannot read the project), else OpenRouter if
   `OPENROUTER_API_KEY` is set, else exit 3 = "no provider" and the agent does the work on Claude.
3. Guards: refuses attachments named like `.env*`, `*.pem`, `id_*`, `*credentials*`; refuses a
   prompt or attachment containing key-like text (`sk-`, `AKIA`, `-----BEGIN`); never prints keys.
4. Prints one line to stderr: provider, model, seconds, output path.
5. Gate: before anything else it walks up from the current directory to the first
   `.claude/app-profile.md` (or uses `--profile <path>`) and proceeds only if it has the line
   `External models: allowed`. No profile, no line, `off` or any other value: exit 6, and the agent
   does the work on Claude. It reads nothing else from the profile.

## Decisions needing sign-off
1. Default `ui-designer` model: `gpt-6.3-astra` on Codex, `openai/gpt-6.3-astra` on OpenRouter.
2. `ui-designer` gets `Bash`, limited by its instructions to running the bridge script. Still no Edit.
3. Off unless the project's profile says `External models: allowed`; a missing line means off
   (decided by the human December 15, 2026). The script enforces it (exit 6).
4. Only design inputs go out: the brief, tokens, component specs, the contract's field names.
   Never real records, database output or screenshots with data.

## Verification
| Check | Status |
|---|---|
| 19 unit tests with stubs (Codex argv, empty temp cwd, OpenRouter via local server, no provider 3, failure 4, guards 5, profile gate 6, model by role/env) | pass, December 15, 2026 |
| Real call through the bridge, Codex + `gpt-6.3-astra`, allowed profile | exit 0 in 8 s and 14 s; contrast ratios in the answers checked and exact |
| Gate with no profile, real run | exit 6 |
| `$build-awwwards-quality-sites` from Codex inside the bridge | model reported it available and used |
| OpenRouter real call | not checked: no key on this machine |
| Agents load in a new session | not checked until a new session |

## Not in scope
- Other roles (opt in later). claude-code-router or any gateway. Local Ollama/LM Studio models
  (16 GB Mac; small models handle tool calls poorly). Installing Codex or creating keys.
