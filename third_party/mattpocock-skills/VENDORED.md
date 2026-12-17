# Vendored: mattpocock/skills

- Source: https://github.com/mattpocock/skills (MIT, see `LICENSE` in this folder)
- Commit: `6f7f783` (November 25, 2026)
- Copied into `core/skills/` unchanged, except:
  - `code-review` is renamed **`review-standards-spec`** (folder, `name:`, display name), because Claude Code ships its own
    `code-review` skill; `implement/SKILL.md` and `tdd/SKILL.md` use the new name.
- Skills: the "main flow" `grill-with-docs`, `to-spec`, `to-tickets`, `implement`, `review-standards-spec`, `retro`; what
  they call: `grilling`, `domain-modeling`, `tdd`, `codebase-design`, `writing-for-agents`; and
  `setup-matt-pocock-skills` (run once per repo).

## Updating
1. `git clone --depth 1 https://github.com/mattpocock/skills /tmp/mps` and note the new commit.
2. Copy the same folders over the ones in `core/skills/`, re-apply the rename above, update the commit line here.
3. Read the diff before merging: these skills drive agents that write code and open issues.
