"""Build the profile on macOS with Python 3.10+ and fonttools.
The cover and the lower illustrations live in cover.webp and art/.
Run python3 scripts/render.py from this directory. No network access needed.
"""

import re
from base64 import b64encode
from functools import lru_cache
from html import escape
from math import cos, sin, sqrt
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

BLOG = "https://kuku940.github.io/"
GIT = "https://github.com/kuku940/"
ART = Path("scripts/cover.webp")
FONTS = Path("/System/Library/Fonts/Supplemental")
# Public totals from github.com/users/kuku940/contributions by calendar year.
AS_OF = "2026.12.23"
TOTALS = [94, 92, 3, 18, 56, 99, 13, 1, 13, 2, 1, 30]


@lru_cache(None)
def font(key):
    file, idx = {
        "cn": ("../Hiragino Sans GB.ttc", 2),
        "zh": ("../Hiragino Sans GB.ttc", 0),
        "heavy": ("../Avenir Next.ttc", 8),
        "bold": ("../Avenir Next.ttc", 0),
        "italic": ("../Avenir Next.ttc", 9),
        "scribble": ("Bradley Hand Bold.ttf", 0),
        "mono": ("../Menlo.ttc", 1),
        "brush": ("Brush Script.ttf", 0),
    }[key]
    tt = TTFont(FONTS / file, fontNumber=idx)
    return tt.getGlyphSet(), tt.getBestCmap(), tt["head"].unitsPerEm


@lru_cache(None)
def glyph(key, ch):
    gs, cmap, units = font(key)
    g = gs[cmap[ord(ch)]]
    pen = SVGPathPen(gs)
    g.draw(pen)
    return re.sub(r"\.0(?=\D|$)", "", pen.getCommands()), g.width, units


def text(s, x, y, size, face="cn", color=None, align=0, spacing=0, limit=None):
    # Outline individual lines so the same typesetting works in GitHub's image proxy.
    runs, pos = [], 0
    for c in s:
        family = face if face not in ("cn", "zh") or ord(c) > 127 else "bold"
        d, advance, em = glyph(family, c)
        if d:
            code = family + str(ord(c))
            defs[code] = f'<path id="{code}" d="{d}"/>'
            runs.append(
                f'<use xlink:href="#{code}" transform="translate({pos:.2f}) scale({size / em:.7f} {-size / em:.7f})"/>'
            )
        pos += size * advance / em + spacing
    pos -= spacing
    k = min(1, limit / pos) if limit else 1
    return (
        f'<g fill="{color or INK}" transform="translate({x - align * pos * k:.2f} {y}) scale({k:.4f} 1)">{"".join(runs)}</g>',
        pos * k,
    )


def t(*a, **kw):
    return text(*a, **kw)[0]


def path(d, fill="none", stroke="none", w=1, attrs=""):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" {attrs}/>'


def dot(x, y, r, color):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>'


def spark(x, y, r, color):
    return (
        f'<g transform="translate({x} {y}) scale({r / 10})">'
        + '<path d="M0 -11 Q1 -1 9 0 Q1 1 0 11 Q-1 1 -9 0 Q-1 -1 0 -11" fill="'
        + color
        + '"/>'
        + "</g>"
    )


INK = "#111e43"
CREAM = "#fff9e5"
GOLD = "#ffda38"
CORAL = "#ff6a3b"


def rect(x, y, w, h, fill, rx=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"/>'


def g(body, transform="", cls=""):
    return f'<g transform="{transform}" class="{cls}">{body}</g>'


def stroke(d, c=INK, w=3):
    return path(d, "none", c, w, 'stroke-linecap="round" stroke-linejoin="round"')


def arrow(x, y, color=INK, k=1):
    return g(stroke("M1 15L15 1M2 1H15V14", color, 2.8), f"translate({x} {y}) scale({k})")


def clip(body, w, h, r=20):
    return (
        '<clipPath id="edge">'
        + rect(0, 0, w, h, "white", r)
        + '</clipPath><g clip-path="url(#edge)">'
        + body
        + "</g>"
    )


def racing():
    # A tiny rear three-quarter view of a midnight-blue coupe.
    tip = "#4354c1"
    a = rect(0, 0, 456, 194, "#ffda50")
    a += path("M179 194L456 53V194Z", "#ffac2f")
    a += path("M456 -25L262 90L456 7ZM456 26L285 99L456 41Z", CREAM)
    a += path("M60 214L456 108V220Z", CORAL)
    a += path("M206 206L456 130V160Z", INK)
    a += path("M350 195L456 169V192Z", CREAM)
    flag = ""
    for i in range(8):
        for j in range(2):
            if (i + j) % 2 == 0:
                flag += rect(15 * i, 15 * j, 15, 15, INK)
    a += g(flag, "translate(345 26) rotate(-15) skewX(-22)")
    # Low spoiler, glasshouse, tires, racing stripes and rear panel.
    car = path("M11 87L218 84L170 99L-29 96Z", INK)
    for x, y, r in [(46, 70, 18), (124, 71, 26), (201, 65, 19)]:
        car += g(
            dot(0, 0, r, INK)
            + dot(0, 0, r * 0.63, tip)
            + dot(0, 0, r * 0.42, INK)
            + dot(2, -2, 3, CREAM),
            f"translate({x} {y}) scale(.68 1)",
        )
    car += path(
        "M6 76L8 39L37 28L84 8Q88 6 102 6L159 10L189 37L212 45L220 67L216 69Q208 38 194 51Q188 58 186 74L143 80Q141 47 122 47Q103 47 102 78L12 81Z",
        tip,
        INK,
        5,
    )
    car += path("M44 31L87 11L151 14L118 32Z", INK)
    car += path("M130 32L158 15L181 36Z", INK)
    car += path("M50 29L88 12L117 13L70 28ZM136 30L158 17L162 21L148 32Z", "#79e2f3")
    car += path("M33 37L116 37L115 42L33 44ZM139 41L190 40L155 46Z", CREAM)
    car += path("M4 42H103L95 78L7 78Z", INK)
    car += rect(10, 48, 82, 11, "#ff5741", 2)
    car += rect(12, 49, 24, 5, "#ffdf9d") + rect(66, 49, 24, 5, "#ffdf9d")
    car += rect(42, 64, 20, 7, "#ffdc5e")
    car += stroke("M13 38V27H96V37M4 28H102", INK, 6)
    car += stroke("M146 67L179 61M166 42H173", INK, 3)
    car += path("M148 70L182 64L182 69L148 75Z", "#65d9f3")
    car += path("M13 65L-45 67L-9 69L-67 78L12 73Z", CREAM)
    a += g(g(car, cls="rev"), "translate(231 85) rotate(-10) scale(.916)")
    a += stroke("M232 142l-29 5m53 8l-44 11m13 -32l-15 2", INK, 3)
    a += spark(283, 53, 12, CREAM) + spark(306, 38, 5, INK)
    return clip(a, 456, 194)


def binary():
    a = rect(0, 0, 456, 194, "#cbb9ff")
    a += path("M202 194C263 124 393 203 456 16V194Z", "#ac90ff")
    a += path("M245 194Q432 175 456 90V194Z", "#8669e6")
    a += path("M295 194Q425 181 456 146V194Z", "#6352cb")
    for x, y, r, c in [
        (250, 29, 7, INK),
        (218, 128, 9, CREAM),
        (403, 144, 10, CREAM),
        (341, 37, 5, CREAM),
        (429, 78, 4, INK),
        (269, 65, 3, INK),
        (308, 156, 4, INK),
        (366, 177, 5, CREAM),
    ]:
        a += spark(x, y, r, c)
    a += g(
        '<ellipse rx="145" ry="39" fill="none" stroke="#fff9e5" stroke-width="2.4" stroke-dasharray="14 8"/>',
        "translate(352 93) rotate(-32)",
    )
    a += g(
        '<ellipse rx="132" ry="43" fill="none" stroke="#121c43" stroke-width="2.8"/>',
        "translate(350 97) rotate(23)",
    )

    def orb(r, body, shadow):
        disk = dot(0, 0, r + 4, INK) + dot(0, 0, r, shadow)
        disk += path(
            f"M0 -{r}A{r} {r} 0 0 0 -{r * 0.8} {r * 0.6} Q{r * 0.76} {r * 1.03} {r * 0.74} -{r * 0.67} Q{r * 0.4} -{r} 0 -{r}",
            body,
        )
        disk += stroke(
            f"M-{r * 0.73} -{r * 0.25}Q-{r * 0.67} -{r * 0.53} -{r * 0.37} -{r * 0.66}", CREAM, 5
        )
        disk += dot(-r * 0.17, -r * 0.74, 2.5, CREAM)
        return disk

    a += g(g(orb(44, "#6ce3ef", "#3685df"), cls="drift"), "translate(296 119)")
    a += g(g(orb(32, "#ffe36d", "#ff8d48"), cls="rise"), "translate(399 61)")
    a += path("M258 129Q286 170 359 86Q405 31 434 49", "none", CREAM, 3)
    a += spark(347, 98, 17, CREAM) + dot(339, 14, 3, INK) + dot(430, 134, 3, CREAM)
    return clip(a, 456, 194)


def poster(game, small):
    a = racing() if game else binary()
    title, tag, action = (
        ("霓虹超车", "ARCADE", "开始游戏") if game else ("引力之间", "BINARY STARS", "定制双星")
    )
    a += t(tag, 24, 42, 21 if small else 15, "italic", spacing=1.1)
    a += t(title, 22, 99, 46 if small else 36, spacing=-1)
    a += stroke("M25 118q56 -8 121 -2", CREAM, 5)
    a += t(action, 24, 165, 30 if small else 19)
    a += arrow(157 if small else 112, 144 if small else 151, k=1.3 if small else 0.88)
    # Include half the gutter in each canvas so the outer edges line up at any width.
    return 464, 194, a if game else g(a, "translate(8 0)")


def hero(small):
    w, h = 960, 362
    img = b64encode(ART.read_bytes()).decode()
    a = f'<image width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice" xlink:href="data:image/webp;base64,{img}"/>'
    # Keep the illustrated background still. Constellations and passing meteors
    # sit on separate layers, with a static fallback for reduced motion.
    for x, y, r in [
        (505, 133, 7),
        (412, 260, 4),
        (302, 73, 5),
        (30, 246, 3),
        (230, 46, 3),
        (880, 251, 6),
        (543, 33, 4),
        (456, 100, 3),
    ]:
        a += (
            f'<g class="glow" style="animation-delay:-{x % 11 / 3:.2f}s">'
            + spark(x, y, r, GOLD)
            + "</g>"
        )
    streak = path("M0 0L84 -44L4 1Z", CREAM) + spark(0, 0, 5, GOLD)
    a += g(g(streak, cls="meteor"), "translate(430 40)")
    a += g(g(streak, cls="meteor late"), "translate(382 278) scale(.6)")
    headline = t("RoinZhang", 0, 0, 81 if small else 78, "italic", CREAM, spacing=-3, limit=405)
    a += g(headline, "translate(37 171) rotate(-4)")
    a += g(t("Hello!", 0, 0, 51 if small else 46, "scribble", GOLD), "translate(48 93) rotate(-8)")
    a += stroke("M183 51l7 -12m5 27l15 -5M165 47l-3 -12", CORAL, 5)
    a += path("M47 192Q194 165 326 180Q210 179 65 200Z", GOLD)
    if small:
        a += t("我是不卜", 45, 252, 43, "cn", CREAM)
        a += t("逛逛博客", 46, 317, 34, "cn", GOLD) + arrow(201, 288, GOLD, 1.65)
    else:
        a += t("我是不卜。写 Java，也在网页里飙车。", 46, 237, 21, "cn", CREAM, limit=367)
        a += t("逛逛博客", 46, 300, 20, "cn", GOLD) + arrow(138, 283, GOLD)
        a += t("kuku940.github.io", 179, 300, 17, "mono", "#bddcfc")
    return w, h, clip(a, w, h, 24)


def lab_art():
    # Hand-built isometric blocks. A data packet travels through the circuit.
    a = stroke("M0 81H64L113 42H241L288 80H395M5 105H94L151 64H215L277 110H383", "#89c8b6", 3)
    a += stroke("M105 9L165 57L211 91L265 138M330 8L240 72L184 112H98", "#89c8b6", 3)
    for x, y in [(4, 81), (383, 110), (331, 8), (110, 9), (96, 112), (266, 138)]:
        a += dot(x, y, 5, INK) + dot(x, y, 2, CREAM)
    a += g(g(dot(0, 0, 6, CORAL), cls="pulse"), "translate(0 81)")

    def module(x, y, top, left, right, lift=False):
        box = path("M0 0L37 -20L74 0V40L37 60L0 40Z", left, INK, 4)
        box += path("M37 20L74 0V40L37 60Z", right, INK, 3)
        box += path("M0 0L37 -20L74 0L37 20Z", top, INK, 3)
        box += stroke("M8 21L26 31M8 29L26 39", INK, 3) + dot(62, 25, 4, INK)
        return g(g(box, cls="rise" if lift else ""), f"translate({x} {y})")

    a += module(71, 49, "#fffde8", "#ffb933", "#ff762b")
    a += module(244, 45, "#fffde8", "#8fa5ff", "#5b67d1")
    a += module(152, 76, "#f9ffef", "#71e2ca", "#33b2bc")
    a += module(152, 34, "#fffde8", "#77e0ec", "#438ae1", True)
    return a + spark(141, 17, 10, CORAL) + spark(249, 18, 7, INK)


def lab(small):
    if small:
        w, h = 480, 156
        a = rect(0, 0, w, h, "#aff1d9") + g(lab_art(), "translate(264 37) scale(.615)")
        a += t("架构实验室", 20, 46, 29) + arrow(187, 23, k=1.3)
        a += t("把线程池的队列加倍，", 20, 91, 21, "zh") + t("任务会更快完成吗？", 20, 126, 21, "zh")
    else:
        w, h = 936, 156
        a = rect(0, 0, w, h, "#aff1d9") + g(lab_art(), "translate(539 9)")
        a += t("架构实验室", 30, 65, 33) + arrow(218, 43, k=1.22)
        a += t("给线程池多加四个排队名额，猜猜有几份报表能按时交？", 31, 112, 18, "zh", limit=497)
    return w, h, clip(a, w, h)


def artwork(name, x, y, width, height):
    """Place a local illustration with its own viewBox inside a README image."""
    svg = (Path("scripts/art") / f"{name}.svg").read_text().strip()
    return svg.replace("<svg ", f'<svg x="{x}" y="{y}" width="{width}" height="{height}" ', 1)


def heading(name, small, dark):
    w = 480 if small else 936
    title, link = {
        "journal": ("从笔记本里挑了几页", "全部文章"),
        "projects": ("开源作品", "全部仓库"),
    }[name]
    more = "#b7c8f4" if dark else "#3c5191"
    a = artwork(name, 2, 12, 36, 36)
    a += t(title, 48, 39, 25, "cn", CREAM if dark else INK)
    a += t(link, w - 32, 37, 19 if small else 17, "cn", more, 1)
    a += arrow(w - 21, 23, more, 0.9)
    return w, 59, a


def tile(a, height, small, right):
    # Desktop pairs share a 16-unit gutter. Narrow pictures stack at full width.
    card = clip(a, 460, height, 19)
    if small:
        return 460, height + (0 if right else 14), card
    return 468, height, g(card, "translate(8 0)") if right else card


def article(agent, small):
    if agent:
        label, lines = "AI AGENT", ("查物流超时了，Agent", "该重试还是停下？")
        a = rect(0, 0, 460, 196, "#d7cbff") + artwork("timeout", 255, 0, 208, 196)
        marker = "#8667f5"
    else:
        label, lines = "JAVA", ("队列加倍，线程池", "为什么反而更慢？")
        a = rect(0, 0, 460, 196, "#ffe19a") + artwork("queue", 244, 0, 216, 196)
        marker = "#ff7543"
    tag, width = text(label, 26, 52, 18 if small else 17, "italic", spacing=0.75)
    a += tag + arrow(37 + width, 39, k=0.8)
    for line, y in zip(lines, [96, 134]):
        a += t(line, 26, y, 27, spacing=-0.45, limit=260)
    a += path("M26 147Q91 137 173 147C145 146 68 147 33 151Z", marker)
    return tile(a, 196, small, agent)


def project(chat, small, dark):
    if chat:
        title, subtitle, tags = "im", "从私聊到群聊", ["Netty"]
        art = artwork("chat", 234, 0, 226, 160)
        colors = (
            ("#152c48", "#a7d6ff", "#e2f0ff", "#213f62", "#8cc3ff")
            if dark
            else ("#e1eeff", "#245899", "#1d3459", "#c6dff9", "#447bca")
        )
    else:
        title, subtitle, tags = "mini-spring", "手写容器和方法拦截", ["IoC", "AOP"]
        art = artwork("container", 245, 0, 215, 160)
        colors = (
            ("#103136", "#93f1d2", "#e0f5ef", "#1c4847", "#77e1ba")
            if dark
            else ("#dbf7ee", "#146354", "#142f39", "#bbe9d8", "#3c9f84")
        )
    bg, tint, body, chip, dust = colors
    a = rect(0, 0, 460, 160, bg)
    a += art.replace("var(--dust)", dust).replace("var(--tint)", tint)
    name, width = text(title, 26, 53, 33, "italic", tint, spacing=-1)
    a += name + arrow(40 + width, 34, tint, 1.12)
    a += t(subtitle, 26, 87, 20 if small else 19, "zh", body)
    x = 26
    for tag in tags:
        label, width = text(tag, x + 10, 125, 16 if small else 15, "bold", tint)
        a += rect(x, 106, round(width + 20), 26, chip, 7) + label
        x += round(width + 28)
    return tile(a, 160, small, chat)


# Highlight, midtone, shadow, and axial tilt for successive worlds.
WORLDS = [
    ("#fff5b9", "#ffc658", "#ff8244", -24),
    ("#d3fff1", "#56dbcc", "#2392b8", 19),
    ("#eedfff", "#ba94fa", "#8756cd", -10),
    ("#fff3cb", "#ff9a68", "#f06659", -25),
    ("#dff8ff", "#76c7ff", "#5271e2", 15),
    ("#fff7ba", "#ffcc58", "#f78a39", -22),
    ("#e1fff8", "#77efc1", "#4aadb1", -17),
    ("#ffddb9", "#ff9c7a", "#f46757", 24),
    ("#ffedff", "#bba2ff", "#7759e0", 27),
    ("#edffff", "#65d7fb", "#4591ec", 5),
    ("#f6ffda", "#74e9b5", "#30b3a0", -9),
    ("#fff7c8", "#ffb168", "#fa7246", -26),
]


def planet(i, radius, ring):
    light, mid, shadow, tilt = WORLDS[i % len(WORLDS)]
    defs[f"world{i}"] = (
        f'<radialGradient id="world{i}" cx=".3" cy=".22" r=".82">'
        f'<stop stop-color="{light}"/><stop offset=".52" stop-color="{mid}"/>'
        f'<stop offset="1" stop-color="{shadow}"/></radialGradient>'
    )
    defs["globe"] = '<clipPath id="globe"><circle r="20"/></clipPath>'
    a = ""
    if ring:
        a += f'<ellipse rx="32" ry="7.2" fill="none" stroke="{light}" stroke-width="2.8"/>'
    a += dot(0, 0, 20, f"url(#world{i})")
    if ring or radius > 14:
        detail = path(
            "M-21-14Q0-9 21-15V-8Q0-4-21-10ZM-20-5Q3-1 21-6v3Q0 1-20-2ZM-20 7Q1 12 20 6v7Q0 17-20 11Z",
            light,
            attrs='opacity=".45"',
        ) + path("M-19-9Q-6-5 6-8m-3 12Q12 4 22 1", "none", shadow, 2.2, 'opacity=".46"')
    else:
        detail = dot(-8, 7, 4.5, shadow) + dot(8, -8, 3.2, shadow) + dot(0, 12, 2, shadow)
        detail = f'<g opacity=".48">{detail}</g>'
    detail += path("M6-19C23 0 3 22-17 10Q-5 29 12 18T19-8Z", shadow, attrs='opacity=".33"')
    detail += stroke("M-13-10q4-5 12-6", "#fff9dd", 2.5)
    a += f'<g clip-path="url(#globe)">{detail}</g>'
    if ring:
        a += stroke("M-32 0A32 7.2 0 0 0 32 0", light, 2.8)
    return g(a, f"rotate({tilt}) scale({radius / 20:.4f})")


def chart(small):
    w, row_height, rows = (480, 151, 2) if small else (936, 197, 1)
    header = 60
    h = header + row_height * rows
    defs["night"] = """
    <linearGradient id="night" x2="1" y2="1">
      <stop stop-color="#071636"/><stop offset=".58" stop-color="#091a46"/><stop offset="1" stop-color="#102557"/>
    </linearGradient>
    <radialGradient id="horizon" cx=".9" cy="1.1" r=".6">
      <stop stop-color="#235395"/><stop offset="1" stop-color="#235395" stop-opacity="0"/>
    </radialGradient>"""
    a = rect(0, 0, w, h, "url(#night)") + rect(0, 0, w, h, "url(#horizon)")
    if small:
        a += "<style>#shooting-stars{display:none}</style>"
    a += artwork("sky", 0, 0, w, h)
    a += artwork("saturn", 21, 19, 40, 35)
    a += t("GitHub 贡献轨迹", 70, 45, 24, "cn", CREAM)
    a += t("截至 " + AS_OF, w - 23, 42, 17 if small else 15, "zh", "#bccbeb", 1)

    # The flight path is decorative. Contribution counts determine planet size.
    scale = 0.72 if small else 1.08
    rocket_x, rocket_y = w - (44 if small else 66), h - row_height * 0.60
    per_row = (len(TOTALS) + rows - 1) // rows
    for row in range(rows):
        start = row * per_row
        counts = TOTALS[start : start + per_row]
        last_row = row == rows - 1
        top = header + row_height * row
        reserve = (95 if small else 143) if last_row else 0
        step = (w - reserve - 12) / len(counts)
        amp = row_height * (0.086 if small else 0.104)
        marks = ""
        previous = None
        for j, count in enumerate(counts):
            i = start + j
            phase = (j + 0.66 + row * 2) * 1.075
            x = round(9 + (j + 0.5) * step)
            y = round(top + row_height * 0.48 - sin(phase) * amp)
            slope = -cos(phase) * amp * 1.075
            if previous is None:
                route = f"M-5 {y - slope:.1f}Q{x / 2} {y - slope / 2:.1f} {x} {y}"
            else:
                px, py, ps = previous
                route += f"C{px + step / 3:.1f} {py + ps / 3:.1f} {x - step / 3:.1f} {y - slope / 3:.1f} {x} {y}"
            previous = x, y, slope
            radius = min(1, step / 62) * (5.6 + 1.63 * sqrt(count))
            ring = i in (0, 5, len(TOTALS) - 1)
            marks += g(planet(i, radius, ring), f"translate({x} {y})")
            marks += t(
                str(count),
                x,
                y - round(max(12, radius)) - 9,
                19,
                "heavy",
                "#ffe199" if ring else CREAM,
                0.5,
            )
            marks += t(
                str(2015 + i),
                x,
                top + row_height - 24,
                17 if small else 15,
                "bold",
                "#c6d9f3",
                0.5,
            )
        if last_row:
            route += f"Q{rocket_x - 67 * scale:.1f} {rocket_y + 64 * scale:.1f} {rocket_x - 27 * scale:.1f} {rocket_y + 45 * scale:.1f}"
        else:
            route += f"Q{w - 3} {y + slope / 2:.1f} {w + 10} {y + slope:.1f}"
        a += path(
            route,
            "none",
            "#ffd481",
            1.85,
            'opacity=".86" stroke-linecap="round" stroke-dasharray="3.3 5.1"',
        )
        a += marks
    pilot = artwork("pilot", -65, -84, 130, 168)
    a += g(pilot, f"translate({rocket_x} {rocket_y:.1f}) scale({scale})")
    return w, h, clip(a, w, h)


STYLE = """<style>
@media (prefers-reduced-motion:no-preference){
  .glow{animation:glimmer 1.8s ease-in-out infinite alternate}
  .meteor{animation:pass 7s ease-in-out infinite;opacity:0}
  .late{animation-delay:-3s}
  .rise{animation:up 2.8s ease-in-out infinite alternate}
  .drift{animation:down 2.8s ease-in-out infinite alternate}
  .rev{animation:drive 4s ease-in-out infinite}
  .pulse{animation:send 3s linear infinite}
  @keyframes glimmer{to{opacity:.1}}
  @keyframes pass{0%{transform:translate(60px,-30px)}4%{opacity:1}13%,100%{opacity:0;transform:translate(-109px,57px)}}
  @keyframes up{to{transform:translateY(-8px)}}
  @keyframes down{to{transform:translateY(5px)}}
  @keyframes drive{0%,100%{transform:translateX(0)}30%{transform:translateX(-11px)}46%,68%{transform:translateX(10px)}}
  @keyframes send{0%{transform:translate(0,0)}22%{transform:translate(64px,0)}38%{transform:translate(113px,-39px)}62%{transform:translate(241px,-39px)}78%{transform:translate(288px,-1px)}100%{transform:translate(395px,-1px)}}
}
</style>"""


def render(key, fn, small=False, dark=False):
    global defs
    defs = {}
    w, h, a = fn(small, dark)
    styles = STYLE if any(f'class="{name}' in a for name in ["glow", "rev", "rise", "pulse"]) else ""
    doc = (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
        + styles
        + "<defs>"
        + "".join(defs.values())
        + "</defs>"
        + a
        + "</svg>\n"
    )
    url = "assets/" + key + ("-narrow" if small else "") + ("-night" if dark else "") + ".svg"
    Path(url).write_text(doc)
    return "./" + url


def block(key, fn, alt, url=None, theme=False, half=False, loop=None, stack=False):
    items = []
    if theme:
        items.append(("(max-width: 650px) and (prefers-color-scheme: dark)", True, True))
    items.append(("(max-width: 650px)", True, False))
    if theme:
        items.append(("(prefers-color-scheme: dark)", False, True))
    html = "<picture>"
    if loop:
        # Keep the original, responsive SVGs for visitors who prefer reduced motion.
        html += f'<source media="(max-width: 650px) and (prefers-reduced-motion: reduce)" srcset="{render(key, fn, True)}">'
        html += f'<source media="(prefers-reduced-motion: reduce)" srcset="{render(key, fn)}">'
        html += f'<source media="(max-width: 650px)" srcset="./assets/{loop}-narrow.gif">'
        html += f'<img width="100%" alt="{escape(alt)}" src="./assets/{loop}.gif"></picture>'
        return f'<a href="{url}">{html}</a>'
    for media, small, dark in items:
        width = ' width="100%"' if small and stack else ""
        html += f'<source media="{media}"{width} srcset="{render(key, fn, small, dark)}">'
    html += f'<img width="{50 if half else 100}%" alt="{escape(alt)}" src="{render(key, fn)}"></picture>'
    if url:
        html = f'<a href="{url}">{html}</a>'
    return html


def build():
    groups = [
        [
            block(
                "takeoff",
                lambda s, d: hero(s),
                "你好，我是 RoinZhang（不卜）。写 Java，也在网页里飙车。逛逛我的博客",
                BLOG,
                loop="typing",
            )
        ],
        [
            block(
                "arcade",
                lambda s, d: poster(True, s),
                "霓虹超车 · 开始游戏",
                BLOG + "games/neon-overpass/",
                half=True,
            )
            + block(
                "orbits",
                lambda s, d: poster(False, s),
                "引力之间 · 定制双星",
                BLOG + "binary/",
                half=True,
            )
        ],
        [
            block(
                "systems",
                lambda s, d: lab(s),
                "架构实验室 · 给线程池多加四个排队名额，猜猜有几份报表能按时交？",
                BLOG + "labs/thread-pool/",
            )
        ],
        [
            block(
                "journal",
                lambda s, d: heading("journal", s, d),
                "从笔记本里挑了几页 · 全部文章",
                BLOG + "archives/",
                theme=True,
            ),
            block(
                "queue",
                lambda s, d: article(False, s),
                "Java · 队列加倍，线程池为什么反而更慢？",
                BLOG + "2026/12/16/thread-pool/",
                half=True,
                stack=True,
            )
            + block(
                "timeout",
                lambda s, d: article(True, s),
                "AI Agent · 查物流超时了，Agent 该重试还是停下？",
                BLOG + "2026/12/16/react-agent/",
                half=True,
                stack=True,
            ),
        ],
        [
            block(
                "projects",
                lambda s, d: heading("projects", s, d),
                "开源作品 · 全部仓库",
                GIT.rstrip("/") + "?tab=repositories",
                theme=True,
            ),
            block(
                "container",
                lambda s, d: project(False, s, d),
                "mini-spring · 手写容器和方法拦截 · IoC / AOP",
                GIT + "mini-spring",
                theme=True,
                half=True,
                stack=True,
            )
            + block(
                "chat",
                lambda s, d: project(True, s, d),
                "im · 从私聊到群聊 · Netty",
                GIT + "im",
                theme=True,
                half=True,
                stack=True,
            ),
        ],
        [
            block(
                "contribution-flight",
                lambda s, d: chart(s),
                "截至 "
                + AS_OF
                + " 的历年 GitHub 贡献数 · "
                + " / ".join(f"{2015 + i} 年 {n} 次" for i, n in enumerate(TOTALS)),
            )
        ],
    ]
    Path("README.md").write_text(
        "<!-- Generated by scripts/render.py -->\n\n"
        + "\n\n".join("<p>\n  " + "\n  ".join(group) + "\n</p>" for group in groups)
        + "\n"
    )


if __name__ == "__main__":
    build()
