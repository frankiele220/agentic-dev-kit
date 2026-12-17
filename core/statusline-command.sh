#!/bin/bash
# Two-line status line:
#   1: model · effort · fast │ project │ git branch │ PR + review state
#   2: % context │ 5h/7d rate limits │ running agents │ cost · duration
input=$(cat)

eval "$(echo "$input" | jq -r '
  @sh "MODEL=\(.model.display_name // "?")",
  @sh "EFFORT=\(.effort.level // "")",
  @sh "FAST=\(.fast_mode // false)",
  @sh "PROJECT_DIR=\(.workspace.project_dir // .cwd // "")",
  @sh "CWD=\(.workspace.current_dir // .cwd // "")",
  @sh "PCT=\(.context_window.used_percentage // 0)",
  @sh "TRANSCRIPT=\(.transcript_path // "")",
  @sh "PR_NUM=\(.pr.number // "")",
  @sh "PR_STATE=\(.pr.review_state // "")",
  @sh "RL5=\(.rate_limits.five_hour.used_percentage // "")",
  @sh "RL5_RESET=\(.rate_limits.five_hour.resets_at // "")",
  @sh "RL7=\(.rate_limits.seven_day.used_percentage // "")",
  @sh "COST=\(.cost.total_cost_usd // 0)",
  @sh "DUR_MS=\(.cost.total_duration_ms // 0)"
')"

RESET=$'\033[0m'; DIM=$'\033[2m'; BOLD=$'\033[1m'
CYAN=$'\033[36m'; BLUE=$'\033[34m'; MAGENTA=$'\033[35m'
GREEN=$'\033[32m'; YELLOW=$'\033[33m'; RED=$'\033[31m'
SEP="${DIM} │ ${RESET}"

# Color by percentage: green < 50, yellow < 80, red >= 80
pct_color() {
  local p=${1%%.*}; p=${p:-0}
  if   [ "$p" -ge 80 ]; then printf '%s' "$RED"
  elif [ "$p" -ge 50 ]; then printf '%s' "$YELLOW"
  else printf '%s' "$GREEN"; fi
}

# ---------- Line 1 ----------
L1="${CYAN}${BOLD}${MODEL}${RESET}"
[ -n "$EFFORT" ] && L1+="${DIM} · ${RESET}${EFFORT}"
[ "$FAST" = "true" ] && L1+="${DIM} · ${RESET}${YELLOW}⚡fast${RESET}"

PROJECT="${PROJECT_DIR##*/}"
L1+="${SEP}📁 ${BLUE}${PROJECT}${RESET}"

BRANCH=$(git -C "$CWD" branch --show-current 2>/dev/null)
[ -z "$BRANCH" ] && BRANCH=$(git -C "$CWD" rev-parse --short HEAD 2>/dev/null)
[ -n "$BRANCH" ] && L1+="${SEP}🌿 ${MAGENTA}${BRANCH}${RESET}"

# PR: prefer the open PR of the current branch (with its review state);
# otherwise use the last PR of the project repo mentioned in the transcript
PR=""
if [ -n "$PR_NUM" ]; then
  case "$PR_STATE" in
    approved)          ST="${GREEN}✓ approved${RESET}" ;;
    changes_requested) ST="${RED}✗ changes${RESET}" ;;
    pending)           ST="${YELLOW}● pending${RESET}" ;;
    draft)             ST="${DIM}◌ draft${RESET}" ;;
    "")                ST="" ;;
    *)                 ST="$PR_STATE" ;;
  esac
  PR="#${PR_NUM}${ST:+ $ST}"
elif [ -f "$TRANSCRIPT" ]; then
  REPO=$(git -C "$CWD" remote get-url origin 2>/dev/null | sed -E 's#^.*github\.com[:/]##; s#\.git$##')
  [ -n "$REPO" ] && LAST=$(grep -oE "github\.com/${REPO}/pull/[0-9]+" "$TRANSCRIPT" 2>/dev/null | tail -1)
  [ -n "$LAST" ] && PR="#${LAST##*/}${DIM} (latest)${RESET}"
fi
[ -n "$PR" ] && L1+="${SEP}🔀 PR ${PR}"

# ---------- Line 2 ----------
L2="🧠 $(pct_color "$PCT")${PCT%%.*}%${RESET}"

if [ -n "$RL5" ] || [ -n "$RL7" ]; then
  RL="⏳"
  if [ -n "$RL5" ]; then
    RL+=" 5h $(pct_color "$RL5")${RL5%%.*}%${RESET}"
    [ -n "$RL5_RESET" ] && RL+="${DIM} ↻$(date -r "$RL5_RESET" +%H:%M 2>/dev/null)${RESET}"
  fi
  [ -n "$RL7" ] && RL+=" ${DIM}·${RESET} 7d $(pct_color "$RL7")${RL7%%.*}%${RESET}"
  L2+="${SEP}${RL}"
fi

# Running agents: subagent transcripts written in the last 30s (estimate)
AGENTS=0
if [ -n "$TRANSCRIPT" ] && [ -d "${TRANSCRIPT%.jsonl}/subagents" ]; then
  AGENTS=$(find "${TRANSCRIPT%.jsonl}/subagents" -name 'agent-*.jsonl' -mtime -30s 2>/dev/null | wc -l | tr -d ' ')
fi
L2+="${SEP}🤖 ${AGENTS}"

# Session cost + duration
SECS=$(( ${DUR_MS%%.*} / 1000 ))
if [ "$SECS" -ge 3600 ]; then DUR="$((SECS/3600))h$(( (SECS%3600)/60 ))m"
else DUR="$((SECS/60))m"; fi
L2+="${SEP}💲$(printf '%.2f' "$COST") ${DIM}·${RESET} ⏱ ${DUR}"

printf '%s\n%s' "$L1" "$L2"
