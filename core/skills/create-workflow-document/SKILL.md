---
name: create-workflow-document
description: Generate a brand-styled interactive HTML workflow document (swimlane diagram with side nav, stage columns, numbered step cards, screenshot lightbox, CRM message modals, and ticket checklists). Trigger this skill whenever the user wants to "create a workflow document", "make a workflow guideline", "build a swimlane diagram", "document a flow as HTML", "draft a new workflow page", or describes a multi-stage process they want rendered as a polished HTML page with stages, actors, and steps. Also trigger on casual phrasings like "let's document this workflow", "turn this flow into HTML", or "make a workflow page for X" — even if they don't say "guideline", since this is the only workflow-document skill in the kit. Output is a single self-contained HTML file.
---

# Create Workflow Document

Generates an interactive HTML workflow document in a swimlane style — fully responsive, with dark/light theme toggle, side nav, lightbox screenshots, CRM message modals, and collapsible ticket lists.

## Trigger and scope

Triggered when the user wants to document a workflow as an HTML page in a swimlane style. The layout system (swimlane, sidenav, cards, lightbox, CRM modals) is fixed. What changes every run is: **brand** (the built-in Default kit or the user's own), **content** (title, stages, steps, actors, screenshots, CRM messages, tickets), and the side-nav structure.

## Step 0 — Choose a template

**This is the first question, always asked before anything else.**

Ask the user:

> Which layout template do you want?
>
> **Template 1 — Columns + actor chips**
> Stage columns side by side. Actor chips (• Operator • System) listed under each stage header. Steps stack vertically within their column. Best for workflows where multiple actors participate in the same stage.
> _(Example: Order Fulfillment workflow)_
>
> **Template 2 — Swimlane (actor rows, no chips)**
> Stage columns on the X-axis, actor rows on the Y-axis. Each step card sits in the cell that matches its actor's row and its stage column. No chips — placement in the row IS the actor signal. Best for workflows where each step clearly belongs to one actor and there are distinct handoffs between actors.
> _(Example: Sales → Support Handoff workflow)_

Wait for the answer. Then proceed to Step 1 for the content interview.

**Template differences that affect later steps:**

| | Template 1 | Template 2 |
|---|---|---|
| Actor chips in stage header | Yes | No |
| Card layout | Stacked vertically in column | Grid cell (row = actor, col = stage) |
| Step 1b (actors per stage) | Ask which actors appear per stage for chip display | Ask which actors are rows (full actors list upfront, ordered top to bottom) |
| Column structure | `col-head` with actor chips + stacked cards | Grid with actor row headers + cards placed at intersections |

## Step 1 — Elicit content

Always ask the user for these five things up front. Use `ask_user_input_v0` for the structural questions; ask the rest in free-form chat afterward. Keep the conversation snappy.

### 1a. Mandatory: brand + workflow title + stage structure

Ask in chat:

> Before I draft, I need:
>
> 1. **Brand** — which brand is this for? Options: **Default** (neutral kit) or **your own brand** (name, colors, logo path; see `branding/brands.md`). Defaults to the neutral kit. Read `branding/brands.md` once a brand is chosen.
> 2. **Document title** — what shows in the header (e.g. "Order Fulfillment", "Customer Onboarding")
> 3. **Workflow sections** — is this one workflow, or multiple workflows in one doc? (e.g. an order-fulfillment doc might have 3: Customer Onboarding, Order Processing, Returns)
> 4. **Stages per workflow** — how many columns, and their names? (e.g. "Stage 01 — Order Intake & Payment Check", "Stage 02 — Verification", ...)
> 5. **Steps per stage** — for each stage, a short list of the steps you want as cards. One-line each is fine; I'll polish the wording.

Wait for the answer. Don't proceed without items 2–5 (brand can default to the neutral kit if unspecified).

### 1b. Actors (differs by template)

**If Template 1 (chips):** Ask per stage which actors are involved — I'll render them as chips in the column header and use the dominant one for card color.

> For each stage, which actors are involved? Available actor tags:
>
> - **Operator** (blue / `t-primary` / `s1`)
> - **System** (gray / `t-sys` / `s2`)
> - **Partner** (amber / `t-partner` / `s3`)
> - **Reviewer** (purple / `t-reviewer` / `s4`)
> - **Vendor** (orange / `t-vendor` / `s5`)
> - **Support** (violet / `t-support` / `s6`)
>
> Just tell me the actors for each stage — I'll pick the dominant one for the card color.

**If Template 2 (swimlane rows):** Ask for the full actor list in the order they should appear as rows (top to bottom), plus a one-line role description for each. Then, when collecting steps, ask which actor row each step belongs to.

> Who are the actors (swimlane rows), in order from top to bottom? For each give:
>
> - Actor name (e.g. "Reviewer")
> - One-line role summary shown under the name (e.g. "Reviews the request, picks a plan, signs off")
>
> Available color codes: `s1` (blue), `s2` (gray), `s3` (amber), `s4` (purple), `s5` (orange), `s6` (violet)
>
> I'll ask which row each step belongs to when we go through the steps.

### 1c. Screenshots per step

Ask:

> Do you have screenshots for any steps? Either:
>
> - **Paths** — give me the file path/name and which step they belong to (I'll add them as `../screenshots/{name}.png`), or
> - **None yet** — I'll add placeholder paths you can fill in later, or
> - **Skip** — no screenshots for this doc

### 1d. CRM messages and ticket lists (the collapsibles)

Ask:

> Two optional collapsibles per card:
>
> 1. **CRM Messages** — auto-fired SMS/email/letter triggers? If yes, for each: MSG ID, title, channels (sms/email/both), trigger event name, auto vs manual, and the body content. Attach to whichever step they fire after.
> 2. **Open Tickets** — Tracker tickets (any issue tracker) to surface per step? Give me ticket IDs, URLs and short descriptions, and I'll group them under the right card.
>
> Either or both can be skipped.

### 1e. Side-nav structure

Ask:

> Side nav (left rail) — what sections should be reachable? Two patterns:
>
> - **Section links** — one entry per workflow (scrolls to top of that workflow's section)
> - **Card links** — entry that highlights a specific card with a cyan glow (good for "the rescheduling card" or "the transfer card")
>
> For each: label (2-3 words) + which target it points to. I'll pick Lucide icons unless you have preferences.

Wait for answers. Then summarize back what you'll build and confirm before generating.

## Step 2 — Read the template and components reference

Before writing the file, read all of these:

- `assets/workflow-template.html` — the skeleton with `{{PLACEHOLDERS}}`
- `references/components.md` — exact HTML snippets for every component
- `branding/brands.md` — brand palette, logo files, and placeholder values (**always read this**, even for the default kit, to get the correct logo paths and base64 instructions)

Use template snippets verbatim — do not invent new class names.

## Step 3 — Assemble the document

Work iteratively, building one workflow section at a time.

### Template 1 assembly (columns + chips)

For each workflow:

1. Write the `<div class="workflow-sep">` separator (skip for the first workflow if it's the only one).
2. Write the `<div class="stage" id="section-{slug}">` wrapper with header.
3. Inside `<div class="diagram" style="--stage-count: N;">`, write one `<div class="col">` per stage.
4. Inside each column, write: `col-head` (with stage label, title, actor chips using `<span class="tag t-primary">• Operator</span>` etc.), then alternating `card` + `down` arrow blocks, then `col-arrow` at the end.
5. Add `tickets-block` and/or `crm-block` to the bottom of cards where the user specified them.
6. Add `card-screenshot` divs inside cards where screenshots were given.

### Template 2 assembly (swimlane rows, no chips)

For each workflow:

1. Write the `<div class="workflow-sep">` separator (skip for first/only workflow).
2. Write the `<div class="stage" id="section-{slug}">` wrapper with header.
3. Build a CSS grid layout: columns = stages (plus a fixed-width actor-label column on the left), rows = actors.
   - Stage headers span the top row.
   - Actor labels occupy the left column of each actor row — show actor name in bold and role summary in small muted text below.
   - Each step card sits in the cell at `(actor-row, stage-col)`. If a cell is empty for that actor in that stage, leave it blank.
   - No actor chips inside cards — the row position is the signal.
4. Use a thin horizontal line (or subtle background-color band) to visually separate actor rows.
5. Add `tickets-block` and/or `crm-block` to the bottom of cards where the user specified them.
6. Add `card-screenshot` divs inside cards where screenshots were given.

**Brand placeholders to fill (from `branding/brands.md`):**
- `{{BRAND_CLASS}}` — body class for brand overrides (e.g. `brand-default`, or your own `brand-<slug>`)
- `{{BRAND_NAME}}` — display name (e.g. `Default`, or your brand name)
- `{{SIDENAV_LOGO_SRC}}` — base64 data URI of the **on-dark** logo (sidenav is always dark)
- `{{BRAND_LOGO_LIGHT_SRC}}` — base64 data URI of the **on-light** logo (watermark in light mode)
- `{{BRAND_LOGO_DARK_SRC}}` — base64 data URI of the **on-dark** logo (watermark in dark mode)

To embed a logo as base64, read the PNG file from `branding/logos/` and convert it. This keeps the output self-contained — no broken images when the file is shared or opened from the filesystem.

**Numbering rules:**
- Step numbers (① ② ③ ...) are continuous across the entire document, NOT reset per stage or per workflow.
- CRM message IDs (MSG-01, MSG-02, ...) are also continuous across the document.

**Color picking rules:**
- Pick the card color (`s1`/`s2`/`s3`/`s4`/`s5`/`s6`/`red`) based on the dominant actor of THAT step, not the dominant actor of the stage.
- Workflow separators get the accent color of the workflow's dominant theme.
- Red cards are reserved for failure/error/stop states.

**Sidenav assembly:**
- Build the sidenav HTML buttons in `{{SIDENAV_ITEMS}}`.
- Build the JS `NAV_MAP` object in `{{NAV_MAP_JSON}}` to match.
- For card-level deep links (`highlight: true`), add the `id` attribute directly on the target `<div class="card ...">`.

**Footer legend:**
- Only include `legend-item` entries for actors that actually appear in the document.

## Step 4 — Save and present

1. Save the assembled file to `/mnt/user-data/outputs/{document-slug}.html` where `{document-slug}` is a short kebab-case version of the title (e.g. `order-fulfillment`, `customer-onboarding`).
2. Call `present_files` with the filepath.
3. In your response, mention:
   - That the file is a single self-contained HTML page, ready to open locally or host anywhere.
   - **Do NOT auto-deploy.** Ask the user explicitly before any deployment action.
   - If screenshots used placeholder paths, list which ones need real files.

## Style guidelines (apply silently)

- Card titles: short, sentence-case, action-oriented (e.g. "Verify customer account", not "Customer account is verified")
- Card descriptions: 1-3 sentences, plain language, present tense
- Use `<strong style="font-weight:500;">` for inline emphasis (the template's font weight is light by default)
- Step verbs should match the actor: System → "auto-generates", Operator → "calls", "submits", Reviewer → "reviews", "completes"
- Avoid filler words ("in order to", "as well as", "the customer will then")

## Iteration

After the user reviews the first draft, expect single-change-per-round refinements: rewording a card, swapping a color, renumbering steps, adding/removing a screenshot, etc. Make ONE change at a time, re-save, re-present. Do not bundle unrelated changes.

## What this skill does NOT do

- Does not deploy. The user always reviews locally first and approves explicitly.
- Does not generate or fetch screenshot images — only references paths.
- Does not generate tracker tickets or CRM message bodies — those come from the user's specifications.
- Does not create the call-flow detail grid (the `.callflow-section` 4x3 phase grid). If the user needs that, ask separately and we'll extend the skill.


## Password protection (ask before delivering)
Before handing over the finished HTML, ask the user: **"Does this file need a password?"** If yes, get the password (shared out-of-band) and protect the file as the final step with the **`protect-html`** skill — it AES-encrypts the page so it stays a single self-contained file that reveals nothing without the password. See `the `protect-html` skill`.
