---
name: create-screen-capture
description: >
  Generate a polished brand-styled how-to guide slide (HTML page) from a screenshot and step descriptions.
  Use this skill whenever the user: shares or pastes a screenshot and wants to document steps, says "prepare screen capture", "make a how-to slide", "create a guide slide", "turn this screenshot into a step guide", "document this flow", or provides an annotated screenshot with numbered callouts and asks for a formatted slide. Also trigger when the user provides step instructions alongside a UI screenshot in any context related to workflow documentation. Always trigger on this even if the request is casual — e.g. "can you make a slide from this" or "build a card for these steps".
---

# Prepare Screen Capture Slide

Turn a screenshot + step descriptions into a print-ready workflow guide slide.

## Step 1 — Collect inputs

Gather these from the user (accept all in one message if they volunteer them upfront):

| Input | Required | Default |
|---|---|---|
| **Screenshot** | Yes | — image path or pasted image |
| **Slide title** | Yes | — e.g. "Reschedule a Consult" |
| **Section / flow name** | Yes | — e.g. "Consult Management" |
| **Steps** | Yes | — list of (action label, one-line description) pairs |
| **Version** | No | `v1.0` |
| **Date** | No | today's date, `YYYY-MM-DD` |
| **Output filename** | No | kebab-case of title, e.g. `reschedule-a-consult.html` |
| **Append to existing file?** | No | create new file |

If the user pastes a screenshot image directly, use its cache path directly as `{{SCREENSHOT_SRC}}` — do **not** copy it into the project. The cache path is sufficient for rendering.

## Step 2 — Build the step cards HTML

For each step, generate one `.slide-step` block. Step circle colors cycle in this fixed order:

| Step # (mod 5) | Color |
|---|---|
| 1 | `#1E5FBF` (blue) |
| 2 | `#0891B2` (cyan) |
| 3 | `#16A34A` (green) |
| 4 | `#B45309` (amber) |
| 0 (5, 10…) | `#4A40B0` (indigo) |

Template for each step card:
```html
      <div class="slide-step">
        <div class="slide-step-num" style="background: #1E5FBF;">1</div>
        <div>
          <div class="slide-step-action">Click the pencil icon next to <strong>Consults #1</strong></div>
          <div class="slide-step-desc">Left panel → Consults section. Modal opens on right.</div>
        </div>
      </div>
```

Bold any text the user wraps in `**...**` — convert to `<strong>...</strong>`.

## Step 3 — Fill the template

Read `assets/slide-template.html` (relative to this skill file), then replace every placeholder:

| Placeholder | Value |
|---|---|
| `{{TITLE}}` | Slide title |
| `{{BRAND_NAME}}` | Brand or product name shown in the header and footer (ask; default `Your Product`) |
| `{{SECTION}}` | Section/flow name |
| `{{STEP_COUNT}}` | Total number of steps |
| `{{SCREENSHOT_SRC}}` | Relative path to screenshot |
| `{{SCREENSHOT_ALT}}` | Slide title |
| `{{STEPS_HTML}}` | All generated step card blocks |
| `{{VERSION}}` | Version string |
| `{{DATE}}` | Date string |
| `{{PAGE_NUM}}` | `1 / 1` for new file; increment if appending |
| `{{DOC_TITLE}}` | `{Section} · {Title}` |

## Step 4 — Save and open

**Output folder:** Always save to `workflow-guides/screen-captures/` (relative to the project root). Create the folder if it doesn't exist.

**New file:** Write the filled template as `workflow-guides/screen-captures/<output-filename>.html`.

**Append to existing file:** Read the target `.html`, insert the new `<div class="page">…</div>` block immediately before `</body>`, then write it back. Update `{{PAGE_NUM}}` counters in existing pages if needed.

If the output file already exists and the user did not say to append or overwrite, ask before writing.

After saving, run: `open workflow-guides/screen-captures/<output-filename>.html`

## Step 5 — Optional PNG export

After saving the HTML, ask the user:

> "Would you like me to also export each slide as a PNG?"

If **yes**:

1. Determine the absolute `file://` URL of the saved HTML, e.g. `file:///<absolute path to the saved file>/<output-filename>.html`.
2. Use `mcp__playwright__browser_navigate` to open that URL.
3. For each `.page` div in the document (query via `mcp__playwright__browser_evaluate` to count them):
   - Use `mcp__playwright__browser_evaluate` to scroll/activate that page if multi-page (e.g. show only page N).
   - Use `mcp__playwright__browser_take_screenshot` to capture a full-page screenshot.
   - Save the result to `<output-dir>/<kebab-title>-slide-<N>.png`.
4. After all pages are captured, report the list of saved PNG paths.

If **no**, skip and finish.

## Quality rules

- Keep step action labels short — one verb phrase, bold the exact UI label name
- Step descriptions: one sentence, ≤ 15 words
- Screenshot path must be relative to the HTML file location so it works when printed or shared
- Never add operator meta-text (capture notes, "before/after" instructions) to the final slide — this is the clean end-user version


## Password protection (ask before delivering)
Before handing over the finished HTML, ask the user: **"Does this file need a password?"** If yes, get the password (shared out-of-band) and protect the file as the final step with the **`protect-html`** skill — it AES-encrypts the page so it stays a single self-contained file that reveals nothing without the password. See `~/.claude/skills/protect-html/SKILL.md`.
