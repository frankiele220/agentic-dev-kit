#!/usr/bin/env python3
"""Render the annotation overlays and retime plan for a walkthrough video.

    python3 render_overlays.py segments.json --outdir build/

Produces, in --outdir:
    overlays/ov_NN.png   one transparent RGBA frame per caption segment
    card_title.png / card_end.png
    retime_plan.txt      "<i> <src_start> <src_end> <rate>" — feed to encode_walkthrough.sh
    overlay_list.txt     ffmpeg concat list (durations filled in after encoding the clips)
    step_times.txt       midpoints on the FINAL timeline, for make_preview.py

Two things here are load-bearing and easy to get wrong:

* Pillow does not antialias ellipses, lines or polygons. Every shape is therefore drawn
  into a canvas SS times larger and Lanczos-downsampled. Text stays at 1x because
  FreeType already antialiases it, and it is drawn AFTER the shape layer is composited
  so nothing buries a numeral.
* Any stretch of recording that outlives its caption is sped up. Dead time and slow
  typing are boring, but a caption still needs long enough on screen to be read, so the
  rate is derived from the caption's own word count rather than picked by hand.
"""
import argparse, json, math, pathlib, re, sys, textwrap
from PIL import Image, ImageDraw, ImageFont

HN = "/System/Library/Fonts/HelveticaNeue.ttc"
AU = "/System/Library/Fonts/Supplemental/Arial Unicode.ttf"
# Helvetica Neue has no glyph for these; fall back to Arial Unicode per run
FALLBACK = set("→←↑↓⋮✓✗⋯›‹")

SS = 3            # shape supersampling factor
BADGE_R = 23
RED = (224, 49, 39)
WHITE = (255, 255, 255)

# Neutral built-in kit. Override per spec with "brand_def": {"navy_d": [r,g,b], "accent": [r,g,b],
# "logo": "file.png"}; the logo is optional (a missing file is skipped).
BRAND_CARD = {
    "default": {"navy_d": (15, 23, 42), "accent": (96, 165, 250), "logo": None},
}

_fb = {}


def font(size, face=0):           # 0 regular, 1 bold, 10 medium
    return ImageFont.truetype(HN, size, index=face)


def fb_font(f):
    if f.size not in _fb:
        _fb[f.size] = ImageFont.truetype(AU, f.size)
    return _fb[f.size]


def runs(s):
    cur, is_fb = "", None
    for c in s:
        f = c in FALLBACK
        if is_fb is None or f == is_fb:
            cur += c; is_fb = f
        else:
            yield cur, is_fb; cur, is_fb = c, f
    if cur:
        yield cur, bool(is_fb)


def tlen(d, s, f):
    return sum(d.textlength(r, font=(fb_font(f) if x else f)) for r, x in runs(s))


def dtext(d, xy, s, f, fill):
    x, y = xy
    for r, x_fb in runs(s):
        ff = fb_font(f) if x_fb else f
        d.text((x, y), r, font=ff, fill=fill)
        x += d.textlength(r, font=ff)
    return x


def parse_bold(s):
    """'plain *bold* plain' -> [word, ...] where word = [(text, bold), ...].

    Tokenising into whole words (rather than splitting on the asterisks) keeps
    punctuation tight against the word it follows: '*Send back*,' must not become
    'Send back ,'.
    """
    chars, bold = [], False
    for part in s.split("*"):
        chars += [(c, bold) for c in part]
        bold = not bold
    words, cur = [], []
    for c, b in chars:
        if c == " ":
            if cur:
                words.append(cur); cur = []
        elif cur and cur[-1][1] == b:
            cur[-1] = (cur[-1][0] + c, b)
        else:
            cur.append((c, b))
    if cur:
        words.append(cur)
    return words


class Renderer:
    def __init__(self, spec, outdir):
        self.spec = spec
        self.out = pathlib.Path(outdir)
        (self.out / "overlays").mkdir(parents=True, exist_ok=True)
        self.VW, self.VH = spec.get("frame", [1512, 804])
        self.BAND = spec.get("band", 116)
        self.CW, self.CH = self.VW, self.VH + self.BAND
        self.brand = dict(BRAND_CARD.get(spec.get("brand", "default"), BRAND_CARD["default"]))
        for k, v in spec.get("brand_def", {}).items():
            self.brand[k] = tuple(v) if isinstance(v, list) else v
        self.F_SEC = font(15, 1)
        self.F_CAP = font(26, 10)
        self.F_CAPB = font(26, 1)
        self.F_BADGE = font(25, 1)
        self.F_CHIP = font(15, 1)
        self.segs = spec["segments"]
        self._retime()

    # ── retiming ──────────────────────────────────────────────────────────────
    def _retime(self):
        wps = self.spec.get("words_per_sec", 4.0)
        lead = self.spec.get("caption_lead", 0.6)
        floor = self.spec.get("min_segment", 2.2)
        cap = self.spec.get("max_rate", 4.0)
        self.rates, self.new = [], []
        for s in self.segs:
            need = max(floor, lead + len(re.sub(r"\*", "", s["text"]).split()) / wps)
            orig = s["t1"] - s["t0"]
            rate = min(cap, max(1.0, orig / need)) if self.spec.get("retime", True) else 1.0
            self.rates.append(rate); self.new.append(orig / rate)
        self.starts = [sum(self.new[:i]) for i in range(len(self.new))]
        self.total_new = sum(self.new)

    # ── shapes ────────────────────────────────────────────────────────────────
    def _arrow(self, ds, start, end, width=3):
        (sx, sy), (ex, ey) = start, end
        ang = math.atan2(ey - sy, ex - sx)
        h, w = 15, 8
        bx, by = ex - h * 0.85 * math.cos(ang), ey - h * 0.85 * math.sin(ang)
        ds.line((sx * SS, sy * SS, bx * SS, by * SS), fill=RED + (255,),
                width=max(1, round(width * SS)))
        ds.polygon([(ex * SS, ey * SS),
                    ((ex - h * math.cos(ang) + w * math.sin(ang)) * SS,
                     (ey - h * math.sin(ang) - w * math.cos(ang)) * SS),
                    ((ex - h * math.cos(ang) - w * math.sin(ang)) * SS,
                     (ey - h * math.sin(ang) + w * math.cos(ang)) * SS)], fill=RED + (255,))

    def _badge_shape(self, ds, centre, target, r=BADGE_R):
        cx, cy = centre
        if target:
            tx, ty = target
            dx, dy = tx - cx, ty - cy
            dist = max(math.hypot(dx, dy), 1)
            self._arrow(ds, (cx + dx / dist * (r + 3), cy + dy / dist * (r + 3)),
                            (tx - dx / dist * 4, ty - dy / dist * 4))
        ds.ellipse(((cx - r - 3) * SS, (cy - r - 3) * SS, (cx + r + 3) * SS, (cy + r + 3) * SS),
                   fill=(0, 0, 0, 55))
        ds.ellipse(((cx - r) * SS, (cy - r) * SS, (cx + r) * SS, (cy + r) * SS),
                   fill=RED + (255,), outline=WHITE + (255,), width=3 * SS)

    # ── caption band ──────────────────────────────────────────────────────────
    def _wrap(self, d, words, max_w):
        lines, cur, cur_w = [], [], 0.0
        space = tlen(d, " ", self.F_CAP)
        for word in words:
            w = sum(tlen(d, t, self.F_CAPB if b else self.F_CAP) for t, b in word)
            if cur and cur_w + space + w > max_w:
                lines.append(cur); cur, cur_w = [], 0.0
            if cur:
                cur.append((" ", False)); cur_w += space
            cur += word; cur_w += w
        if cur:
            lines.append(cur)
        return lines

    def _band_shapes(self, d, ds, step, total):
        chip = f"STEP {step} / {total}"
        cw = tlen(d, chip, self.F_CHIP)
        VH, CW = self.VH, self.CW
        ds.rounded_rectangle(((CW - 40 - cw - 26) * SS, (VH + 42) * SS, (CW - 40) * SS, (VH + 74) * SS),
                             16 * SS, fill=(255, 255, 255, 26), outline=(255, 255, 255, 60), width=SS)
        ds.ellipse(((55 - 16) * SS, (VH + 68 - 16) * SS, (55 + 16) * SS, (VH + 68 + 16) * SS),
                   fill=RED + (255,))
        return chip, cw

    def _band_text(self, d, section, num, text, t_mid, chip, cw):
        VH, CW, CH = self.VH, self.CW, self.CH
        acc = self.brand["accent"]
        d.text((CW - 40 - cw - 13, VH + 50), chip, font=self.F_CHIP, fill=(190, 214, 245, 255))
        dtext(d, (40, VH + 20), section.upper(), self.F_SEC, acc + (255,))
        bx, by = 55, VH + 68
        tb = d.textbbox((0, 0), str(num), font=self.F_CHIP)
        d.text((bx - (tb[2] - tb[0]) / 2 - tb[0], by - (tb[3] - tb[1]) / 2 - tb[1]),
               str(num), font=self.F_CHIP, fill=WHITE + (255,))
        lines = self._wrap(d, parse_bold(text), CW - 240)
        y = by - 17 if len(lines) == 1 else by - 32
        for ln in lines[:2]:
            x = 84
            for txt, bold in ln:
                f = self.F_CAPB if bold else self.F_CAP
                x = dtext(d, (x, y), txt, f, (WHITE if bold else (222, 232, 248)) + (255,))
            y += 32
        d.rectangle((0, CH - 4, CW, CH), fill=(255, 255, 255, 28))
        d.rectangle((0, CH - 4, int(CW * min(t_mid / self.total_new, 1)), CH), fill=acc + (255,))

    # ── main ──────────────────────────────────────────────────────────────────
    def render(self):
        n = len(self.segs)
        for i, s in enumerate(self.segs, start=1):
            img = Image.new("RGBA", (self.CW, self.CH), (0, 0, 0, 0))
            d = ImageDraw.Draw(img, "RGBA")
            layer = Image.new("RGBA", (self.CW * SS, self.CH * SS), (0, 0, 0, 0))
            ds = ImageDraw.Draw(layer, "RGBA")

            d.rectangle((0, self.VH, self.CW, self.CH), fill=self.brand["navy_d"] + (255,))
            d.rectangle((0, self.VH, self.CW, self.VH + 3), fill=self.brand["accent"] + (255,))

            for b in s.get("badges", []):
                self._badge_shape(ds, tuple(b["at"]), tuple(b["to"]) if b.get("to") else None)
            chip, cw = self._band_shapes(d, ds, i, n)

            img.alpha_composite(layer.resize((self.CW, self.CH), Image.LANCZOS))

            self._band_text(d, s["section"], i, s["text"],
                            self.starts[i-1] + self.new[i-1] / 2, chip, cw)
            for b in s.get("badges", []):
                cx, cy = b["at"]
                tb = d.textbbox((0, 0), str(i), font=self.F_BADGE)
                d.text((cx - (tb[2]-tb[0])/2 - tb[0], cy - (tb[3]-tb[1])/2 - tb[1]),
                       str(i), font=self.F_BADGE, fill=WHITE + (255,))
            img.save(self.out / "overlays" / f"ov_{i:02d}.png")

        (self.out / "retime_plan.txt").write_text("\n".join(
            f"{i} {self.segs[i]['t0']:.3f} {self.segs[i]['t1']:.3f} {self.rates[i]:.4f}"
            for i in range(n)) + "\n")

        lead = self.spec.get("title_seconds", 5)
        (self.out / "step_times.txt").write_text(",".join(
            f"{lead + self.starts[i] + self.new[i]*0.62:.3f}" for i in range(n)) + "\n")

        # A still frame gives the reader no motion cues, so the recap is paced a little
        # more generously than the video: same idea, slower words-per-second.
        holds = [max(2.6, 0.8 + len(re.sub(r"\*", "", s["text"]).split()) / 3.4)
                 for s in self.segs]
        (self.out / "step_holds.txt").write_text(",".join(f"{h:.2f}" for h in holds) + "\n")

        self._cards()
        sped = sum(1 for r in self.rates if r > 1.01)
        print(f"{n} overlays + 2 cards -> {self.out}")
        print(f"retimed {sum(s['t1']-s['t0'] for s in self.segs):.0f}s -> {self.total_new:.0f}s "
              f"({sped}/{n} segments sped up, max {max(self.rates):.1f}x)")

    def _cards(self):
        c = self.spec.get("cards", {})
        assets = pathlib.Path(self.spec.get("assets_root", "."))
        for key, name in (("title", "card_title.png"), ("end", "card_end.png")):
            cfg = c.get(key)
            if not cfg:
                continue
            img = Image.new("RGB", (self.CW, self.CH), self.brand["navy_d"])
            d = ImageDraw.Draw(img, "RGBA")
            r0, g0, b0 = self.brand["navy_d"]
            for y in range(self.CH):
                k = y / self.CH
                d.line((0, y, self.CW, y), fill=(int(r0 + 10*k), int(g0 + 24*k), int(b0 + 40*k)))
            logo_p = assets / self.brand["logo"]
            if self.brand.get("logo") and logo_p.is_file():
                lg = Image.open(logo_p).convert("RGBA")
                lg.thumbnail((430, 96), Image.LANCZOS)
                img.paste(lg, ((self.CW - lg.width) // 2, 210), lg)
            fk, ft, fs, fm = font(19, 1), font(78, 1), font(27, 10), font(18, 1)

            def centre(txt, f, y, fill):
                dtext(d, ((self.CW - tlen(d, txt, f)) / 2, y), txt, f, fill)

            centre(cfg.get("kicker", ""), fk, 350, self.brand["accent"])
            centre(cfg.get("title", ""), ft, 392, WHITE)
            for j, ln in enumerate(textwrap.wrap(cfg.get("sub", ""), 62)):
                centre(ln, fs, 508 + j * 38, (206, 220, 242))
            chain = cfg.get("chain")
            if chain:
                fc = font(19, 1)
                widths = [tlen(d, x, fc) + 40 for x in chain]
                total = sum(widths) + 34 * (len(chain) - 1)
                x = (self.CW - total) / 2
                for j, item in enumerate(chain):
                    d.rounded_rectangle((x, 662, x + widths[j], 706), 22,
                                        fill=(255, 255, 255, 22), outline=(120, 176, 232, 150))
                    dtext(d, (x + 20, 674), item, fc, WHITE)
                    x += widths[j]
                    if j < len(chain) - 1:
                        dtext(d, (x + 11, 673), "→", font(22, 1), self.brand["accent"])
                        x += 34
            centre(cfg.get("meta", ""), fm, 800, (150, 178, 214))
            img.save(self.out / name)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--outdir", default="build")
    a = ap.parse_args()
    Renderer(json.loads(pathlib.Path(a.spec).read_text()), a.outdir).render()
