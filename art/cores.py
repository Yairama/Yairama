"""One small block sample per project. Transparent, so the same file works on light and dark."""
import math
import random

from iso import Scene, shade
from mine import _hash, noise, truck

WASTE = ["#85786b", "#8f8274", "#998c7e"]
LOW, MID, ORE, HIGH, BEST, ROAD, STEEL, INK = "#a5694c", "#b8492f", "#CE422B", "#F5A623", "#ffd873", "#e0d2bd", "#8b929c", "#1c1815"
T = dict(ore=ORE, ink=INK, steel=STEEL)


def wrap(label, css, body, w=240, h=240, top=0):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {-top} {w} {h}" width="{w}" height="{h}" role="img" aria-label="{label}">\n'
            f'<style>{css}\n@media (prefers-reduced-motion:reduce){{*{{animation-play-state:paused!important}}}}</style>\n{body}\n</svg>\n')


def waste(x, y, z):
    return WASTE[int(3 * _hash(x, y, z, 2))]


def mine_rs():
    """A block model with a corner lifted off, showing the grades inside."""
    n, sc = 7, Scene(120, 44, 14, 7, 14)

    def c(x, y, z):
        d = math.dist((x, y, z * 1.1), (4.4, 4.4, 2.6)) + 1.1 * (noise(x, y, z, 1.7) - 0.5)
        return BEST if d < 1.5 else HIGH if d < 2.3 else ORE if d < 3 else MID if d < 3.5 else waste(x, y, z)

    v = {(x, y, z): c(x, y, z) for x in range(n) for y in range(n) for z in range(6) if not (x > 3 and y > 3 and z > 2)}
    sc.oy = 84
    sc.voxels(v)
    css, body = sc.svg()
    lift = Scene(120, 84, 14, 7, 14)
    lift.voxels({(x, y, z): c(x, y, z) for x in range(4, 7) for y in range(4, 7) for z in range(3, 6)})
    c2, b2 = lift.svg()
    c2 = c2.replace(".c", ".k")
    b2 = b2.replace('class="c', 'class="k')
    return wrap("A block model with one corner lifting off to show the ore grades inside.",
                css + c2 + ".up{animation:up 7s ease-in-out infinite}@keyframes up{0%,18%,100%{transform:translateY(0)}45%,75%{transform:translateY(-46px)}}",
                f'{body}<g class="up">{b2}</g>')


def vivania():
    """Dispatch: one truck, two shovels, one crusher, and a choice at every trip."""
    n, sc = 11, Scene(120, 40, 10, 5, 10)
    A, B, C = (2, 8), (8, 2), (8, 8)          # crusher, shovel, shovel
    road = {(x, 8) for x in range(2, 9)} | {(8, y) for y in range(2, 9)} | {(2 + i, 8 - i) for i in range(7)} | {(3 + i, 8 - i) for i in range(6)}
    v = {}
    for x in range(n):
        for y in range(n):
            for z in range(3):
                v[x, y, z] = ROAD if z == 2 and (x, y) in road else waste(x, y, z)
            if z == 2 and x < 2 and y < 7:
                for k in range(3, 3 + int(1 + 3 * _hash(x, y, 1))):
                    v[x, y, k] = waste(x, y, k)
    for x, y in ((9, 1), (9, 2), (10, 1), (10, 2), (10, 0), (9, 0)):
        v[x, y, 3] = HIGH if _hash(x, y) > 0.4 else ORE
    for x, y in ((9, 9), (10, 9), (9, 10), (10, 10), (10, 8)):
        v[x, y, 3] = ORE if _hash(x, y) > 0.4 else HIGH
    for z in range(3, 6):
        v[1, 9, z] = v[1, 8, z] = STEEL if z % 2 else shade(STEEL, 0.75)
    v[1, 9, 6] = ORE
    sc.oy = 58
    sc.voxels(v)
    css, body = sc.svg()
    P = {k: sc.at(x + 0.5, y + 0.5, 3) for k, (x, y) in dict(a=A, b=B, c=C).items()}
    stops = [("a", 0), ("a", 4), ("b", 24), ("b", 29), ("a", 49), ("a", 54), ("c", 73), ("c", 78), ("a", 97), ("a", 100)]
    mv = "".join(f"{pc}%{{transform:translate({P[k][0]:.0f}px,{P[k][1]:.0f}px)}}" for k, pc in stops)
    line = lambda a, b: f"M{P[a][0]:.0f} {P[a][1]:.0f}L{P[b][0]:.0f} {P[b][1]:.0f}"
    css += (f".mv{{animation:mv 14s linear infinite}}@keyframes mv{{{mv}}}"
            ".fc{animation:fc 14s step-end infinite}@keyframes fc{0%{transform:scaleX(1)}29%{transform:scaleX(-1)}54%{transform:scaleX(1)}78%{transform:scaleX(-1)}}"
            ".ld{animation:ld 14s step-end infinite}@keyframes ld{0%{opacity:0}27%{opacity:1}52%{opacity:0}76%{opacity:1}99%{opacity:0}}"
            ".r1{animation:r1 14s step-end infinite}.r2{animation:r2 14s step-end infinite}@keyframes r1{0%{opacity:1}52%{opacity:.15}}@keyframes r2{0%{opacity:.15}52%{opacity:1}}")
    body += (f'<g fill="none" stroke="{ORE}" stroke-width="3" stroke-dasharray="3 6"><path class="r1" d="{line("a", "b")}"/><path class="r2" d="{line("a", "c")}"/></g>'
             f'<g class="mv"><g class="fc">{truck(T, 0)}<path class="ld" fill="{ORE}" d="M-12 -15l5 -5h7l4 5z"/></g></g>')
    return wrap("A haul truck choosing between two shovels and returning to the crusher.", css, body, top=16)


def sam():
    """A muck pile being segmented, with the red ball that sets the scale."""
    rnd = random.Random(12)
    n, q = 34, 6
    pts = []
    while len(pts) < 34:
        p = (rnd.uniform(0, n), rnd.uniform(0, n * 0.95))
        if all(math.dist(p, o) > 3.4 + 2.2 * rnd.random() for o in pts):
            pts.append(p)
    ball = (25.5, 23.5, 3.6)
    own = {}
    for x in range(n):
        for y in range(n):
            if math.dist((x + .5, y + .5), ball[:2]) < ball[2]:
                own[x, y] = -1
                continue
            ds = sorted((math.dist((x + .5, y + .5), p) + 0.7 * noise(x, y, i, 3), i) for i, p in enumerate(pts))
            own[x, y] = ds[0][1] if ds[1][0] - ds[0][0] > 0.75 else None
    by, mask = {}, {}
    for (x, y), i in own.items():
        d = f"M{x * q} {y * q}h{q}v{q}h-{q}z"
        if i is None:
            c = "#3a332e"
        elif i == -1:
            c = "#ff8a75" if math.dist((x, y), (24, 22)) < 1.3 else "#d62f22"
        else:
            base = WASTE[i % 3]
            up, dn = own.get((x, y - 1)) != i, own.get((x, y + 1)) != i
            c = shade(base, 1.22 if up else 0.74 if dn else 1)
            mask.setdefault(i, []).append(d)
        by.setdefault(c, []).append(d)
    body = "".join(f'<path fill="{c}" stroke="{c}" stroke-width=".5" d="{"".join(d)}"/>' for c, d in by.items())
    tint = [ORE, HIGH, BEST, "#4A90E2", "#7ED321", "#BD10E0"]
    masks = "".join(f'<path class="m" style="animation-delay:{(i * 7 % len(pts)) * 0.16 - 9:.2f}s" fill="{tint[i % 6]}" d="{"".join(d)}"/>' for i, d in mask.items())
    b = "M-10 14v-24h24M190 -10h24v24M214 190v24h-24M14 214h-24v-24"
    css = ".m{opacity:.5;animation:m 9s linear infinite}@keyframes m{0%{opacity:0}6%,62%{opacity:.5}75%,100%{opacity:0}}"
    return wrap("Broken rock being outlined one fragment at a time, next to a red reference ball.", css,
                f'<g transform="translate(18 12)">{body}{masks}<path fill="none" stroke="{HIGH}" stroke-width="5" d="{b}"/></g>', top=4)


def planning():
    """Topography, and the block model waiting underneath."""
    n, sc = 16, Scene(120, 66, 7.4, 3.7, 7.4)
    h = {}
    for x in range(n):
        for y in range(n):
            h[x, y] = 3 + max(0, int(7.5 * math.exp(-((x - 4) ** 2 + (y - 5) ** 2) / 26) + 3.6 * noise(x, y, 0, 5) - 1))
    band = ["#6f6258", "#7d6f63", "#8d7e70", "#9f8f80", "#b3a393", "#c8b9a9", "#dccfc0", "#ece2d6", "#f6f0e8", "#fbf7f1"]
    v = {}
    for (x, y), top in h.items():
        cut = x + y > 21
        for z in range(-3, 2 if cut else top):
            d = math.dist((x, y, z * 1.6), (11, 11, -1))
            c = BEST if d < 2.4 else HIGH if d < 3.7 else ORE if d < 5 else MID if d < 5.8 else waste(x, y, z)
            if z == top - 1 and not cut:
                c = {"t": band[min(9, top - 3)], "l": waste(x, y, z), "r": waste(x, y, z)}
            v[x, y, z] = c
    sc.oy = 88
    sc.voxels(v)
    css, body = sc.svg()
    return wrap("A stepped terrain model cut open to show the ore blocks below it.", css, body, top=2)


def fleet():
    """The truck from the 2019 hackathon, in blocks."""
    sc = Scene(96, 76, 8, 4, 8)
    Y, D, v = HIGH, "#c97f12", {}

    def box(x0, x1, y0, y1, z0, z1, c):
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for z in range(z0, z1 + 1):
                    v[x, y, z] = c

    box(0, 15, 1, 6, 2, 2, "#453d37")
    for x0 in (1, 11):
        for y0 in (0, 6):
            box(x0, x0 + 3, y0, y0 + 1, 0, 3, "#5a514a")
            for a in (x0, x0 + 3):
                for z in (0, 3):
                    for y in (y0, y0 + 1):
                        v.pop((a, y, z), None)
            for a in (x0 + 1, x0 + 2):
                for z in (1, 2):
                    v[a, y0 + 1, z] = HIGH
    box(0, 9, 0, 7, 4, 4, D)
    box(0, 9, 0, 7, 5, 6, Y)
    for x in range(1, 9):
        for y in range(1, 7):
            v.pop((x, y, 6), None)
            v[x, y, 5] = ORE
            if 2 <= x <= 7 and 2 <= y <= 5:
                v[x, y, 6] = BEST if _hash(x, y, 8) > 0.6 else HIGH if _hash(x, y, 8) > 0.3 else ORE
                if 3 <= x <= 6 and 3 <= y <= 4:
                    v[x, y, 7] = ORE if (x + y) % 2 else HIGH
    box(10, 12, 0, 7, 7, 7, Y)
    box(11, 15, 0, 7, 4, 4, Y)
    box(15, 15, 1, 6, 3, 3, STEEL)
    box(11, 13, 4, 7, 5, 7, Y)
    for y in (5, 6):
        v[13, y, 6] = {"t": Y, "l": Y, "r": "#bfe3ff"}
    v[12, 7, 6] = {"t": Y, "l": "#bfe3ff", "r": Y}
    for y in (1, 6):
        v[15, y, 4] = {"t": Y, "l": Y, "r": "#ffffff"}
    sc.voxels(v)
    css, body = sc.svg()
    css += ".rumble{animation:rb .5s steps(2) infinite}@keyframes rb{50%{transform:translateY(1.5px)}}"
    cx, cy = sc.at(8, 4, 0)
    return wrap("A yellow haul truck made of blocks, loaded with ore.", css,
                f'<ellipse cx="{cx:.0f}" cy="{cy + 6:.0f}" rx="86" ry="38" fill="#000" opacity=".14"/><g class="rumble">{body}</g>', top=24)


ALL = {"mine-rs": mine_rs, "vivania": vivania, "sam": sam, "planning": planning, "fleet": fleet}
