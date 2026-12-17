---
name: create-html-slide-deck
description: Build polished HTML slide decks (single .html file, navigable with arrow keys) far better-looking than PowerPoint or Google Slides — with distinctive themes, real CSS animations, custom typography, flexible layouts, and brand-aware styling (a neutral default kit plus your own brand). Use this skill whenever the user wants slides, a presentation, a deck, a lecture, training, an educational lesson, a pitch, or any sequence of HTML-rendered slides — including brand-aware styling. Trigger on "make slides", "build a deck", "presentation", "training slides", "lesson slides", "HTML slides", "company deck", "brand presentation", or any request to teach/explain a topic across multiple screens. Trigger even on phrasing like "turn this into slides" or "I need a deck for X". The skill drives a slide-by-slide interview (title, content, animations, image, layout) so each slide gets intentional design, and auto-applies brand palette + logo placement when a brand is selected.
---

# Create HTML Slide Deck

Build a single-file HTML slide deck that looks production-grade — with distinctive typography, real CSS animations, themed backgrounds, and per-slide layout choices. Output is one `.html` file that opens in any browser, navigable with **← →** arrow keys, **spacebar**, **number keys**, and a bottom-nav pill.

This skill exists so the user never gets generic "white background + bullet points" output. Every deck commits to an aesthetic direction and every slide is interviewed before it's built.

---

## Workflow

Follow these steps in order. **Do not skip the interview.** The whole point of this skill is intentional per-slide design.

### Step 1 — Capture the deck-level brief

Ask the user, in a single concise `ask_user_input_v0` call where possible, or short prose questions if the answer is open-ended:

1. **Topic** — what is the deck about?
2. **Audience** — who's reading it? (students, customers, team, investors, kids, general public)
3. **Branding** — which brand? Options: **Default** (neutral kit), **your own brand** (name, colors, logo; see `branding/brands.md`), or **None**. If a brand is picked, read `branding/brands.md` and apply the brand palette + logo automatically. The brand also constrains theme recommendations.
4. **Theme** — pick one from the library below. Read `themes/README.md` for the full descriptions if the user isn't sure. If a brand was picked in step 3, lean toward that brand's recommended themes.
5. **Number of slides** — rough count, e.g. 5, 8, 12.
6. **Tone overrides** — anything theme-specific the user wants tweaked (different accent color, swap a font, etc.). Optional.

If the user says "you choose the theme" — pick one that matches the topic + audience (and brand if specified) and tell them which one and why in one sentence.

### Step 2 — Sketch the slide outline

Before interviewing each slide, propose a quick outline: just slide numbers + one-line titles. Example:

```
1. Title — "Photosynthesis: How plants eat sunlight"
2. The 3 ingredients (sun, water, CO₂)
3. The chemical equation
4. Where it happens (chloroplast diagram)
5. Why it matters (oxygen, food chain)
6. Recap + question
```

Get the user's thumbs-up on the outline before going slide-by-slide. They might add/remove/reorder.

### Step 3 — Interview each slide

For **every** slide in the outline, ask these five questions. Use `ask_user_input_v0` for the layout question (multiple choice fits well there). The others can be a short numbered list in chat:

1. **Title** — exact text for the slide title/headline.
2. **Content** — what should the slide say? Bullet ideas, a paragraph, a quote, stats, a question — whatever fits. the user can write loose notes; you'll polish the copy.
3. **Animations** — should this slide have entrance animations (staggered reveal of elements when slide activates)? Yes / No / Subtle only. Default to **Yes** for tech/playful/pastel themes, **Subtle** for editorial/luxury/minimal, **No** if the user explicitly wants static.
4. **Image** — does the user want to insert an image? Options: **No** (text-only), **AI-generated placeholder visual** (CSS gradient/shape art, no real image needed), **User-provided image** (the user will upload or has uploaded a file — use the path), **Icon/emoji only** (lightweight visual accent).
5. **Layout** — propose 2–3 layout options that fit the slide's content and theme, then let the user pick. See `themes/layouts.md` for the full catalog. Always recommend one as your default.

   If the user says **"list the layouts"** or **"what layouts are available?"** at any point, show this full list immediately:

   | # | Layout | Best for |
   |---|--------|----------|
   | 01 | **Centered Hero** | Title slides, section dividers, big statement quotes |
   | 02 | **Two-Column** | Concept + diagram, before/after, hero + visual |
   | 03 | **Three-Card Grid** | 3 features, steps, pillars, or reasons |
   | 04 | **Numbered Pillar** | Step-by-step frameworks, numbered breakdowns |
   | 05 | **Full-Bleed Quote** | Key insight, testimonial, bold one-liner |
   | 06 | **Stats Row** | Key metrics, proof points, scorecard numbers |
   | 07 | **Comparison Table** | Side-by-side, traditional vs. AI-native, pros/cons |
   | 08 | **Tier Grid** | Pricing tiers, ICP levels, service packages |
   | 09 | **Sequence Chain** | Email sequences, SDLC stages, step-by-step processes |
   | 10 | **Sprint Grid** | 30-day plans, quarterly roadmaps, timelines |
   | 11 | **Four-Column Card Grid** | Team intro, buying committee, pillars, comparisons |

   the user can say the number (e.g. "use 08") or the name (e.g. "tier grid") and you'll apply it. If the user doesn't specify a layout, propose your top 2 recommendations and note which you'd default to.

Keep this loop fast. Don't over-explain. Once the user answers, move to the next slide.

### Step 4 — Build the deck

After all slide interviews are complete, build the single HTML file. Reference `themes/themes.md` for the full CSS/HTML for each theme — copy and adapt the relevant theme's styles into one consolidated stylesheet. Reference `themes/layouts.md` for layout HTML patterns.

**Critical build rules:**

- **One HTML file, no external dependencies** other than Google Fonts (linked from fonts.googleapis.com) — the user should be able to email it or drop it on any web server.
- **Viewport meta tag** — always include `<meta name="viewport" content="width=device-width, initial-scale=1">` in `<head>`. Without this, mobile browsers zoom out and the deck is unreadable.
- **Use the theme's actual fonts** — load them via Google Fonts `<link>` tags in `<head>`. Never default to Inter/Arial/Roboto.
- **CSS variables for theme colors** — define `--bg`, `--fg`, `--accent`, `--muted` at the theme level so future tweaks are one-line changes.
- **Each slide is `<div class="slide [theme-class] [layout-class]" data-idx="N">`** inside `<div class="deck">`.
- **First slide gets `class="slide active"`** so it shows on load.
- **Navigation script** — include the full nav script from `themes/nav-script.html`. It covers arrow keys, spacebar, number keys, the bottom pill, **and touch swipe** (swipe left = next, swipe right = prev). Copy all of it — including the nav pill CSS and both the keyboard and touch event listeners.
- **Animations** — if a slide has animations enabled, gate the keyframes on `.slide.active.theme-class` so they re-fire each time the slide is activated. Stagger with `animation-delay`.
- **Images** — if the user provided a real image path, copy the file to the output directory alongside the HTML and reference it relatively (`<img src="hero.jpg" />`). If the user wanted a placeholder visual, build it with CSS (gradient, shapes, typography-as-art) — don't fake a real photo.
- **Responsive layouts** — every deck must work on mobile. Include the "Mobile-first CSS rules to always apply" block from `themes/layouts.md`. For each layout used, include its responsive `@media` CSS. Multi-column layouts (two-column, card grid, sidebar, process, comparison) must collapse to single column at `≤768px`.
- **Font sizes always use `clamp()`** — never hardcode `px` sizes on headings or body text. Use `clamp(min, preferred-vw, max)` so text scales smoothly from phone to 4K screen.
- **Bottom-nav pill** — always include the numbered nav buttons (1, 2, 3...) plus a label showing the current slide title. On mobile (≤480px) the label hides and buttons shrink — this is handled by the nav CSS in `themes/nav-script.html`.

### Step 5 — Present and offer iteration

Save the final file to `/mnt/user-data/outputs/<topic-slug>-deck.html` and present it with `present_files`. In the chat, briefly note:

- What theme was used
- How many slides
- How to navigate (arrows, space, number keys)
- Offer to tweak: "Want me to adjust any slide — change copy, swap layout, add/remove animations?"

Don't post-amble beyond that. The file is the deliverable.

---

## Themes library

11 themes are available. Full CSS in `themes/themes.md`. Quick guide:

| # | Theme | Vibe | Best for |
|---|-------|------|----------|
| 1 | **Editorial** | Magazine, warm cream, serif | Long-form lessons, thoughtful topics, books, history |
| 2 | **Tech / Dark** | Black bg, neon accent, animated grid | Software, AI, data, startups, modern training |
| 3 | **Playful** | Bright yellow, blobs, brutalist shadows | Kids, indie hackers, fun explainers, finance basics |
| 4 | **Minimal / Swiss** | Off-white, lots of whitespace, serif | Design, philosophy, executives, MBA content |
| 5 | **Luxury / Noir** | Dark with gold accents, italic serifs | Premium brands, fine craft, mastery/discipline topics |
| 6 | **Retro / 80s** | Synthwave gradient, neon glow, grid floor | Music, nostalgia, gaming, pop culture |
| 7 | **Organic / Nature** | Earth tones, soft shapes, serif | Wellness, food, sustainability, biology |
| 8 | **Newspaper / Vintage** | Cream paper, classical serif, columns | Journalism, history, economics, op-eds |
| 9 | **Pastel / Soft** | Pink/blue/lavender gradient, friendly | Wellbeing, self-help, lifestyle, beginners |
| 10 | **Handwritten** | Notebook lined paper, Caveat font | Notes, casual lessons, classroom, kids |
| 11 | **Business / Swiss** ⭐ | Warm parchment, dark gold, Inter | Business decks, pitches, strategy, outbound — **default for the Default brand** |

**Theme 11 is the default for the Default (neutral) brand.** It uses Inter (not decorative fonts), warm parchment `#f4f2ec`, and dark gold `#b07d10` — validated for live presentation readability.

If the user wants something not on this list (e.g. "monochrome blueprint"), build it ad-hoc using the principles in `themes/design-principles.md`. Don't refuse — adapt.

---

## When the user gives you a topic without theme choice

Pick by mapping topic to audience emotion:
- **Educational / academic** → Editorial, Minimal, Newspaper
- **Technical / professional** → Tech, Minimal
- **Casual / family / kids** → Playful, Pastel, Handwritten
- **Premium / serious** → Luxury, Editorial, Minimal
- **Nostalgic / cultural** → Retro, Newspaper, Editorial
- **Wellness / lifestyle** → Organic, Pastel

State your pick in one sentence and let the user override before you proceed.

---

## Non-negotiable build rules (always apply, no exceptions)

1. **noindex meta tag** — every deck: `<meta name="robots" content="noindex, nofollow, nosnippet">`. These are internal docs.
2. **Favicon by brand** — embed as base64 `<link rel="icon">`. The Default kit has no favicon file: use a small inline SVG data URI, or the brand's own square PNG from `branding/logos/`. Read the file and encode with Python: `base64.b64encode(open(path,'rb').read()).decode()`.
3. **Font smoothing** — always: `html, body { -webkit-font-smoothing: antialiased; }`.
4. **Nav from nav-script.html** — copy the full nav CSS + JS from `themes/nav-script.html`. It includes auto-hide opacity, progress bar, fullscreen toggle, swipe, and number keys. Never write nav CSS from scratch.
5. **Font sizes with `clamp()`** — never hardcode `px` on headings. Use the validated ranges in `themes/themes.md` universal base CSS section. Minimum body text: 15px. Minimum row/card text: 15px (was 13px — too small for presentations).
6. **Mobile: never use inline `style="display:grid"` on multi-column layouts** — always add a class (`.tier-grid`, `.four-col-grid`, etc.) so media queries can override. Multi-column layouts must collapse to 1-col at ≤768px.
7. **`overflow-y: auto` on mobile slides** — always include: `@media (max-width: 480px) { .slide.active { overflow-y: auto; } }`.

---

## Don'ts

- Don't use bullet-point lists as your default slide content — almost any other layout (cards, stats grid, single big quote, image+text) reads better.
- Don't generate slides without the per-slide interview unless the user explicitly says "skip the interview, just make me a 6-slide deck on X".
- Don't reuse the same layout for every slide — vary across the deck (hero, two-column, grid, full-image, quote, stats).
- Don't default to white background unless the theme is built around it.
- Don't use inline `style="display:grid; grid-template-columns:..."` on multi-column containers — media queries can't override inline styles. Use a CSS class.
- Don't hardcode font sizes — always `clamp()`. Body text floor is 15px, never lower.

---

## Reference files

- `branding/brands.md` — Brand palettes, logo files, and how to apply brand styling to a theme. **Read this first** if the user picked a brand (Default or your own brand).
- `branding/logos/` — where your brand's logo files go (empty by default), in two variants: `logo-{brand}-on-light.png` (for light backgrounds) and `logo-{brand}-on-dark.png` (for dark backgrounds). **Pick the variant that matches the theme bg** — see brands.md picker table. For final delivery, base64-embed the chosen file into the HTML so the deck stays single-file.
- `themes/themes.md` — Full CSS and HTML structure for each of the 10 themes. Read the section for whichever theme the user picked.
- `themes/layouts.md` — Layout patterns (hero, two-column, grid, quote, stats, full-image, etc.) with HTML structure.
- `themes/nav-script.html` — The standard navigation script and bottom-nav pill HTML — copy this into every deck.
- `themes/design-principles.md` — How to invent ad-hoc themes when the user wants something off-menu.


## Password protection (ask before delivering)
Before handing over the finished HTML, ask the user: **"Does this file need a password?"** If yes, get the password (shared out-of-band) and protect the file as the final step with the **`protect-html`** skill — it AES-encrypts the page so it stays a single self-contained file that reveals nothing without the password. See `~/.claude/skills/protect-html/SKILL.md`.
