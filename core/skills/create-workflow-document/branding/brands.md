# Brand Configurations — Workflow Documents

The skill ships with ONE neutral kit ("Default") and an empty slot ("Your brand"). Apply the
chosen kit's body class and palette; the workflow's color token system stays — only the sidenav
background, the nav-glow accent, and the logo change per brand.

---

## Logo files

The Default kit has **no logo image**. Use a text wordmark instead: set `{{BRAND_NAME}}` and
render the three logo placeholders as a small inline SVG/text data URI, or remove the `<img>`
tags. When you add your own brand, supply two PNG/SVG files (one for light backgrounds, one for
dark) under `branding/logos/` and use the table below as the pattern:

| Brand | Light bg (main content) | Dark bg (sidenav + dark mode) |
|---|---|---|
| Default | text wordmark | text wordmark |
| Your brand | `branding/logos/logo-<slug>-on-light.png` | `branding/logos/logo-<slug>-on-dark.png` |

**Sidenav** (`{{SIDENAV_LOGO_SRC}}`): always use the **on-dark** variant — the sidenav background
is always dark regardless of page theme. Width 120px.

**Brand watermark** (bottom-right of main content, `{{BRAND_LOGO_LIGHT_SRC}}` /
`{{BRAND_LOGO_DARK_SRC}}`): supply both variants — the JS `toggleTheme()` swaps `src` when the
user switches themes. Width 110px, opacity 0.45.

**Rule of thumb**: if `--brand-sidenav-bg` is darker than `#444`, use `on-dark` for the sidenav logo.

---

## Base64 embedding

When saving the final HTML file, embed logo variants as base64 data URIs so the document is
fully self-contained (no broken images when opened from the filesystem or shared as a file).

```python
import base64, pathlib
def b64(path):
    return "data:image/png;base64," + base64.b64encode(pathlib.Path(path).read_bytes()).decode()

light_src = b64("branding/logos/logo-<slug>-on-light.png")
dark_src  = b64("branding/logos/logo-<slug>-on-dark.png")
```

Then substitute into `{{BRAND_LOGO_LIGHT_SRC}}`, `{{BRAND_LOGO_DARK_SRC}}`, and `{{SIDENAV_LOGO_SRC}}`.

---

## Kit 1: Default (neutral)

**Body class:** `brand-default` (no CSS overrides needed)

**Placeholders:**
- `{{BRAND_CLASS}}` → `brand-default`
- `{{BRAND_NAME}}` → `Default` (or the product name the user gives)
- `{{SIDENAV_LOGO_SRC}}`, `{{BRAND_LOGO_LIGHT_SRC}}`, `{{BRAND_LOGO_DARK_SRC}}` → a text wordmark data URI, or drop the images

**CSS variables (body defaults):**
```css
--brand-nav-glow: #38BDF8;   /* sky blue */
--brand-sidenav-bg: #0F172A; /* deep slate */
```

---

## Kit 2: Your brand (empty slot)

To add a brand, collect three things from the user: a **name**, **colors** (an accent for the
nav glow and a dark background for the sidenav), and **logo paths** (light-bg and dark-bg files).
Then:

1. Copy the logo files into `branding/logos/` as `logo-<slug>-on-light.png` and `logo-<slug>-on-dark.png`.
2. Add a block to the template's brand-variables CSS (the commented example there shows where):
   ```css
   body.brand-<slug> {
     --brand-nav-glow: #YOUR_ACCENT;
     --brand-sidenav-bg: #YOUR_DARK_BG;
   }
   ```
3. Use `{{BRAND_CLASS}}` → `brand-<slug>` and `{{BRAND_NAME}}` → the brand name.
4. Add a row for the brand to the table at the top of this file.

| Field | Value |
|---|---|
| Name | _(your brand name)_ |
| Slug | _(kebab-case, used in file and class names)_ |
| Accent (nav glow) | _(hex)_ |
| Sidenav background | _(hex, dark)_ |
| Logo, light bg | _(path)_ |
| Logo, dark bg | _(path)_ |

---

## Brand selection

| If the user says... | Apply |
|---|---|
| nothing specified / "default" / "neutral" | Default |
| a brand name that has a kit in this file | that kit |
| a brand name with no kit | offer to add it (see "Your brand") or use Default |
