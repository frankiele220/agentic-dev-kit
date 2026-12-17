#!/usr/bin/env python3
"""Render docs/PRD.md into docs/PRD.html using the skill's brand template.

Usage:
    render_prd.py docs/PRD.md docs/PRD.html --brand default --project "Name" \
                  [--one-liner "..."] [--template <path>]

Handles the subset of Markdown a PRD actually uses -- headed sections, tables,
lists, fenced code, blockquotes, inline emphasis -- and applies the conventions
the template's CSS expects: tables wrapped for horizontal scroll, priority
badges, requirement-id styling, and an open-questions callout.

Deliberately not a general Markdown engine. A PRD has a known shape, and a small
predictable renderer beats a dependency here.
"""
import argparse
import base64
import html
import os
import pathlib
import re

# One neutral built-in kit. For your own brand, pass --brand-name / --hero1 / --hero2 /
# --herotext / --herosub / --accent and, optionally, --logo-dir with
# logo-<slug>-on-dark.png and logo-<slug>-on-light.png (see --brand-slug).
# With no logo files the page shows the brand name as alt text instead of an image.
BRANDS = {
    "default": dict(name="Your Product", hero1="#0F172A", hero2="#1E293B",
                    herotext="#ffffff", herosub="#CBD5E1", accent="#38BDF8", slug="default"),
}
LOGO_DIR = pathlib.Path.home() / ".claude/skills/create-workflow-document/branding/logos"


def b64(path):
    p = pathlib.Path(path)
    if not p.is_file():
        return ""
    return "data:image/png;base64," + base64.b64encode(p.read_bytes()).decode()


def b64_favicon(path, px=64):
    """Downscale to a small square before embedding.

    The brand wordmarks are ~180 KB PNGs. Embedding one at full size purely to
    serve as a 16x16 tab icon adds a quarter of a megabyte to every PRD for no
    visible benefit, so shrink it first. Falls back to the full image where
    `sips` is unavailable (non-macOS).
    """
    import shutil, subprocess, tempfile
    src = pathlib.Path(path)
    if not src.is_file():
        return ""
    if not shutil.which("sips"):
        return b64(src)
    with tempfile.TemporaryDirectory() as td:
        out = pathlib.Path(td) / "favicon.png"
        r = subprocess.run(
            ["sips", "-Z", str(px), str(src), "--out", str(out)],
            capture_output=True,
        )
        return b64(out) if r.returncode == 0 and out.is_file() else b64(src)


def inline(text):
    """Inline emphasis, code, and links. Escape first so content can't inject."""
    t = html.escape(text)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", t)
    t = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', t)
    return t


def cell(text):
    """A table cell, with PRD-specific decoration."""
    t = inline(text.strip())
    if re.fullmatch(r"must|should|could", text.strip(), re.I):
        p = text.strip().lower()
        return f'<span class="pri {p}">{p}</span>'
    if re.fullmatch(r"[RAQ]\d+", text.strip()):
        return f'<span class="rid">{text.strip()}</span>'
    # ids appearing inside a longer cell, e.g. "R1, R4"
    t = re.sub(r"\b([RAQ]\d+)\b", r'<span class="rid">\1</span>', t)
    return t


def split_row(line):
    return [c for c in line.strip().strip("|").split("|")]


def render(md):
    """Markdown -> (body_html, toc_html, section_count)."""
    lines = md.split("\n")
    out, toc = [], []
    i, sec_open, sec_n = 0, False, 0

    def close_section():
        nonlocal sec_open
        if sec_open:
            out.append("</section>")
            sec_open = False

    while i < len(lines):
        ln = lines[i]

        # fenced code
        if ln.startswith("```"):
            i += 1
            buf = []
            while i < len(lines) and not lines[i].startswith("```"):
                buf.append(html.escape(lines[i]))
                i += 1
            i += 1
            out.append("<pre><code>" + "\n".join(buf) + "</code></pre>")
            continue

        # h1 -> skipped (the hero carries the title)
        if ln.startswith("# "):
            i += 1
            continue

        # h2 -> a numbered section
        m = re.match(r"^##\s+(?:(\d+)\.\s*)?(.+)$", ln)
        if m and not ln.startswith("###"):
            close_section()
            sec_n += 1
            num, title = m.group(1), m.group(2).strip()
            sid = f"s{sec_n}"
            label = f'<span class="num">{num}</span>' if num else ""
            is_open = "open question" in title.lower()
            out.append(f'<section id="{sid}"'
                       + (' class="has-open"' if is_open else "") + ">")
            out.append(f"<h2>{label}{inline(title)}</h2>")
            sec_open = True
            toc.append(f'<li><a href="#{sid}">{inline(title)}</a></li>')
            i += 1
            continue

        if ln.startswith("### "):
            out.append(f"<h3>{inline(ln[4:].strip())}</h3>")
            i += 1
            continue

        # table
        if ln.strip().startswith("|") and i + 1 < len(lines) \
                and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
            head = split_row(ln)
            i += 2
            body = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                body.append(split_row(lines[i]))
                i += 1
            th = "".join(f"<th>{inline(h.strip())}</th>" for h in head)
            trs = []
            for row in body:
                tds = "".join(f"<td>{cell(c)}</td>" for c in row)
                trs.append(f"<tr>{tds}</tr>")
            out.append('<div class="tw"><table><thead><tr>' + th
                       + "</tr></thead><tbody>" + "".join(trs)
                       + "</tbody></table></div>")
            continue

        # blockquote
        if ln.startswith("> "):
            buf = []
            while i < len(lines) and lines[i].startswith("> "):
                buf.append(lines[i][2:])
                i += 1
            out.append("<blockquote>" + inline(" ".join(buf)) + "</blockquote>")
            continue

        # lists
        if re.match(r"^\s*[-*]\s+", ln):
            items = []
            while i < len(lines) and re.match(r"^\s*[-*]\s+", lines[i]):
                items.append(re.sub(r"^\s*[-*]\s+", "", lines[i]))
                i += 1
            out.append("<ul>" + "".join(f"<li>{inline(x)}</li>" for x in items) + "</ul>")
            continue
        if re.match(r"^\s*\d+\.\s+", ln):
            items = []
            while i < len(lines) and re.match(r"^\s*\d+\.\s+", lines[i]):
                items.append(re.sub(r"^\s*\d+\.\s+", "", lines[i]))
                i += 1
            out.append("<ol>" + "".join(f"<li>{inline(x)}</li>" for x in items) + "</ol>")
            continue

        if ln.strip() in ("---", "***"):
            i += 1
            continue

        if ln.strip() == "":
            i += 1
            continue

        # paragraph
        buf = []
        while i < len(lines) and lines[i].strip() and not re.match(
                r"^(#|\||>|```|\s*[-*]\s|\s*\d+\.\s|---$)", lines[i]):
            buf.append(lines[i])
            i += 1
        out.append("<p>" + inline(" ".join(buf)) + "</p>")

    close_section()
    return "\n".join(out), "\n".join(toc), sec_n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--brand", default="default", choices=sorted(BRANDS))
    ap.add_argument("--brand-name")
    ap.add_argument("--brand-slug")
    for k in ("hero1", "hero2", "herotext", "herosub", "accent"):
        ap.add_argument(f"--{k}")
    ap.add_argument("--logo-dir")
    ap.add_argument("--project", required=True)
    ap.add_argument("--one-liner", default="")
    ap.add_argument("--status", default="Draft")
    ap.add_argument("--template", default=str(
        pathlib.Path(__file__).resolve().parent.parent / "assets/prd-template.html"))
    a = ap.parse_args()

    md = pathlib.Path(a.src).read_text(encoding="utf-8")
    body, toc, _ = render(md)
    tpl = pathlib.Path(a.template).read_text(encoding="utf-8")
    br = dict(BRANDS[a.brand])
    if a.brand_name:
        br["name"] = a.brand_name
    if a.brand_slug:
        br["slug"] = a.brand_slug
    for k in ("hero1", "hero2", "herotext", "herosub", "accent"):
        if getattr(a, k):
            br[k] = getattr(a, k)
    logo_dir = pathlib.Path(a.logo_dir) if a.logo_dir else LOGO_DIR

    reqs = len(set(re.findall(r"^\|\s*(R\d+)\s*\|", md, re.M)))
    opens = len(set(re.findall(r"^\|\s*(Q\d+)\s*\|", md, re.M)))
    date = re.search(r"^\|\s*Captured\s*\|\s*(\S+)\s*\|", md, re.M)

    subs = {
        "HERO1": br["hero1"], "HERO2": br["hero2"], "HEROTEXT": br["herotext"],
        "HEROSUB": br["herosub"], "ACCENT": br["accent"], "BRAND_NAME": br["name"],
        "PROJECT_NAME": a.project, "ONE_LINER": a.one_liner, "STATUS": a.status,
        "CAPTURED_DATE": date.group(1) if date else "",
        "REQ_COUNT": str(reqs), "OPEN_COUNT": str(opens),
        "TOC": toc, "BODY": body,
        "LOGO_DARK_SRC": b64(logo_dir / f"logo-{br['slug']}-on-dark.png"),
        "LOGO_LIGHT_SRC": b64(logo_dir / f"logo-{br['slug']}-on-light.png"),
        "FAVICON_SRC": b64_favicon(logo_dir / f"logo-{br['slug']}-on-dark.png") or "data:,",
    }
    for k, v in subs.items():
        tpl = tpl.replace("{{" + k + "}}", v)

    # A template that mentions a placeholder inside a comment would get
    # substituted twice, duplicating every element id. Catch that here rather
    # than shipping invalid HTML that still looks fine in a browser.
    ids = re.findall(r'<section id="([^"]+)"', tpl)
    dupes = sorted({i for i in ids if ids.count(i) > 1})
    if dupes:
        raise SystemExit(
            f"refusing to write {a.dst}: duplicate section ids {dupes}. "
            "The template probably contains a placeholder token more than once."
        )

    leftover = re.findall(r"\{\{[A-Z_]+\}\}", tpl)
    pathlib.Path(a.dst).write_text(tpl, encoding="utf-8")
    print(f"wrote {a.dst}  ({len(tpl):,} bytes, {reqs} requirements, "
          f"{opens} open questions, {len(ids)} sections)")
    if leftover:
        print("  WARNING unsubstituted placeholders:", sorted(set(leftover)))


if __name__ == "__main__":
    main()
