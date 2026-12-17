---
name: design-system-architecture
version: 2.0.0
description: Reverse-engineer a vibe-coded UX prototype back into proper system documentation. Accept a prototype URL or screenshot, use grill-me to interview the user relentlessly through the 7-stage product discipline (problem → solution brief → data model → action catalogue → feature specs → architecture → implementation), then produce LEXICON.md, PRD.md, ARCHITECTURE.md, SERVICES.md, ROADMAP.md, SECURITY.md, OPEN_QUESTIONS.md, annotated screenshots, and a branded docs.html web documentation site. All output goes into /product-design/<prototype-name>/. Trigger whenever the user shares a prototype URL or screenshot and asks to "document it", "spec it out", "reverse-engineer it", "build the system docs", "make a PRD from this", "what's the architecture here", "define the system", "design system architecture", or says "we built this but have no docs". Also trigger on "system spec from prototype", "vibe coding cleanup", or any request to produce structured engineering documentation from a visual prototype. The problem: vibe coding collapses Problem → UX Prototype, skipping stages 2–6. UI invents the model, workflows are demo-only, there is no contract for engineering. This skill recovers the discipline.
---

# Design System Architecture

You have received a UX prototype — a URL, a screenshot, or both. The prototype shows **what the system looks like**. Your job is to recover **what the system is**.

The discipline has 7 stages. Each produces an artifact the next stage depends on:

```
1. Define the problem        → Problem statement
2. Shape the solution        → Solution brief
3. Model the domain          → Data model (ERD)
4. Define actions per entity → Action catalogue
5. Specify features and workflows → Feature specs
6. Architect the system      → Architecture
7. Prototype, implement, test → Working software
```

Vibe coding jumps from 1 → 7, skipping 2–6. **This skill recovers stages 1–6 from the evidence in 7.**

---

## Output folder structure

```
/product-design/<prototype-name>/
├── index.html           ← branded web doc site with sidebar + screenshot slides
├── LEXICON.md           ← domain terms and definitions (before entities)
├── PRD.md               ← all 14 sections (comprehensive)
├── ARCHITECTURE.md      ← system design, ERD, auth flow, data flows, deployment
├── SERVICES.md          ← action catalogue per entity, webhooks, background jobs
├── ROADMAP.md           ← launch phases, gates, dependency graph
├── SECURITY.md          ← auth, authorization, secrets, threat model
├── OPEN_QUESTIONS.md    ← all gaps — screen-linked and general
├── observations.md      ← raw recon notes (internal, not a deliverable)
├── provided-docs/       ← documents provided by the user in Phase 0
│   ├── readme.md
│   ├── developer-setup.md
│   └── ...
└── screenshots/
    ├── 00-landing.png           ← raw screenshot
    ├── 00-landing-annotated.png ← numbered annotations (circles/badges)
    ├── 01-<screen>.png
    ├── 01-<screen>-annotated.png
    └── ...
```

Ask the user to confirm the `<prototype-name>` slug before writing any files (e.g. `billing-portal`, `customer-onboarding`, `order-dashboard`).

---

## Phase 0 — Document intake: collect what already exists

After receiving the prototype URL or screenshot, **stop before navigating the prototype**. Ask the user for any existing documents they can share before reconnaissance begins.

> "Before I start reviewing the prototype, do you have any existing documents that give me more context? These could be:
> - A README or project overview
> - A developer setup guide
> - A PRD, spec, or product brief
> - A technical design doc or architecture doc
> - Implementation prompts or workstream docs
> - Any other spec documents
>
> Please paste at least one document now — I won't start the review without at least some written context alongside the prototype. Paste them directly into the chat, one at a time."

**Gate: do not proceed to Phase 0a until the user has pasted at least 1 document.** If they haven't provided any, ask again:

> "I need at least one document before starting — even a brief README or overview is fine. Once you paste that, I'll begin."

After the user has pasted at least one document, acknowledge it and ask if there are more:

> "Got it — [document name or type received]. Do you have any other documents to add before I start? (You can say 'no' to proceed now.)"

Once the user signals they're done (or has pasted everything), **confirm the inputs before proceeding**:

> "Here's what I have before starting:
>
> **Prototype URL:** `[URL as provided]` — is this the correct, live URL?
>
> **Documents received:**
> 1. [doc 1 name/type]
> 2. [doc 2 name/type]
> ...
>
> Are there any other documents I should have? Your leadership or engineering team may have shared a brief, an architecture doc, a previous PRD, or any spec doc that would give me more context. Paste anything else now, or say 'start' to proceed."

**Do not begin reconnaissance until the user confirms the URL is correct and says they have no more documents to add.** This prevents missing valuable handover files.

---

## Phase 0b — Reconnaissance: look before you ask

Navigate the prototype and capture every screen systematically.

### 0b-i — Navigate and screenshot

Use Playwright MCP:

```
browser_navigate(url)
browser_take_screenshot() → screenshots/00-landing.png
browser_snapshot()        → capture accessibility tree
```

Walk every nav item, tab, modal, and flow. For each distinct screen:
1. Take a screenshot: `screenshots/NN-<screen-slug>.png` (zero-padded counter)
2. Capture the accessibility tree snapshot
3. Click into sub-flows, open modals, expand panels

### 0b-ii — Write observations.md

As you walk, record raw observations — don't interpret yet:

```markdown
# Observations — <prototype-name>

## Screen inventory
| # | Screen slug | What it shows | Entities visible | Actions visible |

## Entities implied by the UI
(Things rendered in the prototype that must have a backing data model)

## Actions implied by the UI
(Buttons, links, forms — grouped by screen)

## Roles implied by the UI
(Different views, access levels, personas visible)

## Gaps and stubs
(Placeholder data, hardcoded values, missing states, happy-path-only flows)
```

### 0b-iii — Draft open questions from reconnaissance

Before interviewing, create the initial `OPEN_QUESTIONS.md` with questions you already have from looking at the prototype. Assign each question a number (`OQ-001`, `OQ-002`, ...) and a `screenshot` reference if it relates to a specific screen, or mark it `screenshot: none` if it's a general/systemic question.

```markdown
# Open Questions — <prototype-name>

## Screen-linked questions
| OQ # | Badge | Question | Why it matters | Status |

> **Badge numbering rule:** The Badge column is the *per-screen* local number (1, 2, 3…),
> NOT the global OQ number. The first question on screen 00 gets badge 1, the second gets
> badge 2, etc. Screen 01 also starts at badge 1. This matches what is drawn on the
> annotated screenshot. The OQ-NNN number is reference metadata only.

## General questions (not tied to a specific screen)

### Domain
| OQ # | Question | Why it matters | Status |

### Business
| OQ # | Question | Why it matters | Status |

### Tech — flagged risks only
| OQ # | Question | Recommendation | Status |
```

**General questions discipline:**
- **Domain first:** questions about what the system operates on — entities, relationships, legal structure, lifecycle rules, onboarding flows
- **Business second:** questions about who uses it, for what purpose, what constraints (regulatory, compliance, access control) govern it, and what business rules are incomplete
- **Tech last — and minimal:** only flag tech decisions where (a) the team might go in a wrong direction, (b) there is a clear "don't build this yourself" recommendation, or (c) a choice has outsized architectural consequences. Do NOT list generic "what framework will you use" questions — the team decides those. Examples of flaggable tech questions: "Is there existing SSO you should reuse rather than building auth?", "Should this be polling or webhooks — here's the trade-off", "This feature typically requires a job queue — are you planning for that?"

This draft is what grill-me will work from and expand in Phase 1.

### 0b-iv — Annotate screenshots

For each screenshot that has at least one open question, produce an annotated version using the annotation script below. Each annotation is a red numbered circle badge placed near the relevant UI element.

**Badge numbering rule — restart from 1 for every screenshot.** The first question on screen 00 gets badge `1`, the second gets badge `2`, etc. Screen 01 also starts at badge `1`. Badge numbers are local to each screenshot — they do NOT follow the global OQ-NNN sequence. The OQ number (e.g. `OQ-005`) is metadata shown as text alongside the badge in the portal; it is never the badge number itself.

**Annotation script** — write and run this Python script:

```python
#!/usr/bin/env python3
"""
annotate.py — Draw numbered red circle badges on a screenshot.
Usage: python annotate.py --input <in.png> --output <out.png> \
       --mark 1,x,y --mark 2,x,y ...
Each --mark is badge_number,x_center,y_center (pixel coordinates).
"""
import argparse
from PIL import Image, ImageDraw, ImageFont

def draw_badge(draw, x, y, number, radius=16):
    draw.ellipse([x-radius, y-radius, x+radius, y+radius], fill="#DC2626", outline="white", width=2)
    text = str(number)
    # Use default font; PIL will fall back gracefully
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 18)
    except Exception:
        font = ImageFont.load_default()
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text((x - tw//2, y - th//2), text, fill="white", font=font)

parser = argparse.ArgumentParser()
parser.add_argument("--input", required=True)
parser.add_argument("--output", required=True)
parser.add_argument("--mark", action="append", required=True,
                    help="badge_num,x,y")
args = parser.parse_args()

img = Image.open(args.input).convert("RGBA")
draw = ImageDraw.Draw(img)
for mark in args.mark:
    num, x, y = mark.split(",")
    draw_badge(draw, int(x), int(y), int(num))

img.save(args.output)
print(f"Saved annotated screenshot: {args.output}")
```

Save this as `screenshots/annotate.py`. Run it for each screen that has linked open questions:

```bash
python screenshots/annotate.py \
  --input screenshots/00-landing.png \
  --output screenshots/00-landing-annotated.png \
  --mark 1,320,180 \
  --mark 2,640,420
```

Derive badge coordinates from the accessibility tree snapshot — element positions tell you where to place the badge near the relevant UI element.

### 0b-v — Embed screenshots as base64 in the HTML portal

**Important:** After generating all annotated PNGs, embed them as base64 data URIs in `index.html`. Do NOT reference screenshots with relative file paths (`screenshots/xx-screen-annotated.png`). Relative paths break when the HTML is deployed to a web server unless the entire screenshots directory is also deployed — which is easily missed.

Instead, run this Python snippet once all screenshots are ready (after Phase 4 has been drafted but before saving the final HTML):

```python
import base64, re, os

html_path = 'path/to/project/index.html'
base_dir  = os.path.dirname(html_path)

with open(html_path, 'r') as f:
    html = f.read()

def replace_with_b64(m):
    rel = m.group(1)
    full = os.path.join(base_dir, rel)
    with open(full, 'rb') as img:
        b64 = base64.b64encode(img.read()).decode('ascii')
    return f'src="data:image/png;base64,{b64}"'

html = re.sub(r'src="(screenshots/[^"]+\.png)"', replace_with_b64, html)

with open(html_path, 'w') as f:
    f.write(html)
print("Screenshots embedded as base64 — HTML is now self-contained.")
```

This makes `index.html` fully self-contained: one file, no external dependencies beyond Google Fonts. Typical size: 1–2 MB for 10 screens (~130 KB per PNG). This is fine for browser loading and vastly simpler than managing a screenshots directory in deployment.

---

## Phase 1 — Interview with grill-me

Invoke the `grill-me` skill. Brief it:

> "I'm reverse-engineering a UX prototype to recover the system definition that vibe coding skipped. I have a draft list of open questions from reconnaissance — use those as a starting point but go much deeper. Grill the user relentlessly through 6 topic areas. Don't move to the next topic until you have real, specific answers — not vague hand-waves. Be adversarial. Push back on shallow answers. Ask 'what happens if X fails?', 'what does an admin see differently?', 'what is the empty state?', 'is this data stubbed or real?' These are exactly the questions vibe coding never answered."

Share the draft `OPEN_QUESTIONS.md` with grill-me as its starting context.

### Topic 1 — The problem (Stage 1)
- Who exactly are the users? Not "teams" — named personas with job titles and daily context.
- What is the specific pain? When in their day does it happen? What do they do today instead?
- What does "solved" look like? How do they know the product worked?
- What constraints exist — regulatory, technical, budget, timeline, org?

### Topic 2 — The solution scope (Stage 2)
- What was considered and rejected before this prototype? Why?
- What is explicitly out of scope for v1? What's the pruning rationale?
- What does success look like in 3 months? In 12 months?
- Who decides what's "done enough to ship"?

### Topic 3 — The lexicon and domain model (Stage 3)
- What do the key terms in the UI actually mean in this domain? (Every ambiguous label, acronym, jargon word)
- What are the 5–10 core entities (nouns)? Push past screens — every screen implies entities; name them all.
- What are the key relationships? Which have cardinality constraints that matter?
- What invariants must always be true? (e.g. "A budget line cannot exceed its parent budget")
- What state does each key entity have? What triggers state transitions?

### Topic 4 — Actions and permissions (Stage 4)
- For each entity: what can be created, read, updated, deleted?
- Who can perform each action? Is there a role model? (admin, user, viewer, owner?)
- What actions are async / webhook-driven vs. synchronous?
- What actions are destructive or irreversible — and what guards them?

### Topic 5 — Features and workflows (Stage 5)
- What are the 3–5 core workflows that deliver value? Walk me through each step-by-step.
- Which workflows are happy-path only in the prototype? What do unhappy paths look like?
- Where does the prototype stub or fake data? What should the real system do there?
- What are the notification/email/alert triggers?

### Topic 6 — System architecture (Stage 6)
- What tech stack is intended or already decided? Frontend, backend, database, auth, hosting?
- Where are the system boundaries? First-party vs. third-party?
- What performance requirements affect design decisions? (latency, scale, offline)
- What integrations are required vs. optional?

Do not let the user give one-sentence answers. Probe. Ask for examples. These are exactly the questions vibe coding never answered, and they must be answered before a real system can be built.

---

## Phase 2 — Reconcile

Before writing output files, do a reconciliation pass:

1. Re-read `observations.md` (what you saw in the prototype)
2. Review interview answers (what the user told you)
3. Note every **contradiction** (prototype shows X, user says Y — ask which is right)
4. Note every **gap** (prototype implies an entity/action that was never discussed)
5. Note every **implicit entity** — things the prototype renders but the user never named
6. Update `OPEN_QUESTIONS.md` with all new questions surfaced during the interview, maintaining OQ-NNN numbering

Resolve contradictions directly before writing. Don't silently absorb them.

---

## Phase 2b — Confirm output format before writing

Before writing any files, ask the user:

> "I'm ready to produce the documentation. The HTML portal (`index.html`) will always be generated with all sections.
>
> Do you also want standalone Markdown files?
> - **LEXICON.md** — domain terms and definitions
> - **PRD.md** — full 14-section product requirements
> - **ARCHITECTURE.md** — system design, ERD, data flows
> - **SERVICES.md** — action catalogue per entity
> - **ROADMAP.md** — launch phases and dependency graph
> - **SECURITY.md** — auth, authorization, threat model
> - **OPEN_QUESTIONS.md** — all gaps with badge references
>
> Reply **Yes** to generate all 7 Markdown files, **No** to generate only `index.html`, or list specific files you want (e.g. 'PRD only')."

Proceed only after the user answers. Note their preference and generate files accordingly. The `index.html` is always generated regardless of the answer.

---

## Phase 3 — Write the output files

### LEXICON.md — Domain terms (write this first, before entities)

The lexicon defines what words mean in this specific product. It prevents the data model from being invented by screens. Write this before any other file.

```markdown
# Lexicon — [Product Name]

> Terms are defined here first. Every entity in ARCHITECTURE.md and every action
> in SERVICES.md uses exactly the vocabulary defined below.

## Core terms

| Term | Definition | Synonyms / aliases | Related terms |
|------|------------|-------------------|---------------|
| ... | What it means in this product, not generally | Other words used for this | Other terms it relates to |

## Acronyms and abbreviations

| Acronym | Expansion | Context |

## Ambiguous terms
(Terms that appear in the UI but whose meaning was unclear from the prototype alone — 
resolved via the interview.)

| Term | What it means here | What it does NOT mean |

## Term relationships
(How key terms relate to each other — a mini-ontology in plain English before the ERD.)

Example:
- A **Budget** contains one or more **Budget Lines**
- A **Budget Line** maps to exactly one **Cost Center**
- A **Cost Center** belongs to exactly one **Department**
- An **Expense** is always reconciled against a **Budget Line** or flagged as **Unallocated**
```

---

### PRD.md — All 14 sections

The PRD is the comprehensive product reference. Sections with dedicated files (5–10, 14) get a summary + pointer.

```markdown
# [Product Name] — PRD
*Version X.X · [Date]*

## Table of Contents
1. Product Overview
2. Target Users
3. Business Model
4. Tech Stack
5. System Architecture          → See ARCHITECTURE.md
6. Deployment Architecture      → See ARCHITECTURE.md
7. Entity Relationship Diagram  → See ARCHITECTURE.md
8. API Surface                  → See SERVICES.md
9. Data Flow Diagrams           → See ARCHITECTURE.md
10. Security Model              → See SECURITY.md
11. Feature Map
12. Screen Map
13. Non-Functional Requirements
14. Launch Roadmap              → See ROADMAP.md

---

## 1. Product Overview
## 2. Target Users          (table)
## 3. Business Model
## 4. Tech Stack            (ASCII table)
## 5. System Architecture   (high-level diagram only; see ARCHITECTURE.md)
## 6. Deployment Architecture (summary; see ARCHITECTURE.md)
## 7. Entity Relationship Diagram (abbreviated; see ARCHITECTURE.md)
## 8. API Surface           (summary table; see SERVICES.md)
## 9. Data Flow Diagrams    (key flows only; see ARCHITECTURE.md)
## 10. Security Model       (summary; see SECURITY.md)
## 11. Feature Map          (feature × tier matrix)
## 12. Screen Map           (directory-style, all surfaces)
## 13. Non-Functional Requirements (table)
## 14. Launch Roadmap       (phase summary; see ROADMAP.md)
```

---

### ARCHITECTURE.md — Full system design

1. System Overview — full ASCII box diagram (client → backend → database → external services)
2. Client Layer — one section per surface (web, mobile, etc.)
3. Backend Layer — endpoint map (PUBLIC / AUTH / WEBHOOKS), internal request pattern, gates
4. Database Layer — full ERD in ASCII box-drawing, RLS rules, indexing approach
5. Auth Flow — ASCII flow diagram
6. Data Flows — one ASCII flow diagram per key workflow
7. Deployment Architecture — repo structure, CI/CD, domains, env map

---

### SERVICES.md — Action catalogue

One section per core entity (using lexicon terms):

```markdown
## Entity: [LexiconTerm]

### Actions
| Action | Method | Path | Auth | Plan | Description |

### Business rules
- Invariants
- State machine (if applicable)
- Guard conditions for destructive actions

### Permissions
| Role | Create | Read | Update | Delete |

---
## Webhook Receivers
| Webhook | Caller | Verification |

## Background Jobs
| Job | Trigger | Description |
```

---

### ROADMAP.md — Launch sequencing

```markdown
## Phase 1 — [Name] (current focus)
| Item | Feature | Status | Blocker |

**Phase gate:** [condition to advance]

## Phase 2 — [Name]
## Phase 3 — Growth (non-committed)
## Out of Scope (v1) — with rationale
## Dependency Graph (ASCII)
```

---

### SECURITY.md — Security model

Authentication, authorization (RLS + role checks), webhook verification, environment secrets, data classification, threat model.

---

### OPEN_QUESTIONS.md — All gaps

```markdown
# Open Questions — [Product Name]
*Generated: [date] · [N] total questions*

---

## Screen-linked questions

Questions tied to specific screens. Each annotated screenshot in /screenshots/ shows
the corresponding badge number.

### Screen: [screen-slug] (screenshots/NN-screen-annotated.png)
| OQ # | Badge | Question | Why it matters | Status |
| OQ-001 | 1 | ... | ... | Open |

### Screen: [screen-slug-2] (screenshots/NN-screen2-annotated.png)
| OQ # | Badge | Question | Why it matters | Status |

---

## General questions (not tied to a specific screen)

Questions about the system, domain, architecture, business model, or scope that
are not anchored to a specific UI screen.

| OQ # | Topic area | Question | Why it matters | Status |
| OQ-020 | Domain model | What is the difference between a Budget and a Forecast? | Defines two potentially separate entities | Open |
```

---

## Phase 4 — Build index.html

A single self-contained `index.html` — a branded web documentation site.

### Canonical navigation structure (sidebar) — always follow this order exactly

```
Overview
  ⬡ Overview

Prototype Review
  🖼 UX/UI Questions
  ❓ Open Questions

Document Review
  🔍 Document Review       ← review of provided docs (what's good / what needs work)

Solution Design
  📖 Lexicon
  📋 PRD  ▾                ← collapsible; expands to show 14 section links
    1. Product Overview
    2. Target Users
    3. Business Model
    4. Tech Stack
    5. System Architecture
    6. Deployment Architecture
    7. Entity Relationship Diagram
    8. API Surface
    9. Data Flow Diagrams
    10. Security Model
    11. Feature Map
    12. Screen Map
    13. Non-Functional Requirements
    14. Launch Roadmap
  🏗 Architecture
  ⚙️ Services
  🔒 Security

Plan
  🗺 Roadmap
```

**Rules:**
- This order is canonical. Do not reorder sections across reviews.
- "Document Review" only appears if the user provided at least one document in Phase 0. If no documents were provided, omit it.
- The sidebar group is **Solution Design** (not "System Design" or "Product Design").
- Security is in the **Solution Design** group, not Plan.
- "Plan" is the last sidebar group — it contains Roadmap only.
- Section labels in the sidebar: `Overview` · `Prototype Review` · `Document Review` · `Solution Design` · `Plan`

### PRD sidebar — collapsible 14-section sub-navigation

The **PRD** sidebar item must be an expandable parent with 14 numbered child links. Clicking the PRD parent expands/collapses the list; clicking a child jumps directly to that section within the PRD content area.

Implementation pattern:

```html
<!-- Sidebar PRD item -->
<li class="nav-item has-children" id="nav-prd">
  <button class="nav-link nav-parent" onclick="togglePrdNav()">
    <span class="nav-icon">📋</span>
    <span class="nav-label">PRD</span>
    <span class="nav-chevron" id="prd-chevron">▾</span>
  </button>
  <ul class="nav-children" id="prd-children">
    <li><a class="nav-child-link" href="#prd-1" onclick="showSection('prd')">1. Product Overview</a></li>
    <li><a class="nav-child-link" href="#prd-2" onclick="showSection('prd')">2. Target Users</a></li>
    <li><a class="nav-child-link" href="#prd-3" onclick="showSection('prd')">3. Business Model</a></li>
    <li><a class="nav-child-link" href="#prd-4" onclick="showSection('prd')">4. Tech Stack</a></li>
    <li><a class="nav-child-link" href="#prd-5" onclick="showSection('prd')">5. System Architecture</a></li>
    <li><a class="nav-child-link" href="#prd-6" onclick="showSection('prd')">6. Deployment Architecture</a></li>
    <li><a class="nav-child-link" href="#prd-7" onclick="showSection('prd')">7. Entity Relationship Diagram</a></li>
    <li><a class="nav-child-link" href="#prd-8" onclick="showSection('prd')">8. API Surface</a></li>
    <li><a class="nav-child-link" href="#prd-9" onclick="showSection('prd')">9. Data Flow Diagrams</a></li>
    <li><a class="nav-child-link" href="#prd-10" onclick="showSection('prd')">10. Security Model</a></li>
    <li><a class="nav-child-link" href="#prd-11" onclick="showSection('prd')">11. Feature Map</a></li>
    <li><a class="nav-child-link" href="#prd-12" onclick="showSection('prd')">12. Screen Map</a></li>
    <li><a class="nav-child-link" href="#prd-13" onclick="showSection('prd')">13. Non-Functional Requirements</a></li>
    <li><a class="nav-child-link" href="#prd-14" onclick="showSection('prd')">14. Launch Roadmap</a></li>
  </ul>
</li>
```

```js
function togglePrdNav() {
  const children = document.getElementById('prd-children')
  const chevron  = document.getElementById('prd-chevron')
  const open = children.classList.toggle('open')
  chevron.textContent = open ? '▴' : '▾'
}
```

```css
.nav-children        { display: none; padding-left: 1.5rem; }
.nav-children.open   { display: block; }
.nav-child-link      { display: block; padding: 0.25rem 0.5rem; font-size: 0.8rem;
                        color: var(--sidebar-text-muted); text-decoration: none;
                        border-radius: 4px; }
.nav-child-link:hover { background: rgba(255,255,255,0.08); color: #fff; }
.nav-chevron         { margin-left: auto; font-size: 0.7rem; opacity: 0.6; }
```

- The PRD sub-nav is **collapsed by default**; clicking PRD expands it.
- When a child link is clicked, the PRD content section scrolls to the anchor (`#prd-N`).
- Each PRD section in the content area must have a matching `id`: `id="prd-1"`, `id="prd-2"`, … `id="prd-14"`.
- When the user navigates away from PRD to another section, the PRD sub-nav stays in whatever open/closed state it was — don't auto-collapse.

### PRD section in the HTML portal — always render all 14 sections inline

The PRD section of `index.html` must render **all 14 PRD sections** as actual content inside the portal — not just a link to `PRD.md`. Structure the PRD content area as a vertically stacked document with each section heading visually separated:

```
Section 1. Product Overview          ← full prose content
Section 2. Target Users              ← rendered as a table
Section 3. Business Model            ← full prose content
Section 4. Tech Stack                ← ASCII table
Section 5. System Architecture       ← summary with pointer to Architecture section
Section 6. Deployment Architecture   ← summary with pointer to Architecture section
Section 7. Entity Relationship Diagram ← abbreviated ASCII ERD with pointer
Section 8. API Surface               ← summary table with pointer to Services section
Section 9. Data Flow Diagrams        ← key flows with pointer to Architecture section
Section 10. Security Model           ← summary with pointer to Security section
Section 11. Feature Map              ← feature × tier matrix table
Section 12. Screen Map               ← directory-style list of all screens
Section 13. Non-Functional Requirements ← table
Section 14. Launch Roadmap           ← phase summary with pointer to Roadmap section
```

Cross-reference sections (5, 6, 7, 8, 9, 10, 14) show a summary **plus a sidebar-navigation link** to the full section (`<a onclick="showSection('architecture')">See full Architecture →</a>`). The PRD must not be a stub — every section must have real content.

### UX/UI Questions section — tab-bar viewer

The "UX/UI Questions" section (sidebar label `🖼 UX/UI Questions`) renders all annotated screenshots in a tab-bar layout. **Do not use Prev/Next buttons.**

```
┌─────────────────────────────────────────────────────────────────────┐
│  📷 Captured YYYY-MM-DD  🔴 Numbered badges = open questions         │
│                                                                     │
│  [00·Overview] [01·Claims] [02·CPT Config] [03·…] …  ← pill tabs   │
│                                                                     │
│  ┌────────────────────────────┬──────────────────────────────────┐  │
│  │                            │  SCREEN-LINKED QUESTIONS         │  │
│  │  [annotated screenshot]    │                                  │  │
│  │                            │  ① OQ-001                        │  │
│  │  Full image, badges        │  Bold question text here         │  │
│  │  restart 1, 2, 3…          │  Muted context / description     │  │
│  │  per screen                │                                  │  │
│  │                            │  ② OQ-002                        │  │
│  │                            │  Bold question text here         │  │
│  │                            │  Muted context / description     │  │
│  ├────────────────────────────┤                                  │  │
│  │ 00 · Overview — Landing    │  4 badges                        │  │
│  └────────────────────────────┴──────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────┘
```

**Layout rules:**
- **Pill tab bar** at the top — one tab per screen, format `NN · Screen Name`, active tab highlighted in brand accent colour
- **Left panel** — annotated screenshot fills the panel; footer bar shows `NN · Screen Name` on the left and badge count (`N badges`) on the right
- **Right panel** — header `SCREEN-LINKED QUESTIONS` in small caps; each question item shows:
  - Red circle badge with the **local per-screen number** (1, 2, 3 — NOT the global OQ number)
  - `OQ-NNN` in small muted text above the question
  - Bold question text
  - Muted description/context on the line below (if the question text contains `→`, split on it: text before `→` is the bold question, text after is the muted context)
- **No questions** → right panel says "No open questions for this screen."
- **Keyboard arrows** cycle through tabs
- **Responsive** — stacks vertically below 900px

**CSS:**
```css
.sv-meta { display: flex; align-items: center; gap: 20px; margin-bottom: 20px;
           font-size: 13px; color: var(--muted); flex-wrap: wrap; }
.sv-meta-dot { width: 10px; height: 10px; background: #DC2626; border-radius: 50%;
               display: inline-block; }
.sv-tabs { display: flex; gap: 6px; flex-wrap: wrap; margin-bottom: 16px; }
.sv-tab { padding: 6px 14px; border-radius: 20px; font-size: 12px; font-weight: 600;
          cursor: pointer; border: 1.5px solid var(--border); background: #fff;
          color: var(--muted); transition: all 0.15s ease; white-space: nowrap; }
.sv-tab:hover { border-color: var(--yellow); color: var(--yellow-dark); }
.sv-tab.active { background: var(--yellow); border-color: var(--yellow); color: #fff; }
.sv-body { display: flex; border: 1px solid var(--border); border-radius: 10px;
           overflow: hidden; background: #fff; }
.sv-img-panel { flex: 1; display: flex; flex-direction: column;
                background: var(--bg3); min-width: 0; }
.sv-img-inner { flex: 1; padding: 16px; display: flex; align-items: center;
                justify-content: center; }
.sv-img-inner img { max-width: 100%; max-height: 600px; border-radius: 4px;
                    box-shadow: 0 2px 12px rgba(0,0,0,0.1); }
.sv-img-footer { display: flex; justify-content: space-between; align-items: center;
                 padding: 10px 16px; border-top: 1px solid var(--border);
                 background: #fff; font-size: 12px; }
.sv-img-caption { font-weight: 600; color: var(--ink); }
.sv-badge-count { background: var(--bg3); color: var(--muted); padding: 3px 10px;
                  border-radius: 12px; font-size: 11px; font-weight: 600; }
.sv-q-panel { width: 340px; flex-shrink: 0; border-left: 1px solid var(--border);
              display: flex; flex-direction: column; }
.sv-q-header { padding: 14px 16px 10px; font-size: 10px; font-weight: 700;
               letter-spacing: .1em; text-transform: uppercase; color: var(--muted);
               border-bottom: 1px solid var(--border); }
.sv-q-list { flex: 1; overflow-y: auto; padding: 12px 16px; max-height: 640px; }
.sv-q-empty { color: var(--muted); font-size: 13px; padding: 8px 0; }
.sv-q-item { display: flex; gap: 12px; margin-bottom: 20px; }
.sv-q-badge { width: 28px; height: 28px; border-radius: 50%; background: #DC2626;
              color: #fff; font-size: 13px; font-weight: 700; display: flex;
              align-items: center; justify-content: center; flex-shrink: 0;
              margin-top: 2px; }
.sv-q-content { flex: 1; min-width: 0; }
.sv-q-oqnum { font-size: 11px; font-weight: 700; color: var(--muted); margin-bottom: 3px; }
.sv-q-text { font-size: 13px; font-weight: 600; color: var(--ink); line-height: 1.45;
             margin-bottom: 4px; }
.sv-q-desc { font-size: 12px; color: var(--muted); line-height: 1.4; }
@media (max-width: 900px) {
  .sv-body { flex-direction: column; }
  .sv-q-panel { width: 100%; border-left: none; border-top: 1px solid var(--border); }
}
```

**HTML:**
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

**JS — slides data shape and rendering:**
```js
// Each slide: img (base64), title, questions array
// questions: { num: 'OQ-004', status: 'open'|'answered', text: 'Question → context' }
const slides = [
  { img: 'data:image/png;base64,…', title: 'Overview',
    questions: [
      { num: 'OQ-001', status: 'open', text: 'What does X mean? → Affects the data model.' },
      { num: 'OQ-002', status: 'open', text: 'Who sets the threshold? → Determines admin vs config.' },
    ]
  },
  // …
];
let cur = 0;

function buildTabs() {
  const el = document.getElementById('sv-tabs');
  el.innerHTML = slides.map((s,i) =>
    `<button class="sv-tab${i===cur?' active':''}" onclick="goToSlide(${i})">
      ${String(i).padStart(2,'0')} · ${s.title}
    </button>`
  ).join('');
}

function goToSlide(n) {
  cur = n;
  const s = slides[cur];
  document.getElementById('sv-img').src = s.img;
  document.getElementById('sv-caption').textContent =
    String(cur).padStart(2,'0') + ' · ' + s.title;
  const badgeCount = s.questions.filter(q => q.status === 'open').length;
  document.getElementById('sv-badge-count').textContent =
    badgeCount + ' badge' + (badgeCount !== 1 ? 's' : '');
  const qEl = document.getElementById('sv-q-list');
  if (s.questions.length === 0) {
    qEl.innerHTML = '<p class="sv-q-empty">No open questions for this screen.</p>';
  } else {
    qEl.innerHTML = s.questions.map((q, idx) => {
      const localBadge = idx + 1;          // ← always 1, 2, 3 per screen
      const parts = q.text.split('→');
      const main = parts[0].trim();
      const desc = parts.length > 1 ? parts.slice(1).join('→').trim() : '';
      return `<div class="sv-q-item">
        <div class="sv-q-badge">${localBadge}</div>
        <div class="sv-q-content">
          <div class="sv-q-oqnum">${q.num}</div>
          <div class="sv-q-text">${main}</div>
          ${desc ? `<div class="sv-q-desc">${desc}</div>` : ''}
        </div>
      </div>`;
    }).join('');
  }
  document.querySelectorAll('.sv-tab').forEach((t,i) =>
    t.classList.toggle('active', i === cur));
}

buildTabs();
goToSlide(0);
document.addEventListener('keydown', e => {
  if (e.key === 'ArrowRight') goToSlide((cur+1) % slides.length);
  if (e.key === 'ArrowLeft')  goToSlide((cur-1+slides.length) % slides.length);
});
```

**Critical:** badge in the red circle = `idx + 1` (local per-screen counter, always 1, 2, 3…). The `OQ-NNN` string is shown as small metadata text above the question, never as the badge number.

### General open questions section

After the screenshot slides, a separate "Open Questions" section lists all OQs not tied to any screen — in a clean table with topic-area grouping and status chips (Open / Answered / Deferred).

### Visual style

- **Branding**: Apply the product's brand from the interview. If the user supplies brand tokens, use them. Default kit: `--ink: #0F172A`, `--brand-blue: #2563EB`, `--brand-blue-light: #EFF6FF`, dark slate sidebar, white content area.
- **Typography**: Plus Jakarta Sans (headings), Inter (body). Load via Google Fonts CDN.
- **Sidebar**: Fixed left, ~260px wide, dark background, white text, collapsible parent sections, active-item highlight, scroll-spy.
- **ASCII diagrams**: `<pre class="diagram">` — monospace, light gray background, rounded corners, horizontal scroll if wider than content area. Never truncate.
- **Tables**: Full-width, zebra-striped, `<thead>` in brand-blue.
- **Self-contained**: All screenshots embedded as base64 data URIs (see Phase 0b-v). No relative file path references to images. Fonts via Google Fonts CDN link only. One HTML file deploys cleanly anywhere.
- **Mobile**: Sidebar collapses to hamburger at <768px.
- **Anchor scroll offset**: Add `h2[id], h3[id] { scroll-margin-top: 76px; }` so anchor-linked headings (e.g. PRD sub-sections) land below the fixed 56px topbar with breathing room.
- **Section scroll reset**: The `show(id, el)` function must call `window.scrollTo(0, 0)` when switching sections so the top-level nav always lands at the top of the new section.

### Prototype URL — always visible and clickable

The prototype URL must appear in two places:
1. **Overview hero chips row** — as a clickable chip: `<a class="hero-chip" href="https://..." target="_blank">🔗 the-url.example.com</a>`
2. **UX/UI Questions page-meta row** — as a real link in the `sv-meta` bar: `Source: <a href="https://..." target="_blank">the-url.example.com ↗</a>`

Never display the URL as plain text only.

### Document Review — source file links and viewer

Every review card header must show:
- A monospace file-name tag: `<span class="doc-tag">filename.md</span>`
- If the document was **saved to `provided-docs/`**: a **"View source ↗"** button that opens a lightweight modal using `fetch()` to load and display the raw `.md` content.
- If the document was **provided inline only** (pasted text, no file): an `"Provided inline"` grey badge instead.

Modal implementation (add once to the page, reuse for all docs):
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
  fetch(path)
    .then(r => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.text() })
    .then(t => { document.getElementById('md-modal-content').textContent = t })
    .catch(e => { document.getElementById('md-modal-content').textContent = '⚠ ' + e.message })
}
function closeMdModal() {
  document.getElementById('md-modal').classList.remove('open')
  document.body.style.overflow = ''
}
```

**Instruction**: always save every provided document to `provided-docs/<filename>.md` during Phase 0a so the "View source" button works for all reviewed documents.

---

## Phase 5 — Update CLAUDE.md

Check if a `CLAUDE.md` exists in the project root. If yes, append. If no, create.

```markdown
## Product Design Docs

System documentation for prototypes reviewed with `design-system-architecture`:

| Product | Docs | PRD | Architecture | Services | Roadmap | Security | Open Questions |
|---------|------|-----|--------------|----------|---------|----------|----------------|
| [Name](product-design/<slug>/index.html) | [PRD](product-design/<slug>/PRD.md) | [Arch](product-design/<slug>/ARCHITECTURE.md) | [Svc](product-design/<slug>/SERVICES.md) | [Road](product-design/<slug>/ROADMAP.md) | [Sec](product-design/<slug>/SECURITY.md) | [OQ](product-design/<slug>/OPEN_QUESTIONS.md) |
```

If the "Product Design Docs" section already exists, add a row to the table rather than duplicating the section.

---

## Output quality rules

- **Lexicon first.** Every entity name and term in every other file must use the vocabulary defined in LEXICON.md. If a term was used in the prototype but never defined, it goes in LEXICON.md as `[UNDEFINED — confirm]`.
- **No hallucinated entities.** If the user didn't confirm an entity, mark it `[INFERRED — confirm]` in LEXICON.md and ARCHITECTURE.md.
- **No happy-path-only specs.** Every workflow must include at least one unhappy path, empty state, and error state. If the prototype didn't show them, write `[UNDEFINED — needs spec]` and add to OPEN_QUESTIONS.md.
- **ASCII diagrams required.** Data model, system diagram, data flows — all ASCII box-drawing. Never prose-only.
- **Tables for structured data.** APIs, permissions, personas, NFRs — tables. Never nested bullets for structured data.
- **All files must be produced.** LEXICON + PRD + ARCHITECTURE + SERVICES + ROADMAP + SECURITY + OPEN_QUESTIONS + screenshots/ + index.html.
- **Screenshot annotations must match OPEN_QUESTIONS.** Badge number N on a screenshot always refers to OQ-NNN in the open questions table.
- **index.html renders everything.** Never truncate sections in the HTML. Always use the canonical sidebar order: Overview → Prototype Review → Document Review → Solution Design → Plan. PRD sidebar item is collapsible with 14 child links.

---

## What good output looks like

An engineer who has never seen the prototype can:
1. Read LEXICON.md and know what every word means before touching the code.
2. Open `index.html`, navigate the sidebar, and understand the entire system in one browser session — prototype screenshots first, document critique second, then the full system design.
3. Design the database schema from ARCHITECTURE.md's ERD without guessing.
4. Write the API surface from SERVICES.md without reverse-engineering screens.
5. Know exactly what to build first from ROADMAP.md.
6. Click through the Screenshots section and understand every open question in context.

If the engineer would still need to look at the prototype to fill gaps, the output is incomplete — go back and resolve the gaps.
