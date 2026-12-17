---
name: generate-prd
version: 2.2.0
description: Reverse-engineer a UX prototype into a complete product requirements package. Trigger on "generate PRD", "create PRD", "spec this prototype", "document this", or any request to produce engineering docs from a visual prototype.
---

# Generate PRD

Vibe coding jumps Problem → Prototype, skipping domain modelling, action catalogues, and architecture. This skill recovers stages 2–6 from the evidence in stage 7.

> ⚠️ **Hard rule that has been violated before:** the content wrapper must be **fluid full-width** (`width:calc(100% - <sidebar>)`) — never `max-width:NNNpx`. See "Layout CSS" and the "Mobile-responsive checklist" in Step 5 before you write any CSS.

---

## Output folder

```
/product-design/<prototype-name>/
├── index.html           ← branded review portal (always)
├── PRD.md               ← 14 sections inline (always)
├── LEXICON.md           ← domain vocabulary (always)
├── ROADMAP.md           ← launch sequencing (always)
│   — optional, asked at Step 1 —
├── ARCHITECTURE.md
├── SERVICES.md
├── SECURITY.md
├── OPEN_QUESTIONS.md
├── observations.md      ← internal recon notes
├── provided-docs/       ← documents pasted by user
└── screenshots/
    ├── 00-landing.png
    ├── 00-landing-annotated.png
    └── ...
```

Confirm the `<prototype-name>` slug with the user before writing any files.

---

## Step 1 — Collect inputs

**Gate: do not start reconnaissance until the user has provided ≥1 document AND confirmed the prototype URL is correct.**

Ask for any existing documents (README, PRD, tech design, architecture doc, implementation prompts). Paste at least one before you begin. After documents are received, confirm the full list back to the user and ask if anything is missing — executive/engineering handover files are often forgotten.

**Brand (required) — ask at invocation:**

> "Which brand should I apply to the HTML portal? Options: Default (neutral slate/blue kit), or describe your own (name, colors, logo file). This sets the logo and color scheme."

Record the answer. Default if no answer: the Default kit.

**Output format question (ask once, at invocation, default No):**

> "Default output: index.html + PRD.md + LEXICON.md + ROADMAP.md. Do you also want ARCHITECTURE.md, SERVICES.md, SECURITY.md, OPEN_QUESTIONS.md as separate files? Yes / No (recommended: No)"

Record the answer. Do not ask again.

**Team comments — Supabase (ask once, at invocation, default No):**

> "Do you want to enable team commenting on this portal? Reviewers enter their name once and can leave answers/notes on any question. Name is saved in localStorage so it persists across portals. Uses a shared Supabase table — one setup works for all portals. Yes / No (default: No)"
>
> 💡 **Tip for the user:** Run `generate-prd-install.html` (in the skill's `assets/` folder) for a guided setup wizard that tests your Supabase connection and generates the config snippet.

If **Yes** — ask for Supabase credentials:
> "Please provide your Supabase **Project URL** (e.g. `https://xxxx.supabase.co`) and **publishable key** (Supabase → Project Settings → API Keys → Publishable key)."

If the user **cannot provide credentials** or says skip: set `COMMENTS_ENABLED = false`, omit all comment code, and continue generating the portal without commenting.

If credentials are provided, confirm by showing the config you will bake in, then proceed.

**One-time SQL** (only needed once per Supabase project — skip if table already exists from a previous portal):
1. Show the user this SQL and tell them to run it once in **Supabase Dashboard → SQL Editor → New query**:

```sql
create table if not exists prd_comments (
  id uuid default gen_random_uuid() primary key,
  doc_id text not null,
  section text not null,
  question_id text not null,
  author_email text,        -- null for guest commenters
  author_name text not null,
  body text not null,
  created_at timestamptz default now()
);
create index if not exists idx_prd_comments on prd_comments(doc_id, section, question_id);
alter table prd_comments enable row level security;
-- Anyone (incl. unauthenticated guests) can read and post — doc_id acts as the namespace
-- Note: CREATE POLICY does not support IF NOT EXISTS (requires PG17+); omit it for Supabase (PG15)
create policy "read"   on prd_comments for select using (true);
create policy "insert" on prd_comments for insert with check (true);
create policy "delete" on prd_comments for delete using (auth.email() = author_email);
```

2. Ask for: **Project URL** (e.g. `https://xxxx.supabase.co`) and **publishable key** (Supabase → Project Settings → API Keys → Publishable key).
3. Record both. Set `DOC_ID` = the confirmed project slug (e.g. `billing-portal`). This `doc_id` field separates each portal's comments within the shared table — same Supabase project works for all portals.

If **No**: omit all Supabase + comment code in Step 5. Do not render comment threads anywhere.

---

## Step 2 — Explore the prototype

### 2a — Navigate and screenshot

```
browser_navigate(url)
browser_take_screenshot() → screenshots/00-landing.png
browser_snapshot()        → capture accessibility tree
```

Walk every nav item, tab, modal, sub-flow. Per distinct screen: screenshot `NN-<slug>.png` + accessibility tree snapshot.

### 2b — observations.md

```markdown
# Observations — <name>
## Screen inventory
| # | Screen slug | What it shows | Entities visible | Actions visible |
## Entities implied
## Actions implied
## Roles implied
## Gaps and stubs
```

### 2c — Draft OPEN_QUESTIONS.md

```markdown
# Open Questions — <name>
## Screen-linked questions
| OQ # | Badge | Question | Why it matters | Status |
> Badge = per-screen local number (1,2,3…). NOT the global OQ number.
## General — Domain | OQ # | Question | Why | Status |
## General — Business | OQ # | Question | Why | Status |
## General — Tech (flagged risks only) | OQ # | Recommendation | Status |
```

Tech questions only for: reuse vs build decisions, polling vs webhooks trade-offs, job-queue requirements. Not "what framework will you use."

### 2d — Annotate screenshots

Write and run this script for every screen with ≥1 open question. Badges restart from 1 per screenshot — never use the global OQ number as the badge.

```python
from PIL import Image, ImageDraw, ImageFont
import sys, json

def annotate(inp, out, marks):  # marks = [(num,x,y), ...]
    img = Image.open(inp).convert("RGBA")
    d = ImageDraw.Draw(img)
    for n, x, y in marks:
        r = 16
        d.ellipse([x-r, y-r, x+r, y+r], fill="#DC2626", outline="white", width=2)
        try:   font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 18)
        except: font = ImageFont.load_default()
        bbox = d.textbbox((0,0), str(n), font=font)
        tw, th = bbox[2]-bbox[0], bbox[3]-bbox[1]
        d.text((x-tw//2, y-th//2), str(n), fill="white", font=font)
    img.save(out)

# Usage: annotate("screenshots/00-landing.png", "screenshots/00-landing-annotated.png",
#                 [(1,320,180),(2,640,420)])
```

Derive `(x, y)` from the accessibility tree snapshot element positions.

### 2e — Embed screenshots as base64

After all annotated PNGs are ready, run this to make index.html self-contained:

```python
import base64, re, os
p = 'path/to/project/index.html'
html = open(p).read()
def b64(m):
    full = os.path.join(os.path.dirname(p), m.group(1))
    return f'src="data:image/png;base64,{base64.b64encode(open(full,"rb").read()).decode()}"'
open(p,'w').write(re.sub(r'src="(screenshots/[^"]+\.png)"', b64, html))
```

Never reference screenshots with relative file paths in the final HTML.

---

## Step 2f — System Design Review

Run this analysis immediately after screenshots and before the interview. It is **always required** — not optional. Apply programming fundamentals (OOP, SRP, DRY, state machines, naming) as the lens, not UX instincts.

Produce findings under four categories. For each finding assign a severity: **Critical** (breaks correctness), **Warning** (creates ambiguity or inconsistency), **Advisory** (code smell, future risk).

### Category 1 — Terminology & Lexicon

Scan every visible label, button, heading, status badge, and column header across all screenshots. Flag:
- Same concept named differently across screens (synonym drift)
- Same word used for different concepts (overloaded term)
- Acronyms or domain terms with no visible definition
- Terms that appear in the prototype but conflict with provided documents

### Category 2 — Data Objects (OOP)

For every entity implied by the prototype, evaluate:
- **Identity**: is there a clear, stable primary key shown or implied?
- **Ownership**: which entity is the aggregate root? Who creates and destroys it?
- **State machine**: are all states enumerable? Are all transitions defined? Are there terminal states?
- **Encapsulation**: does the entity do one thing, or does it mix billing logic, submission state, payment state, and audit state?
- **Immutability invariants**: are there fields that must never change after creation? Are they respected?
- **Circular references**: does Entity A reference Entity B while Entity B references Entity A with no clear parent?

### Category 3 — Actions

For every button, link, and row-click across all screens:
- **Verb clarity**: does the action name reveal its intent? (e.g. "Regenerate" is ambiguous — create-new vs mutate-existing?)
- **CRUD coverage**: which entity is being Created / Read / Updated / Deleted? If unclear, flag it.
- **Missing inverse**: does every destructive action have an undo or compensating action?
- **Guard conditions**: are preconditions for the action visible to the user before they click?
- **Side effects**: does the action trigger state changes in other entities that are not visible on this screen?
- **Async vs sync**: is the action shown as instantaneous when it may take seconds (clearinghouse call, AI processing)?
- **Naming pattern consistency**: are actions consistently `Verb Noun` or `Noun Verb` across all screens?

### Category 4 — Consistency

Cross-screen analysis:
- **Label ≠ code ≠ doc**: does the UI label match what the Operator Manual calls it?
- **Badge system**: do status/count/maturity badges use a consistent visual vocabulary?
- **Number formatting**: are financial figures displayed with consistent precision across screens?
- **Detail screen pattern**: do all single-entity detail screens use the same layout pattern (columns, action placement, validation panel)?
- **Empty state coverage**: do all list/queue views define an empty state?
- **Priority vocabulary**: are priority levels (High/Medium/Low) used consistently, or does a second system (Critical/High/Medium) appear elsewhere?

### System Design Review output format

Write findings as structured objects (used to render the `s-sysdesign` section of `index.html`):

```
Finding SD-NNN
  Category: [Terminology | Data Object | Action | Consistency]
  Severity: [Critical | Warning | Advisory]
  Title: short imperative phrase (max 8 words)
  Location: screen(s) affected
  Observation: what is currently true
  Problem: why it violates a programming principle (name the principle)
  Recommendation: one concrete change
```

Aim for 15–25 findings. Fewer means you didn't look hard enough; more than 30 means you're nitpicking.

---

## Step 3 — Interview

Invoke `grill-me`. Brief it:

> "Reverse-engineering a vibe-coded prototype to recover the system definition. Start from the draft OPEN_QUESTIONS.md and go much deeper. Be adversarial — push back on vague answers. Ask what happens on failure, what empty states look like, what's real vs stubbed."

**6 topics — do not advance until you have concrete answers:**

1. **Problem** — Named personas with job titles. Specific pain, when in their day. What does "solved" look like? Constraints (regulatory, budget, org)?
2. **Scope** — What was rejected before this prototype? What's explicitly out of scope for v1? Who decides "done enough to ship"?
3. **Domain & lexicon** — Every ambiguous label/acronym. 5–10 core entities (nouns, not screens). Key relationships and cardinality. Entity state machines and invariants.
4. **Actions & permissions** — CRUD per entity. Role model (admin/user/viewer). Async vs sync. Destructive actions and guards.
5. **Workflows** — 3–5 core workflows step-by-step. Unhappy paths, empty states, error states. What's stubbed in the prototype?
6. **Architecture** — Tech stack decided or intended. System boundaries. Performance requirements. Required vs optional integrations.

---

## Step 4 — Reconcile then write files

1. Re-read `observations.md` vs interview answers. Note every contradiction and gap.
2. Update `OPEN_QUESTIONS.md` with all new questions, maintaining OQ-NNN sequence.
3. Resolve contradictions before writing. Don't silently absorb them.

### LEXICON.md

Write this first. **Group terms by domain area** — not a flat list. Derive groups from the product (e.g. Claims, CPT Codes, External Systems, Workflows). End with Term Relationships.

```markdown
# Lexicon — [Product Name]
> Every entity in ARCHITECTURE.md and every action in SERVICES.md uses this vocabulary.

## [Group 1 — e.g. Core Entities]
| Term | Definition | Related Terms |
## [Group 2 — e.g. External Systems]
| Term | Definition | Related Terms |
## [Group 3 — e.g. Workflows / Actions]
| Term | Definition | Related Terms |
## Acronyms
| Acronym | Expansion | Context |
## Term Relationships
- A **[Entity A]** contains one or more **[Entity B]**
- Each **[Action]** transitions **[Entity A]** from [state X] to [state Y]
```

### PRD.md — 14 sections

```markdown
# [Product Name] — PRD  *Version X.X · [Date]*
1. Product Overview
2. Target Users          (table)
3. Business Model
4. Tech Stack            (ASCII table)
5. System Architecture   → See ARCHITECTURE.md
6. Deployment Architecture → See ARCHITECTURE.md
7. Entity Relationship Diagram → See ARCHITECTURE.md
8. API Surface           → See SERVICES.md
9. Data Flow Diagrams    → See ARCHITECTURE.md
10. Security Model       → See SECURITY.md
11. Feature Map          (feature × tier matrix)
12. Screen Map           (directory-style)
13. Non-Functional Requirements (table)
14. Launch Roadmap       → See ROADMAP.md
```

### ARCHITECTURE.md

1. System Overview — ASCII box diagram (client → backend → DB → external)
2. Client Layer — one section per surface
3. Backend Layer — endpoint map (PUBLIC / AUTH / WEBHOOKS), gates
4. Database Layer — full ERD ASCII, RLS rules, indexes
5. Auth Flow — ASCII diagram
6. Data Flows — one ASCII flow per key workflow
7. Deployment — repo, CI/CD, env map

### SERVICES.md

```markdown
## Entity: [LexiconTerm]
### Actions
| Action | Method | Path | Auth | Description |
### Business rules  (invariants, state machine, guard conditions)
### Permissions
| Role | Create | Read | Update | Delete |
---
## Webhook Receivers | Webhook | Caller | Verification |
## Background Jobs   | Job | Trigger | Description |
```

### ROADMAP.md

```markdown
## Phase 1 — [Name] (current focus)
| Item | Feature | Status | Blocker |
**Phase gate:** [condition to advance]
## Phase 2 — [Name]
## Phase 3 — Growth (non-committed)
## Out of Scope (v1) — with rationale
## Dependency Graph (ASCII)
```

### SECURITY.md

Authentication, authorization (RLS + role checks), webhook verification, environment secrets, data classification, threat model.

### OPEN_QUESTIONS.md

```markdown
# Open Questions — [Product Name]
## Screen-linked questions
### Screen: [slug] (screenshots/NN-slug-annotated.png)
| OQ # | Badge | Question | Why it matters | Status |
## General questions
| OQ # | Topic | Question | Why it matters | Status |
```

---

## Step 5 — Build index.html

Single self-contained HTML file. All screenshots embedded as base64 (Step 2e). Google Fonts CDN only — no other external resources.

### Sidebar — canonical order (do not deviate)

```
Overview              ⬡ Overview
Prototype Review      🖼 UX/UI Questions · ❓ Open Questions
Document Review       🔍 Document Review   (omit if no docs provided)
System Design Review  🔬 System Design Review   (always — never omit)
Solution Design       📖 Lexicon · 📋 PRD ▾ · 🏗 Architecture · ⚙️ Services · 🔒 Security
Plan                  🗺 Roadmap
```

**System Design Review** is its own sidebar group, always present. It sits between Document Review and Solution Design. The group label is "System Design Review" and contains a single nav item: `🔬 System Design Review`.

Sidebar group **Solution Design** (not "System Design"). Security is in Solution Design, not Plan.

### System Design Review — HTML section spec

```html
<section class="section" id="s-sysdesign">
<h2 style="...">System Design Review</h2>
<p style="...">Programming-fundamentals lens: terminology consistency, data object clarity (OOP), action design, and cross-screen consistency.</p>

<!-- Summary chips -->
<div class="sdr-summary">
  <div class="sdr-chip sdr-critical"><span class="sdr-num" id="sdr-count-critical">0</span>Critical</div>
  <div class="sdr-chip sdr-warning"><span class="sdr-num" id="sdr-count-warning">0</span>Warning</div>
  <div class="sdr-chip sdr-advisory"><span class="sdr-num" id="sdr-count-advisory">0</span>Advisory</div>
</div>

<!-- Category filter tabs -->
<div class="sdr-filters" id="sdr-filters">
  <button class="sdr-filter active" onclick="filterSdr('all',this)">All</button>
  <button class="sdr-filter" onclick="filterSdr('Terminology',this)">📝 Terminology</button>
  <button class="sdr-filter" onclick="filterSdr('Data Object',this)">🗃 Data Object</button>
  <button class="sdr-filter" onclick="filterSdr('Action',this)">⚡ Action</button>
  <button class="sdr-filter" onclick="filterSdr('Consistency',this)">🔁 Consistency</button>
</div>

<!-- Finding cards -->
<div id="sdr-list"></div>
</section>
```

```css
.sdr-summary{display:flex;gap:12px;margin:16px 0 20px;flex-wrap:wrap}
.sdr-chip{display:flex;align-items:center;gap:8px;padding:10px 16px;border-radius:10px;font-size:13px;font-weight:600}
.sdr-critical{background:#FEE2E2;color:#991B1B}
.sdr-warning{background:#FEF3C7;color:#92400E}
.sdr-advisory{background:#EFF6FF;color:#1E40AF}
.sdr-num{font-size:22px;font-weight:800;line-height:1}
.sdr-filters{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:20px}
.sdr-filter{padding:6px 14px;border-radius:20px;font-size:12px;font-weight:600;cursor:pointer;border:1.5px solid var(--border);background:#fff;color:var(--muted);transition:all .15s}
.sdr-filter:hover{border-color:var(--ink);color:var(--ink)}
.sdr-filter.active{background:var(--ink);border-color:var(--ink);color:#fff}
.sdr-card{background:#fff;border:1px solid var(--border);border-radius:10px;padding:18px 22px;margin-bottom:12px;border-left:4px solid transparent}
.sdr-card.critical{border-left-color:#DC2626}
.sdr-card.warning{border-left-color:#D97706}
.sdr-card.advisory{border-left-color:#3B82F6}
.sdr-card-header{display:flex;align-items:flex-start;gap:12px;margin-bottom:10px}
.sdr-id{font-size:11px;font-weight:700;color:var(--muted);white-space:nowrap;margin-top:2px}
.sdr-title{font-size:14px;font-weight:700;color:#1e293b;flex:1}
.sdr-badges{display:flex;gap:6px;align-items:center;flex-shrink:0}
.sdr-sev{padding:2px 8px;border-radius:8px;font-size:11px;font-weight:700}
.sdr-cat{padding:2px 8px;border-radius:8px;font-size:11px;font-weight:600;background:var(--bg3);color:var(--muted)}
.sdr-sev.critical{background:#FEE2E2;color:#991B1B}
.sdr-sev.warning{background:#FEF3C7;color:#92400E}
.sdr-sev.advisory{background:#EFF6FF;color:#1E40AF}
.sdr-body{display:grid;grid-template-columns:1fr 1fr 1fr;gap:16px;font-size:13px}
.sdr-field label{font-size:10px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);display:block;margin-bottom:4px}
.sdr-field p{color:#334155;line-height:1.5}
.sdr-rec{grid-column:1/-1;background:var(--paper);border-radius:6px;padding:10px 14px}
.sdr-rec label{font-size:10px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--ink);display:block;margin-bottom:4px}
.sdr-rec p{color:var(--ink);font-weight:500;line-height:1.5}
.sdr-where{font-size:11px;color:var(--muted);margin-top:8px}
@media(max-width:768px){.sdr-body{grid-template-columns:1fr}}
```

```js
// findings = array of SD-NNN objects
const findings = [
  { id:'SD-001', cat:'Terminology', sev:'Warning', title:'...', where:'...', obs:'...', prob:'...', rec:'...' },
  // ...
];

function renderSdr(list) {
  const counts = {Critical:0,Warning:0,Advisory:0};
  findings.forEach(f => counts[f.sev]++);
  document.getElementById('sdr-count-critical').textContent = counts.Critical;
  document.getElementById('sdr-count-warning').textContent  = counts.Warning;
  document.getElementById('sdr-count-advisory').textContent = counts.Advisory;

  document.getElementById('sdr-list').innerHTML = list.map(f => `
    <div class="sdr-card ${f.sev.toLowerCase()}" data-cat="${f.cat}">
      <div class="sdr-card-header">
        <span class="sdr-id">${f.id}</span>
        <span class="sdr-title">${f.title}</span>
        <div class="sdr-badges">
          <span class="sdr-sev ${f.sev.toLowerCase()}">${f.sev}</span>
          <span class="sdr-cat">${f.cat}</span>
        </div>
      </div>
      <div class="sdr-body">
        <div class="sdr-field"><label>Observation</label><p>${f.obs}</p></div>
        <div class="sdr-field"><label>Problem (principle)</label><p>${f.prob}</p></div>
        <div class="sdr-rec"><label>Recommendation</label><p>${f.rec}</p></div>
      </div>
      <div class="sdr-where">📍 ${f.where}</div>
      ${COMMENTS_ENABLED ? commentThread('sysdesign', f.id) : ''}
    </div>`).join('');
}

function filterSdr(cat, el) {
  document.querySelectorAll('.sdr-filter').forEach(b=>b.classList.remove('active'));
  el.classList.add('active');
  renderSdr(cat==='all' ? findings : findings.filter(f=>f.cat===cat));
}

renderSdr(findings);
```

### PRD sidebar — collapsible 14-section sub-nav

```html
<li class="nav-item has-children" id="nav-prd">
  <button class="nav-link nav-parent" onclick="togglePrdNav()">
    <span class="nav-icon">📋</span><span class="nav-label">PRD</span>
    <span class="nav-chevron" id="prd-chevron">▾</span>
  </button>
  <ul class="nav-children" id="prd-children">
    <li><a class="nav-child-link" href="#prd-1" onclick="showSection('prd')">1. Product Overview</a></li>
    <!-- repeat for items 2–14, href="#prd-N" -->
  </ul>
</li>
```

```js
function togglePrdNav() {
  const c=document.getElementById('prd-children'), ch=document.getElementById('prd-chevron')
  ch.textContent = c.classList.toggle('open') ? '▴' : '▾'
}
```

```css
.nav-children { display:none; padding-left:1.5rem; }
.nav-children.open { display:block; }
.nav-child-link { display:block; padding:.25rem .5rem; font-size:.8rem;
  color:var(--sidebar-text-muted); text-decoration:none; border-radius:4px; }
.nav-child-link:hover { background:rgba(255,255,255,.08); color:#fff; }
.nav-chevron { margin-left:auto; font-size:.7rem; opacity:.6; }
```

Collapsed by default. Child click scrolls to `#prd-N`. Each PRD `<h3>` must have `id="prd-1"` … `id="prd-14"`. PRD sub-nav stays open/closed when navigating away.

### PRD content — render all 14 sections inline

Never stub. Cross-reference sections (5,6,7,8,9,10,14) show a summary + `<a onclick="showSection('architecture')">See full Architecture →</a>`.

### Lexicon section — grouped by domain area

Never render a flat table. Group by domain:

```html
<!-- ── [Group Name] ── -->
<h3>[Group Name]</h3>
<div class="card">
<table>
<thead><tr><th>Term</th><th>Definition</th><th>Related Terms</th></tr></thead>
<tbody>
<tr><td><strong>TermA</strong></td><td>Definition.</td><td>TermB</td></tr>
</tbody>
</table>
</div>
<!-- ── Term Relationships ── -->
<h3>Term Relationships</h3>
<pre class="diagram">EntityA ──action──► EntityB</pre>
```

Mirror grouping in LEXICON.md (`##` headings = groups). If a group has a state machine, add a state grid inside the card below the table.

### UX/UI Questions — tab-bar viewer

Pill tabs (one per screen, `NN · Screen Name`). No Prev/Next buttons. Left panel: annotated screenshot. Right panel: per-screen questions. **Badge in red circle = `idx + 1` (local counter, always 1,2,3 per screen). OQ-NNN is metadata text above the question, never the badge.**

```css
.sv-meta { display:flex; align-items:center; gap:20px; margin-bottom:20px; font-size:13px; color:var(--muted); flex-wrap:wrap; }
.sv-meta-dot { width:10px; height:10px; background:#DC2626; border-radius:50%; display:inline-block; }
.sv-tabs { display:flex; gap:6px; flex-wrap:wrap; margin-bottom:16px; }
.sv-tab { padding:6px 14px; border-radius:20px; font-size:12px; font-weight:600; cursor:pointer;
  border:1.5px solid var(--border); background:#fff; color:var(--muted); transition:all .15s; white-space:nowrap; }
.sv-tab:hover { border-color:var(--yellow); color:var(--yellow-dark); }
.sv-tab.active { background:var(--yellow); border-color:var(--yellow); color:#fff; }
.sv-body { display:flex; border:1px solid var(--border); border-radius:10px; overflow:hidden; background:#fff; }
.sv-img-panel { flex:1; display:flex; flex-direction:column; background:var(--bg3); min-width:0; }
.sv-img-inner { flex:1; padding:16px; display:flex; align-items:center; justify-content:center; }
.sv-img-inner img { max-width:100%; max-height:600px; border-radius:4px; box-shadow:0 2px 12px rgba(0,0,0,.1); }
.sv-img-footer { display:flex; justify-content:space-between; align-items:center;
  padding:10px 16px; border-top:1px solid var(--border); background:#fff; font-size:12px; }
.sv-img-caption { font-weight:600; color:var(--ink); }
.sv-badge-count { background:var(--bg3); color:var(--muted); padding:3px 10px; border-radius:12px; font-size:11px; font-weight:600; }
.sv-q-panel { width:340px; flex-shrink:0; border-left:1px solid var(--border); display:flex; flex-direction:column; }
.sv-q-header { padding:14px 16px 10px; font-size:10px; font-weight:700; letter-spacing:.1em;
  text-transform:uppercase; color:var(--muted); border-bottom:1px solid var(--border); }
.sv-q-list { flex:1; overflow-y:auto; padding:12px 16px; max-height:640px; }
.sv-q-empty { color:var(--muted); font-size:13px; padding:8px 0; }
.sv-q-item { display:flex; gap:12px; margin-bottom:20px; }
.sv-q-badge { width:28px; height:28px; border-radius:50%; background:#DC2626; color:#fff;
  font-size:13px; font-weight:700; display:flex; align-items:center; justify-content:center;
  flex-shrink:0; margin-top:2px; }
.sv-q-content { flex:1; min-width:0; }
.sv-q-oqnum { font-size:11px; font-weight:700; color:var(--muted); margin-bottom:3px; }
.sv-q-text { font-size:13px; font-weight:600; color:var(--ink); line-height:1.45; margin-bottom:4px; }
.sv-q-desc { font-size:12px; color:var(--muted); line-height:1.4; }
@media (max-width:900px) {
  .sv-body { flex-direction:column; }
  .sv-q-panel { width:100%; border-left:none; border-top:1px solid var(--border); }
}
```

```html
<section class="section" id="s-screenshots">
<h2>UX/UI Questions</h2>
<div class="sv-meta">
  <span>📷 Captured YYYY-MM-DD</span>
  <span><span class="sv-meta-dot"></span> Numbered badges = open questions</span>
</div>
<div class="sv-tabs" id="sv-tabs"></div>
<div class="sv-body">
  <div class="sv-img-panel">
    <div class="sv-img-inner"><img id="sv-img" src="" alt=""></div>
    <div class="sv-img-footer">
      <span class="sv-img-caption" id="sv-caption"></span>
      <span class="sv-badge-count" id="sv-badge-count"></span>
    </div>
  </div>
  <div class="sv-q-panel">
    <div class="sv-q-header">Screen-Linked Questions</div>
    <div class="sv-q-list" id="sv-q-list"></div>
  </div>
</div>
</section>
```

```js
// slides = [{ img:'data:image/png;base64,…', title:'Overview', questions:[{num:'OQ-001',status:'open',text:'Question → context'}] }]
const slides = [ /* populated per project */ ];
let cur = 0;

function buildTabs() {
  document.getElementById('sv-tabs').innerHTML = slides.map((s,i) =>
    `<button class="sv-tab${i===cur?' active':''}" onclick="goToSlide(${i})">${String(i).padStart(2,'0')} · ${s.title}</button>`
  ).join('');
}

function goToSlide(n) {
  cur = n; const s = slides[cur];
  document.getElementById('sv-img').src = s.img;
  document.getElementById('sv-caption').textContent = String(cur).padStart(2,'0')+' · '+s.title;
  const cnt = s.questions.filter(q=>q.status==='open').length;
  document.getElementById('sv-badge-count').textContent = cnt+' badge'+(cnt!==1?'s':'');
  const qEl = document.getElementById('sv-q-list');
  qEl.innerHTML = s.questions.length === 0
    ? '<p class="sv-q-empty">No open questions for this screen.</p>'
    : s.questions.map((q,idx) => {
        const parts=q.text.split('→'), main=parts[0].trim(), desc=parts.slice(1).join('→').trim();
        return `<div class="sv-q-item">
          <div class="sv-q-badge">${idx+1}</div>
          <div class="sv-q-content">
            <div class="sv-q-oqnum">${q.num}</div>
            <div class="sv-q-text">${main}</div>
            ${desc?`<div class="sv-q-desc">${desc}</div>`:''}
            ${COMMENTS_ENABLED ? commentThread('ux', q.num) : ''}
          </div></div>`;
      }).join('');
  document.querySelectorAll('.sv-tab').forEach((t,i)=>t.classList.toggle('active',i===cur));
}

buildTabs(); goToSlide(0);
document.addEventListener('keydown',e=>{
  if(e.key==='ArrowRight') goToSlide((cur+1)%slides.length);
  if(e.key==='ArrowLeft')  goToSlide((cur-1+slides.length)%slides.length);
});
```

### Open questions section

Separate section after screenshots. All OQs not tied to a screen, in a table grouped by topic area with status chips (Open / Answered / Deferred).

If comments are enabled, add an expandable comment row after every data row:

```html
<!-- For each OQ table row, follow it with: -->
<tr class="oq-comment-row" id="cr-OQ-001" style="display:none">
  <td colspan="5" style="padding:0 16px 12px 40px">
    <div class="comment-thread" data-section="open" data-qid="OQ-001">
      <div class="comment-list"></div>
      <div class="comment-input" style="display:none">
        <textarea class="comment-textarea" placeholder="Add a comment…"></textarea>
        <div class="comment-actions">
          <button class="comment-submit-btn" onclick="submitComment(this)">Post</button>
          <button class="comment-cancel-btn" onclick="cancelComment(this)">Cancel</button>
        </div>
      </div>
      <button class="comment-add-btn" onclick="openCommentBox(this)">💬 Comment</button>
    </div>
  </td>
</tr>
```

Add a `💬` toggle button in the last table column of each OQ row that calls `toggleCommentRow('OQ-001')`:
```js
function toggleCommentRow(qid) {
  const row = document.getElementById('cr-' + qid);
  row.style.display = row.style.display === 'none' ? 'table-row' : 'none';
}
```

---

### Comment system — Supabase (name-only, read/unread)

**Only include when team comments = Yes. Skip entirely when No.**

#### `<head>` additions — place just before `</head>`

```html
<script src="https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2/dist/umd/supabase.min.js"></script>
<script>
  const SUPABASE_URL  = 'https://xxxx.supabase.co';   // bake in at generation time
  const SUPABASE_ANON = 'sb_publishable_...';          // publishable key (safe for browser)
  const DOC_ID        = 'project-slug';                // confirmed project slug
  // Placeholders until the IIFE sets the real implementations
  window.commentThread = () => '';
  window.commentsHtml  = () => '';
</script>
```

When comments are **disabled**:
```html
<script>window.commentThread = () => ''; window.commentsHtml = () => '';</script>
```

#### CSS — add to the main `<style>` block

```css
/* ── Comment buttons — amber-yellow pill ── */
.comment-add-btn{display:inline-flex;align-items:center;gap:5px;font-size:12px;font-weight:500;
  color:#92400E;background:#FEFCE8;border:1px solid #FDE68A;border-radius:12px;
  padding:3px 10px;cursor:pointer;margin-top:6px;white-space:nowrap}
.comment-add-btn:hover{background:#FEF3C7;border-color:#F59E0B;color:#78350F}
/* Red dot badge when unread comments exist */
.comment-add-btn.has-unread{position:relative}
.comment-add-btn.has-unread::after{content:'';position:absolute;top:-4px;right:-4px;
  width:8px;height:8px;background:#DC2626;border-radius:50%;border:2px solid #fff;pointer-events:none}

/* ── Comment threads ── */
.comment-thread{margin-top:10px;border-left:2px solid var(--border);padding-left:10px}
.comment-item{display:flex;gap:8px;margin-bottom:10px}
.comment-avatar{width:22px;height:22px;border-radius:50%;background:var(--ink);color:#fff;
  font-size:10px;font-weight:700;display:flex;align-items:center;justify-content:center;flex-shrink:0}
.comment-body{flex:1}
.comment-author{font-size:11px;font-weight:700;color:var(--ink)}
.comment-time{font-size:10px;color:var(--muted);margin-left:6px}
.comment-text{font-size:12px;color:#334155;margin:3px 0 0;line-height:1.4}
.comment-as{font-size:11px;color:var(--muted);margin-bottom:6px}
.comment-input{margin-top:8px}
.comment-textarea{width:100%;min-height:60px;border:1px solid var(--border);border-radius:6px;
  padding:8px;font-size:12px;font-family:inherit;resize:vertical;box-sizing:border-box}
.comment-textarea:focus{outline:none;border-color:var(--ink)}
.comment-actions{display:flex;gap:8px;margin-top:6px}
.comment-submit-btn{padding:5px 14px;background:var(--ink);color:#fff;border:none;
  border-radius:5px;font-size:12px;font-weight:600;cursor:pointer}
.comment-submit-btn:disabled{opacity:.5;cursor:default}
.comment-cancel-btn{padding:5px 10px;background:none;border:1px solid var(--border);
  border-radius:5px;font-size:12px;cursor:pointer}
/* Name prompt */
.auth-prompt{padding:10px 0}
.auth-name-row{display:flex;gap:6px}
.auth-name-input{flex:1;padding:6px 10px;border:1px solid var(--border);border-radius:6px;
  font-size:13px;font-family:inherit}
.auth-name-input:focus{outline:none;border-color:var(--ink)}
.auth-name-btn{padding:6px 12px;background:var(--ink);color:#fff;border:none;
  border-radius:6px;font-size:14px;cursor:pointer;font-weight:600}
/* OQ table fixed-layout cell wrapping */
.oq-group table td,.oq-group table th{overflow-wrap:break-word;word-break:break-word}
.oq-group table td:first-child{font-weight:600;color:var(--muted);white-space:nowrap}
```

#### JS — place just before `</body>`

```js
// ── Comment system ──
(function() {
  const db = supabase.createClient(SUPABASE_URL, SUPABASE_ANON);
  let guestName   = null;  // set once; persists via localStorage across portals
  let allComments = {};    // key: "section:qid" → array of comment objects

  // ── Load all comments for this doc ──
  async function loadAllComments() {
    const { data, error } = await db.from('prd_comments')
      .select('*').eq('doc_id', DOC_ID).order('created_at', { ascending: true });
    if (error) console.error('Comments error:', error.message); // continue — render empty threads
    allComments = {};
    (data || []).forEach(c => {
      const key = `${c.section}:${c.question_id}`;
      (allComments[key] = allComments[key] || []).push(c);
    });
    injectOqButtons();          // OQ tables → 5-col layout + dedicated Comment column
    injectDocFindingButtons();  // Document Review findings → Comment button per row
    updateCommentCounts();      // Update all toggle buttons with count + unread dot
    renderAllStaticThreads();   // Refresh already-open threads
    // Re-render dynamic sections (UX/UI viewer, SDR cards)
    if (typeof goToSlide === 'function') goToSlide(cur);
    if (typeof renderSdr === 'function') renderSdr(currentFilter === 'all' ? findings : findings.filter(f => f.cat === currentFilter));
  }

  // ── Helpers ──
  function esc(s) {
    return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
  }
  window.commentsHtml = function(section, qid) {
    return (allComments[`${section}:${qid}`] || []).map(c => `
      <div class="comment-item">
        <span class="comment-avatar">${esc(c.author_name[0].toUpperCase())}</span>
        <div class="comment-body">
          <span class="comment-author">${esc(c.author_name)}</span>
          <span class="comment-time">${new Date(c.created_at).toLocaleDateString()}</span>
          <p class="comment-text">${esc(c.body)}</p>
        </div>
      </div>`).join('');
  };
  // Used inside goToSlide and renderSdr template literals
  window.commentThread = function(section, qid) {
    return `<div class="comment-thread" data-section="${section}" data-qid="${esc(qid)}">
      <div class="comment-list">${commentsHtml(section, qid)}</div>
      <div class="comment-input" style="display:none"></div>
      <button class="comment-add-btn" onclick="openCommentBox(this)">💬 Comment</button>
    </div>`;
  };
  function renderAllStaticThreads() {
    document.querySelectorAll('.comment-thread[data-section][data-qid]').forEach(thread => {
      const list = thread.querySelector('.comment-list');
      if (list) list.innerHTML = commentsHtml(thread.dataset.section, thread.dataset.qid);
    });
  }

  // ── Read / Unread tracking (localStorage) ──
  function seenKey(section, qid) { return `prd-seen-${section}-${qid}`; }
  function getSeenCount(section, qid) { return parseInt(localStorage.getItem(seenKey(section, qid)) || '0'); }
  function markAsRead(section, qid) {
    const count = (allComments[`${section}:${qid}`] || []).length;
    if (count > 0) localStorage.setItem(seenKey(section, qid), count);
  }
  function updateCommentCounts() {
    document.querySelectorAll('.oq-comment-toggle[data-qid],.doc-comment-toggle[data-qid]').forEach(btn => {
      const { section, qid } = btn.dataset;
      const count  = (allComments[`${section}:${qid}`] || []).length;
      const unread = count > getSeenCount(section, qid);
      btn.textContent = count > 0 ? `💬 Comment · ${count}` : '💬 Comment';
      btn.style.background   = count > 0 ? '#FEF3C7' : '';
      btn.style.borderColor  = count > 0 ? '#F59E0B' : '';
      btn.style.fontWeight   = count > 0 ? '700' : '';
      btn.classList.toggle('has-unread', count > 0 && unread);
    });
  }

  // ── OQ Tables — inject 5th "Comment" column ──
  function injectOqButtons() {
    const fixedTables = new WeakSet();
    document.querySelectorAll('tbody tr').forEach(row => {
      const first = row.cells[0];
      if (!first || !first.textContent.trim().match(/^OQ-\d+$/)) return;
      if (row.querySelector('.oq-comment-toggle')) return;
      const table = row.closest('table');
      if (table && !fixedTables.has(table)) {
        fixedTables.add(table);
        if (!table.querySelector('colgroup')) {
          const cg = document.createElement('colgroup');
          cg.innerHTML = '<col style="width:68px"><col style="width:30%"><col><col style="width:80px"><col style="width:128px">';
          table.insertBefore(cg, table.firstChild);
          table.style.tableLayout = 'fixed';
        }
        const theadRow = table.querySelector('thead tr');
        if (theadRow && !theadRow.querySelector('.th-comment')) {
          const th = document.createElement('th');
          th.className = 'th-comment';
          theadRow.appendChild(th);
        }
      }
      const qid = first.textContent.trim();
      const btn = document.createElement('button');
      btn.className = 'oq-comment-toggle comment-add-btn';
      btn.dataset.qid = qid; btn.dataset.section = 'open';
      btn.style.marginTop = '0';
      btn.textContent = '💬 Comment';
      btn.onclick = () => toggleOqThread(qid, row);
      const td = document.createElement('td');
      td.style.cssText = 'vertical-align:middle;padding:8px 10px';
      td.appendChild(btn);
      row.appendChild(td);
    });
  }

  window.toggleOqThread = function(qid, row) {
    const existing = document.getElementById('cr-' + qid);
    if (existing) { existing.style.display = existing.style.display === 'none' ? 'table-row' : 'none'; return; }
    const tr = document.createElement('tr'); tr.id = 'cr-' + qid;
    const td = document.createElement('td'); td.colSpan = 5;
    td.style.cssText = 'padding:4px 16px 14px 16px;background:var(--bg)';
    td.innerHTML = `<div class="comment-thread" data-section="open" data-qid="${esc(qid)}" style="max-width:100%;overflow:hidden">
      <div class="comment-list">${commentsHtml('open', qid)}</div>
      <div class="comment-input" style="display:none"></div>
      <button class="comment-add-btn" style="display:none"></button>
    </div>`;
    tr.appendChild(td); row.parentNode.insertBefore(tr, row.nextSibling);
    markAsRead('open', qid); updateCommentCounts();
    openCommentBox(td.querySelector('.comment-add-btn'));
  };

  // ── Document Review — inject Comment button per finding row ──
  function injectDocFindingButtons() {
    document.querySelectorAll('.doc-findings-table tbody tr').forEach((row, idx) => {
      if (row.querySelector('.doc-comment-toggle')) return;
      const strong = row.querySelector('strong');
      const label  = strong ? strong.textContent.trim() : '';
      const ref    = label.match(/§[\d.]+/)?.[0] || String(idx);
      const qid    = 'doc-' + ref.replace(/[^a-z0-9]/gi, '-').toLowerCase();
      const descCell = row.querySelector('.dft-desc');
      if (!descCell) return;
      const btn = document.createElement('button');
      btn.className = 'doc-comment-toggle comment-add-btn';
      btn.dataset.qid = qid; btn.dataset.section = 'doc';
      btn.textContent = '💬 Comment';
      btn.onclick = () => toggleDocThread(qid, row);
      descCell.appendChild(btn);
    });
  }

  window.toggleDocThread = function(qid, row) {
    const existing = document.getElementById('dcr-' + qid);
    if (existing) { existing.style.display = existing.style.display === 'none' ? 'table-row' : 'none'; return; }
    const tr = document.createElement('tr'); tr.id = 'dcr-' + qid;
    const td = document.createElement('td'); td.colSpan = 2;
    td.style.cssText = 'padding:4px 12px 14px 12px;background:var(--bg)';
    td.innerHTML = `<div class="comment-thread" data-section="doc" data-qid="${esc(qid)}" style="max-width:100%;overflow:hidden">
      <div class="comment-list">${commentsHtml('doc', qid)}</div>
      <div class="comment-input" style="display:none"></div>
      <button class="comment-add-btn" style="display:none"></button>
    </div>`;
    tr.appendChild(td); row.parentNode.insertBefore(tr, row.nextSibling);
    markAsRead('doc', qid); updateCommentCounts();
    openCommentBox(td.querySelector('.comment-add-btn'));
  };

  // ── Comment interaction ──
  window.openCommentBox = function(btn) {
    const thread = btn.closest('.comment-thread');
    btn.style.display = 'none';
    guestName ? showTextarea(thread) : showAuthPrompt(thread);
  };

  function showAuthPrompt(thread) {
    const el = thread.querySelector('.comment-input');
    el.style.display = 'block';
    const saved = localStorage.getItem('prd-commenter-name') || '';
    el.innerHTML = `<div class="auth-prompt">
      <div style="font-size:12px;color:var(--muted);margin-bottom:8px">Who's commenting?</div>
      <div class="auth-name-row">
        <input class="auth-name-input" type="text" placeholder="Your name" maxlength="40"
          value="${esc(saved)}" onkeydown="if(event.key==='Enter')useGuestName(this)">
        <button class="auth-name-btn" onclick="useGuestName(this)">→</button>
      </div>
      <button class="comment-cancel-btn" style="margin-top:6px;font-size:11px" onclick="cancelAuthPrompt(this)">Cancel</button>
    </div>`;
    setTimeout(() => el.querySelector('.auth-name-input')?.focus(), 50);
  }

  function showTextarea(thread) {
    const el = thread.querySelector('.comment-input');
    el.style.display = 'block';
    el.innerHTML = `
      <div class="comment-as">Commenting as <strong>${esc(guestName)}</strong>
        <button style="font-size:10px;color:var(--muted);background:none;border:none;cursor:pointer;padding:0 0 0 6px;text-decoration:underline"
          onclick="clearCommenterName();cancelComment(this)">change</button>
      </div>
      <textarea class="comment-textarea"
        placeholder="Add a comment… (Enter to post, Shift+Enter for new line)"
        onkeydown="if(event.key==='Enter'&&!event.shiftKey){event.preventDefault();var b=this.closest('.comment-input').querySelector('.comment-submit-btn');if(b)submitComment(b)}"></textarea>
      <div class="comment-actions">
        <button class="comment-submit-btn" onclick="submitComment(this)">Post</button>
        <button class="comment-cancel-btn" onclick="cancelComment(this)">Cancel</button>
      </div>`;
    el.querySelector('.comment-textarea').focus();
  }

  window.useGuestName = function(el) {
    const input = el.closest('.auth-name-row').querySelector('.auth-name-input');
    const name = input.value.trim();
    if (!name) { input.focus(); return; }
    guestName = name;
    localStorage.setItem('prd-commenter-name', name);
    showTextarea(el.closest('.comment-thread'));
  };
  window.clearCommenterName = function() {
    guestName = null; localStorage.removeItem('prd-commenter-name');
  };

  function collapseThread(thread) {
    const dynRow = thread.closest('tr[id^="cr-"], tr[id^="dcr-"]');
    if (dynRow) { dynRow.style.display = 'none'; return; }
    thread.querySelector('.comment-input').style.display = 'none';
    thread.querySelector('.comment-input').innerHTML = '';
    const add = thread.querySelector('.comment-add-btn');
    if (add) add.style.display = 'inline-flex';
  }
  window.cancelAuthPrompt = function(btn) { collapseThread(btn.closest('.comment-thread')); };
  window.cancelComment    = function(btn) { collapseThread(btn.closest('.comment-thread')); };

  window.submitComment = async function(btn) {
    const thread = btn.closest('.comment-thread');
    const textarea = thread.querySelector('.comment-textarea');
    const body = textarea.value.trim();
    if (!body || !guestName) return;
    btn.disabled = true; btn.textContent = 'Posting…';
    const { error } = await db.from('prd_comments').insert({
      doc_id: DOC_ID, section: thread.dataset.section,
      question_id: thread.dataset.qid, author_name: guestName, author_email: null, body
    });
    if (error) {
      btn.textContent = 'Post'; btn.disabled = false; alert('Failed: ' + error.message);
    } else {
      await loadAllComments();
      markAsRead(thread.dataset.section, thread.dataset.qid);
      updateCommentCounts();
      cancelComment(btn);
    }
  };

  // ── Boot ──
  const _saved = localStorage.getItem('prd-commenter-name');
  if (_saved) guestName = _saved;
  loadAllComments();
})();
```

### Visual style

- **Brand**: Default kit → `--ink:#0F172A; --brand-blue:#2563EB; --paper:#F8FAFC` (dark slate sidebar, white content). For your own brand, use the colors the user gave you.
- **Favicon**: Always embed a favicon as base64 `<link rel="icon">` in `<head>` — eliminates browser 404. The Default kit has none: use a small inline SVG data URI. For your own brand, use its square favicon PNG. Use `base64.b64encode(open(path,'rb').read()).decode()` and inject `<link rel="icon" type="image/png" href="data:image/png;base64,{b64}">`.
- **Fonts**: Plus Jakarta Sans (headings), Inter (body) — Google Fonts CDN.
- **Sidebar**: Fixed left ~260px, dark bg, white text, active highlight, hamburger at <768px.
- **Diagrams**: `<pre class="diagram">` — monospace, light gray bg, rounded, horizontal scroll. Never truncate.
- **Tables**: Full-width, zebra-striped, `<thead>` in brand-blue.
- **Anchor offset**: `h2[id], h3[id] { scroll-margin-top: 16px; }` — no topbar, so no large offset needed.
- **Section reset**: `showSection(id, el)` must call `window.scrollTo(0, 0)` when switching sections.

### Layout CSS (mandatory — do not deviate)

```css
body { font-family:'Inter',sans-serif; background:var(--bg); color:#1e293b; min-height:100vh }
#sidebar { width:264px; min-height:100vh; background:var(--sidebar-bg); position:fixed; top:0; left:0;
  display:flex; flex-direction:column; z-index:100; overflow-y:auto }
/* #main is FLUID — width fills the viewport minus the sidebar. NO max-width on the wrapper. */
#main { margin-left:264px; min-height:100vh; width:calc(100% - 264px); box-sizing:border-box; padding:36px 44px 80px }
.section { display:none }
.section.active { display:block }

@media(max-width:860px) {
  #sidebar { transform:translateX(-100%); transition:transform .2s }
  #sidebar.open { transform:none }
  #main { margin-left:0; width:100%; padding:24px 18px 60px }
  .stat-grid { grid-template-columns:repeat(2,1fr) }
  h2 { font-size:20px } h3 { font-size:15.5px }
  table { font-size:12.5px } th, td { padding:7px 8px }
  .hero { padding:18px 18px } .hero h2 { font-size:22px }
  .sdr-body { grid-template-columns:1fr }
  .hamburger { display:block }
}
@media(max-width:500px) {
  .stat-grid { grid-template-columns:1fr }
}
```

**Critical rules — violations cause regressions:**
- ❌ **NEVER apply `max-width` to `#main` (or `.content`, or whatever wraps the sections).** The wrapper must be fluid: `width:calc(100% - <sidebar>)` only. A `max-width:1080px` (or any fixed cap) leaves dead whitespace on 1440px+ displays and is the most common regression. If you want narrower text columns, apply `max-width` to inner elements (e.g. `.hero .lead { max-width:720px }`), never to the wrapper.
- ❌ NEVER add `display:flex` to `body` — with a fixed sidebar this collapses `#main` to ~13px wide.
- ❌ NEVER add `flex:1` or `flex-basis:0` to `#main`.
- ❌ NEVER close `<div id="main">` immediately — all `<section class="section">` must be direct children of `#main`. Place `</div>` (closing `#main`) just before `</body>`.
- ❌ NEVER omit the `@media(max-width:860px)` block. The sidebar MUST slide off-screen and the hamburger MUST appear on mobile.

### Mobile-responsive checklist (run before declaring done)

Verify at three breakpoints — desktop (1440px), tablet (768px), phone (375px). If any check fails, fix in BOTH the portal AND this skill's "Layout CSS" block before completing.

| Check | Pass criteria |
|---|---|
| **Content fills viewport** | At 1440px+, no empty whitespace > 80px to the right of the widest table/diagram. (Catches accidental `max-width` on wrapper.) |
| **Sidebar collapses on mobile** | At ≤860px the sidebar slides off-screen and a hamburger toggle appears. |
| **Hamburger toggles sidebar** | Tap opens (`.open` class); tapping outside or a nav item closes it. |
| **Tables don't overflow** | Each `<table>` either fits its container or sits inside `<div class="card" style="overflow-x:auto">`. |
| **Diagrams scroll, not page** | `<pre class="diagram">` has `overflow-x:auto`; never forces the page to scroll horizontally. |
| **All pill bars wrap** | UX/UI Questions tabs, SDR filter pills, PRD anchors, hero chips — all use `flex-wrap:wrap`. |
| **SDR cards stack on mobile** | `.sdr-body` collapses from grid to single column ≤768px. |
| **No horizontal scroll on `<body>`** | At 375px, swiping sideways shows nothing — only inner scrollable elements may scroll. |
| **Font sizes scale down** | `h2`, `h3`, table font, hero copy all reduce at ≤860px (defined above). |

### Prototype URL

Show in two places:
1. Overview hero chips: `<a class="hero-chip" href="URL" target="_blank">🔗 hostname</a>`
2. UX/UI Questions sv-meta bar: `Source: <a href="URL" target="_blank">hostname ↗</a>`

### Document Review — modal viewer

Save every provided doc to `provided-docs/<filename>.md` during Step 2a. Each review card shows a `<span class="doc-tag">filename.md</span>` + "View source ↗" button (or "Provided inline" badge if no file).

```html
<div id="md-modal" onclick="if(event.target===this)closeMdModal()">
  <div class="md-modal-box">
    <div class="md-modal-head">
      <span class="md-modal-title" id="md-modal-title"></span>
      <button class="md-modal-close" onclick="closeMdModal()">✕</button>
    </div>
    <div class="md-modal-body"><pre id="md-modal-content">Loading…</pre></div>
  </div>
</div>
```

```js
function openDoc(path, title) {
  document.getElementById('md-modal-title').textContent = title
  document.getElementById('md-modal-content').textContent = 'Loading…'
  document.getElementById('md-modal').classList.add('open')
  document.body.style.overflow = 'hidden'
  fetch(path).then(r=>{ if(!r.ok) throw new Error('HTTP '+r.status); return r.text() })
    .then(t=>{ document.getElementById('md-modal-content').textContent = t })
    .catch(e=>{ document.getElementById('md-modal-content').textContent = '⚠ '+e.message })
}
function closeMdModal() {
  document.getElementById('md-modal').classList.remove('open')
  document.body.style.overflow = ''
}
```

---

## Step 6 — Update CLAUDE.md

Append to existing `CLAUDE.md` or create if absent:

```markdown
## Product Design Docs

| Product | Docs | PRD | Architecture | Services | Roadmap | Security | Open Questions |
|---------|------|-----|--------------|----------|---------|----------|----------------|
| [Name](product-design/<slug>/index.html) | [PRD](product-design/<slug>/PRD.md) | [Arch](product-design/<slug>/ARCHITECTURE.md) | [Svc](product-design/<slug>/SERVICES.md) | [Road](product-design/<slug>/ROADMAP.md) | [Sec](product-design/<slug>/SECURITY.md) | [OQ](product-design/<slug>/OPEN_QUESTIONS.md) |
```

Add a row if the section already exists.

---

## Output quality rules

- **Fluid full-width content.** Run the "Mobile-responsive checklist" before delivering. Any `max-width` on the content wrapper is a failure — fix and re-test.
- **Lexicon first.** Every entity in every other file uses LEXICON.md vocabulary. Undefined terms → `[UNDEFINED — confirm]`.
- **No hallucinated entities.** Unconfirmed entities → `[INFERRED — confirm]` in LEXICON.md and ARCHITECTURE.md.
- **No happy-path-only specs.** Every workflow needs ≥1 unhappy path, empty state, and error state. Unknown → `[UNDEFINED — needs spec]` + add to OPEN_QUESTIONS.md.
- **ASCII diagrams required.** Data model, system diagram, data flows — all ASCII. Never prose-only.
- **Tables for structured data.** APIs, permissions, personas, NFRs — tables, not nested bullets.
- **Sidebar order is canonical.** Overview → Prototype Review → Document Review → **System Design Review** → Solution Design → Plan. PRD item is collapsible with 14 child links `id="prd-1"` … `id="prd-14"`.
- **System Design Review is never omitted.** Even if no documents are provided and the interview is skipped, the System Design Review (Step 2f) must run from prototype observation alone. Minimum 15 findings.
- **index.html renders everything.** No stubs. Cross-reference sections show summary + sidebar link to full section.
