---
name: create-sketch-presentation
description: >
  Generate a hand-drawn sketch-style HTML presentation with slides, font picker, and theme switcher.
  Use when the user wants slides with a whiteboard, sketchbook, or doodle aesthetic — even for prompts
  like "make me a presentation about X", "create slides for Y", "hand-drawn deck", "sketch-style slides",
  or when they upload a sketch-style slide screenshot and ask to replicate it. Output is a single HTML file
  with slide navigation (Prev/Next, numbered dots, keyboard arrows), 7 hand-drawn font choices, and 8 live
  color themes (Notebook, Night Board, Sakura, Forest, Sunset, Slate, Midnight, Sepia). Always use this
  skill for hand-drawn presentations — it encodes the exact CSS variables, theme maps, animations, and
  layout conventions needed.
---

# Hand-Drawn Presentation Skill

Produces a single self-contained HTML file: a 16:9 slide deck with hand-drawn sketch aesthetics, interactive font + theme pickers, and slide navigation.

## Output spec

- **File**: one `.html` file, no external dependencies except Google Fonts CDN
- **Aspect ratio**: 16:9 slide stage (80% viewport width, `aspect-ratio: 16/9`)
- **Navigation**: Prev / Next buttons + numbered dot buttons + keyboard arrow keys
- **Font picker**: 7 hand-drawn Google Fonts (live-swap across all slides)
- **Theme picker**: 8 themes (live CSS variable swap — paper, ink, accents, cards, background all change)

---

## Step 1 — Gather content

Ask the user (or infer from context):
1. What is the presentation topic / title?
2. How many slides? What goes on each one? (title, key points, diagrams)
3. Any preferred font or theme to start with? (defaults: Caveat font, Notebook theme)

If the user uploads a slide screenshot, extract the title, formula/subtitle, and card content from it.

---

## Step 2 — Build the HTML

Use the full template below. Key rules:

### CSS variables (`:root`)
All theming is driven by these variables — never hardcode colors:

```css
:root {
  --font: 'Caveat', cursive;
  /* theming */
  --bg, --paper, --ribbon, --ink, --ink2, --ink-muted, --dash-col, --step-bg
  --accent1 (primary), --accent2 (blue), --accent3 (yellow),
  --accent4 (green), --accent5 (pink), --accent6 (purple)
  --card-blue, --card-orange, --card-yellow, --card-green, --card-pink, --card-purple
  --line-color, --shadow, --nav-border, --nav-color, --nav-active-bg, --nav-active-color
}
```

### Slide structure
Every slide follows this skeleton:
```html
<div class="slide [active]" id="slide-N">
  <span class="cd tl">✦</span><span class="cd tr">✦</span>
  <span class="cd bl">✦</span><span class="cd br">✦</span>

  <!-- Title banner (ribbon shape via clip-path) -->
  <div class="banner">
    <span class="burst">≺</span>
    <div class="banner-ribbon"><h1>SLIDE TITLE</h1></div>
    <span class="burst">≻</span>
  </div>

  <!-- Optional formula/subtitle line -->
  <div class="formula">subtitle or formula text</div>
  <div class="underline-bar"></div>

  <!-- Content: cards row, two-col steps, or center layout -->

  <!-- Optional dashed connector -->
  <div class="connector">
    <div class="dash"></div><span>note text</span><div class="dash"></div>
  </div>

  <!-- Bottom note -->
  <div class="bottom-note"><em>key takeaway</em></div>
</div>
```

### Card layout (3-column default)
```html
<div class="cards">
  <div class="card blue">
    <div class="card-title u-blue">LABEL</div>
    <div class="card-icon">🧠</div>
    <div class="card-desc">description text</div>
  </div>
  <!-- orange, yellow, green, pink, purple variants -->
</div>
```
Card color classes: `blue/orange/yellow/green/pink/purple` + matching `u-{color}` underline on title.

### Two-column step layout (for process slides)
```html
<div class="two-col">
  <div class="col">
    <div class="step-row">
      <div class="step-num">①</div>
      <div class="step-body">
        <div class="step-title">STEP NAME</div>
        <div class="step-sub">description</div>
      </div>
    </div>
  </div>
  <div class="divider-label">
    <div class="v-dash"></div>
    <span>repeat until done</span>
    <div class="v-dash"></div>
  </div>
  <div class="col"><!-- right steps --></div>
</div>
```

### Slide transitions
```css
.slide.enter-right { animation: slideInRight 0.38s cubic-bezier(.4,0,.2,1) both; }
.slide.enter-left  { animation: slideInLeft  0.38s cubic-bezier(.4,0,.2,1) both; }
.slide.exit-left   { animation: slideOutLeft  0.38s cubic-bezier(.4,0,.2,1) both; }
.slide.exit-right  { animation: slideOutRight 0.38s cubic-bezier(.4,0,.2,1) both; }
```
Direction: going forward → exit-left + enter-right. Going back → exit-right + enter-left.

---

## Step 3 — Font picker

7 fonts loaded from Google Fonts CDN:
`Caveat` · `Kalam` · `Patrick Hand` · `Gochi Hand` · `Indie Flower` · `Architects Daughter` · `Permanent Marker`

Clicking a font button sets `--font` CSS variable and applies `fontFamily` inline to all `.slide`, `.nav-btn`, `.dot`, `.slide-counter` elements.

Default: **Caveat** (active on load).

---

## Step 4 — Theme picker (8 themes)

Each theme is a JS object of CSS variable key→value pairs. Clicking applies all via `root.style.setProperty`.

| Name | Paper | Ink | Accent1 | Feel |
|---|---|---|---|---|
| Notebook | `#faf6f0` | `#1e1e1e` | `#e8833a` | Warm cream, default |
| Night Board | `#1e2a3a` | `#e8f4fd` | `#38bdf8` | Dark navy, cyan neon |
| Sakura | `#fff0f5` | `#3d1a28` | `#e8527a` | Soft pink blossom |
| Forest | `#f0f7ec` | `#1a2e14` | `#5a9a40` | Earthy greens |
| Sunset | `#fff8f0` | `#2a1408` | `#e85820` | Warm orange/red |
| Slate | `#f2f4f7` | `#1a2030` | `#3a78c8` | Cool blue-gray |
| Midnight | `#0f0f1a` | `#c8d8f8` | `#6060f8` | Deep black, electric |
| Sepia | `#f5ecd7` | `#2c1e08` | `#a86820` | Aged parchment |

Full variable maps for all 8 themes: see `references/themes.md`.

---

## Step 5 — Navigation JS

```js
const TOTAL = N; // number of slides
let current = 1, animating = false;

function goTo(next) {
  if (animating || next === current || next < 1 || next > TOTAL) return;
  animating = true;
  const dir = next > current ? 'left' : 'right';
  const oldSlide = document.getElementById('slide-' + current);
  const newSlide = document.getElementById('slide-' + next);
  oldSlide.classList.add('exit-' + dir);
  newSlide.style.display = 'flex';
  newSlide.classList.add('enter-' + (dir === 'left' ? 'right' : 'left'));
  oldSlide.addEventListener('animationend', () => {
    oldSlide.style.display = 'none';
    oldSlide.classList.remove('active', 'exit-left', 'exit-right');
    newSlide.classList.remove('enter-left', 'enter-right');
    newSlide.classList.add('active');
    current = next; updateNav(); animating = false;
  }, { once: true });
}
```

Keyboard: `ArrowRight`/`ArrowDown` → next, `ArrowLeft`/`ArrowUp` → prev.

---

## Sizing conventions

All font sizes use `clamp()` for responsive scaling:
- Banner h1: `clamp(1.4rem, 3.5vw, 2.8rem)`
- Formula: `clamp(1rem, 2.5vw, 1.9rem)`
- Card title: `clamp(1rem, 2.4vw, 2rem)`
- Card icon: `clamp(2rem, 5vw, 4rem)`
- Card desc: `clamp(0.75rem, 1.5vw, 1.2rem)`
- Step num: `clamp(1.2rem, 2.8vw, 2.2rem)`

Slide padding: `5% 6%`. Card gap: `2.5%`. Cards flex: `1` each.

---

## Reference files

- `references/themes.md` — Full CSS variable maps for all 8 themes (copy-paste ready JS objects)
- `references/example-slide.html` — Complete working 3-slide example to use as structural reference

Read `references/themes.md` when building the JS theme map.
Read `references/example-slide.html` when you need a complete working reference to verify structure.


## Password protection (ask before delivering)
Before handing over the finished HTML, ask the user: **"Does this file need a password?"** If yes, get the password (shared out-of-band) and protect the file as the final step with the **`protect-html`** skill — it AES-encrypts the page so it stays a single self-contained file that reveals nothing without the password. See `~/.claude/skills/protect-html/SKILL.md`.
