# Design Principles — Building Ad-Hoc Themes

If the user wants a theme that isn't in the library (e.g. "blueprint", "monochrome zen", "newspaper but pink", "Wes Anderson palette"), build it from scratch following these rules. Don't refuse — adapt.

---

## 1. Commit to one aesthetic direction

Before writing any CSS, decide:
- **Tone**: brutalist / refined / playful / luxury / industrial / organic / techy / retro
- **One dominant color** (used for accents, ~10% of pixels)
- **Two background tones** at most (e.g. cream + warm white)
- **One mood word** — write it in a comment at the top of the CSS

Example brief: *"Blueprint theme — engineering vibe, technical, restrained, navy + cream + thin lines, font feels like architectural drawings."*

---

## 2. Typography matters more than color

Never default to Inter, Arial, Roboto, or system fonts. **Pick a distinctive display font + a refined body font.** Some pairings that work well:

| Vibe | Display | Body / Mono |
|---|---|---|
| Editorial | Fraunces, Cormorant Garamond, Playfair Display | DM Sans, Inter, JetBrains Mono |
| Brutalist | Archivo Black, Bricolage Grotesque, Antonio | JetBrains Mono, IBM Plex Mono |
| Refined | Instrument Serif, Cormorant, Libre Caslon | DM Sans, Lora |
| Tech | Space Grotesk, Bricolage, Geist | JetBrains Mono, Geist Mono |
| Hand-drawn | Caveat, Kalam, Shadows Into Light | Caveat (everywhere) |
| Retro | VT323, Press Start 2P, Major Mono Display, Archivo Black | IBM Plex Mono |
| Luxury | Playfair Display Italic, Cormorant SC | Cormorant Garamond Italic |

Always load via Google Fonts:
```html
<link href="https://fonts.googleapis.com/css2?family=YourFont:wght@400;700&display=swap" rel="stylesheet">
```

---

## 3. Backgrounds need atmosphere

Solid flat colors look generic. Add **one** of these to every theme:
- Subtle gradient (135deg, two close tones)
- Blurred colored shape (radial-gradient, filter: blur(40px), opacity 0.3–0.6)
- Grid pattern (linear-gradient repeating, masked at center)
- Paper texture (radial-gradient dots, opacity 0.03–0.05)
- Noise / film grain (SVG noise + opacity)

Don't overdo it. Pick **one** atmospheric layer per theme.

---

## 4. The 10/30/60 color rule

- **60%** background tone (the dominant surface color)
- **30%** secondary tone (mid-contrast — for cards, dividers, secondary text)
- **10%** accent (the *one* attention-grabbing color — used sparingly for emphasis, links, key words)

Avoid evenly-distributed palettes. They look corporate and boring.

---

## 5. Layout: break the grid

A 12-column centered layout reads "PowerPoint export". Try:
- Asymmetric two-column (1.4fr / 1fr instead of 1fr / 1fr)
- Sidebar number + body content
- Offset visual element (large number behind text)
- Generous negative space + one focal point

If a slide feels safe and balanced, push one element to the edge.

---

## 6. Motion: high-impact moments only

Don't sprinkle micro-animations everywhere. Pick **one** of these per slide:
- **Staggered entrance**: title, then body, then cards, each with `animation-delay`
- **Floating blob**: slow ambient motion in the background
- **Pulse/beat**: a single accent element (icon, dot) breathing
- **Number count-up**: a stat ticking up from 0 (JS — only if the user wants it)

Gate entrance animations on `.slide.active.theme-class` so they re-fire on each visit.

---

## 7. Detail makes the difference

Generic AI-styled slides skip these. Don't:
- **Display: grid** instead of flex for anything multi-cell
- **clamp()** for font sizes so they scale with viewport
- **letter-spacing** on uppercase mono labels (0.2em–0.3em)
- **font-style: italic** on at least one element per theme (especially serifs)
- **CSS variables** for theme colors
- **Real punctuation**: em-dashes (—), curly quotes (" "), proper ellipsis (…)
- **Microcopy**: kickers, meta-tags, footers — these tiny text elements make a theme feel "designed"

---

## 8. AI slop to actively avoid

- ❌ Purple-to-pink gradients on white backgrounds (the AI default)
- ❌ Generic system font stacks
- ❌ Solid black on solid white with no accent
- ❌ Inter for everything
- ❌ Rounded buttons with thin gray borders
- ❌ Center-aligned bullet lists
- ❌ Identical layout across every slide
- ❌ Emoji as the only visual element

---

## 9. Checklist before shipping an ad-hoc theme

- [ ] Distinctive font(s) loaded from Google Fonts
- [ ] Background has texture/atmosphere (not solid flat)
- [ ] One clear accent color
- [ ] CSS variables defined for colors and fonts
- [ ] At least one micro-detail (kicker text, ornament, divider line)
- [ ] Works at 1024×768 and 1920×1080 (use clamp + max-width)
- [ ] Animation re-fires when slide is re-activated

---

## Example: building "Blueprint" from scratch

```css
/* BLUEPRINT — engineering, restrained, technical drawings */
:root {
  --bg: #f4f1e8;
  --fg: #1a3a5c;
  --accent: #c44536;
  --line: #1a3a5c;
}

.s-blueprint {
  background: var(--bg);
  color: var(--fg);
  padding: 80px;
  font-family: 'IBM Plex Mono', monospace;
}
.s-blueprint::before {
  content: '';
  position: absolute; inset: 0;
  background-image:
    linear-gradient(rgba(26,58,92,0.08) 1px, transparent 1px),
    linear-gradient(90deg, rgba(26,58,92,0.08) 1px, transparent 1px);
  background-size: 24px 24px;
}
.s-blueprint .inner {
  position: relative; z-index: 2;
  width: 100%; max-width: 1100px;
  border: 2px solid var(--line);
  padding: 48px;
  background: rgba(244,241,232,0.85);
}
.s-blueprint .corner {
  position: absolute;
  width: 24px; height: 24px;
  border: 2px solid var(--accent);
}
.s-blueprint .c-tl { top: -12px; left: -12px; border-right: 0; border-bottom: 0; }
.s-blueprint .c-tr { top: -12px; right: -12px; border-left: 0; border-bottom: 0; }
.s-blueprint .c-bl { bottom: -12px; left: -12px; border-right: 0; border-top: 0; }
.s-blueprint .c-br { bottom: -12px; right: -12px; border-left: 0; border-top: 0; }
.s-blueprint .label {
  font-size: 11px; letter-spacing: 0.3em;
  text-transform: uppercase;
  color: var(--accent);
  margin-bottom: 24px;
}
.s-blueprint h1 {
  font-family: 'Libre Caslon Text', serif;
  font-size: clamp(48px, 6vw, 84px);
  line-height: 1;
  margin-bottom: 24px;
  font-weight: 400;
}
```

The principle: pick a distinct visual metaphor (engineering drawing → grid + corner brackets + monospace + restrained palette) and commit to it everywhere.
