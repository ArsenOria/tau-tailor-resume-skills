"""Brand workflow preview for Tau / Oria skill repositories.

Renders .github/animation/scenes/<id>.json into a 1280x640 animated GIF:
open-source skills on the left, the brand's product on the right, in the
brand's own visual language (light dotted canvas, white cards, ink text,
brand gradient from scene["theme"], brand mark from assets/mark.png, company
logos from assets/logos/<slug>.png).

    python3 render_preview.py --scenes scenes --id skill-comparison --out ../../assets/features
    python3 render_preview.py --scenes scenes --id skill-comparison --social ../../assets/social-preview.png

Left card: either the job-search layout (keywords / filters / searches /
follow_ups) or, when the scene has "left_blocks", a generic stack of blocks:
skill, code, chips, links, rows, note (see the skill's references/preview.md).
Right card texts can be overridden with scene["right_ui"].

Needs Pillow. Uses Inter if installed (TAU_FONT_DIR, ~/Library/Fonts,
/Library/Fonts, /usr/share/fonts), else DejaVu Sans or Arial.
"""
import argparse
import json
import math
import os
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, S = 1280, 640, 2          # output size, supersampling factor
FRAME = 0.08                    # seconds per frame
HOLD_MS = 2600                  # final frame hold

BG = "#f7f7f8"; DOT = "#e3e4e8"; CARD = "#ffffff"; BORDER = "#e6e7ea"
INK = "#1c1d1f"; MUTED = "#6f7277"; SOFT = "#8b8e94"; LINE = "#ececee"
LI_BLUE = "#0a66c2"; LI_SOFT = "#eaf3fc"; VIOLET = "#6d5dfb"; VIOLET_SOFT = "#f0eeff"
GREEN = "#15803d"; GREEN_SOFT = "#e7f6ec"; AMBER = "#b45309"; RED = "#be123c"
GRAD = ["#2563eb", "#6d5dfb", "#9333ea"]   # replaced by scene["theme"]["gradient"]
BASE = Path(__file__).resolve().parent
STATUS = {"offer": GREEN, "interview": VIOLET, "follow": LI_BLUE, "cold": SOFT,
          "good": GREEN, "info": LI_BLUE, "brand": VIOLET, "warn": AMBER, "bad": RED, "muted": SOFT}
UI = {"counter": "Applied today", "connected": "LinkedIn connected", "list": "Matches from your resume",
      "list_tag": "LinkedIn Easy Apply", "button": "Approve", "done": "Applied",
      "toast": "{n} applications sent · {left} left today"}

LX, RX, CY, CW, CH = 32, 652, 76, 596, 536   # card geometry


# ---------- fonts -------------------------------------------------------------------------

def _font_dirs():
    dirs = [os.environ.get("TAU_FONT_DIR", ""), str(Path.home() / "Library/Fonts"), "/Library/Fonts",
            "/usr/share/fonts/opentype/inter", "/usr/share/fonts/truetype/inter"]
    return [Path(d) for d in dirs if d]


@lru_cache(maxsize=64)
def font(size, weight="regular"):
    names = {"regular": "Regular", "medium": "Medium", "semibold": "SemiBold", "bold": "Bold"}
    for d in _font_dirs():
        for ext in ("otf", "ttf"):
            p = d / f"Inter-{names[weight]}.{ext}"
            if p.is_file():
                return ImageFont.truetype(str(p), int(size * S))
    bold = weight in {"semibold", "bold"}
    for p in (Path("/usr/share/fonts/truetype/dejavu") / ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"),
              Path("/System/Library/Fonts/Supplemental") / ("Arial Bold.ttf" if bold else "Arial.ttf"),
              Path("C:/Windows/Fonts") / ("segoeuib.ttf" if bold else "segoeui.ttf")):
        if p.is_file():
            return ImageFont.truetype(str(p), int(size * S))
    return ImageFont.load_default(int(size * S))


@lru_cache(maxsize=8)
def mono(size):
    for p in ("/System/Library/Fonts/Menlo.ttc", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
              "C:/Windows/Fonts/consola.ttf"):
        if Path(p).is_file():
            return ImageFont.truetype(p, int(size * S))
    return font(size)


# ---------- drawing helpers (all coordinates in 1x units) ---------------------------------

def s(*v):
    return tuple(int(round(x * S)) for x in v)


def rrect(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle(s(*box), radius=int(r * S), fill=fill, outline=outline, width=int(width * S))


def text(d, x, y, value, size=13, color=INK, weight="regular", anchor="la", f=None):
    d.text(s(x, y), value, font=f or font(size, weight), fill=color, anchor=anchor)


def tw(value, size=13, weight="regular", f=None):
    return (f or font(size, weight)).getlength(value) / S


def fit(value, max_w, size=13, weight="regular", f=None):
    if tw(value, size, weight, f) <= max_w:
        return value
    while value and tw(value + "…", size, weight, f) > max_w:
        value = value[:-1]
    return value + "…"


def wrap(value, max_w, size=13, weight="regular"):
    lines, line = [], ""
    for word in value.split():
        trial = f"{line} {word}".strip()
        if tw(trial, size, weight) <= max_w:
            line = trial
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def hex_rgb(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def gradient(w, h):
    img = Image.new("RGB", (w, h))
    stops = [hex_rgb(c) for c in GRAD] if len(GRAD) > 1 else [hex_rgb(GRAD[0])] * 2
    px = img.load()
    seg = len(stops) - 1
    for x in range(w):
        t = x / max(1, w - 1)
        k = min(seg - 1, int(t * seg))
        a, b, u = stops[k], stops[k + 1], t * seg - k
        col = tuple(int(a[i] + (b[i] - a[i]) * u) for i in range(3))
        for y in range(h):
            px[x, y] = col
    return img


def paste_gradient(img, box, radius=None, polygon=None):
    x0, y0, x1, y1 = s(*box)
    g = gradient(x1 - x0, y1 - y0)
    mask = Image.new("L", g.size, 0)
    md = ImageDraw.Draw(mask)
    if polygon:
        md.polygon([(px - x0, py - y0) for px, py in polygon], fill=255)
    else:
        md.rounded_rectangle((0, 0, g.size[0] - 1, g.size[1] - 1), radius=int(radius * S), fill=255)
    img.paste(g, (x0, y0), mask)


@lru_cache(maxsize=32)
def asset(name, size):
    p = BASE / "assets" / name
    if not p.is_file():
        return None
    with Image.open(p) as im:
        im = im.convert("RGBA").resize((int(size * S), int(size * S)), Image.Resampling.LANCZOS)
    return im


def rounded(im, radius):
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, im.size[0] - 1, im.size[1] - 1), radius=int(radius * S), fill=255)
    out = im.copy()
    out.putalpha(Image.composite(im.getchannel("A"), mask, mask))
    return out


def mark(img, x, y, size):
    im = asset("mark.png", size)
    if im is None:
        paste_gradient(img, (x, y, x + size, y + size), radius=size / 4)
        return
    img.paste(im, s(x, y), im)


def logo(img, d, x, y, size, slug, fallback, color="#6f7277"):
    im = asset(f"logos/{slug}.png", size) if slug else None
    if im is not None:
        im = rounded(im, size / 4.5)
        img.paste(im, s(x, y), im)
    else:
        rrect(d, (x, y, x + size, y + size), size / 4.5, fill=color)
        text(d, x + size / 2, y + size / 2, fallback[:1], size * 0.45, "#ffffff", "bold", anchor="mm")


def chip(d, x, y, label, fg, bg, size=11, weight="medium", pad=9, h=22, outline=None):
    w = tw(label, size, weight) + 2 * pad
    rrect(d, (x, y, x + w, y + h), h / 2, fill=bg, outline=outline)
    text(d, x + pad, y + h / 2, label, size, fg, weight, anchor="lm")
    return w


def check(d, cx, cy, r, color, bg=None):
    if bg:
        d.ellipse(s(cx - r, cy - r, cx + r, cy + r), fill=bg)
    d.line([s(cx - r * 0.45, cy)[0:2], s(cx - r * 0.1, cy + r * 0.35)[0:2], s(cx + r * 0.5, cy - r * 0.35)[0:2]],
           fill=color, width=max(2, int(1.6 * S)), joint="curve")


def cursor(d, x, y, pressed=False):
    pts = [(0, 0), (0, 17), (4.5, 13), (8, 20.5), (11, 19), (7.5, 12), (13, 12)]
    sc = 0.9 if pressed else 1.0
    poly = [s(x + px * sc, y + py * sc) for px, py in pts]
    d.polygon(poly, fill=INK, outline="#ffffff", width=int(1.4 * S))


def ease(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def shown(t, start):
    return t >= start


def rise(t, start, dist=8, dur=0.28):
    return dist * (1 - ease((t - start) / dur))


# ---------- static canvas -----------------------------------------------------------------

def static_canvas(sc):
    img = Image.new("RGB", (W * S, H * S), BG)
    d = ImageDraw.Draw(img)
    for gx in range(12, W, 24):
        for gy in range(12, H, 24):
            d.ellipse(s(gx - 0.9, gy - 0.9, gx + 0.9, gy + 0.9), fill=DOT)
    # card shadows
    shadow = Image.new("L", img.size, 0)
    sd = ImageDraw.Draw(shadow)
    for x in (LX, RX):
        sd.rounded_rectangle(s(x, CY + 6, x + CW, CY + CH + 6), radius=18 * S, fill=46)
    shadow = shadow.filter(ImageFilter.GaussianBlur(14 * S))
    img.paste(Image.new("RGB", img.size, "#9aa0ad"), (0, 0), shadow)
    d = ImageDraw.Draw(img)
    for x in (LX, RX):
        rrect(d, (x, CY, x + CW, CY + CH), 18, fill=CARD, outline=BORDER)
    # top bar
    mark(img, 32, 13, 34)
    d = ImageDraw.Draw(img)
    brand = sc["theme"]["name"]
    text(d, 72, 30, brand, 20, INK, "semibold", anchor="lm")
    sep = 72 + tw(brand, 20, "semibold") + 14
    d.line(s(sep, 20, sep, 40), fill=BORDER, width=S)
    text(d, sep + 14, 30, sc["title"], 15, MUTED, "medium", anchor="lm")
    bw = tw(sc["badge"], 11, "medium") + 22
    rrect(d, (W - 32 - bw, 18, W - 32, 42), 12, fill=CARD, outline=BORDER)
    text(d, W - 32 - bw + 11, 30, sc["badge"], 11, MUTED, "medium", anchor="lm")
    # card headers
    chip(d, LX + 24, CY + 20, sc["left_tag"], MUTED, "#f1f2f4")
    text(d, LX + 24, CY + 52, sc["left_title"], 19, INK, "semibold")
    gw = tw(sc["right_tag"], 11, "semibold") + 18
    paste_gradient(img, (RX + 24, CY + 20, RX + 24 + gw, CY + 42), radius=11)
    d = ImageDraw.Draw(img)
    text(d, RX + 33, CY + 31, sc["right_tag"], 11, "#ffffff", "semibold", anchor="lm")
    text(d, RX + 24, CY + 52, sc["right_title"], 19, INK, "semibold")
    for x in (LX, RX):
        d.line(s(x + 1, CY + 86, x + CW - 1, CY + 86), fill=LINE, width=S)
    text(d, RX + CW - 24, CY + 28, ui(sc)["counter"], 11, SOFT, "medium", anchor="ra")
    return img


# ---------- per-frame content -------------------------------------------------------------

def timeline(sc):
    jobs = len(sc["jobs"])
    clicks = [3.0 + 1.0 * i for i in range(sc["approve"])]
    end = max(6.4, (clicks[-1] if clicks else 4) + 1.4)
    if sc.get("left_blocks"):
        end = max(end, blocks_layout(sc)[1] + 1.0)
    return {"jobs": [0.9 + 0.3 * i for i in range(jobs)], "clicks": clicks,
            "toast": clicks[-1] + 0.6 if clicks else 4.0, "end": end}


def left_panel(img, d, sc, t):
    x0, inner = LX + 24, CW - 48
    # user prompt bubble, typed
    lines = wrap(sc["prompt"], 440, 13)
    total = sum(len(l) for l in lines)
    n = int(total * ease((t - 0.2) / 1.3)) if t > 0.2 else 0
    if t >= 0.2:
        bw = max(tw(l, 13) for l in lines) + 28
        bh = 20 * len(lines) + 18
        bx = LX + CW - 24 - bw
        rrect(d, (bx, CY + 102, bx + bw, CY + 102 + bh), 14, fill=INK)
        left = n
        for i, l in enumerate(lines):
            part = l[:max(0, left)]
            left -= len(l)
            text(d, bx + 14, CY + 112 + 20 * i, part, 13, "#ffffff")
    y = CY + 102 + 20 * len(lines) + 34
    # skill 1
    if shown(t, 1.8):
        w = chip(d, x0, y, "linkedin-search-filters", VIOLET, VIOLET_SOFT, 11, "semibold", pad=10)
        if t >= 2.1:
            check(d, x0 + w + 12, y + 11, 8, "#ffffff", GREEN)
    y += 32
    if shown(t, 2.2):
        dy = rise(t, 2.2)
        rrect(d, (x0, y + dy, x0 + inner, y + 30 + dy), 8, fill="#f6f7f9", outline=LINE)
        text(d, x0 + 10, y + 15 + dy, fit(sc["keywords"], inner - 20, f=mono(11.5)), color=INK, anchor="lm", f=mono(11.5))
    y += 40
    cx = x0
    for i, label in enumerate(sc["filters"]):
        st = 2.6 + 0.06 * i
        w = tw(label, 11, "medium") + 18
        if cx + w > x0 + inner:
            break
        if shown(t, st):
            chip(d, cx, y + rise(t, st, 5), label, LI_BLUE, CARD, 11, "medium", outline="#bcd6f2")
        cx += w + 6
    y += 34
    for i, (loc, url) in enumerate(sc["searches"]):
        st = 3.1 + 0.3 * i
        if shown(t, st):
            dy = rise(t, st)
            rrect(d, (x0, y + dy, x0 + inner, y + 32 + dy), 9, fill=CARD, outline=BORDER)
            rrect(d, (x0 + 8, y + 7 + dy, x0 + 26, y + 25 + dy), 4, fill=LI_BLUE)
            text(d, x0 + 17, y + 16 + dy, "in", 10, "#ffffff", "bold", anchor="mm")
            text(d, x0 + 36, y + 16 + dy, loc, 12.5, INK, "semibold", anchor="lm")
            text(d, x0 + 140, y + 16 + dy, fit(url, inner - 220, 11), 11, SOFT, anchor="lm")
            text(d, x0 + inner - 12, y + 16 + dy, "Open ↗", 11.5, LI_BLUE, "semibold", anchor="rm")
        y += 38
    y += 8
    if shown(t, 4.0):
        w = chip(d, x0, y, "job-search-tracker", VIOLET, VIOLET_SOFT, 11, "semibold", pad=10)
        if t >= 4.3:
            check(d, x0 + w + 12, y + 11, 8, "#ffffff", GREEN)
    y += 30
    for i, row in enumerate(sc["follow_ups"]):
        action, company, kind = row["action"], row["company"], row["kind"]
        st = 4.4 + 0.22 * i
        if shown(t, st):
            dy = rise(t, st, 5)
            yy = y + 12 + dy
            d.ellipse(s(x0 + 2, yy - 4, x0 + 10, yy + 4), fill=STATUS[kind])
            text(d, x0 + 20, yy, action, 12.5, INK, "semibold", anchor="lm")
            text(d, x0 + inner, yy, company, 12, MUTED, anchor="rm")
            logo(img, d, x0 + inner - tw(company, 12) - 24, yy - 8, 16, row.get("logo"), company)
            d.line(s(x0, y + 24, x0 + inner, y + 24), fill=LINE, width=S)
        y += 24
    if shown(t, 5.4):
        text(d, x0, CY + CH - 24, sc["left_footer"], 12, SOFT, "medium", anchor="lm")


def ui(sc):
    out = dict(UI)
    out.update(sc.get("right_ui") or {})
    return out


BLOCK_TIME = {"skill": 0.35, "code": 0.4, "note": 0.35}


def block_height(b, inner):
    kind = b["type"]
    if kind == "skill":
        return 32
    if kind == "code":
        return 40
    if kind == "chips":
        return 34
    if kind == "links":
        return 38 * len(b["items"]) + 2
    if kind == "rows":
        return 24 * len(b["items"]) + 8
    if kind == "note":
        return 18 * len(wrap(b["text"], inner, 12)) + 8
    raise ValueError(f"unknown left block type: {kind}")


def block_duration(b):
    kind = b["type"]
    if kind == "chips":
        return 0.3 + 0.06 * len(b["items"])
    if kind == "links":
        return 0.3 * len(b["items"]) + 0.1
    if kind == "rows":
        return 0.22 * len(b["items"]) + 0.1
    return BLOCK_TIME[kind]


def blocks_layout(sc):
    """Start time and y of each left block; raises if the stack overflows the card."""
    inner = CW - 48
    lines = wrap(sc["prompt"], 440, 13)
    if len(lines) > 3:
        raise ValueError("prompt wraps to more than 3 lines in the GIF; shorten it")
    y = CY + 102 + 20 * len(lines) + 34
    t = 1.8
    out = []
    for b in sc["left_blocks"]:
        out.append((t, y))
        y += block_height(b, inner)
        t += block_duration(b)
    if y > CY + CH - 40:
        raise ValueError(f"left_blocks overflow the card by {int(y - (CY + CH - 40))}px; drop rows or blocks")
    return out, t


def left_blocks_panel(img, d, sc, t):
    x0, inner = LX + 24, CW - 48
    lines = wrap(sc["prompt"], 440, 13)
    total = sum(len(l) for l in lines)
    n = int(total * ease((t - 0.2) / 1.3)) if t > 0.2 else 0
    if t >= 0.2:
        bw = max(tw(l, 13) for l in lines) + 28
        bh = 20 * len(lines) + 18
        bx = LX + CW - 24 - bw
        rrect(d, (bx, CY + 102, bx + bw, CY + 102 + bh), 14, fill=INK)
        left = n
        for i, l in enumerate(lines):
            part = l[:max(0, left)]
            left -= len(l)
            text(d, bx + 14, CY + 112 + 20 * i, part, 13, "#ffffff")
    layout, end = blocks_layout(sc)
    for b, (st, y) in zip(sc["left_blocks"], layout):
        kind = b["type"]
        if kind == "skill":
            if shown(t, st):
                w = chip(d, x0, y, b["name"], VIOLET, VIOLET_SOFT, 11, "semibold", pad=10)
                if t >= st + 0.3:
                    check(d, x0 + w + 12, y + 11, 8, "#ffffff", GREEN)
        elif kind == "code":
            if shown(t, st):
                dy = rise(t, st)
                rrect(d, (x0, y + dy, x0 + inner, y + 30 + dy), 8, fill="#f6f7f9", outline=LINE)
                text(d, x0 + 10, y + 15 + dy, fit(b["text"], inner - 20, f=mono(11.5)), color=INK, anchor="lm",
                     f=mono(11.5))
        elif kind == "chips":
            cx = x0
            for i, label in enumerate(b["items"]):
                cs = st + 0.06 * i
                w = tw(label, 11, "medium") + 18
                if cx + w > x0 + inner:
                    break
                if shown(t, cs):
                    chip(d, cx, y + rise(t, cs, 5), label, LI_BLUE, CARD, 11, "medium", outline="#bcd6f2")
                cx += w + 6
        elif kind == "links":
            icon, color = b.get("icon", "in"), b.get("color", LI_BLUE)
            for i, (label, url) in enumerate(b["items"]):
                ls = st + 0.3 * i
                yy = y + 38 * i
                if shown(t, ls):
                    dy = rise(t, ls)
                    rrect(d, (x0, yy + dy, x0 + inner, yy + 32 + dy), 9, fill=CARD, outline=BORDER)
                    rrect(d, (x0 + 8, yy + 7 + dy, x0 + 26, yy + 25 + dy), 4, fill=color)
                    text(d, x0 + 17, yy + 16 + dy, icon[:2], 10, "#ffffff", "bold", anchor="mm")
                    text(d, x0 + 36, yy + 16 + dy, fit(label, 150, 12.5, "semibold"), 12.5, INK, "semibold",
                         anchor="lm")
                    text(d, x0 + 196, yy + 16 + dy, fit(url, inner - 270, 11), 11, SOFT, anchor="lm")
                    text(d, x0 + inner - 12, yy + 16 + dy, b.get("cta", "Open ↗"), 11.5, color, "semibold",
                         anchor="rm")
        elif kind == "rows":
            for i, row in enumerate(b["items"]):
                rs = st + 0.22 * i
                yy0 = y + 24 * i
                if shown(t, rs):
                    dy = rise(t, rs, 5)
                    yy = yy0 + 12 + dy
                    d.ellipse(s(x0 + 2, yy - 4, x0 + 10, yy + 4), fill=STATUS.get(row.get("kind", "info"), LI_BLUE))
                    right = row.get("right", "")
                    rw = tw(right, 12) + (24 if row.get("logo") else 0)
                    text(d, x0 + 20, yy, fit(row["text"], inner - rw - 36, 12.5, "semibold"), 12.5, INK, "semibold",
                         anchor="lm")
                    text(d, x0 + inner, yy, right, 12, MUTED, anchor="rm")
                    if row.get("logo"):
                        logo(img, d, x0 + inner - tw(right, 12) - 24, yy - 8, 16, row["logo"], right)
                    d.line(s(x0, yy0 + 24, x0 + inner, yy0 + 24), fill=LINE, width=S)
        elif kind == "note":
            if shown(t, st):
                for i, line in enumerate(wrap(b["text"], inner, 12)):
                    text(d, x0, y + 9 + 18 * i, line, 12, MUTED, "medium", anchor="lm")
    if shown(t, end):
        text(d, x0, CY + CH - 24, sc["left_footer"], 12, SOFT, "medium", anchor="lm")


def job_button_pos(i):
    y = CY + 162 + 72 * i
    return RX + CW - 36 - 92, y + 19, RX + CW - 36, y + 45


def right_panel(img, d, sc, t, tl):
    x0, inner = RX + 24, CW - 48
    applied = sum(1 for c in tl["clicks"] if t >= c + 0.12)
    text(d, RX + CW - 24, CY + 44, f"{applied} / {sc['daily_limit']}", 20, INK, "semibold", anchor="ra")
    y = CY + 102
    if shown(t, 0.2):
        w = tw(sc["resume"], 11.5, "medium") + 40
        rrect(d, (x0, y, x0 + w, y + 26), 13, fill="#f6f7f9", outline=LINE)
        rrect(d, (x0 + 7, y + 6, x0 + 21, y + 20), 3, fill="#ef4444")
        text(d, x0 + 14, y + 13, "PDF", 5.5, "#ffffff", "bold", anchor="mm")
        text(d, x0 + 28, y + 13, sc["resume"], 11.5, INK, "medium", anchor="lm")
        if shown(t, 0.5):
            x1 = x0 + w + 8
            w2 = tw(ui(sc)["connected"], 11.5, "medium") + 34
            rrect(d, (x1, y, x1 + w2, y + 26), 13, fill=GREEN_SOFT)
            d.ellipse(s(x1 + 11, y + 9, x1 + 19, y + 17), fill=GREEN)
            text(d, x1 + 25, y + 13, ui(sc)["connected"], 11.5, GREEN, "medium", anchor="lm")
    if shown(t, 0.7):
        text(d, x0, y + 46, ui(sc)["list"], 12, MUTED, "medium", anchor="lm")
        text(d, x0 + inner, y + 46, ui(sc)["list_tag"], 12, LI_BLUE, "semibold", anchor="rm")
    for i, job in enumerate(sc["jobs"]):
        title, company, where, score = job["title"], job["company"], job["where"], job["score"]
        st = tl["jobs"][i]
        if not shown(t, st):
            continue
        dy = rise(t, st)
        jy = CY + 162 + 72 * i + dy
        rrect(d, (x0, jy, x0 + inner, jy + 64), 12, fill=CARD, outline=BORDER)
        logo(img, d, x0 + 12, jy + 12, 40, job.get("logo"), company, job.get("color", "#6f7277"))
        text(d, x0 + 64, jy + 22, title, 14, INK, "semibold", anchor="lm")
        mx = x0 + 64 + tw(title, 14, "semibold") + 8
        chip(d, mx, jy + 12, f"{score}% match", GREEN, GREEN_SOFT, 10.5, "semibold", pad=7, h=20)
        text(d, x0 + 64, jy + 44, f"{company} · {where}", 12, MUTED, anchor="lm")
        bx0, by0, bx1, by1 = job_button_pos(i)
        by0 += dy; by1 += dy
        click = tl["clicks"][i] if i < len(tl["clicks"]) else None
        if click is not None and t >= click + 0.12:
            rrect(d, (bx0, by0, bx1, by1), 13, fill=GREEN_SOFT)
            check(d, bx0 + 17, (by0 + by1) / 2, 6, GREEN)
            text(d, bx0 + 28, (by0 + by1) / 2, ui(sc)["done"], 12, GREEN, "semibold", anchor="lm")
        else:
            pressed = click is not None and click <= t < click + 0.12
            rrect(d, (bx0 + (2 if pressed else 0), by0 + (1 if pressed else 0), bx1 - (2 if pressed else 0),
                      by1 - (1 if pressed else 0)), 13, fill="#3c3e43" if pressed else INK)
            text(d, (bx0 + bx1) / 2, (by0 + by1) / 2, ui(sc)["button"], 12, "#ffffff", "semibold", anchor="mm")
    if shown(t, tl["toast"]):
        dy = rise(t, tl["toast"], 10)
        msg = ui(sc)["toast"].format(n=applied, left=sc["daily_limit"] - applied, limit=sc["daily_limit"])
        w = tw(msg, 12.5, "medium") + 56
        tx = x0 + (inner - w) / 2
        rrect(d, (tx, CY + 462 + dy, tx + w, CY + 494 + dy), 16, fill=INK)
        check(d, tx + 20, CY + 478 + dy, 8, "#ffffff", GREEN)
        text(d, tx + 36, CY + 478 + dy, msg, 12.5, "#ffffff", "medium", anchor="lm")
    if shown(t, 0.7):
        text(d, x0, CY + CH - 24, sc["right_footer"], 12, SOFT, "medium", anchor="lm")
    # cursor
    path = [(RX + CW - 160, CY + CH - 60)]
    for i in range(len(tl["clicks"])):
        bx0, by0, bx1, by1 = job_button_pos(i)
        path.append(((bx0 + bx1) / 2 + 4, (by0 + by1) / 2 + 2))
    if tl["clicks"] and t >= tl["clicks"][0] - 0.8:
        pos = path[0]
        pressed = False
        for i, c in enumerate(tl["clicks"]):
            if t >= c - 0.6:
                a, b = path[i], path[i + 1]
                u = ease((t - (c - 0.6)) / 0.5)
                pos = (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
                pressed = c <= t < c + 0.12
        if t < tl["toast"] + 0.6:
            cursor(d, pos[0], pos[1], pressed)


def frame(base, sc, t, tl):
    img = base.copy()
    d = ImageDraw.Draw(img)
    if sc.get("left_blocks"):
        left_blocks_panel(img, d, sc, t)
    else:
        left_panel(img, d, sc, t)
    right_panel(img, d, sc, t, tl)
    return img.resize((W, H), Image.Resampling.LANCZOS)


def load(scene_path):
    sc = json.loads(Path(scene_path).read_text(encoding="utf-8-sig"))
    GRAD[:] = sc["theme"]["gradient"]
    return sc


def social(scene_path, out):
    """1280x640 repository social preview: mark, brand, headline, skills."""
    sc = load(scene_path)
    img = Image.new("RGB", (W * S, H * S), BG)
    d = ImageDraw.Draw(img)
    for gx in range(12, W, 24):
        for gy in range(12, H, 24):
            d.ellipse(s(gx - 0.9, gy - 0.9, gx + 0.9, gy + 0.9), fill=DOT)
    soc = sc["social"]
    brand = sc["theme"]["name"]
    bw = 72 + tw(brand, 44, "semibold")
    bx = (W - bw) / 2
    mark(img, bx, 150, 60)
    d = ImageDraw.Draw(img)
    text(d, bx + 74, 180, brand, 44, INK, "semibold", anchor="lm")
    hl = soc["headline"]
    hw = tw(hl, 52, "bold")
    hx = (W - hw) / 2
    layer = Image.new("L", img.size, 0)
    ImageDraw.Draw(layer).text(s(hx, 250), hl, font=font(52, "bold"), fill=255)
    g = gradient(int(hw * S) + 4, int(70 * S))
    full = Image.new("RGB", img.size, BG)
    full.paste(g, s(hx, 250))
    img.paste(full, (0, 0), layer)
    d = ImageDraw.Draw(img)
    text(d, W / 2, 360, soc["sub"], 20, MUTED, "medium", anchor="mm")
    chips = soc.get("chips", [])
    widths = [tw(c, 14, "semibold") + 28 for c in chips]
    cx = (W - sum(widths) - 10 * (len(chips) - 1)) / 2
    for c, w in zip(chips, widths):
        rrect(d, (cx, 410, cx + w, 442), 16, fill=CARD, outline=BORDER)
        text(d, cx + 14, 426, c, 14, INK, "semibold", anchor="lm")
        cx += w + 10
    text(d, W / 2, 560, soc.get("foot", ""), 14, SOFT, "medium", anchor="mm")
    img = img.resize((W, H), Image.Resampling.LANCZOS)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    img.save(out, optimize=True)
    print(f"social preview -> {out}")
    return out


def render(scene_path, out_dir):
    sc = load(scene_path)
    tl = timeline(sc)
    base = static_canvas(sc)
    times = [i * FRAME for i in range(int(math.ceil(tl["end"] / FRAME)) + 1)]
    frames, durations, last = [], [], None
    for t in times:
        im = frame(base, sc, t, tl)
        raw = im.tobytes()
        if raw == last:
            durations[-1] += int(FRAME * 1000)
            continue
        frames.append(im)
        durations.append(int(FRAME * 1000))
        last = raw
    durations[-1] = HOLD_MS
    sample = Image.new("RGB", (W, H * 3))
    for k, im in enumerate((frames[0], frames[len(frames) // 2], frames[-1])):
        sample.paste(im, (0, H * k))
    palette = sample.quantize(colors=255, method=Image.Quantize.MEDIANCUT)
    pal = [im.quantize(palette=palette, dither=Image.Dither.NONE) for im in frames]
    out = Path(out_dir) / f"{sc['id']}.gif"
    out.parent.mkdir(parents=True, exist_ok=True)
    pal[0].save(out, save_all=True, append_images=pal[1:], duration=durations, loop=0, optimize=False, disposal=1)
    print(f"{sc['id']}: {len(frames)} frames, {sum(durations)} ms, {out.stat().st_size} bytes -> {out}")
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--scenes", type=Path, required=True)
    p.add_argument("--id", required=True)
    p.add_argument("--out", type=Path, help="Folder for <id>.gif")
    p.add_argument("--social", type=Path, help="Write the 1280x640 social preview PNG here instead")
    p.add_argument("--jobs", type=int, default=1, help="Accepted for compatibility; rendering is sequential")
    a = p.parse_args()
    if a.social:
        social(a.scenes / f"{a.id}.json", a.social)
    else:
        render(a.scenes / f"{a.id}.json", a.out)


if __name__ == "__main__":
    main()
