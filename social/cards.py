"""Image cards for posts that show Meroitic script. Most phones have no Meroitic font, so the script goes out as a picture.

Drawn with Pillow and the fonts the site already serves (site/static/font). Meroitic cursive runs right to left; the signs are
laid out by hand in that order so the result is the same on every machine.
"""
import math, pathlib, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "site"))
import build as B      # noqa: E402

FONT = ROOT / "site/static/font"
W, H, PAD = 1200, 675, 64
NIGHT, CREAM, GOLD, PARCH, SCRIPT, MUTE = "#10252b", "#f4ecdc", "#ebba69", "#f4ecdc", "#3a2415", "#a9b4b2"
SEG = {"established": "#5fae86", "name": "#d8cfba", "number": "#a39a84", "proposed": "#6ea3d6", "unknown": "#7d8b8c", "damaged": "#4a5d61"}
CHIP = {"A": ("#e3f0e8", "#20543d"), "B": ("#e3edf7", "#204f78"), "C": ("#eee7f7", "#583a83"), "D": ("#faebcb", "#754600"), "U": ("#eceae5", "#514f49")}


def font(name, size, weight=None):
    f = ImageFont.truetype(str(FONT / name), size, layout_engine=ImageFont.Layout.BASIC)
    if weight: f.set_variation_by_axes([weight])
    return f


def serif(size, weight=500): return font("SourceSerif4.woff2", size, weight)
def ital(size, weight=500): return font("SourceSerif4-Italic.woff2", size, weight)
def sans(size, weight=400): return font("SourceSans3.woff2", size, weight)
def mono(size): return font("IBMPlexMono-500.woff2", size)
def mer(size): return font("NotoSansMeroitic-Regular.ttf", size)


def rosette(im, cx, cy, r, k=4):
    """The site's mark (static/favicon.svg): ten petals round a centre, in a ring. Drawn large and scaled down so the edges are smooth."""
    R = r * k; m = Image.new("RGB", (2 * R + 2 * k, 2 * R + 2 * k), NIGHT); d = ImageDraw.Draw(m); c = R + k
    d.ellipse([c - R, c - R, c + R, c + R], fill=NIGHT, outline=GOLD, width=max(2, R // 14))
    for n in range(10):
        a = math.radians(36 * n); ux, uy = math.sin(a), -math.cos(a); px, py = -uy, ux; ts = [i / 12 for i in range(13)]
        side = lambda s, seq: [(c + ux * R * (0.25 + 0.57 * t) + px * R * 0.16 * math.sin(math.pi * t) * s, c + uy * R * (0.25 + 0.57 * t) + py * R * 0.16 * math.sin(math.pi * t) * s) for t in seq]
        d.polygon(side(1, ts) + side(-1, ts[::-1]), fill=GOLD)
    d.ellipse([c - R * 0.17, c - R * 0.17, c + R * 0.17, c + R * 0.17], fill=GOLD)
    m = m.resize((2 * r + 2, 2 * r + 2), Image.LANCZOS); im.paste(m, (cx - r - 1, cy - r - 1))


def base(kicker):
    im = Image.new("RGB", (W, H), NIGHT); rosette(im, PAD + 24, 62, 24); d = ImageDraw.Draw(im)
    d.text((PAD + 62, 62), "Open Meroitic", font=serif(38), fill=CREAM, anchor="lm")
    d.text((W - PAD, 62), kicker.upper(), font=mono(26), fill=GOLD, anchor="rm")
    return im, d


def signs(form):
    """A word as drawable pieces, in reading order: ('sign', char) or ('gap',) for a damaged stretch. Anything else is dropped."""
    out = []
    for ch in B.to_script(form):
        if 0x10980 <= ord(ch) <= 0x109FF: out.append(("sign", ch))
        elif ch == "\u25cc": out.append(("gap",))
    return out


def word_width(d, pieces, f, size):
    return sum(d.textlength(p[1], font=f) if p[0] == "sign" else size * 0.6 for p in pieces)


def draw_word(d, x_right, y_mid, pieces, f, size, fill=SCRIPT):
    """Draw one word leftwards from x_right. Returns the x of its left edge."""
    x = x_right
    for p in pieces:
        if p[0] == "sign":
            w = d.textlength(p[1], font=f); x -= w; d.text((x, y_mid), p[1], font=f, fill=fill, anchor="lm")
        else:
            w = size * 0.6; x -= w; r = size * 0.2
            d.ellipse([x + w / 2 - r, y_mid - r, x + w / 2 + r, y_mid + r], outline=fill, width=max(2, size // 22))
    return x


def fit(d, text, make, size, width, floor=30):
    while size > floor and d.textlength(text, font=make(size)) > width: size -= 2
    return make(size)


def chip(d, x_right, y_mid, cls, label):
    bg, fg = CHIP.get(cls, CHIP["U"]); f = sans(30, 600); w = d.textlength(label, font=f) + 36
    d.rounded_rectangle([x_right - w, y_mid - 26, x_right, y_mid + 26], radius=26, fill=bg)
    d.text((x_right - w / 2, y_mid), label, font=f, fill=fg, anchor="mm")


def word_card(word, cls, line, count, kicker):
    """Script large on parchment, the spelling in italics, one line of meaning, the count, and the evidence class."""
    im, d = base(kicker)
    d.rounded_rectangle([PAD, 118, W - PAD, 372], radius=18, fill=PARCH)
    pieces = signs(word); size = 170
    while size > 60 and word_width(d, pieces, mer(size), size) > W - 2 * PAD - 80: size -= 6
    f = mer(size); w = word_width(d, pieces, f, size)
    draw_word(d, W / 2 + w / 2, 245, pieces, f, size)
    d.text((PAD, 440), word, font=fit(d, word, ital, 76, W - 2 * PAD), fill=CREAM, anchor="lm")
    d.text((PAD, 522), line, font=fit(d, line, lambda s: sans(s, 500), 46, W - 2 * PAD), fill=CREAM, anchor="lm")
    d.text((PAD, 612), count, font=sans(34), fill=MUTE, anchor="lm")
    chip(d, W - PAD, 612, cls, f"{cls} · {B.CLABEL.get(cls, '')}")
    return im


def text_card(t, toks, breakdown):
    """The opening of a text in script, right to left, then a bar and a count of what is read."""
    im, d = base(f"{t['id'].replace('_', ' ')} · {t['site']}")
    box = [PAD, 118, W - PAD, 430]; d.rounded_rectangle(box, radius=18, fill=PARCH)
    size, gap, lines = 62, 46, 3
    f = mer(size); right, left = box[2] - 44, box[0] + 44; rows, x, cut = [[]], right, False
    for tok in toks:                                       # first decide which words go on which line
        pieces = signs(tok["form"])
        if not pieces: continue
        w = word_width(d, pieces, f, size)
        if rows[-1] and x - w < left:
            if len(rows) == lines: cut = True; break
            rows.append([]); x = right
        rows[-1].append(pieces); x -= w + gap
    for r, row in enumerate(rows):                         # then draw them, centred in the panel from top to bottom
        y = (box[1] + box[3]) / 2 + (r - (len(rows) - 1) / 2) * 92; x = right
        for k, pieces in enumerate(row):
            if k:                                          # word divider: two dots, one above the other
                cx = x + gap / 2
                for dy in (-12, 12): d.ellipse([cx - 4, y + dy - 4, cx + 4, y + dy + 4], fill=SCRIPT)
            x = draw_word(d, x, y, pieces, f, size) - gap
    n = len(toks) or 1; x0, y0, bw = PAD, 462, W - 2 * PAD; x = x0; parts = []
    for s, col in SEG.items():
        k = sum(B.shown(tk) == s for tk in toks)
        if k: w = bw * k / n; d.rectangle([x, y0, x + w, y0 + 28], fill=col); x += w; parts.append(col)
    head, _, rest = breakdown.partition(": ")
    d.text((PAD, 544), head + (", opening shown" if cut else ""), font=serif(50), fill=CREAM, anchor="lm")
    labels = [p.strip(" .") for p in rest.split(",")]; size = 38                      # the same counts as the post, each with its colour from the bar
    while size > 24 and sum(d.textlength(l, font=sans(size)) + size * 1.5 for l in labels) > bw: size -= 2
    f = sans(size); x = PAD
    for l, col in zip(labels, parts):
        d.rectangle([x, 614 - size * 0.32, x + size * 0.64, 614 + size * 0.32], fill=col); x += size * 0.9
        d.text((x, 614), l, font=f, fill=CREAM, anchor="lm"); x += d.textlength(l, font=f) + size * 0.6
    return im
