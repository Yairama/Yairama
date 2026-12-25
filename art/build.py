"""Redraws every picture in the profile README:  python art/build.py   (standard library only)"""
import os
import sys

if os.environ.get("PYTHONHASHSEED") != "0":   # keep the ore body the same on every run
    os.execve(sys.executable, [sys.executable, *sys.argv], {**os.environ, "PYTHONHASHSEED": "0"})

import cores  # noqa: E402
import crew  # noqa: E402
import mine  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "svg")


def save(name, svg):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"{name:28} {len(svg) / 1024:6.0f} KB")


for theme in ("dark", "light"):
    save(f"mine-{theme}.svg", mine.build(theme, False))
    save(f"mine-{theme}-phone.svg", mine.build(theme, True))
    save(f"crew-{theme}.svg", crew.build(theme, False))
    save(f"crew-{theme}-phone.svg", crew.build(theme, True))
for name, draw in cores.ALL.items():
    save(f"core-{name}.svg", draw())
