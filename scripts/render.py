"""Build the profile on macOS with Python 3.10+ and fonttools.
Keep the public site repo kuku940.github.io beside this checkout for its art.
Run python3 scripts/render.py from this directory. No network access needed.
"""

import itertools
import re
from base64 import b64encode
from functools import lru_cache
from html import escape
from pathlib import Path
from random import Random

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

BLOG = "https://kuku940.github.io/"
GIT = "https://github.com/kuku940/"
PUBLIC = Path("../kuku940.github.io/public")
FONTS = Path("/System/Library/Fonts/Supplemental")
# Public totals from github.com/users/kuku940/contributions by calendar year.
AS_OF = "2026.12.23"
TOTALS = [94, 92, 3, 18, 56, 99, 13, 1, 13, 2, 1, 30]


@lru_cache(None)
def font(key):
    file, idx = {
        "cn": ("Songti.ttc", 1),
        "zh": ("Songti.ttc", 6),
        "italic": ("Georgia Italic.ttf", 0),
        "roman": ("Georgia.ttf", 0),
        "display": ("Baskerville.ttc", 2),
        "sign": ("SnellRoundhand.ttc", 0),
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
        family = face if face not in ("cn", "zh") or ord(c) > 127 else "roman"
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
        f'<g fill="{color or ink}" transform="translate({x - align * pos * k:.2f} {y}) scale({k:.4f} 1)">{"".join(runs)}</g>',
        pos * k,
    )


def t(*a, **kw):
    return text(*a, **kw)[0]


def path(d, fill="none", stroke="none", w=1, attrs=""):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" {attrs}/>'


def dot(x, y, r, color):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>'


def spark(x, y, r, color, blink=False):
    return (
        f'<g transform="translate({x} {y}) scale({r / 10})">'
        + '<path d="M0 -11 Q1 -1 9 0 Q1 1 0 11 Q-1 1 -9 0 Q-1 -1 0 -11" fill="'
        + color
        + '"/>'
        + (
            f'<g class="glint" style="animation-delay:-{x % 7}s">' + dot(0, 0, 3, "#fff") + "</g>"
            if blink
            else ""
        )
        + "</g>"
    )


def arrow(x, y, k=1):
    return (
        f'<g transform="translate({x} {y}) scale({k})" stroke-linecap="round" stroke-linejoin="round">'
        + path("M0 10L10 0M1 0H10V9", "none", blue, 2)
        + "</g>"
    )


def picture(file, x, y, w, h):
    b64 = b64encode((PUBLIC / file).read_bytes()).decode()
    mime = file.split(".")[-1]
    return f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice" xlink:href="data:image/{mime};base64,{b64}"/>'


def ring(x, y, r):
    return (
        f'<g transform="translate({x} {y}) rotate(-24) scale({r / 20})">'
        + dot(0, 0, 19, blue)
        + path("M-17 -5C-55 -4 -18 13 26 4 Q42 -1 18 -5", "none", paper, 6)
        + path("M-17 -5C-55 -4 -18 13 26 4 Q42 -1 18 -5", "none", blue, 3)
        + path("M-12 -5 Q-9 -13 1 -13", "none", paper, 2.5)
        + "</g>"
    )


def header():
    x, y, w = (5, 181, W - 10) if small else (395, 12, W - 401)
    h = round(w * 0.432)
    f = 61 if small else 77
    a, width = text("RoinZhang", 0, 58 if small else 92, f, "display", spacing=-1, limit=347)
    a += dot(width + 7, 55 if small else 88, 4.6, blue)
    b = 74 if small else 115
    a += path(
        f"M2 {b}q60 5 {width * 0.47:.2f} -1T{width + 10:.2f} {b + 1}q-39 -2 -58 2Q90 {b + 8} 2 {b + 2}",
        blue,
    )
    a += t("你好，我是不卜。", 1, b + 35, 23, spacing=2)
    a += t("I write code and take notes along the way.", 1, b + 61, 16, "italic", muted)
    a += t("kuku940.github.io", 1, b + 88, 17, "italic", blue) + arrow(154, b + 76)
    a += (
        f'<rect x="{x - 5}" y="{y - 5}" width="{w + 10}" height="{h + 10}" fill="none" stroke="{line}"/>'
    )
    a += picture("orbits/" + ("night" if dark else "sky") + "-sm.webp", x, y, w, h)
    a += (
        '<g class="fly">'
        + picture("orbits/sky-ship.webp", x + w * 0.26, y + h * 0.17, w * 0.35, w * 0.23)
        + "</g>"
    )
    for u, v in [(0.12, 0.24), (0.28, 0.53), (0.7, 0.26), (0.79, 0.15), (0.93, 0.37)]:
        a += spark(int(x + w * u), int(y + h * v), 4, "#fff", True)
    a += t("Earthrise   /   BuBu", W - 1, y + h + 25, 14, "italic", muted, 1)
    return y + h + 31, a


def sprite(rows, palette, x, y, size):
    result = f'<g transform="translate({x} {y}) scale({size})" shape-rendering="crispEdges">'
    for key, color in palette.items():
        runs = [
            f"M{m.start()} {j}h{len(m[0])}v1H{m.start()}z"
            for j, row in enumerate(rows)
            for m in re.finditer(key + "+", row)
        ]
        result += path("".join(runs), color)
    return result + "</g>"


SUIT = """
.........##########........
.......##wwwwwwwwww##......
......#wwwwwwwwwwwwbb#.....
.....#wwwbbbbbbbbwwbbb#....
....#wwb##########bbbbb#...
....#wb#dddddddddd#bbwb#...
...#wb#ddlllllddddd#bwbb#..
...#wb#dlwwlddddddd#bbbb#..
..##wb#dwwldddddddd#b####..
..#bwb#dldddddddddd##wwbb#.
..#bwb#dddddddddddd##wffb#.
..#bwb#dddddddlllld##bffb#.
...#wb#dddlllllllld#b#bb#..
...#wwb############bb###...
....#wwwbbbbbbbbbbbbbb#....
.....##wwwwwwwwwwbbb##.....
.......#############ff####.
......#ffffffffffffforrrff#
.....#ww###########b#..###.
....#wwb#wwwwwwwww#bb###...
...#wwbb#wwddddwww#wwb#b#..
...#wb#b#wwlfflwb#wwbb#b#..
...#ff#b#wwllllwb#wbbb#b#..
...#bb###bbbbbbbb#ffff#b#..
....##..#wwwwwwbb#bbbb##...
........#########b####.....
........#wwww#.#wwwbb#.....
.......#wwwwb#.#wwwbb#.....
.......#bbbb#..#bbbbbb#....
.......#####...########....
""".strip().splitlines()
BOT = """
.....ff......
......#......
..#########..
.#wwwwwwwwb#.
.#w#######b#.
##b#dldld#b##
b#b#ddddd#b#b
.#bb#####bb#.
..#########..
...#wwffb#...
..#########..
..#bb#.#bb#..
..####.####..
""".strip().splitlines()


def orbit():
    base = 220 if small else 166
    a = t("落笔之前，先跑一遍。", 2, 29 if small else 51, 21, spacing=1)
    a += t("Run it first. Then write it down.", 2, 55 if small else 79, 17, "italic", muted)
    a += t("Java   /   AI Agents   /   Web", 2, 86 if small else 126, 17, "italic", blue)
    pal = {
        "w": "#f9fbff",
        "b": "#a4bdfb",
        "d": "#163265",
        "l": "#4e93ff",
        "f": "#ffab54",
        "r": "#ee663e",
        "o": "#ffdf83",
    }
    pal["#"] = "#486abe" if dark else "#253e86"
    a += sprite(SUIT, pal, W - 147, base - 150, 5)
    a += '<g class="bob">' + sprite(BOT, pal, W - 233, base - 62, 4) + "</g>"
    x = W - 354 if not small else 81
    y = base - 72
    a += ring(x, y, 23) + spark(x + 35, y - 23, 6, orange) + spark(x - 42, y + 14, 4, blue)
    for dx, dy, r in [
        (14, 91, 5),
        (165, 142, 8),
        (257, 88, 5),
        (180, 99, 3),
        (236, 37, 4),
        (315, 39, 3),
        (401, 112, 6),
        (477, 70, 4),
        (452, 129, 3),
    ]:
        if small and (dx > 310 or dy > 124):
            continue
        a += (
            f'<g class="twinkle" style="animation-delay:-{dx % 9 * 0.6:.1f}s">'
            + spark(W - dx, base - dy, r, blue)
            + "</g>"
        )
    if not small:
        a += path("M341 110L381 68L409 76L435 35", "none", line, 1.3)
        for i, j in [(341, 110), (381, 68), (409, 76), (435, 35)]:
            a += dot(i, j, 3, blue)
    a += path(
        f"M0 {base}h{W}m-195 8h126m-77 8h48m-217 -8h55m-114 0h28M13 {base + 8}h99", "none", blue, 2
    )
    return base + 20, a


def label(cn, en):
    a, width = text(cn, 0, 37, 22, spacing=3)
    b, length = text(en, width + 12, 37, 17, "italic", muted)
    start = int(width + length + 28)
    d = f"M{start} 31" + "q7 -4 14 0t14 0" * max(0, (W - start - 43) // 28)
    return 56, a + b + path(d, "none", blue, 1.7) + ring(W - 20, 30, 11) + spark(W - 36, 18, 4, orange)


def entry(num, title, desc, en, tag):
    x = 34 if small else 43
    a = t(["i.", "ii.", "iii.", "iv."][num], 1, 30, 19, "italic", blue)
    b, l = text(title, x, 30, 23, "roman" if title.isascii() else "cn")
    c, r = text(tag, W - 25, 29, 16, "italic", blue, 1)
    a += b + c + arrow(W - 12, 17)
    a += path(f"M{x + l + 15:.1f} 24H{W - r - 41:.1f}", "none", line, 1.8, 'stroke-dasharray="2 6"')
    a += t(desc, x, 60, 17, "zh", limit=W - x - 1)
    a += t(en, x, 83, 15, "italic", muted, limit=W - x - 2)
    return 96, a


def note(num, title, tag):
    x = 34 if small else 43
    a = t(f"0{num}", 1, 28, 15, "italic", blue)
    b, l = text(title, x, 28, 18, "cn", limit=W - x - (22 if small else 180))
    a += b + arrow(W - 12, 17)
    if not small:
        a += t(tag, W - 27, 28, 16, "italic", muted, 1)
        a += path(f"M{x + l + 18:.1f} 22H{W - 143}", "none", line, 1.8, 'stroke-dasharray="2 6"')
    return 45, a


def history():
    a = t("GitHub contributions", 1, 24, 17, "italic", ink)
    a += t("截至 " + AS_OF, W - 1, 24, 15, "zh", muted, 1)
    a += (
        '<defs><linearGradient id="area" x2="0" y2="1"><stop stop-color="'
        + blue
        + '" stop-opacity=".73"/><stop offset="1" stop-color="'
        + blue
        + '" stop-opacity=".04"/></linearGradient></defs>'
    )
    step = (W - 40) / (len(TOTALS) - 1)
    pts = [(round(20 + i * step), 174 - n) for i, n in enumerate(TOTALS)]
    d = f"M{pts[0][0]} {pts[0][1]}"
    for (x, y), (u, v) in itertools.pairwise(pts):
        d += f"C{(x + u) // 2} {y} {(x + u) // 2} {v} {u} {v}"
    a += path(d + "V177H20Z", "url(#area)") + path(d, "none", blue, 2)
    for i, (x, y) in enumerate(pts):
        a += dot(x, y, 3.5, blue) + dot(x, y, 1.5, paper)
        a += t(str(TOTALS[i]), x, y - 10, 14, "roman", ink, 0.5)
        if not small or i % 2 == 0 or i == len(pts) - 1:
            a += t(str(i + 2015) if not small else "’" + str(i + 15), x, 199, 14, "italic", muted, 0.5)
    return 211, a + spark(pts[5][0], 43, 7, orange)


def postcard(game):
    h = round(W * 0.51)
    a = f'<clipPath id="frame"><rect width="{W}" height="{h}" rx="6"/></clipPath><g clip-path="url(#frame)">'
    if game:
        a += picture("articles/neon-overpass.png", 0, 0, W, h)
        title, en = "霓虹超车", "Neon Overpass"
    else:
        title, en = "引力之间", "Binary Stars"
        a += '<rect width="100%" height="100%" fill="#080f28"/>'
        rng = Random(940)
        a += "<defs>"
        for key, c in [("hot", "#ff794c"), ("ice", "#4385ff")]:
            a += f'<radialGradient id="{key}"><stop stop-color="white"/><stop offset=".24" stop-color="{c}"/><stop offset=".49" stop-color="{c}" stop-opacity=".28"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
        a += "</defs>"
        a += dot(92, 139, 213, "url(#ice)").replace("<circle", '<circle opacity=".3"')
        a += dot(351, 42, 183, "url(#hot)").replace("<circle", '<circle opacity=".24"')
        for i in range(125):
            a += dot(
                rng.randint(1, W),
                rng.randint(0, h),
                rng.choice([0.4, 0.6, 0.9, 1.1]),
                rng.choice(["#658dd3", "#fff", "#edcb9f"]),
            )
        for x, y in [(50, 50), (145, 37), (345, 167), (390, 61), (210, 133), (64, 177)]:
            a += spark(x, y, 4, "#fff")
        a += f'<g transform="translate({W // 2} {h // 2}) rotate(-17)">'
        for r in [108, 146, 188]:
            a += f'<ellipse rx="{r}" ry="{r * 0.41}" fill="none" stroke="#c0d7ff" opacity=".45" stroke-width=".8"/>'
        for x, y, r, c in [(-95, 21, 27, "ice"), (95, -21, 19, "hot")]:
            a += dot(x, y, r * 4, "url(#" + c + ")") + dot(
                x, y, r, "#d9f7ff" if c == "ice" else "#ffebbd"
            )
            a += spark(x, y, r * 1.7, "white", True)
        a += "</g>"
    if small:
        return h + 76, a + "</g>" + t(title, 1, h + 50, 32) + t(
            en, 154, h + 49, 24, "italic", muted
        ) + arrow(W - 24, h + 29, 1.8)
    return h + 43, a + "</g>" + t(title, 1, h + 28, 19) + t(en, 91, h + 28, 16, "italic", muted) + arrow(
        W - 14, h + 16
    )


def footer():
    a = spark(W // 2, 23, 11, blue) + spark(W // 2 + 15, 15, 4, orange) + spark(W // 2 - 16, 29, 3, blue)
    a += t("不卜的博客，始于二〇一五年。", W / 2, 60, 16, "zh", muted, 0.5, 1.4)
    a += t("RoinZhang", W / 2, 113, 51, "sign", ink, 0.5)
    a += t("kuku940.github.io", W / 2, 146, 14, "italic", blue, 0.5)
    sky = "#243a68" if dark else "#d5e4fb"
    hills = "#405888" if dark else "#98b6ee"
    front = "#516fc2" if dark else "#526fc3"
    a += f'<g transform="translate({(W - 880) / 2} 0)">'
    a += dot(591, 196, 34, "#ffc18a") + dot(591, 196, 26, "#ff946a")
    a += path("M0 185L96 167 205 203 329 173 418 205 553 183 600 196 739 151 880 194V242H0Z", sky)
    a += path(
        "M0 199L165 184 243 208 335 192 401 197 506 226 638 186 727 208 798 180 880 192V242H0Z", hills
    )
    a += path("M0 208L137 196 223 215 338 199 472 220 591 210 703 221 817 197 880 206V242H0Z", front)
    a += (
        path("M284 207v-18h24v14Z", paper)
        + path("M281 189l15 -14 15 14Z", "#fe925b")
        + path("M293 205v-11h6v10", "#334e93")
    )
    for x, y in [(252, 210), (266, 209), (648, 217), (665, 218), (678, 220), (753, 211), (77, 204)]:
        a += path(f"M{x} {y}v-7h-7l4 -8h-3l7 -13 7 13h-3l4 8h-7v7Z", "#273f83")
    a += path("M40 152h92m45 6h49m63 3h44m282 -5h51m21 -8h99m-85 -9h40", "none", line, 2)
    return 242, a + "</g>"


STYLE = """<style>
@media (prefers-reduced-motion: no-preference) {
.fly {animation:float 5s ease-in-out infinite alternate}
.bob {animation:hover 3.1s ease-in-out infinite alternate}
.twinkle,.glint {animation:twinkle 2.5s ease-in-out infinite alternate}
@keyframes float {to {transform:translate(11px,-7px)}}
@keyframes hover {to {transform:translateY(-9px)}}
@keyframes twinkle {to {opacity:.26}}
}
</style>"""


def render(key, function, width, night):
    global W, small, dark, blue, orange, ink, muted, paper, line, defs
    W, small, dark, defs = width, width == 408, night, {}
    ink, muted, paper, line, blue, orange = (
        ("#edf3fc", "#afbed3", "#0d1117", "#516289", "#89abff", "#ffbc84")
        if night
        else ("#202733", "#516079", "#ffffff", "#a2b1cd", "#4266ed", "#ef8443")
    )
    height, data = function()
    style = STYLE if "class=" in data else ""
    content = (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {height}" width="{W}" height="{height}">'
        + style
        + "<defs>"
        + "".join(defs.values())
        + "</defs>"
        + data
        + "</svg>\n"
    )
    name = f"assets/{key}" + ("-mobile" if small else "") + ("-dark" if dark else "") + ".svg"
    Path(name).write_text(content)
    return name


def block(key, function, alt, href="", half=False):
    size = 430 if half else 880
    versions = [
        ("(max-width: 600px) and (prefers-color-scheme: dark)", 408, True),
        ("(max-width: 600px)", 408, False),
        ("(prefers-color-scheme: dark)", size, True),
    ]
    markup = "<picture>"
    for media, width, night in versions:
        url = render(key, function, width, night)
        markup += f'<source media="{media}" srcset="./{url}">'
    url = render(key, function, size, False)
    markup += f'<img width="{49 if half else 100}%" alt="{escape(alt)}" src="./{url}"></picture>'
    if href:
        markup = f'<a href="{href}">{markup}</a>'
    return markup


groups = [
    [
        block("intro", header, "RoinZhang · 你好，我是不卜。访问我的博客 kuku940.github.io", BLOG),
        block("orbit", orbit, "落笔之前，先跑一遍。Java / AI Agents / Web", BLOG + "labs/"),
    ],
    [
        block("projects", lambda: label("几件作品", "selected work"), "几件作品 · Selected work"),
        block(
            "lab",
            lambda: entry(
                0,
                "架构实验室",
                "调一调队列长度，看看哪份任务先超时。",
                "Change the queue size and see which job times out first.",
                "Interactive",
            ),
            "架构实验室 · 调一调队列长度，看看哪份任务先超时。",
            BLOG + "labs/",
        ),
        block(
            "spring",
            lambda: entry(
                1,
                "mini-spring",
                "手写 IoC 容器，再给方法加上前置和后置通知。",
                "A small Spring implementation, from IoC to AOP.",
                "Java",
            ),
            "mini-spring · 用 Java 实现 IoC 容器和 AOP 方法拦截",
            GIT + "mini-spring",
        ),
        block(
            "im",
            lambda: entry(
                2,
                "im",
                "用 Netty 写聊天程序，试试私聊、群聊和心跳检测。",
                "A Netty chat server with groups and heartbeats.",
                "Java",
            ),
            "im · 基于 Netty 的私聊、群聊和心跳检测",
            GIT + "im",
        ),
    ],
    [
        block("notes", lambda: label("写过的文章", "field notes"), "写过的文章 · Field notes"),
        block(
            "pool",
            lambda: note(1, "线程池的队列加倍，为什么反而更慢？", "Java"),
            "Java 线程池 · 队列加倍，为什么反而更慢？",
            BLOG + "2026/12/16/thread-pool/",
        ),
        block(
            "react",
            lambda: note(2, "物流查询超时，Agent 该重试还是停下？", "ReAct"),
            "ReAct · 物流查询超时，Agent 该重试还是停下？",
            BLOG + "2026/12/16/react-agent/",
        ),
    ],
    [
        block("years", lambda: label("这些年", "on GitHub"), "这些年 · On GitHub"),
        block(
            "commits",
            history,
            "截至 "
            + AS_OF
            + "，GitHub 年度贡献数 · "
            + " / ".join(f"{2015 + i} 年 {n} 次" for i, n in enumerate(TOTALS)),
        ),
    ],
    [
        block("play", lambda: label("闲时小作", "after hours"), "闲时小作 · After hours"),
        block(
            "race",
            lambda: postcard(True),
            "霓虹超车 · 浏览器赛车游戏",
            BLOG + "games/neon-overpass/",
            True,
        )
        + " "
        + block(
            "stars", lambda: postcard(False), "引力之间 · 用名字和纪念日定制双星", BLOG + "binary/", True
        ),
    ],
    [block("sign", footer, "不卜的博客，始于二〇一五年。RoinZhang", BLOG)],
]
Path("README.md").write_text(
    "<!-- Generated by scripts/render.py -->\n\n"
    + "\n\n".join("<p>\n  " + "\n  ".join(group) + "\n</p>" for group in groups)
    + "\n"
)
