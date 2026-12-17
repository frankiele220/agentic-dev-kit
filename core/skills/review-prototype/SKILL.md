---
name: review-prototype
description: Adversarial UX and QA review of a live web prototype — drives a real browser, captures annotated screenshots, prepares a sharp list of meeting questions for the prototype's builder, and produces a brand-styled interactive HTML report (executive summary + slide-by-slide findings + 5W-grouped questions with checkbox/note-taking). Use when the user gives a URL and asks for a "UX review", "QA pass", "walk through this prototype", "find bugs", "audit the frontend", "review this before I show the team/investor", or "help me prep for the meeting about this prototype". Also trigger on casual phrasing like "what's wrong with this?", "does this work?", "click around and tell me what's broken", or "what should I ask the person who built this?" when a URL is provided. Interviews the user up front about what the prototype is and who built it before walking the site, so it can tell bugs apart from intentional stubs. Requires Playwright MCP (tools prefixed `browser_`).
---

# Prototype Review

Drive a real browser through a live URL, find every flaw a human reviewer would catch (and several they would miss), annotate the evidence, and hand back a structured report ready to share with a CEO or engineering team.

## When this skill applies

The user has given a URL and wants Claude to *exercise* the product, not just look at the homepage. They want findings ordered by severity, with screenshots, and ideally with the problem element circled. This is QA work, not design critique — the goal is to enumerate concrete, fixable issues.

## Prerequisites

The Playwright MCP server must be connected. You can verify by checking for tools starting with `browser_` (e.g., `browser_navigate`, `browser_snapshot`, `browser_take_screenshot`, `browser_click`, `browser_evaluate`, `browser_resize`).

If those tools are missing, stop and tell the user: "I need the Playwright MCP to run this. Install it once with `claude mcp add playwright -- npx @playwright/mcp@latest`, then start a fresh session."

If Pillow (Python imaging library) is not installed, the annotation script will install it on first run via `pip install --break-system-packages Pillow`. No action needed from the user.

## Procedure

Run these phases in order. Phase 0 is mandatory — context matters more than speed here, because a "missing input" can't be told apart from "deliberately stubbed for the demo" without it. Every later phase depends on the context gathered up front.

### Phase 0 — Interview the user (before touching the browser)

The user did not build this prototype. They were handed it. They want two things from this skill: (1) a thorough QA pass, and (2) a sharp set of questions to bring to the next meeting with whoever did build it. Phase 0 collects what's known, and Phase 8 captures what's not.

Drive the interview **one question at a time**. Wait for an answer before asking the next. Don't dump a list. If the user has already volunteered some of these answers in their initial message, skip those — never re-ask what they already said.

**Round 1 — Basics (always ask if not given):**

1. **URL** — required. Confirm even if visible: "Reviewing `<url>` — correct?"
2. **Auth credentials** — does the site need login? If yes, ask once and warn that credentials may appear in screenshots or DOM snapshots; offer to skip authenticated areas instead if the user is uncomfortable.
3. **Output folder** — default to `./review-prototype-<YYYY-MM-DD-HHMM>/` unless the user prefers elsewhere. Ask only if it matters (e.g. the cwd is a deploy folder — see Guardrails below).

**Round 2 — Product context (these unlock everything else):**

4. **What is this prototype supposed to do?** — one or two sentences from the user. If they can't say, that *itself* is a finding for the meeting questions: the prototype's purpose isn't clear from the artifact alone.
5. **Who built it and what's the user's relationship to them?** — CEO handing down a vendor demo, an engineer on the user's team, an external agency, a co-founder? This changes the *tone* of the question list in Phase 8 (vendor → blunt; teammate → collaborative; CEO → diplomatic).
6. **What's the intended audience for the prototype itself?** — investors, internal stakeholders, end users in a pilot, just a clickable mock? Determines what counts as "blocker" — an investor demo and a pilot with real users have very different thresholds.
7. **What's known to be incomplete or stubbed?** — ask explicitly: "Anything the builder told you not to worry about?" This prevents Phase 8 filling up with redundant questions about acknowledged stubs.
8. **What's the next conversation?** — is there a scheduled meeting with the builder? When? This shapes the urgency and grouping of the Phase 8 questions (questions for tomorrow's meeting look different from questions to ship via Slack).

**Round 3 — Scope (ask only if relevant):**

9. **Audience for the report** — "CEO / exec demo prep" vs. "engineering team for ticketing" vs. "personal notes for the meeting." Default: meeting-prep, since that's why the user is doing this.
10. **Any flows to skip or focus on?** — e.g. "skip the admin panel, focus on patient signup". Respect this strictly during Phase 2.

**Capture as you go.** Write all answers to `<output-folder>/context.md` *before* Phase 1 starts. This file is referenced by every later phase and shows up in Phase 8 so the meeting questions stay grounded in what's known vs. unknown.

**Don't over-interview.** If the user answers Round 1 + Round 2 question 4 and says "just go," respect that — proceed and let any remaining ambiguity flow into Phase 8 questions naturally. The interview is a tool, not a checklist to enforce.

### Guardrails

- Never write output inside a folder that auto-deploys. Specifically, if the cwd contains a deploy script or hosting config (for example `deploy.sh`, `vercel.json`) or is a known deploy folder, default to `~/Projects/prototype-reviews/<site-hostname>-<YYYY-MM-DD-HHMM>/` instead and tell the user where output went and why.
- Never run a deploy command. Output is for local review only and may contain test credentials, internal screenshots, or unreleased branding.

### Phase 1 — Reconnaissance

1. Create the output folder structure:
   ```
   <output-folder>/
     screenshots/
     screenshots-annotated/
     context.md              ← written in Phase 0
     findings.json           ← appended during walk
     open-questions.json     ← appended during walk
     findings.md             ← written in Phase 6
     summary.md              ← written in Phase 6
     questions.md            ← written in Phase 8
     report.html             ← written in Phase 7
   ```
2. `browser_navigate` to the URL.
3. `browser_take_screenshot` → save as `screenshots/00-landing-desktop.png`.
4. `browser_snapshot` to get the accessibility tree. Save the raw snapshot to `<output-folder>/snapshots/00-landing.txt` for reference.
5. From the snapshot, enumerate: nav items, primary CTAs, forms, lists, links. This is your **flow map** — write it to `<output-folder>/flow-map.md` as a checklist.

### Phase 2 — Walk every flow (desktop, 1280×800)

For each clickable nav item / CTA / link on the flow map:

1. Navigate or click into it.
2. Screenshot (`screenshots/NN-<screen-slug>-desktop.png`, zero-padded counter).
3. Snapshot the accessibility tree.
4. Run the **adversarial checklist** for this screen (see `reference/checklist.md`).
5. If you find an issue, record it (see "Recording findings" below) — do not stop walking; one screen can have many findings.
6. If a form is present, attempt to submit it twice: once with realistic valid data, once with deliberately invalid/empty data. Screenshot both results.
7. After a flow completes (or fails), test the back button and a hard refresh to look for state-loss bugs.
8. **Log open questions as they surface.** Whenever you encounter something that is *not clearly a bug* but is something a reasonable reviewer would want to ask the builder about, append a question entry to `open-questions.json`. See "Recording open questions" below for what counts and how. Be liberal here — it's cheaper to drop a question later than to walk back into the prototype.

### Phase 3 — Mobile pass (375×812)

1. `browser_resize` to 375×812 (iPhone-ish).
2. Re-navigate to the URL.
3. Re-walk the same flow map. Screenshots go to `screenshots/NN-<screen-slug>-mobile.png`.
4. Mobile-specific checks: horizontal scroll, tap target size (~44px min), nav drawer behavior, text overflow, fixed-position elements blocking content.

### Phase 4 — Accessibility & semantic structure

For the landing page and one representative inner page, evaluate:

1. **Form labels** — every `<input>` should have an associated `<label>` (check via the accessibility snapshot — unlabeled inputs show as `textbox` with no name).
2. **Heading order** — `h1` → `h2` → `h3`, no skipped levels.
3. **Button vs. link semantics** — div-with-onclick is a finding.
4. **Color contrast** — use `browser_evaluate` to read computed styles for primary text/background; flag pairs below 4.5:1 contrast ratio.
5. **Keyboard navigation** — simulate Tab through interactive elements (`browser_press_key` with "Tab"). Note any focus traps or skipped elements.

### Phase 5 — Annotate findings

After all walking is done, for each finding that has a specific element location:

1. Run `scripts/annotate.py` (see below) to draw a red box and numbered badge on the relevant screenshot. Output goes to `screenshots-annotated/`.
2. The findings.md entry references the annotated file by numbered badge.

### Phase 6 — Write the markdown reports

Produce two markdown files:

- **`findings.md`** — full detail, one entry per issue. Use the template in `reference/findings-template.md`.
- **`summary.md`** — one-screen executive summary, ≤300 words, for pasting into Slack/email. Headline counts: total findings, blockers, majors, minors. Top three blockers listed first.

Sort findings by severity, then by screen flow order.

### Phase 7 — Generate the branded HTML report

Output a single self-contained `report.html` at the root of the output folder. One document, two parts:

**Part A — Cover / Executive Summary** (top of the page)
- Brand wordmark (`{{BRAND_NAME}}`, default "Your Product") + branded header — Inter font, brand-blue palette, white background
- Title: "Prototype Review — &lt;site hostname&gt;", eyebrow line with date and reviewed URL
- **Executive summary card** with brand-blue left-border and light-blue background: status verdict (🟢 Demo-ready / 🟡 Demo-ready with caveats / 🔴 Not demo-ready), one-paragraph summary
- **4-metric strip**: Blockers / Majors / Minors / Nits, colored numbers (red / navy / blue / muted)
- **Top 3 blockers** list with anchor links jumping to their detail slides below

**Part B — Detail slides** (one per finding, severity-sorted)
- Each finding renders as a presentation-style slide reusing the guideline-slide visual language: full-width dark banner with finding title, metadata row (severity pill, category, screen, viewport), annotated screenshot left, numbered callout list right with red arrows, footer with brand mark and finding ID
- Plus Jakarta Sans for headings, Libre Franklin for body inside slides (matches the guideline-slide visual language)
- Banner color encodes severity — red for blockers, navy for majors, blue for minors, muted gray for nits

**How to build it**
1. Read `assets/report-template.html` from this skill folder — it has placeholders for cover, sidebar nav, iterable slide block, and questions card
2. For each finding, generate a slide block by substituting placeholders into the slide section, then concatenate
3. **Also generate the sidebar nav entries.** For each finding, emit one `<a class="nav-link sev-X">` link into `{{SIDEBAR_FINDINGS_HTML}}` using this structure:
   ```html
   <a href="#F-001" class="nav-link sev-blocker" data-target="F-001">
     <span class="dot"></span>
     <span class="nav-id">F-001</span>
     <span class="nav-title">Email signup form has no validation</span>
   </a>
   ```
   The `sev-X` class drives the colored dot (blocker/major/minor/nit). The `data-target` must match the slide's `id`. Truncate `nav-title` if it's over ~50 characters; the CSS will ellipsis-clip but very long titles waste space.
4. **Embed every annotated screenshot inline as base64** so the HTML is self-contained and shareable as a single file. For each finding:
   ```bash
   base64 -i screenshots-annotated/<file>.png | tr -d '\n'
   ```
   Use `data:image/png;base64,<result>` for the slide's image src — never a file path.
5. Fill in cover metrics from `findings.json` counts
6. **Set `{{REPORT_ID}}`** to a stable, unique identifier for this review — recommended format: `<hostname>-<YYYY-MM-DD>`, e.g. `app.example.com-2026-05-18`. This is what the browser uses to namespace localStorage for the user's checkbox state and answer notes, so multiple reviews opened in the same browser don't collide.
7. **Use stable `data-question-id` values** (`Q-001`, `Q-002`, …) matching those in `questions.md` and `open-questions.json`. If the user re-runs the skill against the same prototype later, IDs should be regenerated stably so existing notes still align — never reorder IDs between runs.
8. Save assembled HTML to `<output-folder>/report.html`

The sidebar handles itself — scroll-spy (active-link highlighting on scroll) and the mobile drawer toggle are built into the template's inline `<script>`. No JS to write.

**Interactive features (built into the template, no extra work):**
- Each question has a **checkbox**. Checking it strikes through the question and dims the W pill — visual progress through the meeting.
- Each question has an **"Answer from builder" textarea** for the user to type the response live during the meeting.
- **Auto-save to localStorage**, scoped by `{{REPORT_ID}}`. Saves on each checkbox toggle and on textarea blur (with a 600ms debounce during typing). A small "Saved ✓" indicator flashes by the storage notice.
- **"Clear my notes"** button at the bottom of the questions card resets state for this report only (asks for confirm).
- **Print/PDF clean:** checkboxes render as numbered markers, controls are hidden, notes appear as plain text below each question. Strikethrough on answered questions is preserved.
- **Privacy:** state lives only in the user's browser, never sent anywhere. If they open the report in a different browser or send the file to someone else, those readers start with a clean slate.

**Visual rules**
- White background (matches weekly updates and exec deliverables)
- Logo: a text wordmark from `{{BRAND_NAME}}` by default; if the user supplies a logo, embed it as base64 (36px header, smaller in slide footers)
- Brand tokens: `--ink: #0A1628`, `--brand-blue: #1B3A6B`, `--brand-blue-light: #EAF1FB`, `--red-mid: #B91C1C`, `--navy: #0D2D6E`, `--blue: #1E5FBF`
- Severity color map: blocker → `#B91C1C`, major → `#0D2D6E`, minor → `#1E5FBF`, nit → `#6B7280`
- Self-contained: external Google Fonts links are fine; no external images or CSS files

## Severity scale

- **Blocker** — Feature is unusable, data is lost, or the user is stuck. Cannot demo this to a CEO without acknowledgment.
- **Major** — Core flow works but a key path is broken, missing, or confusing (e.g., no error message on failed submit, no way to add an item to a list view).
- **Minor** — Cosmetic, copy, or non-critical interaction issue.
- **Nit** — Polish-level: alignment, spacing, microcopy.

## Recording findings (during walking)

Maintain a running `findings.json` in the output folder as you go — do **not** wait until the end to write findings.md. Each finding object:

```json
{
  "id": "F-001",
  "severity": "blocker|major|minor|nit",
  "category": "navigation|missing-input|validation|mobile|accessibility|empty-state|state-loss|copy|other",
  "screen": "<screen-slug>",
  "viewport": "desktop|mobile",
  "title": "Short one-line description",
  "description": "What's broken or missing, what the user expected, what happened instead",
  "screenshot": "screenshots/NN-screen-desktop.png",
  "element_bbox": [x, y, width, height],
  "suggested_fix": "Concrete fix, one or two sentences"
}
```

The `element_bbox` is what `scripts/annotate.py` consumes. Pull bbox coordinates from `browser_snapshot` results — the accessibility tree includes element positions.

## Recording open questions (during walking)

This is the meeting-prep deliverable. Whenever you encounter something that *could* be a deliberate choice, an unfinished stub, or a feature the builder will explain in 5 seconds — but you can't tell from the artifact alone — log a question. Don't try to resolve it inside the prototype; that's the user's job in the meeting.

Maintain a running `open-questions.json` in the output folder. One entry per question:

```json
{
  "id": "Q-001",
  "w": "what|who|why|when|where",
  "type": "intent|scope|behavior|data|integration|copy|design|technical",
  "screen": "<screen-slug or 'general'>",
  "trigger": "What you saw that prompted the question (one sentence)",
  "question": "The question to ask the builder, phrased as the user would ask it",
  "why_it_matters": "One line — why the answer changes how the user thinks about the prototype",
  "screenshot": "screenshots/NN-screen-desktop.png (optional)",
  "related_finding": "F-NNN (optional — if this question would change a finding's severity)"
}
```

The `w` field is the **5W classification** — every question must land in exactly one of `what`, `who`, `why`, `when`, `where`. Pick the *primary* angle:

- **what** — what is this thing, what does it do, what data does it use, what's the intended behavior, what's in scope
  *Examples:* "What does 'Process queue' actually do?" · "What data source feeds the dropdown?" · "What's the difference between a Patient and a Lead in this system?"
- **who** — who is this for, who can access it, who built it, what role assumptions
  *Examples:* "Who is the target user — patient coordinators or marketing teams?" · "What permissions does this account have?" · "Who's the design owner for the empty states?"
- **why** — why was this decision made, why does this exist, why this approach over alternatives
  *Examples:* "Why is the signup multi-step instead of single-page?" · "Why are these three options hardcoded?" · "Why is the admin view behind a separate URL?"
- **when** — when is this planned, when does state change, when is the integration live, what's the timeline
  *Examples:* "When is the email pipeline going to be wired up?" · "When does a Lead become a Patient?" · "Is this stubbed for now, or is it the final build?"
- **where** — where will this be used/shown, where does the data go, where's the canonical source, what environment
  *Examples:* "Where will this be embedded — standalone site or inside the main portal?" · "Where does the form submission actually go?" · "Where's the production version of this hosted?"

If a question genuinely spans two Ws, pick the one that *unlocks the meeting* — usually the more concrete one. A "what + when" question about a stub belongs under `when` if the user already knows what the thing is supposed to be.

**When to log a question (not exhaustive):**

- **Intent unclear:** a button labeled "Process" with no indication of what it processes → "What does 'Process' do? Is it batching, single-row, or a state transition?"
- **Stubbed UI:** a screen with lorem ipsum, placeholder data, or visibly fake content → "Is this stubbed for the demo, or is the real data layer not wired up yet?"
- **Missing affordance that might be intentional:** no "Add" button on a list view → could be a bug (Finding) *and* a question ("Is read-only intentional for this role, or did the create flow not make it into this build?")
- **Unexplained jargon or acronyms in the UI:** "Open MER queue" — does the user know what MER means in this context?
- **Out-of-scope features visible in nav:** sections that say "Coming soon" or are greyed out → "What's the roadmap for these? Is the prototype scoped to only the live sections?"
- **Auth/permission ambiguity:** different things visible to different users → "What role is this account? What changes for an admin vs. a regular user?"
- **Integration gaps:** form says "We'll email you" but no clear indication that an email service is wired up → "Is the email pipeline live in this build, or is it stubbed?"
- **Data assumptions:** dropdowns with 3 hardcoded options where production would have hundreds → "Is this seed data, or is the data source not connected?"
- **Performance or scale concerns:** infinite-scroll list that loaded 50 records instantly → "What's the expected dataset size in production? Is pagination needed?"

**When NOT to log a question:**

- The answer is obviously a bug (it's a finding, not a question — though one issue can produce both: a Finding for the user to file as a ticket, and a Question for the user to verify intent before filing).
- The user already answered it in Phase 0's context.md.
- It's pedantic and the user would be embarrassed to ask it ("Why is the logo 36px instead of 32?").

**Be liberal but de-duplicate.** Five questions about the same stubbed area should collapse into one well-phrased question. At the end of the walk, before writing questions.md, re-read `open-questions.json` and merge near-duplicates.

## Adversarial mindset

Default LLM behavior is to *succeed* at a task. For this skill, success means *finding flaws and surfacing ambiguities*. Adopt these heuristics:

- Assume every form is broken until proven otherwise. Try empty submit, invalid email, SQL-injection-shaped strings, 2000-character pastes, leading/trailing whitespace.
- Assume every list view is missing its "Add" / "Create" affordance. If you can't find one, that's a finding, not a Claude oversight.
- Assume every multi-step flow loses state on refresh. Test it.
- Assume mobile is broken. Most prototypes are.
- A page that "looks fine" is suspicious — re-read the snapshot looking for elements present in the DOM but invisible, or visible but non-functional (button with no handler).
- If something fails silently, that's worse than a visible error.
- **If you find yourself "guessing" what something is supposed to do, that's a question, not a finding.** Log it in `open-questions.json` and keep walking.

### Phase 8 — Write the meeting questions document

The user is going into a meeting with the prototype's builder. They need a deliverable they can scan in the elevator and reference in the room.

Produce `questions.md` with this exact structure, **grouped by the 5Ws**. The 5W frame is the user's preferred shape for these conversations: it forces clarity ("we still don't know *who* this is for") and gives the user natural conversational handles in the meeting ("Can we walk through the *what* first, then come back to *when*?").

```markdown
# Meeting Questions — {{site hostname}}

**Prototype:** {{REVIEWED_URL}}
**Built by:** {{from context.md}}
**Reviewed:** {{date}}
**Total questions:** {{count}}

## Context recap

A 3–5 line restatement of what the user told you in Phase 0: what the prototype is, who built it, what the user already knows is incomplete. Pull this from `context.md`. This is the only place in the file that's *not* a question — it grounds the meeting.

## Must-ask (before any decisions are made)

The top 3–5 questions where the answer changes whether the prototype is shippable, what should be built next, or what's blocking. Order by importance, not by W. Each entry tags its W so the user can mentally route it.

- **Q-NNN — One-line question.** _[what]_
  *Why it matters:* One line.
  *Where it came up:* Screen / area.

## What — the thing itself

Questions about *what* this prototype is, does, or contains. Group these tightly because they tend to chain in conversation ("what is it" leads to "what's in scope" leads to "what's stubbed").

- **Q-NNN — Question.**
  *Trigger:* What you saw.
  *Why it matters:* One line.

## Who — users, builders, audience

Questions about roles, audiences, ownership. Useful for routing follow-ups ("who do I ask about the design decisions?") and clarifying assumptions ("who is the target user, really?").

- **Q-NNN — Question.**
  *Trigger:* What you saw.

## Why — decisions and rationale

Questions about why something was built the way it was. These often surface assumptions the user didn't realize were assumptions. Ask diplomatically.

- **Q-NNN — Question.**
  *Trigger:* What you saw.

## When — timing, state, lifecycle

Questions about timing — when something becomes live, when a state changes, when an integration ships, when the next milestone is. Maps directly to roadmap conversations.

- **Q-NNN — Question.**
  *Trigger:* What you saw.

## Where — environment, surface, destination

Questions about where this lives, where data goes, where it'll be deployed or embedded. Often the smallest section, but high-leverage for production planning.

- **Q-NNN — Question.**
  *Trigger:* What you saw.

## Quick yes/no checklist

A trailing list of binary questions the user can run through in 30 seconds at the start of the meeting. Each one is tagged with its W in brackets so the user can route them visually.

- [ ] Is the email service live in this build? _[when]_
- [ ] Are the dropdown options seed data? _[what]_
- [ ] Is the admin view in scope for this prototype? _[what]_
- [ ] Will this be embedded inside the main portal? _[where]_

These come from question entries that are pure binary clarifications — extract them as a separate list at the end so the user can knock them out fast.

## Out of scope (acknowledged)

If `context.md` recorded things the user already knows are stubbed or out of scope, list them here so the user can skip them in the meeting. Short bullets. This prevents the meeting from rehashing what the user already knows.
```

**Rules for the 5W structure:**

- **Omit empty W sections.** If the walk produced no "where" questions, don't render an empty "Where" header — drop the section entirely. A skeletal section signals nothing useful was asked.
- **Order Ws as listed above** (What → Who → Why → When → Where). This isn't arbitrary: it goes from concrete-and-easy to abstract-and-political. Builders find it easier to answer "what" before "why", and the user can stop the meeting at any W if time runs out.
- **Must-ask spans all Ws.** The top 3–5 questions might be a mix of *what* and *why* and *when* — that's fine. Tag each with its W so the user can see the distribution at a glance.
- **No question appears twice.** If "Q-007 — Is the email pipeline live?" is in Must-ask, don't repeat it under When. Either-or, with a preference for Must-ask if it qualifies.

**Style rules for `questions.md`:**

- Questions are written as the user would ask them out loud — natural, not stiff. "Is the email pipeline live?" not "Can you confirm whether the SMTP integration is operational in this build?"
- Each question stands alone — the user shouldn't have to flip back to context to know why they're asking it.
- Tone matches what the user said in Phase 0 about the builder relationship: blunt for vendors, collaborative for teammates, diplomatic for CEOs.
- No more than ~15 total questions in the main body. If `open-questions.json` has 30 entries, ruthlessly merge and prune. The Quick yes/no checklist can absorb up to 10 more binary ones.
- Reference findings where relevant: "(see F-003)" so the user can flip between the two docs in the meeting.

**Also add a "Questions for the builder" section to the HTML report.** After the existing detail slides in `report.html`, append a closing section with the top 5 must-ask questions, **grouped by W with section dividers**. Use the same 5W ordering as `questions.md`. Each question keeps its W label as a small pill next to the question number, and each W group header gets a modifier class (`w-what` / `w-who` / `w-why` / `w-when` / `w-where`) that drives a subtle per-W accent color (navy / green / purple / amber / blue). The header itself is rendered as a highlighted section-break row with a tinted background so groups read as clear visual breaks. This means the single shareable HTML carries both the findings and the conversation prompts, organized the way the user thinks about them.

## What good output looks like

The user should be able to:
1. Open `summary.md` or scroll the cover of `report.html`, read it in 60 seconds, and know whether this is shippable.
2. Open `findings.md`, scan severity column, and triage into tracker tickets in 10 minutes.
3. Open `screenshots-annotated/` and immediately see what each finding refers to without reading text.
4. Send `report.html` to an executive or an external stakeholder via a single link — branded, self-contained, no external dependencies — and have it look like a polished deliverable, not a debug dump.
5. Walk into a meeting with the builder holding `questions.md` and get clear, confident answers to the must-ask questions in the first 10 minutes.

See `reference/example-findings.md` for a sample of well-written findings entries.

## What to avoid

- **Subjective design critique** — "the colors feel cold" is not a finding. "The submit button has 2.8:1 contrast against its background, below WCAG AA" is.
- **Aggregating multiple issues into one finding** — if the cart and checkout are both broken, that's two findings, not one "checkout flow is broken".
- **Speculating about implementation** — describe symptoms from the user's perspective; let the engineer diagnose root cause.
- **Skipping the mobile pass** — it's where most prototypes hide their worst issues.
- **Auto-deploying or running `deploy.sh`** — this skill produces local artifacts only. Never push the review folder to Vercel or anywhere public; it may contain test credentials.
- **Turning ambiguity into bugs** — if you don't know whether something is broken or intentional, log it in `open-questions.json`, not in `findings.json`. Flagging an intentional design choice as a blocker burns trust with the builder.
- **Skipping the Phase 0 interview** — without context, the entire walk is guesswork and `questions.md` becomes a long list of things the user already knows.

## Reference files

- `reference/checklist.md` — the full per-screen adversarial checklist. Read this once at the start of Phase 2.
- `reference/findings-template.md` — the markdown template for each finding entry in findings.md.
- `reference/example-findings.md` — a worked example showing tone and detail level.
- `assets/report-template.html` — the full brand-styled HTML template with `{{COVER_*}}` and `{{SLIDE_BLOCK}}` placeholders. Read before Phase 7.
- `scripts/annotate.py` — Pillow helper that draws red box + numbered badge on a screenshot. Usage:
  ```bash
  python scripts/annotate.py \
    --input screenshots/02-onboarding-desktop.png \
    --output screenshots-annotated/02-onboarding-desktop.png \
    --bbox 420,680,140,40 \
    --label 3
  ```
  Pass `--bbox` multiple times with `--label` to draw multiple annotations on one screenshot.
