# Themes Reference

Each theme below includes:
- Google Fonts to load
- CSS variables (colors, fonts)
- Theme CSS block
- Example slide HTML

Copy the relevant theme's `<link>`, CSS, and adapt the example HTML. **Do not load all 10 themes' fonts** — only the one(s) the user picked.

For multi-theme decks (rare), you can mix — just load all needed fonts and use the right class on each slide.

---

## Universal base CSS

Add this to every deck regardless of theme — it handles the slide container, transitions, and nav. The nav CSS and JS live in `nav-script.html` — copy from there.

**Required `<head>` tags (every deck, no exceptions):**
```html
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow, nosnippet">
<!-- Favicon: embed as base64 (the brand's square PNG, or an inline SVG data URI for the Default kit) -->
<link rel="icon" type="image/png" href="data:image/png;base64,BASE64_HERE">
```

```css
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body {
  height: 100%; overflow: hidden;
  background: var(--bg, #0a0a0a);
  font-family: var(--font-body, 'DM Sans', sans-serif);
  -webkit-font-smoothing: antialiased;
}

.deck { position: relative; width: 100vw; height: 100vh; overflow: hidden; }
.slide {
  position: absolute; inset: 0;
  display: none;
  align-items: center; justify-content: center;
  overflow: hidden;
}
.slide.active { display: flex; }
@media (max-width: 480px) { .slide.active { overflow-y: auto; } }

/* Nav + progress bar: see nav-script.html for full CSS */

@keyframes riseIn { from { opacity: 0; transform: translateY(20px); } to { opacity: 1; transform: translateY(0); } }
```

**Font size rules — always use `clamp()`, never hardcode px on headings:**
| Element | Minimum clamp range |
|---------|-------------------|
| Title h1 | `clamp(52px, 8vw, 108px)` |
| Section h2 | `clamp(32px, 5vw, 64px)` |
| Content h2 | `clamp(28px, 4vw, 54px)` |
| Body / lead | `clamp(17px, 2vw, 22px)` |
| Row / card body | `15px` minimum (17px preferred) |
| Labels / mono | `11–12px` |

These ranges were validated in live presentations. Smaller values cause readability failures on real screens.

---

## 1. Editorial

**Fonts to load:**
```html
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,300;9..144,600;9..144,900&family=JetBrains+Mono:wght@400;700&display=swap" rel="stylesheet">
```

**CSS:**
```css
.s-editorial { background: #f5f1e8; color: #1a1a1a; padding: 60px 80px; }
.s-editorial .inner { width: 100%; max-width: 1200px; display: grid; grid-template-columns: 1fr 1fr; gap: 80px; align-items: center; }
.s-editorial .meta { font-family: 'JetBrains Mono', monospace; font-size: 11px; letter-spacing: 0.3em; text-transform: uppercase; color: #8b6f3e; margin-bottom: 24px; display: flex; align-items: center; gap: 12px; }
.s-editorial .meta::before { content: ''; width: 40px; height: 1px; background: #8b6f3e; }
.s-editorial h1 { font-family: 'Fraunces', serif; font-weight: 300; font-size: clamp(48px, 6vw, 88px); line-height: 0.95; letter-spacing: -0.03em; margin-bottom: 32px; }
.s-editorial h1 em { font-style: italic; font-weight: 600; color: #8b6f3e; }
.s-editorial p { font-family: 'Fraunces', serif; font-size: 19px; line-height: 1.6; color: #4a4a4a; max-width: 480px; margin-bottom: 32px; }
.s-editorial .stats { display: flex; gap: 48px; padding-top: 24px; border-top: 1px solid rgba(0,0,0,0.1); }
.s-editorial .stat .num { font-family: 'Fraunces', serif; font-size: 42px; font-weight: 300; display: block; line-height: 1; }
.s-editorial .stat .lbl { font-family: 'JetBrains Mono', monospace; font-size: 10px; letter-spacing: 0.2em; text-transform: uppercase; color: #8b6f3e; margin-top: 6px; }
.s-editorial .visual { aspect-ratio: 4/5; background: linear-gradient(135deg, #d4a574 0%, #8b6f3e 100%); position: relative; overflow: hidden; border-radius: 4px; }
.s-editorial .visual::before { content: ''; position: absolute; inset: 0; background: radial-gradient(circle at 30% 20%, rgba(255,255,255,0.3) 0%, transparent 50%), radial-gradient(circle at 70% 80%, rgba(0,0,0,0.2) 0%, transparent 50%); }
.s-editorial .visual .num { position: absolute; bottom: 24px; left: 24px; font-family: 'Fraunces', serif; font-size: 160px; font-weight: 200; color: rgba(255,255,255,0.9); line-height: 0.8; }
.s-editorial .visual .cap { position: absolute; top: 24px; right: 24px; font-family: 'JetBrains Mono', monospace; font-size: 10px; letter-spacing: 0.2em; text-transform: uppercase; color: rgba(255,255,255,0.8); text-align: right; }
```

**Example slide HTML:**
```html
<div class="slide s-editorial active" data-idx="1">
  <div class="inner">
    <div>
      <div class="meta">Chapter 01 · The Renaissance</div>
      <h1>The art of <em>slow</em> craftsmanship.</h1>
      <p>In an age of infinite scroll and disposable content, the artisans of Florence remind us that beauty rewards patience.</p>
      <div class="stats">
        <div class="stat"><span class="num">427</span><span class="lbl">Years</span></div>
        <div class="stat"><span class="num">12k</span><span class="lbl">Works</span></div>
      </div>
    </div>
    <div class="visual">
      <div class="cap">Fig. 01<br/>Oil on canvas</div>
      <div class="num">01</div>
    </div>
  </div>
</div>
```

---

## 2. Tech / Dark

**Fonts:**
```html
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@400;700;900&family=JetBrains+Mono:wght@400;700&display=swap" rel="stylesheet">
```

**CSS:**
```css
.s-tech { background: #050505; color: #fff; padding: 80px; overflow: hidden; }
.s-tech::before { content: ''; position: absolute; inset: 0; background-image: linear-gradient(rgba(0,255,140,0.05) 1px, transparent 1px), linear-gradient(90deg, rgba(0,255,140,0.05) 1px, transparent 1px); background-size: 60px 60px; mask-image: radial-gradient(circle at center, black 0%, transparent 70%); }
.s-tech .glow { position: absolute; width: 600px; height: 600px; background: radial-gradient(circle, rgba(0,255,140,0.15) 0%, transparent 60%); top: 50%; left: 50%; transform: translate(-50%, -50%); filter: blur(40px); }
.s-tech .inner { position: relative; z-index: 2; width: 100%; max-width: 1100px; text-align: center; }
.s-tech .tag { display: inline-block; font-family: 'JetBrains Mono', monospace; font-size: 11px; letter-spacing: 0.3em; text-transform: uppercase; color: #00ff8c; padding: 6px 16px; border: 1px solid rgba(0,255,140,0.3); border-radius: 100px; margin-bottom: 32px; background: rgba(0,255,140,0.05); }
.s-tech h1 { font-family: 'Bricolage Grotesque', sans-serif; font-weight: 900; font-size: clamp(56px, 8vw, 120px); line-height: 0.95; letter-spacing: -0.04em; margin-bottom: 32px; background: linear-gradient(180deg, #ffffff 0%, #888 100%); -webkit-background-clip: text; background-clip: text; -webkit-text-fill-color: transparent; }
.s-tech h1 .accent { background: linear-gradient(180deg, #00ff8c 0%, #00b35f 100%); -webkit-background-clip: text; background-clip: text; -webkit-text-fill-color: transparent; }
.s-tech p { font-size: 20px; color: rgba(255,255,255,0.6); max-width: 640px; margin: 0 auto 56px; line-height: 1.5; }
.s-tech .cards { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; max-width: 900px; margin: 0 auto; }
.s-tech .card { background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.08); padding: 24px; border-radius: 12px; text-align: left; backdrop-filter: blur(10px); transition: all 0.3s; }
.s-tech .card:hover { background: rgba(0,255,140,0.05); border-color: rgba(0,255,140,0.3); transform: translateY(-2px); }
.s-tech .card .icon { width: 32px; height: 32px; background: rgba(0,255,140,0.1); border: 1px solid rgba(0,255,140,0.3); border-radius: 8px; display: flex; align-items: center; justify-content: center; margin-bottom: 16px; color: #00ff8c; font-family: 'JetBrains Mono', monospace; font-weight: 700; }
.s-tech .card h3 { font-size: 15px; font-weight: 600; margin-bottom: 6px; }
.s-tech .card p { font-size: 13px; color: rgba(255,255,255,0.5); margin: 0; line-height: 1.5; }

/* Entrance animations — gate on .slide.active.s-tech */
.slide.active.s-tech .tag, .slide.active.s-tech h1, .slide.active.s-tech > .inner > p, .slide.active.s-tech .card { animation: riseIn 0.8s cubic-bezier(.2,.7,.3,1) backwards; }
.slide.active.s-tech .tag { animation-delay: 0.1s; }
.slide.active.s-tech h1 { animation-delay: 0.25s; }
.slide.active.s-tech > .inner > p { animation-delay: 0.45s; }
.slide.active.s-tech .card:nth-child(1) { animation-delay: 0.6s; }
.slide.active.s-tech .card:nth-child(2) { animation-delay: 0.7s; }
.slide.active.s-tech .card:nth-child(3) { animation-delay: 0.8s; }
```

**Example slide HTML:**
```html
<div class="slide s-tech" data-idx="2">
  <div class="glow"></div>
  <div class="inner">
    <div class="tag">◆ Lesson 04 · Neural Networks</div>
    <h1>How machines<br/><span class="accent">actually learn.</span></h1>
    <p>From a single neuron to billion-parameter models — the principle hasn't changed.</p>
    <div class="cards">
      <div class="card"><div class="icon">01</div><h3>Forward Pass</h3><p>Input flows through layers to produce a prediction.</p></div>
      <div class="card"><div class="icon">02</div><h3>Loss Function</h3><p>Compare prediction to truth. The gap guides learning.</p></div>
      <div class="card"><div class="icon">03</div><h3>Backprop</h3><p>Gradients flow backward, nudging weights toward better answers.</p></div>
    </div>
  </div>
</div>
```

---

## 3. Playful

**Fonts:**
```html
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@400;700;900&family=JetBrains+Mono:wght@400;700&display=swap" rel="stylesheet">
```

**CSS:**
```css
.s-playful { background: #ffde59; color: #000; padding: 60px; overflow: hidden; }
.s-playful .blob { position: absolute; border-radius: 50%; filter: blur(60px); opacity: 0.6; }
.s-playful .blob-1 { width: 400px; height: 400px; background: #ff5e7e; top: -100px; right: -100px; animation: float 8s ease-in-out infinite; }
.s-playful .blob-2 { width: 350px; height: 350px; background: #4a9eff; bottom: -120px; left: 100px; animation: float 10s ease-in-out infinite reverse; }
@keyframes float { 0%, 100% { transform: translate(0,0) scale(1); } 50% { transform: translate(30px,-30px) scale(1.1); } }
.s-playful .inner { position: relative; z-index: 2; width: 100%; max-width: 1200px; display: grid; grid-template-columns: 1.4fr 1fr; gap: 60px; align-items: center; }
.s-playful .number { font-family: 'Bricolage Grotesque', sans-serif; font-weight: 900; font-size: 24px; background: black; color: #ffde59; display: inline-block; padding: 4px 14px; margin-bottom: 24px; transform: rotate(-2deg); }
.s-playful h1 { font-family: 'Bricolage Grotesque', sans-serif; font-weight: 900; font-size: clamp(56px, 7vw, 110px); line-height: 0.9; letter-spacing: -0.04em; margin-bottom: 32px; }
.s-playful h1 .underline { position: relative; display: inline-block; }
.s-playful h1 .underline::after { content: ''; position: absolute; bottom: 8px; left: -4px; right: -4px; height: 16px; background: #ff5e7e; z-index: -1; transform: rotate(-1deg); }
.s-playful p { font-size: 22px; line-height: 1.4; font-weight: 500; max-width: 580px; margin-bottom: 32px; }
.s-playful .button { display: inline-flex; align-items: center; gap: 12px; background: black; color: #ffde59; padding: 16px 28px; font-family: 'Bricolage Grotesque', sans-serif; font-weight: 700; font-size: 17px; border: 3px solid black; box-shadow: 6px 6px 0 #000; }
.s-playful .card { background: white; border: 3px solid black; padding: 32px; box-shadow: 10px 10px 0 #000; transform: rotate(2deg); }
.s-playful .card .label { font-family: 'JetBrains Mono', monospace; font-size: 11px; letter-spacing: 0.2em; text-transform: uppercase; margin-bottom: 16px; }
.s-playful .card .big { font-family: 'Bricolage Grotesque', sans-serif; font-weight: 900; font-size: 96px; line-height: 1; }
.s-playful .card .small { font-size: 16px; font-weight: 600; margin-top: 8px; margin-bottom: 24px; }
.s-playful .card ul { list-style: none; border-top: 2px solid black; padding-top: 16px; }
.s-playful .card li { display: flex; justify-content: space-between; padding: 6px 0; font-size: 14px; font-weight: 500; }
.s-playful .card li span:last-child { font-family: 'JetBrains Mono', monospace; font-weight: 700; }
```

**Color variations:** Swap `#ffde59` (yellow bg) with `#ff8c42` (orange) or `#74d3ae` (mint) for variety across slides.

---

## 4. Minimal / Swiss

**Fonts:**
```html
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif&family=JetBrains+Mono:wght@400;700&display=swap" rel="stylesheet">
```

**CSS:**
```css
.s-minimal { background: #fafafa; color: #111; padding: 80px 120px; }
.s-minimal .inner { width: 100%; max-width: 1200px; display: grid; grid-template-columns: 200px 1fr; gap: 80px; align-items: start; padding-top: 40px; }
.s-minimal .sidebar { border-top: 2px solid #111; padding-top: 16px; }
.s-minimal .sidebar .num { font-family: 'Instrument Serif', serif; font-size: 84px; line-height: 0.9; font-weight: 400; }
.s-minimal .sidebar .of { font-family: 'JetBrains Mono', monospace; font-size: 12px; letter-spacing: 0.2em; text-transform: uppercase; color: #999; margin-top: 12px; }
.s-minimal .body { border-top: 2px solid #111; padding-top: 16px; }
.s-minimal .kicker { font-family: 'JetBrains Mono', monospace; font-size: 12px; letter-spacing: 0.3em; text-transform: uppercase; color: #999; margin-bottom: 32px; }
.s-minimal h1 { font-family: 'Instrument Serif', serif; font-weight: 400; font-size: clamp(60px, 7.5vw, 104px); line-height: 1.02; letter-spacing: -0.02em; margin-bottom: 48px; max-width: 900px; }
.s-minimal h1 em { font-style: italic; color: #c44536; }
.s-minimal .grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 48px; padding-top: 32px; border-top: 1px solid rgba(0,0,0,0.1); }
.s-minimal .grid h3 { font-family: 'Instrument Serif', serif; font-weight: 400; font-size: 24px; margin-bottom: 12px; }
.s-minimal .grid p { font-size: 16px; line-height: 1.6; color: #555; }
.s-minimal .footer { position: absolute; bottom: 40px; left: 120px; right: 120px; display: flex; justify-content: space-between; font-family: 'JetBrains Mono', monospace; font-size: 11px; letter-spacing: 0.2em; text-transform: uppercase; color: #999; padding-top: 16px; border-top: 1px solid rgba(0,0,0,0.1); }
```

---

## 5. Luxury / Noir

**Fonts:**
```html
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;0,700;1,400&family=Cormorant+Garamond:ital,wght@0,300;0,600;1,300&display=swap" rel="stylesheet">
```

**CSS:**
```css
.s-luxury { background: #0d0d0d; color: #f0e6d2; padding: 80px; overflow: hidden; }
.s-luxury::before { content: ''; position: absolute; inset: 0; background: radial-gradient(ellipse at top, rgba(180,150,90,0.15) 0%, transparent 50%); }
.s-luxury .gold-line { position: absolute; top: 60px; left: 80px; right: 80px; height: 1px; background: linear-gradient(90deg, transparent, #c9a961, transparent); }
.s-luxury .gold-line-b { position: absolute; bottom: 60px; left: 80px; right: 80px; height: 1px; background: linear-gradient(90deg, transparent, #c9a961, transparent); }
.s-luxury .inner { position: relative; z-index: 2; width: 100%; max-width: 1000px; text-align: center; }
.s-luxury .est { font-family: 'Cormorant Garamond', serif; font-style: italic; font-size: 14px; letter-spacing: 0.5em; text-transform: uppercase; color: #c9a961; margin-bottom: 16px; }
.s-luxury .ornament { color: #c9a961; font-size: 24px; margin: 20px 0 32px; letter-spacing: 1em; }
.s-luxury h1 { font-family: 'Playfair Display', serif; font-weight: 400; font-style: italic; font-size: clamp(64px, 8vw, 130px); line-height: 1; letter-spacing: -0.01em; margin-bottom: 24px; }
.s-luxury h1 .gold { color: #c9a961; }
.s-luxury .sub { font-family: 'Playfair Display', serif; font-size: 22px; font-weight: 400; letter-spacing: 0.05em; color: rgba(240,230,210,0.7); margin-bottom: 48px; }
.s-luxury .quote { font-family: 'Cormorant Garamond', serif; font-style: italic; font-size: 18px; max-width: 600px; margin: 0 auto; color: rgba(240,230,210,0.6); line-height: 1.7; }
.s-luxury .quote::before { content: '"'; color: #c9a961; font-size: 28px; margin-right: 8px; }
.s-luxury .quote::after { content: '"'; color: #c9a961; font-size: 28px; margin-left: 8px; }
.s-luxury .signature { font-family: 'Cormorant Garamond', serif; font-style: italic; margin-top: 24px; color: #c9a961; letter-spacing: 0.2em; font-size: 12px; }
```

---

## 6. Retro / 80s

**Fonts:**
```html
<link href="https://fonts.googleapis.com/css2?family=Archivo+Black&family=IBM+Plex+Mono:wght@400;700&display=swap" rel="stylesheet">
```

**CSS:**
```css
.s-retro { background: linear-gradient(180deg, #1a0033 0%, #330066 50%, #ff006e 100%); color: #fff; padding: 80px; overflow: hidden; }
.s-retro::before { content: ''; position: absolute; bottom: 0; left: 0; right: 0; height: 50%; background-image: linear-gradient(0deg, transparent 0%, rgba(255,0,110,0.3) 100%), linear-gradient(90deg, rgba(0,255,255,0.4) 1px, transparent 1px), linear-gradient(0deg, rgba(0,255,255,0.4) 1px, transparent 1px); background-size: 100% 100%, 40px 40px, 40px 40px; transform: perspective(400px) rotateX(60deg); transform-origin: bottom; }
.s-retro .sun { position: absolute; top: 15%; left: 50%; transform: translateX(-50%); width: 300px; height: 300px; background: radial-gradient(circle, #ffeb00 0%, #ff8c00 60%, transparent 70%); border-radius: 50%; filter: blur(2px); opacity: 0.7; }
.s-retro .sun::before { content: ''; position: absolute; inset: 0; background: repeating-linear-gradient(0deg, transparent 0%, transparent 65%, rgba(26,0,51,0.9) 65%, rgba(26,0,51,0.9) 70%, transparent 70%, transparent 80%, rgba(26,0,51,0.9) 80%, rgba(26,0,51,0.9) 85%, transparent 85%); border-radius: 50%; }
.s-retro .inner { position: relative; z-index: 2; width: 100%; max-width: 1100px; text-align: center; }
.s-retro .badge { display: inline-block; font-family: 'IBM Plex Mono', monospace; font-size: 11px; letter-spacing: 0.4em; text-transform: uppercase; color: #00ffff; padding: 8px 20px; border: 2px solid #00ffff; margin-bottom: 24px; text-shadow: 0 0 10px #00ffff; box-shadow: 0 0 20px rgba(0,255,255,0.3), inset 0 0 20px rgba(0,255,255,0.1); }
.s-retro h1 { font-family: 'Archivo Black', sans-serif; font-size: clamp(70px, 10vw, 160px); line-height: 0.9; letter-spacing: -0.02em; margin-bottom: 24px; background: linear-gradient(180deg, #fff 0%, #ff006e 50%, #8b00ff 100%); -webkit-background-clip: text; background-clip: text; -webkit-text-fill-color: transparent; text-shadow: 0 0 40px rgba(255,0,110,0.5); filter: drop-shadow(2px 2px 0 #00ffff); }
.s-retro .tagline { font-family: 'IBM Plex Mono', monospace; font-size: 18px; letter-spacing: 0.2em; color: #fff; text-shadow: 0 0 10px rgba(255,0,110,0.8); margin-top: 32px; }
```

---

## 7. Organic / Nature

**Fonts:**
```html
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,300;0,600;1,300&family=IBM+Plex+Mono:wght@400;700&display=swap" rel="stylesheet">
```

**CSS:**
```css
.s-organic { background: #e8e4d8; color: #2a2520; padding: 80px; overflow: hidden; }
.s-organic::before { content: ''; position: absolute; top: -100px; right: -100px; width: 500px; height: 500px; background: radial-gradient(circle, #d4654a 0%, transparent 70%); opacity: 0.3; filter: blur(40px); }
.s-organic::after { content: ''; position: absolute; bottom: -100px; left: -100px; width: 400px; height: 400px; background: radial-gradient(circle, #6b8e4e 0%, transparent 70%); opacity: 0.25; filter: blur(40px); }
.s-organic .leaf { position: absolute; font-size: 200px; opacity: 0.04; }
.s-organic .leaf-1 { top: 10%; left: 5%; }
.s-organic .leaf-2 { bottom: 10%; right: 8%; transform: rotate(180deg); }
.s-organic .inner { position: relative; z-index: 2; width: 100%; max-width: 1100px; display: grid; grid-template-columns: 1fr 1fr; gap: 80px; align-items: center; }
.s-organic .label { font-family: 'IBM Plex Mono', monospace; font-size: 11px; letter-spacing: 0.3em; text-transform: uppercase; color: #6b8e4e; margin-bottom: 24px; }
.s-organic h1 { font-family: 'Cormorant Garamond', serif; font-weight: 300; font-size: clamp(56px, 7vw, 100px); line-height: 1.02; letter-spacing: -0.01em; margin-bottom: 32px; }
.s-organic h1 em { font-style: italic; color: #d4654a; }
.s-organic p { font-size: 17px; line-height: 1.7; color: #5a4f45; max-width: 480px; margin-bottom: 32px; }
.s-organic .pill { display: inline-flex; align-items: center; gap: 10px; font-family: 'IBM Plex Mono', monospace; font-size: 12px; padding: 10px 18px; background: rgba(107,142,78,0.15); border: 1px solid rgba(107,142,78,0.3); border-radius: 100px; color: #4a6b35; margin-right: 8px; margin-bottom: 8px; }
.s-organic .pill::before { content: '●'; color: #6b8e4e; }
.s-organic .visual { aspect-ratio: 1; border-radius: 50%; background: linear-gradient(135deg, #d4654a 0%, #8b4a3a 100%); position: relative; overflow: hidden; box-shadow: 0 30px 60px rgba(212,101,74,0.3); }
.s-organic .visual::before { content: ''; position: absolute; inset: 0; background: radial-gradient(circle at 30% 30%, rgba(255,255,255,0.3), transparent 50%); }
```

---

## 8. Newspaper / Vintage

**Fonts:**
```html
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;0,700;1,400&family=IBM+Plex+Mono:wght@400;700&display=swap" rel="stylesheet">
```

**CSS:**
```css
.s-newspaper { background: #f4ecd8; color: #1a1a1a; padding: 60px 80px; font-family: 'Playfair Display', serif; }
.s-newspaper::before { content: ''; position: absolute; inset: 0; background-image: radial-gradient(circle, rgba(0,0,0,0.03) 1px, transparent 1px); background-size: 3px 3px; opacity: 0.5; }
.s-newspaper .inner { position: relative; z-index: 2; width: 100%; max-width: 1200px; }
.s-newspaper .masthead { display: flex; justify-content: space-between; align-items: baseline; border-top: 4px double #1a1a1a; border-bottom: 2px solid #1a1a1a; padding: 14px 0; margin-bottom: 32px; }
.s-newspaper .masthead .title { font-family: 'Playfair Display', serif; font-weight: 700; font-style: italic; font-size: 38px; letter-spacing: -0.02em; }
.s-newspaper .masthead .date { font-family: 'IBM Plex Mono', monospace; font-size: 11px; letter-spacing: 0.2em; text-transform: uppercase; }
.s-newspaper .columns { display: grid; grid-template-columns: 1.5fr 1fr; gap: 48px; }
.s-newspaper .kicker { font-family: 'IBM Plex Mono', monospace; font-size: 11px; letter-spacing: 0.3em; text-transform: uppercase; margin-bottom: 12px; color: #8b3a3a; font-weight: 700; }
.s-newspaper h1 { font-family: 'Playfair Display', serif; font-weight: 700; font-size: clamp(44px, 5.5vw, 78px); line-height: 1; letter-spacing: -0.02em; margin-bottom: 20px; }
.s-newspaper .deck { font-family: 'Playfair Display', serif; font-style: italic; font-size: 22px; line-height: 1.4; color: #4a4a4a; margin-bottom: 24px; padding-bottom: 24px; border-bottom: 1px solid #1a1a1a; }
.s-newspaper .body-text { font-size: 15px; line-height: 1.65; columns: 2; column-gap: 24px; }
.s-newspaper .body-text .lead::first-letter { font-family: 'Playfair Display', serif; font-weight: 700; font-size: 56px; float: left; line-height: 1; padding: 4px 8px 0 0; }
.s-newspaper .sidebar { border: 2px solid #1a1a1a; padding: 20px; background: rgba(0,0,0,0.03); }
.s-newspaper .sidebar h3 { font-family: 'IBM Plex Mono', monospace; font-size: 11px; letter-spacing: 0.2em; text-transform: uppercase; margin-bottom: 16px; padding-bottom: 12px; border-bottom: 1px solid #1a1a1a; }
.s-newspaper .sidebar dl { font-size: 14px; }
.s-newspaper .sidebar dt { font-weight: 700; margin-top: 12px; }
.s-newspaper .sidebar dd { color: #4a4a4a; font-style: italic; }
```

---

## 9. Pastel / Soft

**Fonts:**
```html
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;700&display=swap" rel="stylesheet">
```

**CSS:**
```css
.s-pastel { background: linear-gradient(135deg, #fce4ec 0%, #e1f5fe 50%, #f3e5f5 100%); color: #4a3a5a; padding: 80px; overflow: hidden; }
.s-pastel .bubble { position: absolute; border-radius: 50%; filter: blur(40px); opacity: 0.5; }
.s-pastel .b1 { width: 300px; height: 300px; background: #ffc1cc; top: 10%; left: 60%; }
.s-pastel .b2 { width: 250px; height: 250px; background: #c1deff; bottom: 15%; left: 10%; }
.s-pastel .b3 { width: 200px; height: 200px; background: #e0c1ff; top: 50%; right: 15%; }
.s-pastel .inner { position: relative; z-index: 2; width: 100%; max-width: 1100px; }
.s-pastel .top { display: flex; align-items: center; gap: 16px; margin-bottom: 32px; }
.s-pastel .top .dot { width: 12px; height: 12px; border-radius: 50%; background: #ff8fab; }
.s-pastel .top .text { font-family: 'Space Grotesk', sans-serif; font-size: 13px; letter-spacing: 0.2em; text-transform: uppercase; color: #b06090; font-weight: 700; }
.s-pastel h1 { font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: clamp(56px, 7vw, 104px); line-height: 0.95; letter-spacing: -0.03em; margin-bottom: 24px; max-width: 900px; }
.s-pastel h1 .heart { color: #ff8fab; display: inline-block; animation: beat 1.5s ease-in-out infinite; }
@keyframes beat { 0%, 100% { transform: scale(1); } 50% { transform: scale(1.15); } }
.s-pastel p { font-size: 19px; line-height: 1.6; max-width: 600px; color: #6a5a7a; margin-bottom: 40px; }
.s-pastel .chips { display: flex; gap: 12px; flex-wrap: wrap; }
.s-pastel .chip { background: rgba(255,255,255,0.7); backdrop-filter: blur(10px); padding: 14px 22px; border-radius: 100px; font-family: 'Space Grotesk', sans-serif; font-weight: 500; font-size: 15px; border: 1px solid rgba(255,255,255,0.8); display: flex; align-items: center; gap: 10px; box-shadow: 0 4px 12px rgba(0,0,0,0.04); }
.s-pastel .chip .e { font-size: 18px; }
```

---

## 10. Handwritten

**Fonts:**
```html
<link href="https://fonts.googleapis.com/css2?family=Caveat:wght@400;700&display=swap" rel="stylesheet">
```

**CSS:**
```css
.s-handwritten { background: #fffdf5; color: #2a2a2a; padding: 60px 80px; overflow: hidden; }
.s-handwritten::before { content: ''; position: absolute; inset: 0; background-image: linear-gradient(rgba(0,0,0,0.04) 1px, transparent 1px); background-size: 100% 36px; }
.s-handwritten .inner { position: relative; z-index: 2; width: 100%; max-width: 1100px; }
.s-handwritten .topbar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 32px; }
.s-handwritten .topbar .left { font-family: 'Caveat', cursive; font-size: 22px; font-weight: 700; color: #d62828; }
.s-handwritten .topbar .right { font-family: 'Caveat', cursive; font-size: 18px; color: #6a6a6a; }
.s-handwritten h1 { font-family: 'Caveat', cursive; font-weight: 700; font-size: clamp(64px, 8vw, 110px); line-height: 1; margin-bottom: 32px; }
.s-handwritten h1 .circled { display: inline-block; position: relative; padding: 0 12px; }
.s-handwritten h1 .circled::after { content: ''; position: absolute; inset: -6px -10px; border: 3px solid #d62828; border-radius: 50%; transform: rotate(-3deg); }
.s-handwritten .arrow { display: inline-block; transform: rotate(8deg); color: #d62828; font-size: 36px; margin: 0 8px; }
.s-handwritten .grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 32px; margin-top: 16px; }
.s-handwritten .note { padding: 20px; position: relative; background: #fffacd; transform: rotate(-1.5deg); box-shadow: 0 8px 20px rgba(0,0,0,0.1); }
.s-handwritten .note:nth-child(2) { background: #c1f0c1; transform: rotate(1deg); }
.s-handwritten .note:nth-child(3) { background: #c1deff; transform: rotate(-0.5deg); }
.s-handwritten .note .pin { position: absolute; top: -8px; left: 50%; transform: translateX(-50%); width: 16px; height: 16px; background: #d62828; border-radius: 50%; box-shadow: 0 2px 4px rgba(0,0,0,0.2); }
.s-handwritten .note h3 { font-family: 'Caveat', cursive; font-weight: 700; font-size: 28px; margin-bottom: 8px; }
.s-handwritten .note p { font-family: 'Caveat', cursive; font-size: 18px; line-height: 1.4; color: #3a3a3a; }
.s-handwritten .scribble { position: absolute; bottom: 80px; right: 80px; font-family: 'Caveat', cursive; font-size: 24px; color: #d62828; transform: rotate(-8deg); }
```

---

## 11. Business / Swiss (Default kit)

Best for: business decks, pitches, strategy presentations, outbound playbooks, internal alignment. This is the default theme for the Default (neutral) brand decks. Clean, high-contrast, readable at any screen size.

**Fonts:**
```html
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&family=IBM+Plex+Mono:wght@400;700&display=swap" rel="stylesheet">
```

**CSS variables:**
```css
:root {
  --bg: #f4f2ec;          /* warm parchment — never cold white */
  --fg: #1a1410;          /* warm near-black */
  --accent: #b07d10;      /* dark gold — readable on light bg */
  --accent-warm: #8b6f3e; /* amber secondary */
  --muted: rgba(26,20,16,0.55);
  --fail: #c0392b;        /* red for contrast/warning elements */
  --fix:  #2e7d52;        /* green for positive elements */
}
html, body { font-family: 'Inter', sans-serif; -webkit-font-smoothing: antialiased; }
```

**Theme CSS:**
```css
.s-swiss { background: var(--bg); color: var(--fg); padding: 72px 80px; overflow: hidden; }
/* Gold rule at top of every slide */
.s-swiss::before { content: ''; position: absolute; top: 0; left: 80px; right: 80px; height: 2px; background: linear-gradient(90deg, var(--accent), rgba(176,125,16,0.2), transparent); pointer-events: none; }
.s-swiss .inner { position: relative; z-index: 2; width: 100%; max-width: 1160px; box-sizing: border-box; }

/* Tag / kicker pill */
.s-swiss .tag { display: inline-block; font-family: 'Inter', sans-serif; font-weight: 600; font-size: 12px; letter-spacing: 0.15em; text-transform: uppercase; color: var(--accent); padding: 6px 16px; border: 1px solid rgba(176,125,16,0.35); border-radius: 100px; margin-bottom: 28px; background: rgba(176,125,16,0.06); }

/* Meta kicker (with flanking ruled lines) */
.s-swiss .meta { font-family: 'IBM Plex Mono', monospace; font-size: 11px; letter-spacing: 0.3em; text-transform: uppercase; color: var(--accent); margin-bottom: 20px; display: flex; align-items: center; gap: 12px; justify-content: center; }
.s-swiss .meta::before, .s-swiss .meta::after { content: ''; width: 28px; height: 1px; background: rgba(26,20,16,0.25); flex-shrink: 0; }

/* Headings */
.s-swiss h1 { font-family: 'Inter', sans-serif; font-weight: 800; font-size: clamp(52px, 8vw, 108px); line-height: 0.95; letter-spacing: -0.04em; color: var(--fg); margin-bottom: 24px; }
.s-swiss h1 em, .s-swiss h1 .accent { font-style: normal; color: var(--accent); }
.s-swiss h2 { font-family: 'Inter', sans-serif; font-weight: 700; font-size: clamp(32px, 5vw, 64px); line-height: 1.0; letter-spacing: -0.03em; color: var(--fg); margin-bottom: 14px; }
.s-swiss h2 em { font-style: normal; color: var(--accent); font-weight: 800; }
.s-swiss .lead { font-size: clamp(17px, 2vw, 22px); color: var(--muted); max-width: 660px; margin: 0 auto 36px; line-height: 1.6; }

/* Section divider */
.s-swiss.divider .inner { text-align: center; max-width: 860px; margin: 0 auto; }
.s-swiss .secbig { font-family: 'Inter', sans-serif; font-weight: 900; font-size: clamp(100px, 17vw, 260px); line-height: 0.82; color: var(--accent); opacity: 0.8; margin-bottom: 14px; }
.s-swiss .div-h1 { font-family: 'Inter', sans-serif; font-weight: 700; font-size: clamp(34px, 5vw, 70px); letter-spacing: -0.03em; color: var(--fg); margin-bottom: 18px; line-height: 1.0; }
.s-swiss .div-h1 em { font-style: normal; color: var(--accent); }
.s-swiss .div-sub { font-size: clamp(16px, 1.8vw, 20px); color: var(--muted); max-width: 580px; margin: 0 auto 24px; line-height: 1.65; }
.chips { display: flex; flex-wrap: wrap; gap: 10px; justify-content: center; }
.chip { font-family: 'IBM Plex Mono', monospace; font-size: 11px; letter-spacing: 0.12em; text-transform: uppercase; color: var(--accent); border: 1px solid rgba(176,125,16,0.4); padding: 6px 14px; border-radius: 3px; background: rgba(176,125,16,0.05); }

/* Ruled-line card rows (no glass, no border-radius) */
.s-swiss .rows { border-top: 2px solid var(--fg); display: flex; flex-direction: column; }
.s-swiss .row { border-bottom: 1px solid rgba(26,20,16,0.12); padding: 12px 0; display: flex; gap: 12px; align-items: flex-start; transition: background 0.2s; }
.s-swiss .row:hover { background: rgba(176,125,16,0.05); }
.s-swiss .row .ic { flex-shrink: 0; width: 26px; height: 26px; border-radius: 3px; background: rgba(176,125,16,0.08); border: 1px solid rgba(176,125,16,0.25); color: var(--accent); font-family: 'IBM Plex Mono', monospace; font-weight: 700; font-size: 11px; display: flex; align-items: center; justify-content: center; margin-top: 1px; }
.s-swiss .row .txt h3 { font-size: 17px; font-weight: 600; color: var(--fg); margin-bottom: 4px; }
.s-swiss .row .txt p { font-size: 15px; color: var(--muted); line-height: 1.55; }
.s-swiss .stat { font-family: 'IBM Plex Mono', monospace; font-size: 12px; color: var(--muted); margin-top: 12px; padding-top: 12px; border-top: 1px solid rgba(26,20,16,0.12); }
.s-swiss .stat b { color: var(--accent); }

/* Mobile */
@media (max-width: 768px) {
  .s-swiss { padding: 20px 18px 80px; }
  .s-swiss h1 { font-size: clamp(28px, 8vw, 48px) !important; }
  .s-swiss h2 { font-size: clamp(20px, 5.5vw, 32px) !important; }
  .s-swiss .secbig { font-size: clamp(72px, 20vw, 110px); }
  .s-swiss .div-h1 { font-size: clamp(24px, 7vw, 36px); }
  .s-swiss .row .txt h3 { font-size: 14px; }
  .s-swiss .row .txt p  { font-size: 13px; }
}
```

**Important colour notes:**
- `--accent: #b07d10` — dark gold chosen specifically to be readable on light backgrounds. Never use a bright yellow such as `#f0d000` as text — insufficient contrast on white/parchment.
- Use `var(--fail)` (#c0392b) for critical/warning indicators. Use `var(--fix)` (#2e7d52) for positive/solution indicators.
- The top gradient rule (`::before`) automatically adapts to `var(--accent)` — no changes needed when colours change.

**Example title slide:**
```html
<div class="slide s-swiss is-title active" data-idx="1">
  <img src="LOGO_BASE64" class="brand-logo" alt="Your Product" />
  <div class="inner" style="text-align:center;max-width:960px;margin:0 auto;">
    <div class="tag">&#9670; Deck Topic · 2026</div>
    <h1>The main point<br/>of this <em>deck.</em></h1>
    <p class="lead">One sentence of context. Who this is for and what they'll walk away with.</p>
    <div style="font-size:12px;font-weight:500;letter-spacing:0.2em;text-transform:uppercase;color:rgba(26,20,16,0.4);">Your Product<span style="color:var(--accent);margin:0 10px;">&#9679;</span>Confidential</div>
  </div>
</div>
```
