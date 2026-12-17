#!/usr/bin/env python3
"""Build a branded, self-contained user-manual slide deck from a JSON spec.

Everything (logo, favicon, screenshots, animated recap) is base64-inlined, so the
result is one .html file you can email or drop on a static host.

    python3 build_deck.py deck.json

See references/spec-format.md for the full schema.
"""
import argparse, base64, html, json, pathlib, sys

try:
    from PIL import Image
except ImportError:
    Image = None

# One neutral built-in kit. To use your own brand, either add an entry here or pass
# "brand_def": {...} (same keys) in the spec. "logo" and "favicon" are file names under
# the spec's assets_root; leave them None (or missing on disk) to get a text wordmark.
BRANDS = {
    "default": {"ink": "#111827", "muted": "#5C6779", "blue": "#2563EB", "navy": "#1E3A8A",
                "banner": "#1E293B", "accent": "#60A5FA", "cover_a": "#0f172a", "cover_b": "#1e293b",
                "logo": None, "favicon": None, "label": "Your Product"},
}
RED = "#E03127"
MIME = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".gif": "image/gif",
        ".svg": "image/svg+xml", ".webp": "image/webp"}


def b64(path):
    p = pathlib.Path(path)
    return f"data:{MIME.get(p.suffix.lower(), 'application/octet-stream')};base64," + \
           base64.b64encode(p.read_bytes()).decode()


def annotation_svg(callouts, w, h):
    """Numbered red badges with arrows, as an SVG overlaid on the screenshot.

    SVG rather than burning pixels in: the numbers stay sharp at any zoom, and you can
    nudge a coordinate later without re-exporting the image.
    """
    if not callouts:
        return ""
    r = max(13, round(min(w, h) * 0.019))
    fs = round(r * 1.16)
    out = [f'<svg class="shot-ann" viewBox="0 0 {w} {h}" preserveAspectRatio="none" '
           f'xmlns="http://www.w3.org/2000/svg" aria-hidden="true">',
           '<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5.5" '
           'markerHeight="5.5" orient="auto-start-reverse">'
           f'<path d="M0,0 L10,5 L0,10 z" fill="{RED}"/></marker></defs>']
    for n, c in enumerate(callouts, start=1):
        (bx, by), (tx, ty) = c["badge"], c["target"]
        dx, dy = tx - bx, ty - by
        dist = max((dx * dx + dy * dy) ** 0.5, 1)
        sx, sy = bx + dx / dist * (r + 2), by + dy / dist * (r + 2)
        ex, ey = tx - dx / dist * 5, ty - dy / dist * 5
        out += [f'<line x1="{sx:.0f}" y1="{sy:.0f}" x2="{ex:.0f}" y2="{ey:.0f}" '
                f'stroke="{RED}" stroke-width="2.6" marker-end="url(#ah)"/>',
                f'<circle cx="{bx}" cy="{by}" r="{r}" fill="{RED}" stroke="#fff" stroke-width="2"/>',
                f'<text x="{bx}" y="{by + fs*0.35:.0f}" text-anchor="middle" fill="#fff" '
                f'font-family="Plus Jakarta Sans, Helvetica, Arial, sans-serif" '
                f'font-weight="800" font-size="{fs}">{n}</text>']
    out.append("</svg>")
    return "".join(out)


def build(spec_path):
    spec = json.loads(pathlib.Path(spec_path).read_text())
    base = pathlib.Path(spec_path).parent
    out = pathlib.Path(spec["out"])
    out.parent.mkdir(parents=True, exist_ok=True)

    brand = dict(BRANDS.get(spec.get("brand", "default"), BRANDS["default"]))
    brand.update(spec.get("brand_def", {}))
    assets = pathlib.Path(spec.get("assets_root", "."))

    def asset_b64(name):
        return b64(assets / name) if name and (assets / name).is_file() else None

    logo_src = asset_b64(brand.get("logo"))
    favicon = asset_b64(brand.get("favicon")) or "data:,"
    # No logo file: fall back to a text wordmark with the same CSS class.
    def logo_tag(cls):
        if logo_src:
            return f'<img class="{cls}" src="{logo_src}" alt="{brand["label"]}">'
        return f'<div class="{cls}" style="font-weight:800;letter-spacing:.04em">{brand["label"]}</div>'
    product = spec["product"]
    ver, date = spec.get("version", "v1.0"), spec.get("date", "")
    meta_line = f"{ver} &middot; {date}"

    shots_dir = base / spec.get("shots_dir", ".")
    css = (pathlib.Path(__file__).parent.parent / "assets" / "deck.css").read_text()
    for k, v in brand.items():
        if isinstance(v, str):
            css = css.replace(f"__{k.upper()}__", v)

    slides, labels = [], []

    def banner():
        return (f'<div class="banner">{logo_tag("banner-logo")}'
                f'<div class="banner-title">{product}</div></div>')

    def footer():
        return ('<div class="slide-footer"><div class="footer-brand">'
                f'{brand["label"]}<span> &middot; {product}</span></div>'
                f'<span>{meta_line}</span></div>')

    for sl in spec["slides"]:
        i = len(slides) + 1
        t = sl["type"]

        if t == "cover":
            labels.append(sl.get("label", f"{product} — User Manual"))
            slides.append(f'''<section class="slide is-cover active" data-idx="{i}">
      <div class="cover-inner">
        {logo_tag("cover-logo")}
        <div class="cover-kicker">{sl.get("kicker", product)}</div>
        <h1 class="cover-title">{sl.get("title", "User Manual")}</h1>
        <p class="cover-sub">{sl.get("sub", "")}</p>
        <div class="cover-meta">{sl.get("org", brand["label"])} &nbsp;&middot;&nbsp; {ver} &nbsp;&middot;&nbsp; {date}</div>
        <div class="cover-hint">Use <b>&larr; &rarr;</b> arrows, <b>space</b>, number keys, or swipe to navigate &middot; <b>F</b> for fullscreen</div>
      </div>
    </section>''')

        elif t == "section":
            labels.append(sl.get("label", sl["title"]))
            slides.append(f'''<section class="slide is-section" data-idx="{i}">
      <div class="section-inner">
        {logo_tag("section-logo")}
        <div class="section-kicker">{sl.get("kicker", "")}</div>
        <h2 class="section-title">{sl["title"]}</h2>
        <p class="section-sub">{sl.get("sub", "")}</p>
      </div>
      <div class="section-footer">{brand["label"]} · {product}</div>
    </section>''')

        elif t == "step":
            shot = shots_dir / sl["shot"]
            if not shot.exists():
                for ext in (".jpg", ".png", ".jpeg"):
                    if (shots_dir / (sl["shot"] + ext)).exists():
                        shot = shots_dir / (sl["shot"] + ext); break
            if not shot.exists():
                sys.exit(f"screenshot not found: {sl['shot']} in {shots_dir}")
            w, h = (Image.open(shot).size if Image else (sl.get("w", 1512), sl.get("h", 804)))
            cos = sl.get("callouts", [])
            ann = annotation_svg(cos, w, h)
            callout_html = "".join(
                f'<div class="callout"><div class="callout-num">{n}</div>'
                f'<div class="callout-text">{c["text"]}</div></div>'
                for n, c in enumerate(cos, start=1))
            warn = (f'<div class="slide-warn"><span class="slide-warn-ico">&#9888;</span>'
                    f'<span>{sl["warn"]}</span></div>') if sl.get("warn") else ""
            labels.append(sl.get("label", sl["heading"]))
            slides.append(f'''<section class="slide" data-idx="{i}">
      {banner()}
      <div class="slide-body">
        <div class="step-heading">{sl["heading"]}</div>
        <div class="step-instruction">{sl.get("instruction", "")}</div>
        {warn}
        <div class="content-grid">
          <div class="screenshot-wrap shot">
            <img src="{b64(shot)}" alt="{html.escape(sl["heading"])}">{ann}
          </div>
          <div class="callouts">{callout_html}</div>
        </div>
      </div>
      {footer()}
    </section>''')

        elif t == "html":
            labels.append(sl.get("label", sl["heading"]))
            slides.append(f'''<section class="slide" data-idx="{i}">
      {banner()}
      <div class="slide-body overview-body">
        <div class="step-heading">{sl["heading"]}</div>
        <div class="overview-lead">{sl.get("lead", "")}</div>
        {sl.get("body", "")}
      </div>
      {footer()}
    </section>''')

        elif t == "preview":
            p = spec["preview"]
            gif = out.parent / (p.get("file") or p["gif"])
            if not gif.exists():
                sys.exit(f"preview animation not found: {gif}")
            labels.append(sl.get("label", "The Whole Flow — Animated Recap"))
            slides.append(f'''<section class="slide" data-idx="{i}">
      {banner()}
      <div class="slide-body">
        <div class="step-heading">{sl.get("heading", "The Whole Flow &mdash; Animated Recap")}</div>
        <div class="step-instruction">{sl.get("instruction", "Every step in this manual, in order, one frame at a time.")}</div>
        <div class="preview-wrap"><img src="{b64(gif)}" alt="Animated walkthrough recap"></div>
        <div class="preview-meta">
          <span class="preview-chip">Loops automatically</span>
          <span>{p["steps"]} steps &middot; {p["loop_s"]}s &middot; one frame per step.</span>
          <span>Full-motion version with captions: <code>{p["mp4"]}</code></span>
        </div>
      </div>
      {footer()}
    </section>''')
        else:
            sys.exit(f"unknown slide type: {t}")

    nav = "".join(f'<button data-go="{n}">{n}</button>' for n in range(1, len(slides) + 1))
    labels_js = ",\n  ".join("'" + l.replace("\\", "\\\\").replace("'", "\\'") + "'" for l in labels)
    anchors = json.dumps(spec.get("anchors", {}))
    js = (pathlib.Path(__file__).parent.parent / "assets" / "deck.js").read_text()

    doc = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{spec.get("title", product + " — User Manual")}</title>
<link rel="icon" type="image/png" href="{favicon}">
<link href="https://fonts.googleapis.com/css2?family=Libre+Franklin:wght@400;500;600&family=Plus+Jakarta+Sans:wght@700;800&display=swap" rel="stylesheet">
<style>
{css}
</style>
</head>
<body>
<div class="progress" id="progress"></div>
<div class="deck">
{chr(10).join(slides)}
</div>
<div class="nav">
  {nav}
  <div class="label" id="lbl">{labels[0]}</div>
</div>
<script>
const labels = [
  {labels_js}
];
const anchors = {anchors};
{js}
</script>
</body>
</html>
'''
    out.write_text(doc)
    print(f"wrote {out}  ({out.stat().st_size/1024/1024:.2f} MB, {len(slides)} slides)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    build(ap.parse_args().spec)
