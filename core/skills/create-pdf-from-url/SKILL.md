---
name: create-pdf-from-url
version: 1.4.0
description: >
  Crawl a web URL, screenshot every page or slide reachable via its navigation, then
  produce a single print-ready HTML file (one slide per screen) that can be opened
  in a browser and saved as PDF with Ctrl+P / Cmd+P. Trigger whenever the user says
  "screenshot this URL", "capture all pages of a site", "make a PDF from a website",
  "crawl and screenshot", "slide deck from URL", "document this app", or any variation
  of "take screenshots of all the pages and make a PDF". Also trigger when they paste
  a URL and say "capture", "PDF", "slides", or "document".
---

# Create PDF from URL

Crawl a web app or website, screenshot every distinct screen reachable via its
navigation, and output a single print-ready HTML file — one slide per page —
ready to open in Chrome and export to PDF.

---

## Step 1 — Collect inputs

Ask the user for the following (accept all in one message if volunteered upfront):

| Input | Required | Default |
|---|---|---|
| **URL** | Yes | — the root URL to start from |
| **Screen size** | No | Full Desktop 16:9 (see options below) |
| **Output filename** | No | `<hostname>-screens.html` |
| **Max pages** | No | `20` |
| **Follow external links?** | No | No — stay on same origin |
| **Output folder** | No | `pdf-exports/` relative to project root |

**Ask the screen size question using AskUserQuestion with these options:**

| Option | Viewport | PDF page | Use for |
|---|---|---|---|
| Full Desktop 16:9 (default) | 1920×1080 | screen 297×167mm + 9mm header + 6mm footer = **182mm total** | Web apps, dashboards, slide decks |
| Desktop 4:3 | 1440×1080 | screen 297×223mm + 9mm header + 6mm footer = **238mm total** | Older apps, print-oriented tools |
| Tablet | 768×1024 | screen 148×197mm + 9mm header + 6mm footer = **212mm total** | Tablet-optimised UIs |
| Mobile | 390×844 | screen 92×199mm + 9mm header + 6mm footer = **214mm total** | Mobile web, PWAs |

**Critical layout rule:** The `@page` height = screen height + header (9mm) + footer (6mm). The `.slide-screen` must use the SCREEN height only (not total slide height) so `object-fit: fill` works without distortion. Never use a single `height` for both slide and screen — they are different values.

Once you have the URL and screen size, proceed immediately — do not ask for more.

---

## Step 2 — Set viewport and navigate

**Always resize the browser to the chosen screen size before any screenshot:**

```
browser_resize({ width: W, height: H })
```

Use the width/height from the screen size table in Step 1. Default is 1920×1080.
Never skip this step — incorrect viewport size triggers responsive breakpoints
that collapse sidebar navigation into hidden hamburger menus.

Then navigate:

```
browser_navigate(url)
browser_wait_for({ time: 1 })
browser_snapshot()
```

---

## Step 3 — Detect navigation type

From the accessibility tree snapshot, determine which navigation pattern the page uses:

### Pattern A — Multi-URL site (standard web app / docs)

Links with distinct `href` paths. Build a **visit queue**:
- Extract all `<a href>` elements that are same-origin and non-anchor
- Prioritise nav/menu links (inside `<nav>`, `role="navigation"`, `.navbar`, `.sidebar`, `header a`)
- Cap queue at **max pages**

For each URL: `browser_navigate(url)` → hide chrome (see Step 4) → screenshot → collect new links.

### Pattern B — Single-page slide deck (SPA with in-page navigation)

Detected when the snapshot shows **numbered buttons** (`<button>1</button>`, `<button>2</button>`…)
or a visible slide counter (`"1 / 12"`, `"Slide 1 of 12"`), and there is only **one URL**.

Procedure:
1. Count the slides: find all `<button>` elements whose text is purely numeric → that count is the total
2. Hide UI chrome (see Step 4)
3. For each slide index 0…N-1:
   - Use `browser_evaluate` to click the button without revealing it:
     ```js
     () => {
       const btns = Array.from(document.querySelectorAll('button'))
         .filter(b => /^\d+$/.test(b.textContent.trim()));
       btns[INDEX].click();
     }
     ```
   - Take screenshot immediately (no wait needed for in-page transitions)
4. Read the slide title from the accessibility tree or `h1`/`[class*="title"]` per slide

---

## Step 4 — Hide UI chrome before capturing

**Pattern A (multi-URL web apps):** Do NOT hide anything. The sidebar, topbar, and
navigation are part of the UI being documented — they must appear in screenshots.

**Pattern B (SPA slide decks only):** Hide the slide-number nav bar at the bottom
so it doesn't burn into the screenshot. Target only narrow bottom-strip elements:

```js
browser_evaluate(() => {
  const viewH = window.innerHeight;
  // Only hide slide-counter bars at the very bottom (bottom 10% of viewport,
  // height < 80px, width > 50% viewport) — NOT sidebars or app headers
  Array.from(document.querySelectorAll('*'))
    .filter(el => {
      const r = el.getBoundingClientRect();
      return r.top > viewH * 0.90 && r.height > 0 && r.height < 80
          && r.width > window.innerWidth * 0.5;
    })
    .forEach(el => el.style.display = 'none');
})
```

The buttons remain in the DOM (just invisible) so JS navigation via `evaluate()` still works.

---

## Step 5 — Screenshot each screen

For each screen:

1. Run the hide-chrome evaluate (Step 4) if not already done this session
2. `browser_take_screenshot({ type: 'png', filename: 'slide-NN.png' })`
3. Read the current slide title from the DOM:
   ```js
   () => document.title || document.querySelector('h1')?.textContent?.trim() || 'Slide N'
   ```
4. Store `{ index, title, url, filename }`

---

## Step 6 — Generate the HTML slide deck

Encode all screenshots as base64 data URIs in Python:

```python
import base64
with open('slide-01.png', 'rb') as f:
    data_uri = 'data:image/png;base64,' + base64.b64encode(f.read()).decode()
```

Build a single `.html` file using this template:

### HTML template

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="robots" content="noindex, nofollow, nosnippet">
<title>{{SITE_TITLE}} — Screen Capture</title>
<style>
  *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: #1a1a1a; }

  /* 16:9 page — matches 1920×1080 screenshots exactly, zero distortion */
  @page { size: 297mm 167mm; margin: 0; }

  @media print {
    body { background: white; }
    .no-print { display: none !important; }
    .slide { page-break-after: always; break-after: page; }
    .slide:last-child { page-break-after: auto; break-after: auto; }
    .slide-wrap { padding: 0; gap: 0; background: white; }
  }

  .slide-wrap {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 4mm;
    padding: 4mm 0;
  }

  .slide {
    width: 297mm;
    height: 167mm;
    background: #fff;
    display: flex;
    flex-direction: column;
    overflow: hidden;
    box-shadow: 0 4px 24px rgba(0,0,0,0.35);
  }

  .slide.cover {
    background: #1C1C1C;
    color: #fff;
    align-items: center;
    justify-content: center;
    gap: 6mm;
  }
  .cover-logo { font-size: 11pt; font-weight: 700; letter-spacing: 0.12em; text-transform: uppercase; color: rgba(255,255,255,0.4); }
  .cover-title { font-size: 28pt; font-weight: 800; letter-spacing: -0.02em; color: #fff; text-align: center; max-width: 240mm; line-height: 1.1; }
  .cover-url { font-size: 10pt; color: rgba(255,255,255,0.45); font-family: monospace; }
  .cover-meta { font-size: 9pt; color: rgba(255,255,255,0.3); margin-top: 4mm; }

  .slide-header {
    background: #1C1C1C;
    color: #fff;
    padding: 3mm 6mm;
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-shrink: 0;
    min-height: 10mm;
  }
  .slide-title { font-size: 10pt; font-weight: 700; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 240mm; }
  .slide-num { font-size: 8pt; color: rgba(255,255,255,0.45); font-weight: 600; flex-shrink: 0; margin-left: 8mm; }

  /* object-fit: fill — screenshots are pre-sized to A4 ratio so no distortion */
  /*
    CRITICAL: use fixed height on slide-screen (167mm for 16:9), NOT flex:1.
    flex:1 = remaining space after header/footer = less than 167mm = wider-than-16:9
    aspect ratio = horizontal stretch. Fixed height = exact 16:9 = zero distortion.
  */
  .slide-screen { width: 297mm; height: 167mm; flex-shrink: 0; overflow: hidden; display: flex; }
  .slide-screen img { width: 100%; height: 100%; object-fit: fill; display: block; }

  .slide-footer {
    background: #f8f8f8;
    border-top: 1px solid #e0e0e0;
    padding: 2mm 6mm;
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-shrink: 0;
    min-height: 7mm;
  }
  .slide-url { font-size: 7.5pt; color: #888; font-family: monospace; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 250mm; }
  .slide-date { font-size: 7.5pt; color: #aaa; flex-shrink: 0; margin-left: 4mm; }

  .toolbar { position: fixed; bottom: 20px; right: 20px; display: flex; gap: 10px; z-index: 999; align-items: center; }
  .toolbar button { background: #1C1C1C; color: #fff; border: none; border-radius: 8px; padding: 10px 18px; font-size: 13px; font-weight: 700; cursor: pointer; font-family: inherit; box-shadow: 0 4px 14px rgba(0,0,0,0.4); transition: background 0.15s; }
  .toolbar button.primary { background: #2563EB; }
  .toolbar span { background: #1C1C1C; color: rgba(255,255,255,0.45); border-radius: 8px; padding: 10px 14px; font-size: 12px; font-weight: 600; }
</style>
</head>
<body>

<div class="toolbar no-print">
  <button onclick="window.print()" class="primary">&#x1F4BE; Save as PDF</button>
  <span>{{TOTAL_SLIDES}} slides</span>
</div>

<div class="slide-wrap">

  <section class="slide cover">
    <div class="cover-logo">Screen Capture</div>
    <div class="cover-title">{{SITE_TITLE}}</div>
    <div class="cover-url">{{ROOT_URL}}</div>
    <div class="cover-meta">Captured {{CAPTURE_DATE}} &nbsp;&middot;&nbsp; {{TOTAL_SLIDES}} screens</div>
  </section>

  {{SLIDES_HTML}}

</div>
</body>
</html>
```

### Per-screen slide block

```html
  <section class="slide">
    <div class="slide-header">
      <div class="slide-title">{{PAGE_TITLE}}</div>
      <div class="slide-num">{{SLIDE_NUM}} / {{TOTAL_SLIDES}}</div>
    </div>
    <div class="slide-screen">
      <img src="{{SCREENSHOT_DATA_URI}}" alt="{{PAGE_TITLE}}">
    </div>
    <div class="slide-footer">
      <div class="slide-url">{{PAGE_URL}}</div>
      <div class="slide-date">{{CAPTURE_DATE}}</div>
    </div>
  </section>
```

### Placeholder substitutions

| Placeholder | Value |
|---|---|
| `{{SITE_TITLE}}` | Hostname or `<title>` of root page |
| `{{ROOT_URL}}` | The starting URL |
| `{{CAPTURE_DATE}}` | Today's date: `YYYY-MM-DD` |
| `{{TOTAL_SLIDES}}` | Number of screen slides (excluding cover) |
| `{{SLIDES_HTML}}` | All per-screen slide blocks joined |
| `{{PAGE_TITLE}}` | Page `<title>` or `h1` text, max 80 chars |
| `{{SLIDE_NUM}}` | 1-based slide index |
| `{{PAGE_URL}}` | Full URL of the captured page |
| `{{SCREENSHOT_DATA_URI}}` | `data:image/png;base64,...` |

---

## Step 7 — Save and open

**Output folder:** `pdf-exports/` relative to project root. Create it if it doesn't exist.

Save the file, then open it:
```
open pdf-exports/<filename>.html
```

Tell the user:
> "Opened in browser. Press **Cmd+P** (Mac) or **Ctrl+P** (Windows) → Destination: **Save as PDF** → enable **Background graphics** → **Save**."

---

## Quality rules

- **Always** resize to the chosen viewport before the first screenshot — default 1920×1080; never skip, narrower sizes collapse responsive sidebars
- **Never** hide fixed/sticky elements for Pattern A (web apps) — sidebar and header must show; only hide bottom slide-counter strips for Pattern B (SPA slide decks)
- `@page` height = screen height + 9mm header + 6mm footer (16:9 → `297mm 182mm`, 4:3 → `297mm 238mm`, tablet → `148mm 212mm`, mobile → `92mm 214mm`)
- `.slide-screen` must use a fixed height equal to the SCREEN height alone — never `flex:1`, which makes it shorter than the screenshot ratio and causes horizontal stretch
- Embed all screenshots as base64 data URIs — output must be self-contained
- Use `object-fit: fill` — screenshot and page share the same aspect ratio, so fill = pixel-perfect, zero distortion
- If a navigation fails or times out, skip and note in a "Skipped" summary
- Always include the `noindex, nofollow, nosnippet` meta tag in output HTML
- After saving, report: total slides captured, any skipped, and the output file path


## Password protection (ask before delivering)
Before handing over the finished HTML, ask the user: **"Does this file need a password?"** If yes, get the password (shared out-of-band) and protect the file as the final step with the **`protect-html`** skill — it AES-encrypts the page so it stays a single self-contained file that reveals nothing without the password. See `~/.claude/skills/protect-html/SKILL.md`.
