"""The open pit in the header: a small block model, mined, with a haulage loop on its ramp."""
import math
import random

from iso import Scene, shade
from pixel import path, width

N = 47                       # blocks per side
CX = CY = 29.5               # pit centre
R, BENCHES, BENCH_W = 14.5, 7, 1.7
TURNS, PHI = 1.6, math.radians(152)
CAT = (4, 1)                 # where Frida sits

THEMES = {
    "dark": dict(
        waste=["#38322f", "#413a35", "#4a423b"], low="#6e3a29", mid="#a53a26", ore="#CE422B", high="#F5A623", best="#ffd873",
        road="#8b7765", rock="#4d4a52", snow="#cfd6e4", fur="#3a3645", title="#f4efe9", sub="#a49a90", line="#F5A623",
        steel="#7d8590", net="#F5A623", ink="#15120f", sky="#ffffff"),
    "light": dict(
        waste=["#c9bba7", "#d3c6b3", "#ddd1c0"], low="#c58f6c", mid="#cd6843", ore="#CE422B", high="#F5A623", best="#ffdc7d",
        road="#efe6d8", rock="#a39d9b", snow="#e4eaf3", fur="#34303c", title="#231d19", sub="#6d6259", line="#CE422B",
        steel="#8b929c", net="#CE422B", ink="#231d19", sky="#CE422B"),
    # one phone version that reads on both a white and a black page
    "phone": dict(
        waste=["#574d46", "#61564e", "#6b6057"], low="#7d4632", mid="#ad3f2a", ore="#CE422B", high="#F5A623", best="#ffd873",
        road="#b09a85", rock="#6c6972", snow="#dfe4ee", fur="#383443", title="#CE422B", sub="#857a70", line="#c0780c",
        steel="#7d8590", net="#F5A623", ink="#1b1713", sky="#d98a12"),
}


def _hash(*k):
    return random.Random(hash(k)).random()


def noise(x, y, z, s):
    """Trilinear value noise with cell size s."""
    x, y, z = x / s, y / s, z / s
    i, j, k = math.floor(x), math.floor(y), math.floor(z)
    f = [t * t * (3 - 2 * t) for t in (x - i, y - j, z - k)]
    v = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                w = (f[0] if a else 1 - f[0]) * (f[1] if b else 1 - f[1]) * (f[2] if c else 1 - f[2])
                v += w * _hash(i + a, j + b, k + c)
    return v


def grade(x, y, z):
    """Ore grade: a porphyry blob under the pit plus one dipping vein that reaches the cut faces."""
    d = ((x - CX) / 10.5) ** 2 + ((y - CY) / 10.5) ** 2 + ((z + 9) / 5.2) ** 2
    vein = abs((x - y) * 0.25 + (z + 5) * 0.9 + 3.2 * (noise(x, y, z, 9) - 0.5)) / 2.6
    far = max(0.0, 1 - math.hypot(x - CX, y - CY) / 30)
    return math.exp(-d * 0.8) + 0.75 * math.exp(-vein * vein) * (0.35 + far) + 0.34 * (noise(x, y, z, 3.1) - 0.5)


def colour(t, x, y, z):
    if z >= 6:
        return t["snow"]
    if z >= 1:
        return shade(t["rock"], 0.92 + 0.16 * (_hash(x, y, z) > 0.5))
    g = grade(x, y, z)
    for cut, name in ((0.98, "best"), (0.8, "high"), (0.6, "ore"), (0.46, "mid"), (0.36, "low")):
        if g > cut:
            return t[name]
    return t["waste"][int(_hash(x, y, z) * 3)]


def ramp(t):
    """Centre line of the haul road, t from 0 (rim) to 1 (pit floor)."""
    a = PHI + 2 * math.pi * TURNS * t
    r = R + 0.6 - (BENCH_W * BENCHES - 0.4) * t
    return CX + r * math.cos(a), CY + r * math.sin(a), -BENCHES * t


RAMP = [(*ramp(i / 400), i / 400) for i in range(401)]


def surface():
    h, road = {}, set()
    for x in range(N):
        for y in range(N):
            px, py = x + 0.5, y + 0.5
            r = math.hypot(px - CX, py - CY)
            z = -min(BENCHES, math.ceil((R - r) / BENCH_W)) if r < R else 0
            near = min(RAMP, key=lambda q: (q[0] - px) ** 2 + (q[1] - py) ** 2 + 0.25 * (q[2] - z) ** 2)
            if math.hypot(near[0] - px, near[1] - py) < 1.12:
                z = round(near[2] * 4) / 4
                road.add((x, y))
            # road from the rim to the crusher
            if r >= R and 10 <= x <= 17 and 35 <= y <= 37:
                road.add((x, y))
            # Andes on the two back edges
            if z == 0 and (x, y) not in road:
                a = (5.2 + 7 * noise(0, y, 1, 5)) * (1 - x / (6 + 3 * noise(3, y, 0, 6))) if y > 17 else 0
                b = (5.2 + 7 * noise(x, 0, 5, 5)) * (1 - y / (6 + 3 * noise(x, 3, 0, 6))) if x > 17 else 0
                a *= min(1, (y - 17) / 5) * min(1, (N - y) / 9)
                b *= min(1, (x - 17) / 5) * min(1, (N - x) / 9)
                m = max(a, b)
                if m > 0.8:
                    z = int(m + 1.6 * (_hash(x, y) - 0.5))
            h[x, y] = max(z, -BENCHES)
    return h, road


def frida(t):
    """A voxel cat the size of a mountain, chin over the pit."""
    v = {}
    fur = {"t": shade(t["fur"], 1.35), "l": t["fur"], "r": t["fur"]}

    def box(x0, x1, y0, y1, z0, z1, cut=2):
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for z in range(z0, z1 + 1):
                    edge = min(x - x0, x1 - x) + min(y - y0, y1 - y)
                    if edge + (z1 - z) >= cut and min(x - x0, x1 - x) + (z1 - z) >= cut - 1 and min(y - y0, y1 - y) + (z1 - z) >= cut - 1:
                        v[x, y, z] = fur

    box(1, 12, -1, 11, 0, 9, 3)                       # back
    box(0, 12, 7, 15, 4, 14)                          # head
    for x0 in (2, 8):
        box(x0, x0 + 2, 12, 18, 0, 2)                 # paws
    for y in range(0, 14):                            # tail, wrapped round to the front
        v[14, y, 0] = v[15, y, 0] = v[14, y, 1] = fur
    for x, y, z in ((13, 14, 0), (14, 14, 0), (13, 14, 1), (13, 15, 0), (13, 15, 1), (13, 0, 0), (13, 0, 1)):
        v[x, y, z] = fur
    ear = {**fur, "l": "#a8685f"}
    for i, w in enumerate((4, 4, 3, 2, 1)):           # ears
        for x in range(w):
            for y in (12, 13):
                c = ear if y == 13 and 0 < x < w - 1 and i < 3 else fur
                v[x, y, 14 + i] = v[12 - x, y, 14 + i] = c
    eye, pupil = {**fur, "l": "#ffd93b"}, {**fur, "l": "#08070a"}
    for z in (9, 10, 11):
        for x in (2, 3, 4, 8, 9, 10):
            v[x, 15, z] = pupil if x in (3, 9) and z < 11 else eye
    v[2, 15, 11] = v[10, 15, 11] = v[4, 15, 9] = v[8, 15, 9] = fur
    v[6, 15, 8] = {**fur, "l": "#8d8494"}
    v[6, 15, 6] = {"t": "#ffb3c0", "l": "#ff9fb0", "r": "#ff9fb0"}
    v[6, 16, 5] = {"t": "#ffb3c0", "l": "#ff9fb0", "r": "#ff9fb0"}
    ox, oy = CAT
    return {(x + ox, y + oy, z): c for (x, y, z), c in v.items()}


def crusher(t):
    v = {}
    s, d = t["steel"], shade(t["steel"], 0.7)
    for x in range(8, 11):
        for y in range(35, 39):
            for z in range(0, 4 if x < 10 else 2):
                v[x, y, z] = s if z % 2 else d
    for z in range(4, 7):
        v[8, 36, z] = t["ore"] if z % 2 else t["snow"]
    for z in range(2):
        v[10, 36, z] = {"t": t["ink"], "l": d, "r": t["ink"]}
    # coarse ore stockpile
    for x in range(3, 9):
        for y in range(39, 45):
            r = max(abs(x - 5.5), abs(y - 41.5))
            for z in range(0, int(3.2 - r)):
                v[x, y, z] = t["high"] if _hash(x, y, z, 7) > 0.35 else t["ore"]
    return v


def truck(t, loaded):
    """Haul truck sprite, about 26x20, facing right, origin at the wheels."""
    y, dk = "#F5A623", "#b46f0c"
    load = f'<path fill="{t["ore"]}" d="M-11 -15l5 -4h6l4 4z"/>' if loaded else ""
    return (f'{load}<path fill="{t["ink"]}" d="M-13 -5h26v3h-26z"/><path fill="{y}" d="M-14 -15h18v3l-3 6h-12z"/>'
            f'<path fill="{dk}" d="M-14 -15h18v2h-18z"/><path fill="{y}" d="M4 -12h8v8h-8z"/><path fill="#fff4d6" d="M7 -11h4v3h-4z"/>'
            f'<path fill="{t["ink"]}" d="M-11 -6h7v6h-7zM5 -6h7v6h-7z"/><path fill="{t["steel"]}" d="M-9 -4h3v2h-3zM7 -4h3v2h-3z"/>')


def haul_cycle(sc):
    """Keyframes for the dispatch loop: crusher, down the ramp, shovel, back up loaded."""
    dump = [(11.8, 36.6, 0), (15.0, 36.4, 0)]
    ts = [i / 44 * 0.985 for i in range(45)]

    def lane(k):
        out = []
        for u in ts:
            x, y, z = ramp(u)
            r = math.hypot(x - CX, y - CY)
            out.append((CX + (x - CX) * (r + k) / r, CY + (y - CY) * (r + k) / r, z))
        return out

    down, up = dump + lane(0.42), lane(-0.42)[::-1] + dump[::-1]
    pts = [(p, "e") for p in down] + [(down[-1], "e"), (up[0], "l")] + [(p, "l") for p in up] + [(up[-1], "l"), (up[-1], "e")]
    scr = [sc.at(*p) for p, _ in pts]
    seg = [math.dist(a, b) for a, b in zip(scr, scr[1:])]
    seg = [s * (1.35 if i > len(down) else 1) for i, s in enumerate(seg)]
    seg[len(down) - 1] += 55          # loading
    seg[-2] += 40                     # dumping
    tot, acc = sum(seg), [0]
    for s in seg:
        acc.append(acc[-1] + s)
    move, face, load, last = [], [], [], None
    for i, ((x, y), (_, st)) in enumerate(zip(scr, pts)):
        pc = 100 * acc[i] / tot
        move.append(f"{pc:.2f}%{{transform:translate({x:.1f}px,{y:.1f}px)}}")
        j = min(i, len(scr) - 2)
        dx = scr[j + 1][0] - scr[j][0]
        if abs(dx) > 0.5:
            f = 1 if dx > 0 else -1
            if f != last:
                face.append(f"{pc:.2f}%{{transform:scaleX({f})}}")
                last = f
    face.append(f"100%{{transform:scaleX({1 if 'scaleX(1)' in face[0] else -1})}}")
    a = 100 * acc[len(down)] / tot
    b = 100 * acc[-2] / tot
    load = [f"0%{{opacity:0}}{a:.2f}%{{opacity:1}}{b:.2f}%{{opacity:0}}100%{{opacity:0}}"]
    return "".join(move), "".join(face), "".join(load)


def network(t, x0, y0, sx, sy, dot):
    """A small policy network, hung in the sky like a constellation."""
    layers = [3, 4, 4, 2]
    pos = [[(x0 + i * sx + 4 * math.sin(3 * i + 2 * j), y0 + (j - (n - 1) / 2) * sy + 3 * math.cos(5 * i + j)) for j in range(n)]
           for i, n in enumerate(layers)]
    faint, live = [], []
    rnd = random.Random(4)
    for a, b in zip(pos, pos[1:]):
        for p in a:
            for q in b:
                faint.append(f"M{p[0]:.0f} {p[1]:.0f}L{q[0]:.0f} {q[1]:.0f}")
    for k in range(4):
        p = [rnd.choice(l) for l in pos]
        live.append(f'<path class="pulse" style="animation-delay:{-k * 1.1:.1f}s" d="M' + "L".join(f"{x:.0f} {y:.0f}" for x, y in p) + '"/>')
    dots = "".join(f'<path d="M{x - dot:.0f} {y - dot:.0f}h{2 * dot}v{2 * dot}h{-2 * dot}z"/>' for l in pos for x, y in l)
    return (f'<g fill="none" stroke="{t["net"]}"><path opacity=".22" d="{"".join(faint)}"/><g stroke-width="2">{"".join(live)}</g></g>'
            f'<g fill="{t["net"]}">{dots}</g>')


def stars(t, w, h, n, seed):
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        x, y = rnd.uniform(10, w - 10), rnd.uniform(8, h) * rnd.random() ** 0.4
        s = rnd.choice((2, 2, 3))
        out.append(f'<path class="tw" style="animation-delay:{-rnd.uniform(0, 5):.1f}s" d="M{x:.0f} {y:.0f}h{s}v{s}h-{s}z"/>')
    return f'<g fill="{t["sky"]}" opacity=".55">{"".join(out)}</g>'


def build(theme):
    t, mobile = THEMES[theme], theme == "phone"
    if mobile:
        W, H, sc = 780, 966, Scene(390, 352, 8, 4, 8)
    else:
        W, H, sc = 1320, 744, Scene(838, 152)
    h, road = surface()
    cat = frida(t)
    under = {(x, y) for x, y, z in cat if z == 0}
    bottom = {}
    for i in range(N):
        bottom[i, N - 1] = -8 - int(5 * noise(i, 0, 0, 4)) + int(max(0, 5 - i) * 0.9) + int(max(0, i - N + 4) * 0.4)
        bottom[N - 1, i] = -8 - int(5 * noise(0, i, 9, 4)) + int(max(0, 5 - i) * 0.9)
    bottom[N - 1, N - 1] = min(bottom[N - 2, N - 1], bottom[N - 1, N - 2])
    for (x, y), z in h.items():
        k = math.ceil(z) - 1
        c = t["road"] if (x, y) in road else colour(t, x, y, k)
        if (x, y) not in under:
            sc.top(x, y, z, c, 0, 0.97 + 0.06 * (_hash(x, y, 3) > 0.5))
        for nx, ny, face in ((x, y + 1, sc.left), (x + 1, y, sc.right)):
            lo = h.get((nx, ny), bottom.get((x, y), -9))
            top = z
            while top > lo:
                b = max(lo, math.ceil(top) - 1)
                face(x, y, b, top, colour(t, x, y, math.ceil(top) - 1), 0)
                top = b
    sc.voxels({**cat, **crusher(t)})
    css, body = sc.svg()
    move, face, load = haul_cycle(sc)

    # Frida blinks
    lids = []
    ox, oy = CAT
    for x0 in (2, 8):
        px, py = sc.at(ox + x0, oy + 16, 12)
        lids.append(f"M{px:g} {py:g}l{3 * sc.hw:g} {3 * sc.hh:g}v{3 * sc.bh:g}l{-3 * sc.hw:g} {-3 * sc.hh:g}z")
    hairs = []
    for x0, x1, z0, z1 in ((4, -1.5, 7.6, 8.4), (4, -1.5, 6.6, 6), (9, 14.5, 7.6, 8.4), (9, 14.5, 6.6, 6)):
        (ax, ay), (bx, by) = sc.at(ox + x0, oy + 16, z0), sc.at(ox + x1, oy + 16.6, z1)
        hairs.append(f"M{ax:.0f} {ay:.0f}L{bx:.0f} {by:.0f}")
    lid = shade(t["fur"], 0.78)

    fleet, n, dur = [], 6, 64
    s = 1.05 if mobile else 1.2
    for i in range(n):
        d = f"animation-delay:{-dur * i / n - 3:.1f}s"
        fleet.append(f'<g class="mv" style="{d}"><g transform="scale({s})"><g class="fc" style="{d}">{truck(t, 0)}'
                     f'<path class="ld" style="{d}" fill="{t["ore"]}" d="M-12 -15l5 -5h7l4 5z"/></g></g></g>')

    # shovel on the pit floor
    x, y, z = ramp(1)
    qx, qy = sc.at(CX + 0.7, CY - 0.3, -BENCHES)
    shovel = (f'<g transform="translate({qx:.0f} {qy:.0f}) scale({s})"><path fill="{t["ink"]}" d="M-9 -4h18v5h-18z"/><path fill="{t["ore"]}" d="M-8 -15h15v11h-15z"/>'
              f'<path fill="#fff4d6" d="M-6 -13h5v4h-5z"/><g class="arm"><path fill="{t["ink"]}" d="M5 -14l13 -9 3 3 -13 9zM17 -23h4v14h-4zM13 -11h9v6h-9z"/></g></g>')

    gx, gy = sc.at(CX, CY, -BENCHES)
    if mobile:
        px = 13
        ax = (W - width("CAMBORDA", px)) / 2
        title = (path("YAIR", ax, 30, px), path("CAMBORDA", ax, 30 + 9 * px, px))
        sub = path("AI/ML & SOFTWARE TECH LEAD", (W - width("AI/ML & SOFTWARE TECH LEAD", 4)) / 2, 864, 4)
        sub2 = path("MINING · SUPPLY CHAIN · LIMA", (W - width("MINING · SUPPLY CHAIN · LIMA", 4)) / 2, 902, 4)
        sky = ""
        cursor = (ax + width("YAIR", px) + px, 30, px)
        st = stars(t, W, 330, 26, 5)
    else:
        px = 9
        title = (path("YAIR", 44, 44, px), path("CAMBORDA", 44, 44 + 9 * px, px))
        sub = path("AI/ML & SOFTWARE", 46, 224, 3) + path("TECH LEAD", 46, 254, 3)
        sub2 = path("MINING · SUPPLY CHAIN", 46, 290, 3)
        sky = network(t, 1100, 100, 58, 34, 4)
        cursor = (44 + width("YAIR", px) + px, 44, px)
        st = stars(t, W, 300, 46, 5) if theme == "dark" else ""
    cx, cy, p = cursor
    sh = p / 3
    tl = title[0] + title[1]
    desc = ("Pixel art: an open-pit copper mine built from blocks, with haul trucks driving its spiral ramp, "
            "a snow-capped ridge behind it and a mountain-sized black cat watching over the pit.")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Yair Camborda. {desc}">
<style>{css}
.mv{{animation:mv {dur}s linear infinite}}.fc{{animation:fc {dur}s step-end infinite}}.ld{{animation:ld {dur}s step-end infinite}}
.arm{{animation:arm 6s ease-in-out infinite;transform-origin:5px -13px}}.lid{{animation:lid 7s step-end infinite}}.cur{{animation:cur 1.1s step-end infinite}}
.glow{{animation:glow 6s ease-in-out infinite}}.tw{{animation:tw 5s ease-in-out infinite}}
.pulse{{stroke-dasharray:26 400;animation:pulse 4.4s linear infinite}}
@keyframes mv{{{move}}}
@keyframes fc{{{face}}}
@keyframes ld{{{load}}}
@keyframes arm{{0%,100%{{transform:rotate(-8deg)}}50%{{transform:rotate(16deg)}}}}
@keyframes lid{{0%{{opacity:0}}93%{{opacity:1}}96%{{opacity:0}}}}
@keyframes cur{{50%{{opacity:0}}}}
@keyframes glow{{50%{{opacity:.45}}}}
@keyframes tw{{50%{{opacity:.15}}}}
@keyframes pulse{{from{{stroke-dashoffset:30}}to{{stroke-dashoffset:-240}}}}
@media (prefers-reduced-motion:reduce){{*{{animation-play-state:paused!important}}.lid{{opacity:0;animation:none}}}}
</style>
<defs><radialGradient id="g"><stop offset="0" stop-color="#ffcf5a" stop-opacity=".55"/><stop offset="1" stop-color="#F5A623" stop-opacity="0"/></radialGradient></defs>
{st}{sky}
{body}
<path fill="none" stroke="#bdb5c6" stroke-width="1.5" opacity=".75" d="{"".join(hairs)}"/>
<path class="lid" fill="{lid}" d="{"".join(lids)}"/>
<ellipse class="glow" cx="{gx:.0f}" cy="{gy:.0f}" rx="{9 * sc.hw:.0f}" ry="{9 * sc.hh:.0f}" fill="url(#g)"/>
{shovel}
{"".join(fleet)}
<path fill="{shade(t["ore"], 0.55) if mobile else t["ore"]}" transform="translate({sh:g} {sh:g})" d="{tl}"/><path fill="{t["title"]}" d="{tl}"/>
<path class="cur" fill="{t["high"]}" d="M{cx:g} {cy:g}h{4 * p}v{7 * p}h-{4 * p}z"/>
<path fill="{t["line"]}" d="{sub}"/><path fill="{t["sub"]}" d="{sub2}"/>
</svg>
'''
