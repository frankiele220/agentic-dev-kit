# Component Reference — HTML Snippets

Copy-paste these snippets verbatim, swap the content, and assemble the workflow document. Do not invent new class names — the CSS in the template only styles these.

---

## 1. Workflow section separator (one per workflow if there are multiple)

```html
<div class="workflow-sep">
  <div class="workflow-sep-accent" style="background:var(--s1-mid);"></div>
  <span class="workflow-sep-label">01 · Workflow Name Here</span>
  <div class="workflow-sep-line"></div>
</div>
```

Accent color: pick from `--s1-mid` (blue), `--s3-mid` (amber), `--s4-mid` (purple), `--s5-mid` (orange), `--s6-mid` (violet). Use the same color as the dominant actor in the workflow.

---

## 2. Workflow `<div class="stage">` wrapper

Each workflow is wrapped in a stage div. The `id` is referenced by the side nav.

```html
<div class="stage" id="section-{slug}">
  <div class="header">
    <div class="header-left">
      <span class="eyebrow">{Audience/Group: e.g. Operations, Engineering}</span>
      <h1 class="title">{Workflow Title} <em>{optional subtitle}</em></h1>
    </div>
  </div>

  <div class="diagram" style="--stage-count: {N};">
    <!-- N stage columns go here -->
  </div>
</div>
```

`--stage-count` defaults to 4. Set it explicitly if the workflow has a different number of stages.

---

## 3. Stage column (one per stage)

```html
<div class="col">
  <div class="col-head">
    <div class="col-stage-label">Stage 01</div>
    <div class="col-title">Stage Title Here</div>
    <div class="tags">
      <span class="actor-tag t-primary"><span class="actor-dot"></span>Operator</span>
      <span class="actor-tag t-sys"><span class="actor-dot"></span>System</span>
    </div>
  </div>

  <!-- Cards and arrows go here -->

  <div class="col-arrow">
    <svg viewBox="0 0 12 12" fill="none"><path d="M1 6h9M7 2l4 4-4 4" stroke="var(--arrow-col)" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round"/></svg>
  </div>
</div>
```

The `.col-arrow` at the end renders the right-pointing chevron between this column and the next. OMIT it on the last column (or leave it — the CSS handles it).

**Available actor-tag classes:** `t-primary` (Operator, blue), `t-sys` (System, gray), `t-partner` (Partner, amber), `t-reviewer` (Reviewer, purple), `t-vendor` (Vendor, orange), `t-support` (Support, violet).

---

## 4. Card (numbered step)

```html
<div class="card s1">
  <div class="card-title"><span class="step-num">①</span> Step Title</div>
  <div class="card-desc">Step description goes here. Keep it to 1-3 sentences.</div>
</div>
```

**Card color classes (match the dominant actor of that step):**
- `s1` — blue (Operator, primary flow)
- `s2` — gray (System / automated)
- `s3` — amber (Partner / verification)
- `s4` — purple (Reviewer)
- `s5` — orange (Vendor)
- `s6` — violet (Support)
- `red` — red (error/failure/stop states)

**Step numbers:** Use circled numerals ① ② ③ ④ ⑤ ⑥ ⑦ ⑧ ⑨ ⑩ ⑪ ⑫ ⑬ ⑭ ⑮ ⑯ ⑰ ⑱ ⑲ ⑳. Numbering should be continuous across stages (NOT reset per stage).

---

## 5. Down arrow between cards in same column

```html
<div class="down">
  <svg width="10" height="14" viewBox="0 0 10 14" fill="none">
    <line x1="5" y1="0" x2="5" y2="10" stroke="var(--s1-mid)" stroke-width="1"/>
    <path d="M1 7L5 12L9 7" stroke="var(--s1-mid)" stroke-width="1" stroke-linecap="round" stroke-linejoin="round"/>
  </svg>
</div>
```

Use the matching `--s{N}-mid` stroke color for the column's dominant theme. For dashed (conditional/exception) arrows, add `stroke-dasharray="3 2"` to both `<line>` and `<path>` elements, and use `var(--red-mid)`.

---

## 6. Screenshots inside a card

```html
<div class="card-screenshot"><img src="../screenshots/{filename}.png" alt="Descriptive alt text"></div>
```

Place 1-N of these inside a `<div class="card">` after the `card-desc`. The template's JS auto-converts them into a "View screenshot(s)" toggle that opens a lightbox carousel. The thumbnails themselves are auto-hidden.

If the user doesn't have screenshot files yet, use placeholder paths like `../screenshots/PLACEHOLDER_step_name.png` and the user can fill in real files later.

---

## 7. Ticket checklist (collapsible) at the bottom of a card

```html
<div class="tickets-block">
  <div class="tickets-toggle" onclick="toggleTickets(this)">
    <span class="tickets-toggle-label">Open Tickets</span>
    <span class="tickets-count">3</span>
    <span class="tickets-chevron">▾</span>
  </div>
  <div class="tickets-list">
    <div class="ticket-item">
      <a class="ticket-id" href="https://tracker.example.com/t/PROJ-1234" target="_blank">PROJ-1234</a>
      <span>Short ticket description</span>
    </div>
    <div class="ticket-item">
      <a class="ticket-id" href="https://tracker.example.com/t/PROJ-1235" target="_blank">PROJ-1235</a>
      <span>Another ticket</span>
    </div>
  </div>
</div>
```

Tickets are sorted ascending by ticket ID. The count badge should match the actual ticket count. Each ticket-id link uses your tracker's URL format, e.g. `https://tracker.example.com/t/{ticket_id}`.

---

## 8. CRM message list (collapsible) at the bottom of a card

```html
<div class="crm-block">
  <div class="crm-toggle" onclick="toggleCRM(this)">
    <span class="crm-toggle-label">CRM Messages</span>
    <span class="crm-count">2</span>
    <span class="crm-chevron">▾</span>
  </div>
  <div class="crm-list">
    <div class="crm-msg">
      <div class="crm-msg-header">
        <div class="crm-msg-header-row1">
          <span class="crm-msg-id">MSG-01</span>
          <span class="crm-badge auto">Auto</span>
          <div class="crm-msg-channels">
            <span class="crm-channel sms">SMS</span>
            <span class="crm-channel email">EMAIL</span>
          </div>
        </div>
        <div class="crm-msg-title">Welcome message after intake</div>
        <span class="crm-event-name">event.intake.completed</span>
      </div>
      <button class="crm-detail-btn"
        data-msg-id="MSG-01"
        data-title="Welcome message after intake"
        data-event="event.intake.completed"
        data-badge="auto"
        data-channels="sms,email"
        data-sms-body="Hi {{name}}, thanks for completing your intake. We'll reach out soon."
        data-email-subject="Welcome — next steps"
        data-email-body="Hi {{name}},&lt;br/&gt;&lt;br/&gt;Thanks for completing your intake form..."
        data-attachments=""
        onclick="openCRMDetail(this)">View detail</button>
    </div>
  </div>
</div>
```

**Field meanings:**
- `data-msg-id` — Identifier like MSG-01, MSG-02 (continuous numbering across the whole document)
- `data-badge` — `auto` or `manual` (whether the message fires automatically or is manually sent)
- `data-channels` — comma-separated: `sms`, `email`, or both
- `data-sms-body` — the SMS body (only used if `sms` is in channels)
- `data-email-subject` and `data-email-body` — email subject and HTML body (only used if `email` is in channels). Use `&lt;br/&gt;` for line breaks in email body.
- `data-attachments` — pipe-separated list of attachment labels (e.g. `Welcome Packet.pdf|Order Form.pdf`). Leave empty if none.

---

## 9. Outcome pill (terminal state at end of a column)

```html
<div class="outcome" style="background:var(--s4-bg);border-color:var(--s4-border);color:var(--s4-text);margin-top:8px;">
  <div class="outcome-dot" style="background:var(--s4-mid);"></div>
  Encounter closed — always
</div>
```

Match the color (`s1`–`s5`, `s6`, `red`) to the card it belongs to. Use sparingly — typically one outcome pill per column, at the bottom.

---

## 10. Fork label (separator inside a column for branches/alternatives)

```html
<div class="fork-label">optional — during consultation</div>
```

Or for OR-style alternatives:
```html
<div class="fork-label" style="margin:10px 0;">OR — alternative path label</div>
```

---

## 11. Side nav items (build dynamically)

```html
<button class="sidenav-item" onclick="navTo('customer-onboarding')">
  <span class="sidenav-num">01</span>
  <span class="sidenav-label"><i data-lucide="user-check" style="width:13px;height:13px;vertical-align:middle;margin-right:5px;"></i>Customer Onboarding</span>
</button>
```

**Common Lucide icons for workflow sections** (use the `data-lucide` attribute):
- `user-check` — onboarding/verification
- `clipboard-list` — intake/forms
- `phone-forwarded` — call routing / transferring
- `calendar-clock` — scheduling/rescheduling
- `stethoscope` — clinical/medical
- `flask-conical` — lab / testing
- `truck` — shipping/delivery
- `file-text` — documentation/reports
- `users` — multi-actor stages
- `check-circle` — completion/closure
- `alert-triangle` — exceptions/errors

---

## 12. NAV_MAP JSON (drop into `{{NAV_MAP_JSON}}` placeholder)

```javascript
{
  'customer-onboarding': { id: 'section-customer-onboarding', highlight: false },
  'order-processing':    { id: 'section-order-processing', highlight: false },
  'order-handoff':       { id: 'card-order-handoff', highlight: true },
  'rescheduling':        { id: 'card-rescheduling', highlight: true }
}
```

Keys match the strings passed to `navTo('...')` in the side nav buttons. Values:
- `id` — the DOM id to scroll to (must exist somewhere in the document)
- `highlight: true` — apply a cyan glow animation on arrival (good for targeting a specific card)
- `highlight: false` — just scroll to the section top (good for whole-workflow sections)

For section-level nav items, the id should be on the `<div class="stage">` wrapper (`id="section-{slug}"`). For card-level deep links, put the id directly on the `<div class="card ...">` element.

---

## 13. Footer legend items

```html
<div class="legend-item"><span class="legend-pip" style="background:var(--s1-mid);"></span>Operator</div>
<div class="legend-item"><span class="legend-pip" style="background:var(--s3-mid);"></span>Partner</div>
<div class="legend-item"><span class="legend-pip" style="background:var(--s4-mid);"></span>Reviewer</div>
<div class="legend-item"><span class="legend-pip" style="background:var(--s2-mid);"></span>System</div>
<div class="legend-item"><span class="legend-pip" style="background:var(--s5-mid);"></span>Vendor</div>
<div class="legend-item"><span class="legend-pip" style="background:var(--s6-mid);"></span>Support</div>
```

Only include legend items for actors that actually appear in the document.

---

## 14. Inline link inside card-desc

For external links inside descriptions:
```html
<a class="wf-link" href="https://example.com" target="_blank" rel="noopener">link text</a>
```

For pending/TBD links (renders with a red pulsing dot):
```html
<a class="wf-link" href="#" data-link-target="Form URL" target="_blank">link text</a>
```

---

## Color → Actor mapping cheat sheet

| Color | Variable | Typical actor |
|-------|----------|---------------|
| Blue | `s1` | Operator, primary happy path |
| Gray | `s2` | System, automated steps |
| Amber | `s3` | Partner, verification |
| Purple | `s4` | Reviewer |
| Orange | `s5` | Vendor |
| Violet | `s6` | Support, partner |
| Red | `red` | Errors, failures, stop states |
