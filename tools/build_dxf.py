"""Draws the 2D plan: plan/apartment-d.dxf and plan/apartment-d.png."""
import math
from pathlib import Path

import ezdxf
from ezdxf.addons.drawing import matplotlib as ezdxf_mpl
from ezdxf.enums import TextEntityAlignment
from shapely.geometry import MultiPolygon, box

from plan import CLOSETS, DOORS, SHAFTS, WINDOWS, walls

OUT = Path(__file__).resolve().parent.parent / "plan"

# ---------------------------------------------------------------- DXF
doc = ezdxf.new("R2010", setup=True)
doc.units = ezdxf.units.M
doc.header["$MEASUREMENT"] = 1
doc.header["$LTSCALE"] = 0.3
msp = doc.modelspace()
for name, color, lt in [
    ("WALLS", 7, "CONTINUOUS"), ("WALLS_FILL", 8, "CONTINUOUS"),
    ("DEMOLISHED_WALL", 1, "DASHED"), ("BEAM", 2, "DASHDOT"), ("DOORS", 3, "CONTINUOUS"),
    ("WINDOWS", 5, "CONTINUOUS"), ("CLOSETS", 30, "CONTINUOUS"),
    ("BALCONY", 4, "CONTINUOUS"), ("SHAFTS", 8, "CONTINUOUS"),
    ("TEXT", 7, "CONTINUOUS"), ("DIMENSIONS", 6, "CONTINUOUS"),
]:
    doc.layers.add(name, color=color, linetype=lt)
doc.styles.add("PLAN", font="arial.ttf")


def ring(coords):
    return [(round(x, 4), round(y, 4)) for x, y in list(coords)[:-1]]


def rect(b, layer, **kw):
    x0, y0, x1, y1 = b.bounds
    msp.add_lwpolyline([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], close=True,
                       dxfattribs={"layer": layer, **kw})


polys = list(walls.geoms) if isinstance(walls, MultiPolygon) else [walls]
for p in polys:
    if p.area < 1e-6:
        continue
    h = msp.add_hatch(color=8, dxfattribs={"layer": "WALLS_FILL"})
    h.paths.add_polyline_path(ring(p.exterior.coords), is_closed=True, flags=1)
    msp.add_lwpolyline(ring(p.exterior.coords), close=True, dxfattribs={"layer": "WALLS"})
    for i in p.interiors:
        h.paths.add_polyline_path(ring(i.coords), is_closed=True, flags=16)
        msp.add_lwpolyline(ring(i.coords), close=True, dxfattribs={"layer": "WALLS"})

# demolished wall between living and former bedroom
rect(box(9.76, -3.50, 9.86, -0.76), "DEMOLISHED_WALL")
# beam above the demolished wall (projection)
rect(box(9.76, -3.50, 9.91, -0.76), "BEAM")

# doors
for cut, hinge, closed, opened in DOORS:
    r = math.dist(hinge, closed)
    a1 = math.degrees(math.atan2(closed[1] - hinge[1], closed[0] - hinge[0]))
    a2 = math.degrees(math.atan2(opened[1] - hinge[1], opened[0] - hinge[0]))
    s, e = (a1, a2) if abs((a2 - a1) % 360 - 90) < 1 else (a2, a1)
    msp.add_line(hinge, opened, dxfattribs={"layer": "DOORS"})
    msp.add_arc(hinge, r, s, e, dxfattribs={"layer": "DOORS"})

# windows: frame + glass line
for w in WINDOWS:
    rect(w, "WINDOWS")
    x0, y0, x1, y1 = w.bounds
    if (x1 - x0) > (y1 - y0):
        msp.add_line((x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2), dxfattribs={"layer": "WINDOWS"})
    else:
        msp.add_line(((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1), dxfattribs={"layer": "WINDOWS"})

# shafts
for s in SHAFTS:
    rect(s, "SHAFTS")
    x0, y0, x1, y1 = s.bounds
    msp.add_line((x0, y0), (x1, y1), dxfattribs={"layer": "SHAFTS"})

# closets: outline + hanging rail
for c in CLOSETS:
    rect(c, "CLOSETS")
    x0, y0, x1, y1 = c.bounds
    msp.add_line((x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2),
                 dxfattribs={"layer": "CLOSETS", "linetype": "DASHED"})
rect(box(13.85, -3.70, 14.33, -3.33), "CLOSETS")       # small linen closet

# balcony: floor edge + parapet
msp.add_lwpolyline([(7.04, 0.20), (6.97, 0.20), (6.97, 0.54), (12.39, 0.54),
                    (12.39, 0.20), (12.32, 0.20)], dxfattribs={"layer": "BALCONY"})
msp.add_lwpolyline([(6.97, 0.20), (6.91, 0.20), (6.91, 0.60), (12.45, 0.60),
                    (12.45, 0.20), (12.39, 0.20)], dxfattribs={"layer": "BALCONY"})


# texts
def label(txt, x, y, h=0.16):
    msp.add_text(txt, height=h, dxfattribs={"layer": "TEXT", "style": "PLAN"}
                 ).set_placement((x, y), align=TextEntityAlignment.MIDDLE_CENTER)


def room(name, size, x, y):
    label(name, x, y)
    if size:
        label(size, x, y - 0.26, 0.11)


room("Laundry", "1.96 x 1.20 / 1.43", 2.50, -0.30)
room("Service room", "1.96 x 3.17", 2.78, -2.60)
room("Service toilet", "1.80 x 0.98", 0.90, -4.10)
room("Kitchen", "2.81 x 2.78", 5.25, -1.20)
room("Living / dining", "3.00 x 5.12", 8.20, -2.30)
room("Former bedroom", "open to the living - 2.93 x 3.14", 11.30, -1.70)
room("Hallway", None, 11.60, -4.62)
room("Bedroom", "3.03 x 3.10", 14.40, -1.50)
room("Bathroom", "2.07 x 1.56", 14.95, -4.45)
room("Guest toilet", "1.77 x 1.08", 11.90, -5.85)
room("Balcony", "5.42 x 0.90", 9.68, 0.22)
label("Closet", 10.85, -3.66, 0.10)
label("Closet", 14.95, -3.26, 0.10)
label("Cl.", 10.38, -5.20, 0.10)
label("demolished wall", 9.22, -1.20, 0.09)
label("beam (0.35 drop)", 10.42, -3.20, 0.09)
label("Entrance", 5.55, -4.95, 0.11)
label("Service entr.", 4.30, -4.75, 0.09)
label("APARTMENT D", 8.0, 1.75, 0.25)

# dimensions
ds = doc.dimstyles.new("DIM")
ds.dxf.dimtxt = 0.12
ds.dxf.dimasz = 0.08
ds.dxf.dimtsz = 0.06
ds.dxf.dimexe = 0.05
ds.dxf.dimexo = 0.05
ds.dxf.dimgap = 0.04
ds.dxf.dimdec = 2
ds.dxf.dimtad = 1
ds.dxf.dimzin = 0
ds.dxf.dimdsep = ord(".")
ds.dxf.dimtxsty = "PLAN"


def dim(p1, p2, base, angle=0):
    msp.add_linear_dim(base=base, p1=p1, p2=p2, angle=angle, dimstyle="DIM",
                       dxfattribs={"layer": "DIMENSIONS"}).render()


dim((1.80, 0.20), (3.76, 0.20), (0, 1.0))           # laundry 1.96
dim((3.86, 0.20), (6.67, 0.20), (0, 1.0))           # kitchen 2.81
dim((6.91, 0.60), (12.45, 0.60), (0, 1.0))          # balcony 5.54
dim((12.89, 0.20), (15.92, 0.20), (0, 1.0))         # bedroom 3.03
dim((16.12, 0.0), (16.12, -5.36), (16.7, 0), 90)    # depth 5.36
dim((13.85, -5.51), (15.92, -5.51), (0, -6.0))      # bathroom 2.07
dim((10.85, -6.38), (12.62, -6.38), (0, -6.85))     # guest toilet 1.77
dim((4.87, -5.63), (10.02, -5.63), (0, -6.10))      # living 5.15
dim((1.65, -4.87), (3.61, -4.87), (0, -5.35))       # service room 1.96
dim((0.0, -4.87), (1.65, -4.87), (0, -5.35))        # service toilet 1.65
dim((-0.15, -3.74), (-0.15, -4.72), (-0.6, 0), 90)  # service toilet 0.98
dim((1.65, 0.10), (1.65, -1.10), (1.25, 0), 90)     # laundry 1.20
dim((1.65, -1.10), (1.65, -3.74), (1.25, 0), 90)    # 2.64
dim((1.65, 0.10), (1.65, -3.74), (0.75, 0), 90)     # 3.84 total

OUT.mkdir(exist_ok=True)
doc.saveas(OUT / "apartment-d.dxf")
ezdxf_mpl.qsave(msp, str(OUT / "apartment-d.png"), bg="#FFFFFF", dpi=170, size_inches=(16, 8))
print("wrote", OUT / "apartment-d.dxf", "and .png")
