#!/usr/bin/env python3
"""Merge core/settings.template.json into a target settings.json without clobbering it.

Rules: never remove or overwrite an existing value; add what is missing; append hooks that
are not already present (matched by command string). Prints what it did. Never writes secrets.
"""
import argparse, json, os, shlex, shutil, sys, time
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--template", required=True)
ap.add_argument("--target", required=True)
ap.add_argument("--config-dir", required=True)
ap.add_argument("--have-rtk", action="store_true")
ap.add_argument("--dry-run", action="store_true")
ap.add_argument("--backup-dir", required=True)
a = ap.parse_args()

tpl = json.loads(Path(a.template).read_text())
tgt_path = Path(a.target)
cur = json.loads(tgt_path.read_text()) if tgt_path.exists() else {}
orig = json.dumps(cur, sort_keys=True)
cfg = a.config_dir.rstrip("/")
notes = []

# statusLine: point at the installed script, not at ~/.claude
if "statusLine" in tpl:
    tpl["statusLine"]["command"] = f"bash {shlex.quote(cfg + '/statusline-command.sh')}"

# hooks to add
want = {"PreToolUse": []}
for entry in tpl.get("hooks", {}).get("PreToolUse", []):
    cmds = [h.get("command", "") for h in entry.get("hooks", [])]
    if any(c.startswith("rtk ") for c in cmds) and not a.have_rtk:
        notes.append("skipped hook 'rtk hook claude' (rtk not installed; install rtk, then re-run)")
        continue
    want["PreToolUse"].append(entry)

# env: add missing keys only
for k, v in (tpl.get("env") or {}).items():
    if k not in cur.setdefault("env", {}):
        cur["env"][k] = v; notes.append(f"added env {k}")

# scalars / objects: set only if absent; report differences
for k, v in tpl.items():
    if k in ("env", "hooks"):
        continue
    if k not in cur:
        cur[k] = v; notes.append(f"added {k}")
    elif cur[k] != v:
        notes.append(f"kept your {k} = {json.dumps(cur[k])} (template has {json.dumps(v)})")

# hooks: append missing entries
have = {h.get("command") for ev in cur.get("hooks", {}).values() for e in ev for h in e.get("hooks", [])}
for event, entries in want.items():
    for e in entries:
        new = [h for h in e["hooks"] if h.get("command") not in have]
        if new:
            cur.setdefault("hooks", {}).setdefault(event, []).append({**e, "hooks": new})
            notes.append(f"added {event} hook: {new[0]['command']}")

changed = json.dumps(cur, sort_keys=True) != orig
for n in notes:
    print("  settings:", n)
if not changed:
    print("  settings: no changes"); sys.exit(0)
if a.dry_run:
    print("  [dry-run] would write", tgt_path); sys.exit(0)
tgt_path.parent.mkdir(parents=True, exist_ok=True)
if tgt_path.exists():
    b = Path(a.backup_dir) / "settings.json"
    b.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(tgt_path, b); print(f"  settings: old copy saved to {b}")
tmp = tgt_path.with_suffix(".json.tmp")
tmp.write_text(json.dumps(cur, indent=2) + "\n")
os.chmod(tmp, 0o600 if not tgt_path.exists() else (tgt_path.stat().st_mode & 0o777))
tmp.replace(tgt_path)
print("  settings: written")
