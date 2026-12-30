"""Builds index.html: the viewer template plus the geometry from plan.py."""
import json
from pathlib import Path

from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

from plan import CLOSETS, DOORS, FOOT, WINDOWS, walls

HERE = Path(__file__).resolve().parent
MARK = "/*GEO*/null"


def parts(g):
    return [p for p in getattr(g, "geoms", [g]) if p.area > 1e-6]


def pts(ring):
    return [[round(x, 3), round(y, 3)] for x, y in list(ring.coords)[:-1]]


def clean(p):
    return p.simplify(0.0005)


def outlines(g):
    return [pts(clean(p).exterior) for p in parts(g)]


def outlines_with_holes(g):
    return [[pts(clean(p).exterior)] + [pts(i) for i in clean(p).interiors] for p in parts(g)]


# The laundry front is a low parapet, open above.
parapet = box(1.80, 0.10, 3.66, 0.20)
# Shafts are filled in: only the outer outline of each wall is kept.
low = unary_union([Polygon(p.exterior) for p in parts(walls)]).difference(parapet)

doorways = [cut for cut, *_ in DOORS if cut is not None]
# Openings that need a lintel but are gaps between walls, not cuts in one.
gaps = [box(9.76, -5.05, 9.86, -4.20), box(11.99, -3.80, 12.79, -3.70),
        box(12.89, -3.80, 13.75, -3.70), box(13.75, -4.55, 13.85, -3.98)]
# Above door height the walls run over every opening.
top = unary_union([low] + [b.buffer(1e-4, join_style=2) for b in doorways + gaps + WINDOWS + [parapet]])

free = FOOT.difference(unary_union([walls] + CLOSETS + doorways + gaps[3:] + WINDOWS))


def region(x, y):
    return next(g for g in free.geoms if g.contains(Point(x, y)))


wood = region(8.2, -2.3)            # living, former bedroom, hallway and bedroom
tiled = [region(*p) for p in [(5, -1.5), (2.8, -2.6), (2.5, -0.3), (0.9, -4.2), (14.9, -4.5), (11.6, -5.8)]]

geo = {
    "low": outlines(low),
    "top": outlines_with_holes(top),
    "foot": pts(FOOT.exterior),
    "wood": outlines(unary_union([wood, doorways[0]])),
    "tiles": [p for g in tiled for p in outlines(g)],
    "doors": [[list(hinge), list(shut), list(open_)] for _, hinge, shut, open_ in DOORS],
    "wins": [list(w.bounds) for w in WINDOWS],
    "closets": [list(c.bounds) for c in CLOSETS],
}

page = (HERE / "viewer.template.html").read_text(encoding="utf-8")
assert page.count(MARK) == 1
out = HERE.parent / "index.html"
out.write_text(page.replace(MARK, json.dumps(geo, separators=(",", ":"))), encoding="utf-8")
print("wrote", out, f"| wood floor {wood.area:.1f} m2")
