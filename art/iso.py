"""Isometric block renderer: painter's algorithm, one path per colour per diagonal."""
from collections import defaultdict


def shade(hex_, k):
    r, g, b = (int(hex_[i : i + 2], 16) for i in (1, 3, 5))
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(c * k))) for c in (r, g, b))


class Scene:
    def __init__(self, ox, oy, hw=10, hh=5, bh=10, light=(1.0, 0.78, 0.6)):
        self.ox, self.oy, self.hw, self.hh, self.bh, self.light = ox, oy, hw, hh, bh, light
        self.layers = defaultdict(lambda: defaultdict(list))

    def at(self, x, y, z=0.0):
        return self.ox + (x - y) * self.hw, self.oy + (x + y) * self.hh - z * self.bh

    def _add(self, key, colour, d):
        self.layers[key][colour].append(d)

    def top(self, x, y, z, c, order=0, k=1.0):
        px, py = self.at(x, y, z)
        w, h = self.hw, self.hh
        self._add((x + y, order), shade(c, self.light[0] * k), f"M{px:g} {py:g}l{w} {h} {-w} {h} {-w} {-h}z")

    def left(self, x, y, z0, z1, c, order=0, k=1.0):
        """Face looking down-left (+y), between heights z0 and z1."""
        px, py = self.at(x, y + 1, z1)
        t = (z1 - z0) * self.bh
        self._add((x + y, order), shade(c, self.light[1] * k), f"M{px:g} {py:g}l{self.hw} {self.hh}v{t:g}l{-self.hw} {-self.hh}z")

    def right(self, x, y, z0, z1, c, order=0, k=1.0):
        """Face looking down-right (+x)."""
        px, py = self.at(x + 1, y, z1)
        t = (z1 - z0) * self.bh
        self._add((x + y, order), shade(c, self.light[2] * k), f"M{px:g} {py:g}l{-self.hw} {self.hh}v{t:g}l{self.hw} {-self.hh}z")

    def voxels(self, vox, order=1):
        """Draw a {(x, y, z): colour} set. A colour may be a dict with t/l/r faces."""
        for (x, y, z), c in vox.items():
            f = c if isinstance(c, dict) else {"t": c, "l": c, "r": c}
            o = order + z / 100
            if (x, y, z + 1) not in vox:
                self.top(x, y, z + 1, f["t"], o)
            if (x, y + 1, z) not in vox:
                self.left(x, y, z, z + 1, f["l"], o)
            if (x + 1, y, z) not in vox:
                self.right(x, y, z, z + 1, f["r"], o)

    def svg(self):
        classes, body = {}, []
        for key in sorted(self.layers):
            for colour, ds in self.layers[key].items():
                n = classes.setdefault(colour, f"c{len(classes)}")
                body.append(f'<path class="{n}" d="{"".join(ds)}"/>')
        css = "".join(f".{n}{{fill:{c};stroke:{c}}}" for c, n in classes.items())
        return css, f'<g stroke-width=".6" stroke-linejoin="round">{"".join(body)}</g>'
