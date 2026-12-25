"""Ore-block tiles with a logo or a pixel glyph on the face, and the signposts under the header."""
import os
import re

from iso import shade
from mine import _hash
from pixel import path, width

HERE = os.path.dirname(os.path.abspath(__file__))
CREAM = "#fff3e0"
RUST, AMBER, SLATE, EARTH = "#a83a26", "#97590f", "#4f4c57", "#66523f"

PIXELS = {
    "globe": """
...######...
.##..##..##.
.#..#..#..#.
#...#..#...#
############
#...#..#...#
#...#..#...#
############
#...#..#...#
.#..#..#..#.
.##..##..##.
...######...""",
    "mail": """
............
############
##........##
#.#......#.#
#..#....#..#
#...#..#...#
#....##....#
#..........#
#..........#
############
............
............""",
    "database": """
..########..
.##########.
.##########.
..########..
.#........#.
.##########.
..########..
.#........#.
.##########.
..########..
.#........#.
..########..""",
    "layers": """
.....##.....
...######...
.##########.
...######...
#....##....#
###......###
..###..###..
#...####...#
###......###
..###..###..
....####....
............""",
    "loop": """
....####..#.
..##....###.
.#......###.
.#.....####.
#...........
#...........
...........#
...........#
.####.....#.
.###......#.
.###....##..
.#..####....""",
    "robot": """
.....##.....
.....##.....
..########..
.##########.
.##..##..##.
###..##..###
############
.##########.
.###....###.
.##########.
..########..
...##..##...""",
    "eye": """
............
............
...######...
.##......##.
#....##....#
#...####...#
#...####...#
#....##....#
.##......##.
...######...
............
............""",
    "route": """
.........##.
........####
........####
.........##.
.........#..
....######..
...#........
...#........
..##........
.####.......
.####..##.##
..##...#####""",
    "ingot": """
............
....####....
...######...
...######...
..########..
............
.####..####.
.####..####.
######.#####
######.#####
............
............""",
    "clock": """
...######...
.##......##.
.#...##...#.
#....##....#
#....##....#
#....##....#
#....#####.#
#....#####.#
#..........#
.#........#.
.##......##.
...######...""",
}


def glyph(name, x, y, size):
    """A pixel glyph or a logo from logos/, fitted to a square."""
    if name in PIXELS:
        rows, p, d = PIXELS[name].split(), size / 12, []
        for r, row in enumerate(rows):
            for m in re.finditer("#+", row):
                n = len(m[0])
                d.append(f"M{x + m.start() * p:g} {y + r * p:g}h{n * p:g}v{p:g}h{-n * p:g}z")
        return f'<path fill="{CREAM}" d="{"".join(d)}"/>'
    with open(os.path.join(HERE, "logos", name + ".svg"), encoding="utf-8") as f:
        src = f.read()
    box = float(re.search(r'viewBox="0 0 ([\d.]+)', src)[1])
    d = "".join(f'<path d="{p}"/>' for p in re.findall(r'<path[^>]*?\sd="([^"]+)"', src))
    return f'<g fill="{CREAM}" transform="translate({x:g} {y:g}) scale({size / box:.5g})">{d}</g>'


def face(x, y, cols, rows, q, base, seed):
    """A block face: speckled rock, lit from the top left."""
    by = {}
    for r in range(rows):
        for c in range(cols):
            k = 1 + 0.13 * (_hash(r, c, seed) - 0.5)
            if (r in (0, rows - 1)) and (c in (0, cols - 1)):
                continue
            if r == 0 or c == 0:
                k = 1.42
            elif r == rows - 1 or c == cols - 1:
                k = 0.62
            by.setdefault(shade(base, round(k, 2)), []).append(f"M{x + c * q} {y + r * q}h{q}v{q}h-{q}z")
    return "".join(f'<path fill="{c}" stroke="{c}" stroke-width=".3" d="{"".join(d)}"/>' for c, d in by.items())


def tile(name, base):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">{face(0, 0, 16, 16, 4, base, len(name))}'
            f'{glyph(name, 14, 14, 36)}</svg>\n')


def plate(name, label, base, h, icon, f):
    """Icon and name on one block, so they never part when a line wraps."""
    q, pad = 4, (h - icon) // 2
    x = pad + icon + 3 * f
    cols = -(-(x + width(label.upper(), f) + pad + 3) // q)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {cols * q} {h + 4}" width="{cols * q}" height="{h + 4}" role="img" aria-label="{label}">'
            f'{face(0, 0, cols, h // q, q, base, len(label))}{glyph(name, pad, pad, icon)}'
            f'<path fill="{CREAM}" d="{path(label.upper(), x, (h - 7 * f) // 2, f)}"/></svg>\n')


SIGNS = [("globe", "yairama.dev", RUST), ("linkedin", "LinkedIn", SLATE), ("instagram", "Instagram", AMBER), ("mail", "Email", EARTH)]
TILES = [("robot", RUST), ("ingot", AMBER), ("clock", SLATE)]
TOOLS = [
    ("Languages", RUST, [("python", "Python"), ("rust", "Rust"), ("typescript", "TypeScript"), ("database", "SQL"), ("cplusplus", "C/C++"), ("csharp", "C#")]),
    ("AI and optimization", AMBER, [("pytorch", "PyTorch"), ("tensorflow", "TensorFlow"), ("loop", "Reinforcement learning"), ("robot", "LLM agents"),
                                    ("eye", "Computer vision"), ("route", "Operations research")]),
    ("Data and MLOps", SLATE, [("azure", "Azure"), ("databricks", "Databricks"), ("apachespark", "Spark"), ("mlflow", "MLflow"), ("kedro", "Kedro"),
                               ("apacheairflow", "Airflow"), ("layers", "dbt"), ("docker", "Docker")]),
    ("Apps", EARTH, [("fastapi", "FastAPI"), ("react", "React"), ("nodedotjs", "Node.js")]),
]
