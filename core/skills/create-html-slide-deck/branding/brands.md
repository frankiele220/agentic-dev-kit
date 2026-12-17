# Brand Configurations

The skill ships with ONE neutral kit ("Default") and an empty slot ("Your brand"). When a brand
is picked, apply its palette, fonts, and logo placement automatically. The chosen theme stays —
but its accent colors and atmospheric tones shift to match the brand. **And the logo file you pick
depends on whether the deck's background is light or dark.**

---

## Workflow integration

This question belongs in **Step 1 — Capture the deck-level brief** in SKILL.md, right after Topic
and Audience:

> **Branding** — which brand is this for? Options: **Default** (neutral kit), **Your brand**
> (give me a name, colors and a logo file), or **None** (use theme defaults).

If a brand is picked:
- Apply the brand's color palette to the chosen theme (override `--accent`, `--bg-secondary`, etc.).
- Place the logo (or text wordmark) on the title slide and a smaller version in the corner of subsequent slides.
- **Pick the correct logo variant for the theme's background** — see "Logo variant picker" below.
- Use the brand's recommended themes as defaults if the user said "you choose the theme".

---

## Logo files

The Default kit has **no logo image**: use a text wordmark (the brand name in the theme's display
font) in the same position. Your own brand adds two files under `branding/logos/`:

| Brand | Use on LIGHT backgrounds | Use on DARK backgrounds |
|---|---|---|
| Default | text wordmark, dark ink | text wordmark, white |
| Your brand | `branding/logos/logo-<slug>-on-light.png` | `branding/logos/logo-<slug>-on-dark.png` |

Do not rely on CSS filters to flip a logo at runtime; ship both variants.

---

## Logo variant picker

When building a deck, you already know the chosen theme. Map theme → bg darkness → logo variant:

| Theme | Background | Logo variant to use |
|---|---|---|
| Editorial | cream `#f5f1e8` | `on-light` |
| Tech / Dark | near-black `#050505` | `on-dark` |
| Playful | yellow `#ffde59` | `on-light` |
| Minimal / Swiss | off-white `#fafafa` | `on-light` |
| Luxury / Noir | black `#0d0d0d` | `on-dark` |
| Retro / 80s | dark gradient (`#1a0033`→`#ff006e`) | `on-dark` |
| Organic / Nature | warm tan `#e8e4d8` | `on-light` |
| Newspaper / Vintage | cream `#f4ecd8` | `on-light` |
| Pastel / Soft | pink-blue gradient (light) | `on-light` |
| Handwritten | notebook cream `#fffdf5` | `on-light` |

**Rule of thumb**: if the theme's `--bg` is darker than `#444`, use `on-dark`. Otherwise `on-light`.
For brand-tinted themes use the brand's own `--brand-bg-light` / `--brand-bg-dark` to decide.

---

## Kit 1: Default (neutral)

**Color palette:**
```css
--brand-primary: #0F172A;   /* deep slate — wordmark, headings */
--brand-secondary: #1E293B; /* lifted slate for secondary surfaces */
--brand-accent: #2563EB;    /* blue accent */
--brand-muted: #64748B;     /* muted body text */
--brand-bg-light: #F8FAFC;  /* near-white */
--brand-bg-dark: #0B1220;   /* near-black slate for dark mode */
```

**Gradient signature:** `linear-gradient(135deg, #2563EB 0%, #0F172A 100%)`.

**Recommended themes:**
1. **Minimal / Swiss** — clean, high-contrast
2. **Business / Swiss (theme 11)** — business decks and pitches
3. **Tech / Dark** — modern, data-forward

**Fonts:** keep theme defaults, or **Inter** for body and **DM Sans** for display.

**Wordmark usage:**
- **Title slide:** brand name top-left, ~28px, 40–60px margin
- **Content slides:** small wordmark in the bottom-right corner, 0.6–0.75 opacity

---

## Kit 2: Your brand (empty slot)

Collect three things from the user, then fill in the block below and (optionally) save it in this file for next time:

| Field | Value |
|---|---|
| Name | _(brand name)_ |
| Slug | _(kebab-case; used in class and file names)_ |
| Colors | _(primary, accent, light bg, dark bg as hex)_ |
| Logo paths | _(light-bg and dark-bg files under `branding/logos/`)_ |
| Recommended themes | _(optional)_ |

```css
/* paste your palette here */
--brand-primary: #______;
--brand-accent: #______;
--brand-bg-light: #______;
--brand-bg-dark: #______;
```

---

## Standard CSS for brand-logo placement

Add this to every brand-using deck:

```css
/* Brand logo positioning */
.brand-logo {
  position: absolute;
  z-index: 50;
  pointer-events: none;
  user-select: none;
}

/* Title slide: prominent */
.slide.is-title .brand-logo {
  top: 48px;
  left: 60px;
  width: 280px;
  height: auto;
}

/* Content slides: subtle corner mark */
.slide:not(.is-title) .brand-logo {
  bottom: 32px;
  right: 32px;
  width: 140px;
  height: auto;
  opacity: 0.7;
}

/* Reduce opacity further on photographic/full-image slides for legibility */
.slide.is-full-image .brand-logo { opacity: 0.55; }
```

---

## Mark the title slide

The title (first) slide gets the prominent logo. Mark it with `is-title`:

```html
<div class="slide s-tech is-title active" data-idx="1">
  <img src="branding/logos/logo-<slug>-on-dark.png" class="brand-logo" alt="Your brand" />
  <div class="inner">
    <h1>Slide deck title here</h1>
  </div>
</div>
```

Subsequent slides just get the same logo `<img>` without the `is-title` class — it auto-positions to the corner.

---

## Applying a brand palette to a theme

Override the theme's accent variables at the top of the CSS, scoped to a `.brand-<slug>` class on the `<body>`:

```css
body.brand-default {
  --accent: #2563EB;
  --accent-secondary: #0F172A;
  --brand-primary: #0F172A;
}

/* Then in each theme, reference these instead of hard-coded colors */
body.brand-default .s-tech .tag { color: var(--accent); border-color: rgba(37, 99, 235, 0.3); background: rgba(37, 99, 235, 0.05); }
body.brand-default .s-tech h1 .accent { background: linear-gradient(180deg, var(--accent-secondary) 0%, var(--accent) 100%); }
```

**Don't override every color** — keep the theme's background and base typography intact. Only swap
the accent color and any "vibrant" color usage. This way the theme still feels like the theme,
just brand-tinted.

---

## Brand selection cheatsheet

| If the user says... | Apply brand |
|---|---|
| "default" / "neutral" / nothing specified | Default (ask once) |
| a brand name with a kit in this file | that kit |
| a brand name with no kit | offer to add it under "Your brand" |

---

## Portability — embed logos as base64

When packaging the final deck, **base64-embed the chosen logo into the HTML** so the deliverable
stays a single file. The skill's logo files live inside the skill folder and won't resolve from a
deck dropped on another machine.

```python
import base64
logo_path = "branding/logos/logo-<slug>-on-light.png"  # or -on-dark.png
with open(logo_path, "rb") as f:
    b64 = base64.b64encode(f.read()).decode()
data_url = f"data:image/png;base64,{b64}"
```

For a multi-slide deck, define the data URL once in CSS and reuse it:

```css
.brand-logo {
  background-image: url("data:image/png;base64,...");
  background-size: contain;
  background-repeat: no-repeat;
}
```
Then use `<div class="brand-logo"></div>` per slide.
