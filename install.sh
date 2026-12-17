#!/usr/bin/env bash
# Install the agentic-dev-kit (agents, skills, status line, settings) into a Claude Code config directory.
#   ./install.sh                     install into $CLAUDE_CONFIG_DIR (or ~/.claude)
#   ./install.sh --target DIR        install somewhere else
#   ./install.sh --dry-run           show what would change, write nothing
# Existing files that differ are copied to <target>/.harness-backup-<timestamp>/ first.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
DRY=0

while [ $# -gt 0 ]; do
  case "$1" in
    --target) TARGET="${2:?--target needs a directory}"; shift 2 ;;
    --dry-run) DRY=1; shift ;;
    -h|--help) sed -n '2,7p' "$0"; exit 0 ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
done
TARGET="${TARGET/#\~/$HOME}"
STAMP="$(date +%Y%m%d-%H%M%S)"
BACKUP="$TARGET/.harness-backup-$STAMP"
CHANGED=0

say() { printf '%s\n' "$*"; }
run() { if [ "$DRY" = 1 ]; then say "  [dry-run] $*"; else "$@"; fi; }

install_file() {  # src dst
  local src="$1" dst="$2" rel="${2#"$TARGET"/}"
  if [ -e "$dst" ] && cmp -s "$src" "$dst"; then return 0; fi
  if [ -e "$dst" ]; then
    run mkdir -p "$BACKUP/$(dirname "$rel")"
    run cp -p "$dst" "$BACKUP/$rel"
    say "  update  $rel  (old copy in .harness-backup-$STAMP)"
  else
    say "  add     $rel"
  fi
  run mkdir -p "$(dirname "$dst")"
  run cp -p "$src" "$dst"
  CHANGED=$((CHANGED + 1))
}

install_tree() {  # srcdir dstdir
  local f
  while IFS= read -r f; do
    install_file "$1/$f" "$2/$f"
  done < <(cd "$1" && find . -type f ! -name .DS_Store | sed 's|^\./||' | sort)
}

say "Installing into $TARGET$([ "$DRY" = 1 ] && echo '  (dry run, nothing is written)')"
[ "$DRY" = 1 ] || mkdir -p "$TARGET"

# --- tool checks (warn, never fail) ---
command -v python3 >/dev/null || { echo "python3 is required" >&2; exit 1; }
command -v jq >/dev/null || say "  warn: jq not found; the status line needs it (brew install jq)"
HAVE_RTK=0; command -v rtk >/dev/null && HAVE_RTK=1
[ "$HAVE_RTK" = 1 ] || say "  warn: rtk not found; its hook will be skipped (RTK.md is still installed)"

# --- core ---
install_tree "$HERE/core/agents" "$TARGET/agents"
install_tree "$HERE/core/skills" "$TARGET/skills"
install_file "$HERE/core/statusline-command.sh" "$TARGET/statusline-command.sh"
install_file "$HERE/core/RTK.md" "$TARGET/RTK.md"
install_file "$HERE/core/app-profile.template.md" "$TARGET/templates/app-profile.md"
install_tree "$HERE/core/rules" "$TARGET/rules"

# --- rules import: exactly one "@rules/engineering-rules.md" line in <target>/CLAUDE.md ---
IMPORT_LINE="@rules/engineering-rules.md"
CLAUDE_MD="$TARGET/CLAUDE.md"
if [ -f "$CLAUDE_MD" ] && grep -Fxq "$IMPORT_LINE" "$CLAUDE_MD"; then
  :  # already imported
elif [ -f "$CLAUDE_MD" ]; then
  run mkdir -p "$BACKUP"
  run cp -p "$CLAUDE_MD" "$BACKUP/CLAUDE.md"
  say "  update  CLAUDE.md  (added $IMPORT_LINE; old copy in .harness-backup-$STAMP)"
  if [ "$DRY" != 1 ]; then
    # ensure the existing text ends with a newline, then append a blank line, comment and import
    [ -s "$CLAUDE_MD" ] && [ -n "$(tail -c1 "$CLAUDE_MD")" ] && printf '\n' >> "$CLAUDE_MD"
    printf '\n# agentic-dev-kit rules\n%s\n' "$IMPORT_LINE" >> "$CLAUDE_MD"
  fi
  CHANGED=$((CHANGED + 1))
else
  say "  add     CLAUDE.md  ($IMPORT_LINE)"
  if [ "$DRY" != 1 ]; then
    printf '# agentic-dev-kit rules\n%s\n' "$IMPORT_LINE" > "$CLAUDE_MD"
  fi
  CHANGED=$((CHANGED + 1))
fi

[ "$DRY" = 1 ] || chmod +x "$TARGET/statusline-command.sh" 2>/dev/null || true

# --- settings merge (never overwrites your values) ---
args=(--template "$HERE/core/settings.template.json" --target "$TARGET/settings.json"
      --config-dir "$TARGET" --backup-dir "$BACKUP")
[ "$HAVE_RTK" = 1 ] && args+=(--have-rtk)
[ "$DRY" = 1 ] && args+=(--dry-run)
python3 -I "$HERE/scripts/merge_settings.py" "${args[@]}"

say ""
say "Done: $CHANGED file(s) added or updated."
say "Secrets are never installed; set any API keys you need yourself (shell profile or settings.json \"env\")."
say "Restart Claude Code (or open /hooks once) so settings and hooks reload."
