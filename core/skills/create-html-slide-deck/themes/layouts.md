# Layout Patterns

For each slide, pick a layout that matches the content. Don't reuse the same one across the deck — vary across hero, two-column, grid, full-image, quote, stats.

When interviewing the user per-slide, offer 2–3 layouts that fit the content type. Below is the catalog with HTML structure (theme-agnostic — wrap in the chosen theme's class).

Each layout includes a `<style>` block with mobile breakpoints — copy these into the deck's `<style>` tag or inline on the element.

---

## 1. Centered Hero
Best for: title slides, section dividers, big statement quotes, opening/closing slides.

```html
<div class="inner" style="text-align:center; max-width: 900px; padding: 24px;">
  <div class="tag">Optional kicker</div>
  <h1>The big idea<br/><span class="accent">in two lines.</span></h1>
  <p>One sentence of context underneath the headline, max 18 words.</p>
</div>
```

No responsive override needed — centered hero is inherently flexible. Ensure `h1` uses `clamp()` font sizes.

---

## 2. Two-Column (Text + Visual)
Best for: explaining a concept with a supporting graphic, before/after, hero pages.

```html
<div class="inner two-col">
  <div>
    <div class="meta">Section · 02</div>
    <h1>Headline goes here</h1>
    <p>Paragraph of explanation, 1–3 sentences.</p>
  </div>
  <div class="visual">
    <!-- CSS-art visual, image, or chart -->
  </div>
</div>
```

```css
.two-col {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 80px;
  align-items: center;
  padding: 40px;
}
@media (max-width: 768px) {
  .two-col {
    grid-template-columns: 1fr;
    gap: 32px;
    padding: 24px;
    overflow-y: auto;
  }
  .two-col .visual { max-height: 200px; overflow: hidden; }
}
```

---

## 3. Three-Card Grid
Best for: 3 features, 3 steps, 3 pillars, 3 reasons.

```html
<div class="inner" style="text-align:center; max-width: 1100px; padding: 24px;">
  <h1>Three things to know</h1>
  <p>Optional subtitle</p>
  <div class="cards three-card">
    <div class="card"><div class="icon">01</div><h3>Title</h3><p>Description.</p></div>
    <div class="card"><div class="icon">02</div><h3>Title</h3><p>Description.</p></div>
    <div class="card"><div class="icon">03</div><h3>Title</h3><p>Description.</p></div>
  </div>
</div>
```

```css
.three-card {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
  margin-top: 32px;
}
@media (max-width: 768px) {
  .three-card { grid-template-columns: 1fr; gap: 12px; }
}
@media (min-width: 481px) and (max-width: 768px) {
  .three-card { grid-template-columns: repeat(2, 1fr); }
}
```

For 4 items, use `repeat(2, 1fr)` (2×2 grid). For 6 items, `repeat(3, 1fr)` with 2 rows. Avoid more than 6 items per slide.

---

## 4. Stats Row
Best for: showcasing 2–4 numbers, results, milestones, KPIs.

```html
<div class="inner" style="text-align:center; padding: 24px;">
  <div class="meta">By the numbers</div>
  <h1>What we accomplished</h1>
  <div class="stats stats-row">
    <div class="stat"><span class="num">427</span><span class="lbl">Customers</span></div>
    <div class="stat"><span class="num">$12k</span><span class="lbl">MRR</span></div>
    <div class="stat"><span class="num">98%</span><span class="lbl">Retention</span></div>
  </div>
</div>
```

```css
.stats-row {
  display: flex;
  gap: 48px;
  justify-content: center;
  margin-top: 48px;
  flex-wrap: wrap;
}
@media (max-width: 480px) {
  .stats-row { gap: 24px; margin-top: 24px; }
  .stats-row .num { font-size: clamp(36px, 10vw, 72px); }
}
```

---

## 5. Quote / Pull-Quote
Best for: testimonials, philosophical statements, transitions between sections.

```html
<div class="inner" style="text-align:center; max-width: 900px; padding: 32px;">
  <div class="ornament">❦</div>
  <div class="quote" style="font-size: clamp(20px, 4vw, 48px); line-height: 1.3; font-style: italic;">
    "The most important thing in communication is hearing what isn't said."
  </div>
  <div class="signature" style="margin-top: 32px; font-size: 14px; letter-spacing: 0.2em;">
    — Peter Drucker
  </div>
</div>
```

No extra responsive override needed — `clamp()` on font-size handles scaling naturally.

---

## 6. Full-Image Hero
Best for: emotional impact, photographs, big visual moments. Image fills the slide, text overlays.

```html
<div class="bg-image" style="position:absolute; inset:0; background-image:url('hero.jpg'); background-size:cover; background-position:center;"></div>
<div class="overlay" style="position:absolute; inset:0; background: linear-gradient(180deg, transparent 40%, rgba(0,0,0,0.8) 100%);"></div>
<div class="inner full-image-inner" style="position:relative; z-index:2; align-self: flex-end; color: white;">
  <div class="tag">Chapter 03</div>
  <h1>Where it all began</h1>
</div>
```

```css
.full-image-inner {
  padding: 80px;
}
@media (max-width: 480px) {
  .full-image-inner { padding: 24px 20px; }
}
```

If no real image, build a CSS-only "abstract hero" using gradients + blurred shapes (see Pastel and Organic themes for examples).

---

## 7. Sidebar + Main (Editorial)
Best for: numbered lessons, lecture series, content with chapter markers.

```html
<div class="inner sidebar-main">
  <div class="sidebar">
    <div class="num">04</div>
    <div class="of">of seven</div>
  </div>
  <div class="body">
    <div class="kicker">Section title</div>
    <h1>The main headline</h1>
    <p>Body copy here.</p>
  </div>
</div>
```

```css
.sidebar-main {
  display: grid;
  grid-template-columns: 200px 1fr;
  gap: 80px;
  align-items: start;
  padding: 40px;
}
@media (max-width: 768px) {
  .sidebar-main {
    grid-template-columns: 1fr;
    gap: 16px;
    padding: 24px;
  }
  .sidebar-main .sidebar { display: flex; gap: 8px; align-items: baseline; }
  .sidebar-main .sidebar .num { font-size: clamp(32px, 8vw, 64px); }
}
```

---

## 8. Process / Timeline
Best for: 3–5 step sequences, journeys, before/middle/after.

```html
<div class="inner" style="padding: 24px;">
  <h1 style="text-align:center;">How it works</h1>
  <div class="steps process-steps">
    <div class="step"><div class="num">1</div><h3>Discover</h3><p>Short copy.</p></div>
    <div class="step"><div class="num">2</div><h3>Design</h3><p>Short copy.</p></div>
    <div class="step"><div class="num">3</div><h3>Build</h3><p>Short copy.</p></div>
    <div class="step"><div class="num">4</div><h3>Ship</h3><p>Short copy.</p></div>
  </div>
</div>
```

```css
.process-steps {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
  margin-top: 48px;
  position: relative;
}
@media (max-width: 768px) {
  .process-steps {
    grid-template-columns: repeat(2, 1fr);
    gap: 16px;
    margin-top: 24px;
  }
}
@media (max-width: 480px) {
  .process-steps {
    grid-template-columns: 1fr;
    gap: 12px;
  }
}
```

Add a horizontal connector with `::before` on the parent (desktop only — hide on mobile with `@media`). Use `transform: translateY()` for staggered animation.

---

## 9. Comparison (Side-by-Side)
Best for: this vs that, before vs after, option A vs option B.

```html
<div class="inner comparison-cols" style="padding: 24px;">
  <div class="col col-bad">
    <div class="label">Before</div>
    <h2>The old way</h2>
    <ul><li>Slow</li><li>Expensive</li><li>Painful</li></ul>
  </div>
  <div class="col col-good">
    <div class="label">After</div>
    <h2>The new way</h2>
    <ul><li>Fast</li><li>Affordable</li><li>Delightful</li></ul>
  </div>
</div>
```

```css
.comparison-cols {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 24px;
}
@media (max-width: 600px) {
  .comparison-cols {
    grid-template-columns: 1fr;
    gap: 16px;
    overflow-y: auto;
  }
}
```

Use color contrast: muted/desaturated for "before", vibrant/themed for "after".

---

## 10. Big Number Hero
Best for: a single dramatic stat, e.g. "$1M revenue" or "10 years".

```html
<div class="inner" style="text-align:center; padding: 24px;">
  <div class="kicker">Result</div>
  <div class="big-num" style="font-size: clamp(80px, 18vw, 280px); line-height: 0.9; font-weight: 900;">
    $150k
  </div>
  <p style="font-size: clamp(16px, 3vw, 24px); margin-top: 16px;">in passive income, over 30 years</p>
</div>
```

`clamp()` on font-size handles all screen sizes — no extra breakpoints needed.

---

## 11. Question Slide
Best for: opening a section, audience engagement, recap quiz.

```html
<div class="inner" style="text-align:center; max-width: 900px; padding: 32px;">
  <div class="kicker">Question 03</div>
  <h1 style="font-style: italic;">
    What would you do<br/>with an extra hour a day?
  </h1>
</div>
```

No responsive override needed — use `clamp()` on `h1`.

---

## 12. Notes / Sticky Notes (great for Handwritten theme)
Best for: brainstorm, casual takeaways, fun summary.

```html
<div class="inner" style="padding: 24px;">
  <h1>Today's takeaways</h1>
  <div class="sticky-grid">
    <div class="note"><div class="pin"></div><h3>Idea 1</h3><p>Short note.</p></div>
    <div class="note"><div class="pin"></div><h3>Idea 2</h3><p>Short note.</p></div>
    <div class="note"><div class="pin"></div><h3>Idea 3</h3><p>Short note.</p></div>
  </div>
</div>
```

```css
.sticky-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 32px;
  margin-top: 24px;
}
@media (max-width: 768px) {
  .sticky-grid { grid-template-columns: 1fr; gap: 16px; }
}
```

---

## Layout selection cheatsheet

| Slide purpose | Default layout |
|---|---|
| Title / opener | Centered Hero |
| Single concept | Two-Column |
| 3 features/steps | Three-Card Grid |
| Numbers/metrics | Stats Row or Big Number Hero |
| Quote | Quote / Pull-Quote |
| Photo emphasis | Full-Image Hero |
| Numbered lesson | Sidebar + Main |
| Process | Process / Timeline |
| A vs B | Comparison |
| Section divider | Question Slide or Quote |
| Recap | Three-Card Grid or Notes |
| Closing | Centered Hero or Big Number |

---

## Mobile-first CSS rules to always apply

Include these in every deck's `<style>` block — they establish the mobile-safe foundation before layout-specific overrides:

```css
/* Slide inner wrapper */
.inner {
  width: 100%;
  max-width: 1200px;
  padding: 40px 60px;
  box-sizing: border-box;
}
@media (max-width: 768px) {
  .inner { padding: 24px 20px; }
}

/* Overflow safety — slides should never scroll on desktop,
   but on mobile some layouts may need to scroll vertically */
.slide { overflow: hidden; }
@media (max-width: 480px) {
  .slide { overflow-y: auto; -webkit-overflow-scrolling: touch; }
}

/* Universal font scaling — use clamp() on all heading sizes */
h1 { font-size: clamp(52px, 8vw, 108px); }
h2 { font-size: clamp(32px, 5vw, 64px); }
h3 { font-size: clamp(20px, 2.5vw, 32px); }
p  { font-size: clamp(15px, 1.8vw, 20px); line-height: 1.6; }

---

## 8. Tier Grid (3-column)
Best for: pricing tiers, ICP levels, skill levels, service packages, risk categories — any "3 options with different effort/cost" content.

```html
<div class="inner">
  <div style="margin-bottom:18px;">
    <div class="kicker">Section · Kicker</div>
    <h2>Three tiers. <em>Three levels of effort.</em></h2>
    <p>One sentence framing the choice.</p>
  </div>
  <div class="tier-grid">
    <div class="tier-card">
      <div class="tier-label">Tier 1 · Best fit</div>
      <h3>High-touch</h3>
      <p>Who this tier is for and what qualifies them. 2–3 sentences.</p>
      <div class="tier-approach">Approach: what you do differently for this tier. Specific tactics.</div>
      <div class="tier-vol">&#128308; Volume / frequency indicator</div>
    </div>
    <div class="tier-card">
      <div class="tier-label">Tier 2 · Good fit</div>
      <h3>Semi-automated</h3>
      <p>Description.</p>
      <div class="tier-approach">Approach: tactics.</div>
      <div class="tier-vol">&#128992; Volume indicator</div>
    </div>
    <div class="tier-card">
      <div class="tier-label">Tier 3 · Possible fit</div>
      <h3>Automated</h3>
      <p>Description.</p>
      <div class="tier-approach">Approach: tactics.</div>
      <div class="tier-vol">&#128994; Volume indicator</div>
    </div>
  </div>
  <div class="stat">Bottom stat or note across the full width.</div>
</div>
```

```css
.tier-grid { display: grid; grid-template-columns: repeat(3,1fr); gap: 16px; border-top: 2px solid var(--fg); padding-top: 16px; }
.tier-card { display: flex; flex-direction: column; gap: 9px; border-right: 1px solid rgba(26,20,16,0.1); padding-right: 16px; }
.tier-card:last-child { border-right: none; padding-right: 0; }
.tier-label { font-family: 'IBM Plex Mono', monospace; font-size: 10px; font-weight: 700; letter-spacing: .12em; text-transform: uppercase; color: var(--accent); }
.tier-card h3 { font-size: clamp(16px, 2vw, 20px); font-weight: 700; color: var(--fg); letter-spacing: -0.02em; }
.tier-card p { font-size: 14px; color: var(--muted); line-height: 1.55; }
.tier-approach { font-size: 13px; color: var(--fg); font-weight: 500; background: rgba(176,125,16,0.07); border-left: 2px solid var(--accent); padding: 8px 10px; line-height: 1.5; }
.tier-vol { font-family: 'IBM Plex Mono', monospace; font-size: 11px; color: var(--muted); }
@media (max-width: 768px) {
  .tier-grid { grid-template-columns: 1fr; }
  .tier-card { border-right: none; padding-right: 0; border-bottom: 1px solid rgba(26,20,16,0.1); padding-bottom: 12px; }
}
```

---

## 9. Sequence Chain
Best for: multi-step processes, email sequences, onboarding flows, SDLC stages, any "step N happens on day X" timeline content.

```html
<div class="inner">
  <div style="margin-bottom:16px;">
    <div class="kicker">Section · Process</div>
    <h2>Five steps. <em>Give before you ask.</em></h2>
    <p>One sentence framing the sequence.</p>
  </div>
  <div class="seq-chain">
    <div class="seq-step">
      <div class="seq-day">Day 1</div>
      <div class="seq-name">Step Name</div>
      <div class="seq-body"><b>Key rule or constraint.</b> What happens in this step and why it matters. What NOT to do. <span class="seq-cta">CTA or output: "what you send / what you produce."</span></div>
    </div>
    <!-- repeat for each step -->
  </div>
</div>
```

```css
.seq-chain { display: flex; flex-direction: column; border-top: 2px solid var(--fg); }
.seq-step { display: grid; grid-template-columns: 48px 140px 1fr; gap: 16px; padding: 12px 0; border-bottom: 1px solid rgba(26,20,16,0.1); align-items: start; }
.seq-day { font-family: 'IBM Plex Mono', monospace; font-size: 10px; font-weight: 700; color: var(--muted); letter-spacing: .1em; text-transform: uppercase; padding-top: 2px; }
.seq-name { font-size: 15px; font-weight: 700; color: var(--fg); }
.seq-body { font-size: 14px; color: var(--muted); line-height: 1.5; }
.seq-body b { color: var(--fg); font-weight: 600; }
.seq-cta { display: block; font-family: 'IBM Plex Mono', monospace; font-size: 11px; color: var(--accent); margin-top: 4px; }
@media (max-width: 768px) {
  .seq-step { grid-template-columns: 40px 1fr; gap: 10px; }
  .seq-name { display: none; } /* step name hidden; day label + body sufficient on mobile */
}
```

---

## 10. Sprint Grid (4-column week plan)
Best for: project roadmaps, go-to-market timelines, quarterly plans, learning curricula, 30-day action plans.

```html
<div class="inner">
  <div style="margin-bottom:18px;">
    <div class="tag">&#9670; The 30-Day Plan</div>
    <h2>Four weeks to <em>a system that works.</em></h2>
    <p>One sentence framing the sprint.</p>
  </div>
  <div class="sprint-grid">
    <div class="sprint-week">
      <div class="sw-label">Week 1</div>
      <h3>Phase Name</h3>
      <div class="task">First action item for this week</div>
      <div class="task">Second action item</div>
      <div class="task">Third action item</div>
      <div class="sprint-metric">Metric: what success looks like this week</div>
    </div>
    <!-- repeat for weeks 2–4 -->
  </div>
</div>
```

```css
.sprint-grid { display: grid; grid-template-columns: repeat(4,1fr); gap: 16px; border-top: 2px solid var(--fg); padding-top: 16px; }
.sprint-week { display: flex; flex-direction: column; gap: 8px; border-right: 1px solid rgba(26,20,16,0.1); padding-right: 16px; }
.sprint-week:last-child { border-right: none; padding-right: 0; }
.sw-label { font-family: 'IBM Plex Mono', monospace; font-size: 10px; font-weight: 700; letter-spacing: .15em; text-transform: uppercase; color: var(--accent); }
.sprint-week h3 { font-size: clamp(15px, 2vw, 19px); font-weight: 700; color: var(--fg); letter-spacing: -0.02em; }
.task { font-size: 13.5px; color: var(--muted); line-height: 1.45; display: flex; gap: 7px; align-items: flex-start; }
.task::before { content: "→"; color: var(--accent); font-weight: 700; flex-shrink: 0; }
.sprint-metric { margin-top: 6px; font-family: 'IBM Plex Mono', monospace; font-size: 11px; color: var(--fg); background: rgba(176,125,16,0.08); padding: 7px 10px; border-radius: 3px; line-height: 1.4; }
@media (max-width: 768px) {
  .sprint-grid { grid-template-columns: 1fr; }
  .sprint-week { border-right: none; padding-right: 0; border-bottom: 1px solid rgba(26,20,16,0.1); padding-bottom: 12px; }
}
```

---

## 11. Four-Column Card Grid
Best for: team introductions, product pillars, feature comparisons, buying committee maps, responsibility matrices — any "4 distinct entities with a role, description, and key message."

```html
<div class="inner">
  <div style="margin-bottom:18px;">
    <div class="kicker">Section · Kicker</div>
    <h2>One account. <em>Four conversations.</em></h2>
    <p>One sentence framing why these four matter.</p>
  </div>
  <div class="four-col-grid">
    <div class="fcol-card">
      <div class="fcol-role">Role / Category</div>
      <h3>Card Title</h3>
      <p>Description — who this is, what they care about, 2–3 sentences.</p>
      <div class="fcol-msg">"The key message or question that resonates with this person."</div>
    </div>
    <!-- repeat ×4 -->
  </div>
  <div class="stat">Bottom note or insight spanning the full row.</div>
</div>
```

```css
.four-col-grid { display: grid; grid-template-columns: repeat(4,1fr); gap: 14px; border-top: 2px solid var(--fg); padding-top: 16px; }
.fcol-card { display: flex; flex-direction: column; gap: 8px; border-right: 1px solid rgba(26,20,16,0.1); padding-right: 14px; }
.fcol-card:last-child { border-right: none; padding-right: 0; }
.fcol-role { font-family: 'IBM Plex Mono', monospace; font-size: 10px; font-weight: 700; letter-spacing: .12em; text-transform: uppercase; color: var(--accent); }
.fcol-card h3 { font-size: clamp(15px, 1.8vw, 19px); font-weight: 700; color: var(--fg); letter-spacing: -0.02em; }
.fcol-card p { font-size: 13.5px; color: var(--muted); line-height: 1.55; }
.fcol-msg { font-size: 13px; font-style: italic; color: var(--fg); border-left: 2px solid rgba(176,125,16,0.4); padding-left: 10px; line-height: 1.5; }
@media (max-width: 768px) {
  .four-col-grid { grid-template-columns: 1fr 1fr; }
  .fcol-card { border-right: none; padding-right: 0; border-bottom: 1px solid rgba(26,20,16,0.1); padding-bottom: 10px; }
}
```
```
