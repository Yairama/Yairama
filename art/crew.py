"""Eight cats on the night shift, hard hats on."""
from mine import THEMES, _hash, truck
from iso import shade
from pixel import path, width

SPRITE = """
.....YYYYYY.....
....YYYYYYYY....
.F..YYYWWYYY..F.
.FF.YYYWWYYY.FF.
.FIFyyyyyyyyFIF.
.FFFFFFFFFFFFFF.
.FFFFFFFFFFFFFF.
.FFeeFFFFFFeeFF.
.FFepFFFFFFpeFF.
.FFFFFFnnFFFFFF.
..FFFFMFFMFFFF..
...FFFFFFFFFF...
...FFFFFFFFFF...
..FFFFFFFFFFFF..
..FFFFFFFFFFFF..
..FFFFFFFFFFFF..
..PPPFFFFFFPPP..
""".split()
TAIL = [(14, 15), (15, 14), (15, 13), (15, 12), (14, 11), (14, 10)]

W_, B_, G_, C_, O_ = "#f1ece6", "#2b2833", "#6d6b75", "#f3e2c8", "#dfa565"
AMBER, GREEN, BLUE = "#ffd93b", "#9ccf6b", "#8fc3e8"
HATS = ["#F5A623", "#CE422B", "#f4efe9", "#F5A623", "#CE422B", "#f4efe9", "#F5A623", "#CE422B"]


def box(c, r0, r1, c0, c1):
    return {(r, k): c for r in range(r0, r1 + 1) for k in range(c0, c1 + 1)}


# name, coat, eyes, tail, patches. The first four follow their photos on yairama.dev.
CATS = [
    ("FRIDA", B_, AMBER, B_, {(10, 7): "#ff9fb0", (10, 8): "#ff9fb0"}),
    ("LARA", C_, BLUE, O_, {**box(O_, 5, 6, 1, 4), **box(O_, 5, 6, 11, 14), **box(O_, 2, 4, 1, 1), **box(O_, 2, 4, 14, 14)}),
    ("EKKO", W_, GREEN, G_, {**box(G_, 5, 7, 10, 14), **box(G_, 2, 4, 12, 14), **box(G_, 13, 15, 3, 6)}),
    ("GAIA", W_, "#6b5a3c", W_, {**box(B_, 2, 4, 12, 14), **box(B_, 5, 5, 12, 14)}),
    ("CALIOPE", G_, AMBER, G_, {**box(W_, 9, 10, 5, 10), **box(W_, 11, 14, 6, 9), **box(W_, 16, 16, 2, 4), **box(W_, 16, 16, 11, 13)}),
    ("OSIRIS", W_, GREEN, B_, {**box(G_, 2, 6, 1, 3), **box(G_, 14, 15, 10, 13)}),
    ("GANESHA", W_, AMBER, G_, {**box(G_, 2, 5, 1, 3), **box(G_, 2, 5, 12, 14), **box(O_, 12, 15, 4, 7), **box(O_, 5, 5, 6, 9), **box(O_, 6, 6, 7, 8)}),
    ("FREYJA", W_, BLUE, O_, {**box(B_, 2, 6, 1, 4), **box(B_, 2, 4, 12, 14), **box(O_, 5, 6, 12, 14)}),
]


def cat(i, x, y, p, rim):
    name, coat, eye, tail, patch = CATS[i]
    cells = {}
    for r, row in enumerate(SPRITE):
        for k, ch in enumerate(row):
            if ch == ".":
                continue
            c = {"F": coat, "I": "#e79a94", "Y": HATS[i], "y": shade(HATS[i], 0.75), "W": "#fff6cf", "e": eye, "p": "#0b0a0d",
                 "n": "#e88a8f", "M": shade(coat, 0.7), "P": shade(coat, 1.12)}[ch]
            if ch in "FPM":
                c = patch.get((r, k), c)
            if ch in "FP" and r > 11 and k in (7, 8) and r > 13:
                c = shade(c, 0.88)
            cells[r, k] = c
    by = {}
    for (r, k), c in sorted(cells.items()):
        by.setdefault(c, []).append((r, k))
    out = []
    for c, ps in by.items():
        d, j = [], 0
        while j < len(ps):
            r, k = ps[j]
            n = 1
            while j + n < len(ps) and ps[j + n] == (r, k + n):
                n += 1
            d.append(f"M{k * p} {r * p}h{n * p}v{p}h{-n * p}z")
            j += n
        out.append(f'<path fill="{c}" d="{"".join(d)}"/>')
    t = "".join(f"M{k * p} {r * p}h{p}v{p}h-{p}z" for k, r in TAIL)
    edge = "".join(f"M{k * p} {r * p}h{p}v{p}h-{p}z" for r, k in cells if r < 16)
    stroke = f' stroke="{rim}" stroke-width="{p * 0.7:.1f}" paint-order="stroke"' if rim else ""
    # a black tail needs its own outline on a dark page
    tail_stroke = stroke or (f' stroke="#6f687c" stroke-width="{p * 0.7:.1f}" paint-order="stroke"' if tail == B_ else "")
    halo = f'<path fill="{rim}"{stroke} d="{edge}"/>' if rim else ""
    # eyelids match whatever fur is around each eye
    lids = "".join(f'<path fill="{patch.get((7, k0 - 1), coat)}" d="M{k0 * p} {7 * p}h{2 * p}v{2 * p}h{-2 * p}z"/>'
                   f'<path fill="{shade(coat, 0.55) if coat != B_ else "#6d6875"}" d="M{k0 * p} {8 * p}h{2 * p}v{p / 2:g}h{-2 * p}z"/>' for k0 in (3, 11))
    sleepy = ' style="opacity:1;animation:none"' if name == "LARA" else f' style="animation-delay:{-i * 1.7:.1f}s"'
    return (f'<g transform="translate({x} {y})"><path class="tail" style="animation-delay:{-i * .6:.1f}s;transform-origin:{14 * p}px {15 * p}px" fill="{tail}"{tail_stroke} d="{t}"/>'
            f'{halo}{"".join(out)}<g class="lid"{sleepy}>{lids}</g></g>')


def ledge(t, x0, y0, w, rows, q, seed):
    """A bench of ore blocks to sit on."""
    by = {}
    n = w // q
    for r in range(rows):
        for k in range(n):
            g = _hash(k // 2, r, seed) + 0.5 * _hash(k, r, seed + 1) - 0.12 * r
            c = t["high"] if g > 1.22 else t["ore"] if g > 1.08 else t["mid"] if g > 0.95 else t["waste"][int(3 * _hash(k, r, 5))]
            if r == rows - 1 and _hash(k, 9, seed) > 0.55:
                continue
            by.setdefault(shade(c, 1.12 if r == 0 else 0.95), []).append(f"M{x0 + k * q} {y0 + r * q}h{q}v{q}h-{q}z")
    return "".join(f'<path fill="{c}" stroke="{c}" stroke-width=".6" d="{"".join(d)}"/>' for c, d in by.items())


def build(theme):
    t, phone = THEMES[theme], theme == "phone"
    cols, cell, p, W, f = (4, 180, 8, 720, 4) if phone else (8, 155, 7, 1240, 3)
    rows = 8 // cols
    rh = 17 * p + (112 if phone else 92)
    H = rows * rh + 18
    body = []
    for r in range(rows):
        y = r * rh + 6
        body.append(ledge(t, 0, y + 17 * p, W, 3, 20, 11 + r))
        for k in range(cols):
            i = r * cols + k
            x = k * cell + (cell - 16 * p) // 2
            body.append(cat(i, x, y, p, "#8d7f72" if theme != "dark" else "#6f687c" if CATS[i][1] in (B_, G_) else None))
            n = CATS[i][0]
            body.append(f'<path fill="{t["title"]}" d="{path(n, k * cell + (cell - width(n, f)) / 2, y + 17 * p + 68, f)}"/>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Pixel portraits of eight cats in hard hats: Frida, Lara, Ekko, Gaia, Caliope, Osiris, Ganesha and Freyja.">
<style>.tail{{animation:tail 2.8s ease-in-out infinite}}.lid{{opacity:0;animation:lid 6s step-end infinite}}
@keyframes tail{{0%,100%{{transform:rotate(-4deg)}}50%{{transform:rotate(9deg)}}}}
@keyframes lid{{0%{{opacity:0}}94%{{opacity:1}}97%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
{"".join(body)}
</svg>
'''
