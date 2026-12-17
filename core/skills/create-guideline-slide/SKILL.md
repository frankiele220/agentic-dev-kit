---
name: create-guideline-slide
description: >
  Generate a branded training/guideline presentation slide (HTML page) in the Google Slides style — full-width banner title, step heading, instruction line, screenshot on the left, and lettered callouts with red arrows on the right. Supports a neutral default brand or your own brand name and banner color.
  Use this skill when the user says "prepare guideline slide", "make a training slide", "create a presentation slide", "make a slide like the guideline format", "guideline slide for this step", or shares a screenshot and wants a formal step-by-step training slide with sub-step callouts. Trigger even on casual phrasing like "guideline slide from this" or "training slide for these steps". Prefer this over prepare-screen-capture when the output should look like a presentation (Google Slides style) rather than a how-to card.
---

# Prepare Guideline Slide

Generate a training/presentation slide: branded banner title, screenshot left, numbered callouts with red arrows right.

## Step 1 — Guided wizard (one question at a time)

Use `AskUserQuestion` for **every** question. Never dump a list of questions — ask one, wait for the answer, then ask the next.

---

### Q0 — Brand

```
Question: "Which brand is this slide for?"
Options:
  - "Default (neutral)" → BANNER_BG_COLOR="#0F172A"  BANNER_TEXT_COLOR="#ffffff"  BRAND_NAME="Your Product"
  - "Your brand"        → ask for the brand name and a banner color (hex); pick BANNER_TEXT_COLOR
                          (#ffffff or #1C1C1C) for readable contrast
```

Save the three values (`BANNER_BG_COLOR`, `BANNER_TEXT_COLOR`, `BRAND_NAME`) — they are used as template placeholders in Step 3.

---

### Q1 — Layout mode

```
Question: "How many slides do you need?"
Options:
  - "One slide — all callouts on one page"
      description: "Best when one screenshot covers everything. Callout letters a/b/c map to the numbered circles already on the screenshot. No step heading shown."
  - "Multiple slides — one slide per step"
      description: "Best for multi-step flows. Each slide gets its own screenshot, step heading (Step N: Title), and callouts."
```

Save answer as `mode = "one" | "multiple"`.

---

### Q2 — Slide title

```
Question: "What is the slide title? (shown in the banner)"
Options:
  - "Rescheduling Appointment"
  - "Scheduling Appointment"
  - "Transfer Call"
  - "Other (type your own)"
```

If user picks "Other", accept free-text input. Save as `slide_title`.

---

### Q3 — Section / flow

```
Question: "Which section or training material is this for?"
Options:
  - "MR & PCC Training Material"
  - "Consult Management"
  - "Call Manager Workflow"
  - "Other (type your own)"
```

Save as `section`.

---

### Q4 — Screenshot

Ask the user to paste the screenshot or provide a file path.

```
Question: "Please paste the screenshot or provide the file path."
(free input — no fixed options)
```

If pasted image: save to `screenshots/<kebab-title>.png` first, then base64-encode from that path.
If `mode = "multiple"`: repeat Q4 + Q5–Q6 for each step.

**Critical — embed screenshot as base64, not a file path:**
The HTML output must be fully self-contained so it works on any machine (Claude Desktop, shared via email, etc). After receiving the screenshot file path, run:
```bash
base64 -i <path> | tr -d '\n'
```
Use the result as `data:image/png;base64,<result>` for the `{{SCREENSHOT_SRC}}` placeholder — never use a relative file path.

---

### Q5 — Instruction line

```
Question: "What is the instruction line? (one sentence telling the user what to do)"
Options:
  - "Other (type your own)"
```

Accept free-text. Save as `instruction`.

---

### Q6 — Callouts

For **each numbered annotation** visible on the screenshot (detect count from image or ask), ask one at a time:

```
Question: "What does callout [a / b / c] say?"
(free-text — no fixed options)
```

Repeat until all callouts are collected.

---

### Q7 (multiple mode only) — Per-step details

After Q4–Q6 for the first step, ask:

```
Question: "Do you have another step to add?"
Options:
  - "Yes — add another step"
  - "No — that's all the steps"
```

If Yes: loop back to Q4 for the next step (auto-increment step number).

---

### Q8 — Output filename (optional)

```
Question: "What should the output file be named?"
Options:
  - "<kebab-case of slide title>.html"   ← suggest this as default
  - "Append to an existing file"
  - "Other (type your own)"
```

If "Append": ask for the target file path.

---

## Step 2 — Build callouts HTML

Each callout: red left-pointing arrow, then the **number matching the annotation circle on the screenshot** + description.

```html
        <div class="callout">
          <div class="callout-arrow"></div>
          <div class="callout-text"><strong>1.</strong> Click the edit icon next to Consults #1 to open the Reschedule panel.</div>
        </div>
```

Number the callouts **1., 2., 3.** — always use the same number as the circle annotation already on the screenshot. Never use a, b, c.

**Bold all CTA/UI element names** inside the callout text using `<strong>`. This includes: button labels, icon names, field names, link text — anything the user must click or interact with.

Examples:
- `Click the <strong>edit (pencil) icon</strong> next to Consults #1…`
- `Click on an <strong>available time slot</strong> in the calendar…`
- `Click <strong>Save</strong> to confirm…`
- `Select a provider from the <strong>Provider</strong> dropdown…`

---

## Step 3 — Fill the template

Read `assets/guideline-template.html` (relative to this skill file), then replace placeholders:

| Placeholder | Value |
|---|---|
| `{{BRAND_NAME}}` | From Q0: `Your Product` / your brand name |
| `{{BANNER_BG_COLOR}}` | From Q0: `#0F172A` / your banner color |
| `{{BANNER_TEXT_COLOR}}` | From Q0: `#ffffff` or `#1C1C1C` |
| `{{SLIDE_TITLE}}` | Banner title |
| `{{SECTION}}` | Section / flow name |
| `{{STEP_HEADING}}` | **One-slide:** `""` (empty) · **Multiple:** `Step N: Step title` |
| `{{STEP_HEADING_DISPLAY}}` | **One-slide:** `display:none` · **Multiple:** `""` (empty, so heading shows) |
| `{{INSTRUCTION}}` | Instruction sentence |
| `{{SCREENSHOT_SRC}}` | `data:image/png;base64,<base64-encoded screenshot>` — never a file path |
| `{{SCREENSHOT_ALT}}` | Slide title |
| `{{CALLOUTS_HTML}}` | All callout blocks for this slide |
| `{{VERSION}}` | Version string |
| `{{DATE}}` | Date string |

**For multiple slides:** generate one complete `<div class="slide">…</div>` block per step. All share the same `<html>/<head>` wrapper — insert each additional slide block before `</body>`.

**Step heading visibility:** The template uses `.step-heading`. When `{{STEP_HEADING}}` is empty (one-slide mode), the element renders but is empty — add `display:none` inline or leave it empty; either works.

---

## Step 4 — Save and open

**Output folder:** Always save to `workflow-guides/screen-captures/` (relative to the project root). Create the folder if it doesn't exist.

**New file:** Write to `workflow-guides/screen-captures/<output-filename>.html`.

**Append to existing:** Insert new `<div class="slide">` block before `</body>`.

Ask before overwriting an existing file unless the user already said to overwrite.

After saving: `open workflow-guides/screen-captures/<output-filename>.html`

---

## Step 5 — Optional PNG export

After saving the HTML, ask:

> "Would you like me to also export each slide as a PNG?"

If **yes**:

1. Start a local HTTP server in the `workflow-guides/screen-captures/` folder:
   ```bash
   cd <project>/workflow-guides/screen-captures && python3 -m http.server 8765 &>/tmp/http-server.log &
   ```
2. Use `mcp__playwright__browser_resize` to set viewport to `1400 × 900`.
3. Use `mcp__playwright__browser_navigate` to open `http://localhost:8765/<output-filename>.html`.
4. For each `.slide` div in the page (query count via `mcp__playwright__browser_evaluate`):
   - **Trim white padding** — collapse min-height and measure the exact content height:
     ```js
     () => {
       document.querySelectorAll('.slide').forEach(el => el.style.minHeight = 'auto');
       document.body.style.margin = '0';
       document.body.style.padding = '0';
       return Math.ceil(document.querySelector('.slide').getBoundingClientRect().bottom);
     }
     ```
   - Use `mcp__playwright__browser_resize` to set the viewport height to the returned value (keep width 1400).
   - Use `mcp__playwright__browser_take_screenshot` with `fullPage: false` (viewport only — no extra scroll height) and save to:
     `workflow-guides/screen-captures/<kebab-title>-slide-<N>.png`
5. Kill the HTTP server after all slides are captured.
6. Report the saved PNG path(s).

If **no**, skip and finish.

---

## Quality rules

- Banner title: short topic name only — not the step title
- Callouts: one sentence each, ≤ 20 words, describe exactly what to click or look for
- Callout numbers must match the annotation circles on the screenshot exactly (1. → ①, 2. → ②, etc.) — never use a/b/c
- Screenshot path must be relative so the file works when shared


## Password protection (ask before delivering)
Before handing over the finished HTML, ask the user: **"Does this file need a password?"** If yes, get the password (shared out-of-band) and protect the file as the final step with the **`protect-html`** skill — it AES-encrypts the page so it stays a single self-contained file that reveals nothing without the password. See `~/.claude/skills/protect-html/SKILL.md`.
