#!/usr/bin/env python3
"""Validate a tasks/ directory produced by break-down-build-tasks.

Usage:
    validate_waves.py [tasks_dir] [--prd docs/PRD.md]

Checks the invariants that are easy to get wrong by hand and expensive to
discover later:

  ERROR   duplicate task numbers
  ERROR   depends_on referencing a task that does not exist
  ERROR   dependency cycles
  ERROR   a dependency in the same or a later wave (breaks the wave contract)
  ERROR   two tasks in one wave owning the same file (breaks parallelism)
  ERROR   a cited requirement that does not exist in the PRD      (with --prd)
  ERROR   a `must` requirement no task covers -- it will not get built (--prd)
  WARN    a `should`/`could` requirement no task covers            (with --prd)
  WARN    a task declaring no owned files (probably a decision, not a task)
  WARN    a task citing no requirements (infrastructure, or work nobody asked for)
  WARN    a task in a later wave than its dependencies require
          (accidental serialisation -- the main thing this skill exists to avoid)

Then recomputes critical path, max parallelism and serial ratio. If the README
disagrees with this output, the README is wrong.

No third-party dependencies. Exit status: 1 if any ERROR, else 0.
"""
import os
import re
import sys
from collections import defaultdict


def parse_task(path):
    """Parse the restricted YAML-ish frontmatter used by task files."""
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    m = re.match(r"^---\n(.*?)\n---", text, re.S)
    if not m:
        return None, "no frontmatter block"
    fm = m.group(1)

    def scalar(key):
        mm = re.search(rf"^{key}:[ \t]*(.*?)[ \t]*$", fm, re.M)
        return mm.group(1).strip() if mm else ""

    num_raw, wave_raw = scalar("task"), scalar("wave")
    if not re.fullmatch(r"\d+", num_raw or ""):
        return None, f"task: must be a number, got {num_raw!r}"
    if not re.fullmatch(r"\d+", wave_raw or ""):
        return None, f"wave: must be a number, got {wave_raw!r}"

    dep_raw = scalar("depends_on").lower()
    deps = []
    if dep_raw and dep_raw not in ("none", "-", "[]"):
        deps = [int(d) for d in re.findall(r"\d+", dep_raw)]

    req_raw = scalar("requirements")
    reqs = re.findall(r"\b([RA]\d+)\b", req_raw or "", re.I)
    reqs = [r.upper() for r in reqs]

    def dash_list(key):
        blk = re.search(rf"^{key}:[ \t]*\n((?:[ \t]*-[ \t]*\S.*\n?)*)", fm, re.M)
        if not blk:
            return []
        return [
            ln.strip().lstrip("-").strip()
            for ln in blk.group(1).splitlines()
            if ln.strip().lstrip("-").strip()
        ]

    files = dash_list("files")
    if not reqs:
        reqs = [r.upper() for r in re.findall(r"\b([RA]\d+)\b", " ".join(dash_list("requirements")), re.I)]

    return {
        "num": int(num_raw),
        "title": scalar("title") or "(untitled)",
        "wave": int(wave_raw),
        "deps": deps,
        "files": files,
        "reqs": reqs,
        "path": os.path.basename(path),
    }, None


def parse_prd(path):
    """Pull requirement and acceptance-criterion IDs out of the PRD tables.

    Expects rows shaped like:
        | R1 | <requirement text> | must |
        | A1 | <criterion>        | R1   |
    """
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    reqs = {}
    for m in re.finditer(
        r"^\|\s*(R\d+)\s*\|(.+?)\|\s*(must|should|could)\s*\|", text, re.M | re.I
    ):
        reqs[m.group(1).upper()] = {
            "priority": m.group(3).lower().strip(),
            "text": m.group(2).strip()[:70],
        }
    accs = {m.group(1).upper() for m in re.finditer(r"^\|\s*(A\d+)\s*\|", text, re.M)}
    return reqs, accs


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    root = args[0] if args else "tasks"
    prd_path = None
    if "--prd" in argv:
        i = argv.index("--prd")
        if i + 1 < len(argv):
            prd_path = argv[i + 1]

    if not os.path.isdir(root):
        print(f"error: {root}/ is not a directory")
        return 1

    names = sorted(
        f for f in os.listdir(root)
        if f.endswith(".md") and f.lower() != "readme.md"
    )
    if not names:
        print(f"error: no task files in {root}/")
        return 1

    errors, warns, tasks = [], [], {}
    for n in names:
        t, err = parse_task(os.path.join(root, n))
        if err:
            errors.append(f"{n}: {err}")
            continue
        if t["num"] in tasks:
            errors.append(
                f"duplicate task number {t['num']:02d}: "
                f"{tasks[t['num']]['path']} and {t['path']}"
            )
            continue
        tasks[t["num"]] = t

    # --- referential integrity ---
    for num, t in sorted(tasks.items()):
        for d in t["deps"]:
            if d not in tasks:
                errors.append(f"task {num:02d} depends on {d:02d}, which does not exist")

    # --- cycles (iterative DFS with colouring) ---
    WHITE, GREY, BLACK = 0, 1, 2
    color = {n: WHITE for n in tasks}

    def find_cycle(start):
        stack = [(start, iter(tasks[start]["deps"]))]
        color[start] = GREY
        path = [start]
        while stack:
            node, it = stack[-1]
            advanced = False
            for d in it:
                if d not in tasks:
                    continue
                if color[d] == GREY:
                    return path[path.index(d):] + [d]
                if color[d] == WHITE:
                    color[d] = GREY
                    path.append(d)
                    stack.append((d, iter(tasks[d]["deps"])))
                    advanced = True
                    break
            if not advanced:
                color[node] = BLACK
                stack.pop()
                if path:
                    path.pop()
        return None

    for n in sorted(tasks):
        if color[n] == WHITE:
            cyc = find_cycle(n)
            if cyc:
                errors.append("dependency cycle: " + " -> ".join(f"{c:02d}" for c in cyc))
                break

    # --- wave contract: every dependency strictly earlier ---
    for num, t in sorted(tasks.items()):
        for d in t["deps"]:
            if d in tasks and tasks[d]["wave"] >= t["wave"]:
                errors.append(
                    f"task {num:02d} (wave {t['wave']}) depends on {d:02d} "
                    f"(wave {tasks[d]['wave']}) -- a dependency must be in an earlier wave"
                )

    # --- file disjointness within a wave ---
    by_wave = defaultdict(list)
    for num, t in tasks.items():
        by_wave[t["wave"]].append(num)
    for wave, members in sorted(by_wave.items()):
        owner = {}
        for num in sorted(members):
            for f in tasks[num]["files"]:
                if f in owner:
                    errors.append(
                        f"wave {wave}: tasks {owner[f]:02d} and {num:02d} both own "
                        f"{f!r} -- they cannot run in parallel"
                    )
                else:
                    owner[f] = num

    # --- requirement traceability ---
    coverage_lines = []
    if prd_path:
        if not os.path.isfile(prd_path):
            errors.append(f"--prd {prd_path} does not exist")
        else:
            reqs, accs = parse_prd(prd_path)
            known = set(reqs) | accs
            covered = defaultdict(list)
            for num, t in sorted(tasks.items()):
                for r in t["reqs"]:
                    if r not in known:
                        errors.append(
                            f"task {num:02d} cites {r}, which is not in {prd_path}"
                        )
                    else:
                        covered[r].append(num)
                if not t["reqs"]:
                    warns.append(
                        f"task {num:02d} cites no requirements -- infrastructure, "
                        f"or work nobody asked for?"
                    )
            for r, meta in sorted(reqs.items(), key=lambda kv: int(kv[0][1:])):
                if r not in covered:
                    msg = f"{r} ({meta['priority']}) is covered by no task: {meta['text']}"
                    if meta["priority"] == "must":
                        errors.append(msg + " -- it will not get built")
                    else:
                        warns.append(msg)
            n_must = sum(1 for m in reqs.values() if m["priority"] == "must")
            must_cov = sum(
                1 for r, m in reqs.items()
                if m["priority"] == "must" and r in covered
            )
            n_cited = len(set(covered) & set(reqs))
            coverage_lines = [
                f"requirements    {n_cited}/{len(reqs)} cited  "
                f"({must_cov}/{n_must} must covered)",
            ]

    # --- warnings ---
    for num, t in sorted(tasks.items()):
        if not t["files"]:
            warns.append(f"task {num:02d} owns no files -- is it a task, or a decision?")
        need = 1 + max((tasks[d]["wave"] for d in t["deps"] if d in tasks), default=0)
        if t["wave"] > need:
            warns.append(
                f"task {num:02d} is in wave {t['wave']} but only needs wave {need} "
                f"-- accidental serialisation, move it earlier"
            )

    # Structural errors make the metrics meaningless AND unsafe to compute
    # (a cycle sends any longest-path walk into infinite recursion). Report what
    # we found and stop, rather than crashing and printing nothing at all.
    fatal = [e for e in errors if "cycle" in e or "does not exist" in e]
    if fatal:
        for w in warns:
            print(f"WARN   {w}")
        for e in errors:
            print(f"ERROR  {e}")
        print(f"\nFAILED — {len(errors)} error(s), {len(warns)} warning(s)")
        print("       skipped critical-path metrics: the dependency graph is not a DAG")
        return 1

    # --- metrics: longest chain over a graph proven acyclic above ---
    depth_cache, pred = {}, {}
    for n in sorted(tasks, key=lambda k: tasks[k]["wave"]):
        best, best_p = 1, None
        for d in tasks[n]["deps"]:
            if d in tasks and d in depth_cache:
                cand = 1 + depth_cache[d]
                if cand > best:
                    best, best_p = cand, d
        depth_cache[n], pred[n] = best, best_p

    end_node = max(tasks, key=lambda n: (depth_cache[n], -n)) if tasks else None
    chain = []
    while end_node is not None:
        chain.append(end_node)
        end_node = pred.get(end_node)
    chain.reverse()

    n_tasks = len(tasks)
    n_waves = max((t["wave"] for t in tasks.values()), default=0)
    widest = max(by_wave.items(), key=lambda kv: (len(kv[1]), -kv[0])) if by_wave else (0, [])

    print(f"tasks/          {n_tasks} tasks, {n_waves} waves")
    print(f"critical path   {' -> '.join(f'{c:02d}' for c in chain)}  ({len(chain)} deep)")
    print(f"max parallelism {len(widest[1])}  (wave {widest[0]})")
    print(f"serial ratio    {n_tasks / n_waves:.2f}" if n_waves else "serial ratio    n/a")
    for line in coverage_lines:
        print(line)
    print()
    for wave in sorted(by_wave):
        members = sorted(by_wave[wave])
        flag = "  <- single-task wave, justify it" if len(members) == 1 else ""
        print(f"  wave {wave}: {len(members)} parallel  "
              f"[{' '.join(f'{m:02d}' for m in members)}]{flag}")
    print()

    for w in warns:
        print(f"WARN   {w}")
    for e in errors:
        print(f"ERROR  {e}")

    if errors:
        print(f"\nFAILED — {len(errors)} error(s), {len(warns)} warning(s)")
        return 1
    print(f"\nOK — 0 errors, {len(warns)} warning(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
