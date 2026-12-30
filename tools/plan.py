"""Apartment D: plan geometry, the single source for the DXF and the 3D viewer.

Units: metres. Origin: x=0 at the west face of the service toilet, y=0 at the
interior face of the facade. y is negative going into the apartment.
"""
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

# ---------------------------------------------------------------- footprint
FOOT = Polygon([
    (1.80, 0.10), (3.81, 0.10), (3.81, 0.0), (6.67, 0.0), (6.67, -0.36),
    (12.89, -0.36), (12.89, 0.0), (15.92, 0.0), (15.92, -5.36),
    (13.85, -5.36), (13.85, -5.05), (12.62, -5.05), (12.62, -6.23),
    (10.85, -6.23), (10.85, -5.63), (10.02, -5.63), (10.02, -5.48),
    (4.87, -5.48), (4.87, -4.43), (5.19, -4.43), (5.19, -2.78),
    (4.72, -2.78), (4.72, -4.28), (3.61, -4.28), (3.61, -4.59),
    (1.65, -4.59), (1.65, -4.72), (0.0, -4.72), (0.0, -3.74), (1.80, -3.74),
])
assert FOOT.is_valid

# ---------------------------------------------------------------- walls
walls = FOOT.buffer(0.15, join_style=2).difference(FOOT)
extra = [
    box(3.66, 0.0, 16.12, 0.20),          # facade 0.20
    box(15.92, -5.51, 16.12, 0.20),       # east wall 0.20
    box(1.65, 0.10, 3.86, 0.20),          # laundry outer wall 0.10
    box(6.67, -0.36, 7.04, 0.20),         # column left of balcony
    box(12.32, -0.36, 12.89, 0.20),       # column right of balcony
    box(4.72, -4.43, 5.19, -2.78),        # duct block by the kitchen
    box(12.62, -6.23, 13.85, -5.05),      # duct block by the guest toilet
    # interior partitions
    box(1.80, -1.42, 3.11, -1.10),        # laundry / service room (window wall)
    box(3.11, -1.42, 3.76, -1.33),
    box(3.76, -4.28, 3.86, 0.10),         # service room + laundry / kitchen
    box(1.80, -4.59, 1.85, -3.74),        # service toilet / service room (thin door partition)
    box(6.67, -2.88, 6.76, -0.36),        # kitchen east wall
    box(5.19, -2.88, 6.76, -2.78),        # kitchen south wall
    box(9.76, -4.20, 11.99, -4.10),       # former bedroom closet, back
    box(9.76, -4.20, 9.86, -3.50),        # former bedroom closet, west side
    box(11.74, -4.20, 11.99, -3.50),      # former bedroom closet, east side
    box(9.76, -0.76, 9.91, -0.36),        # column between living and former bedroom, 15 x 40 cm
    box(12.79, -3.76, 12.89, -0.36),      # former bedroom / bedroom
    box(13.75, -3.80, 15.92, -3.70),      # bedroom closet, back
    box(13.75, -3.98, 13.85, -3.10),      # bedroom closet, west side
    box(13.75, -5.05, 13.85, -4.55),      # bathroom west wall
    box(10.85, -5.15, 12.62, -5.05),      # guest toilet north wall
    box(10.75, -5.63, 10.85, -5.05),      # guest toilet / hallway closet
    box(9.67, -5.48, 10.02, -5.05),       # column at hallway entrance
]
walls = unary_union([walls] + extra)
walls = walls.difference(box(7.04, -0.26, 12.32, 3.0))      # balcony recess
walls = walls.intersection(box(-2, -10, 20, 0.20))           # nothing beyond facade

# shafts inside duct blocks
SHAFTS = [box(4.80, -3.60, 5.11, -2.86),
          box(12.72, -6.13, 12.95, -5.15),
          box(13.05, -6.13, 13.75, -5.50)]

# openings ------------------------------------------------------------
# doors: (cut box or None, hinge, closed end, open end)
DOORS = [
    (box(4.72, -5.40, 4.87, -4.50), (4.87, -5.40), (4.87, -4.50), (5.77, -5.40)),   # main entrance
    (box(3.96, -4.43, 4.66, -4.28), (4.66, -4.28), (3.96, -4.28), (4.66, -3.58)),   # service entrance
    (box(3.76, -1.24, 3.86, -0.58), (3.86, -1.24), (3.86, -0.58), (4.52, -1.24)),   # laundry (opens into the kitchen)
    (box(3.76, -4.15, 3.86, -3.45), (3.76, -4.15), (3.76, -3.45), (3.06, -4.15)),   # service room
    (box(1.80, -4.45, 1.85, -3.80), (1.85, -4.45), (1.85, -3.80), (2.50, -4.45)),   # service toilet
    (box(6.67, -2.75, 6.76, -2.05), (6.67, -2.75), (6.67, -2.05), (5.97, -2.75)),   # kitchen / living
    (None, (9.86, -4.20), (9.86, -5.00), (10.66, -4.20)),                           # hallway
    (None, (12.79, -3.76), (11.99, -3.76), (12.79, -2.96)),                         # former bedroom
    (None, (12.89, -3.76), (13.69, -3.76), (12.89, -2.96)),                         # bedroom
    (None, (13.85, -4.55), (13.85, -3.98), (14.42, -4.55)),                         # bathroom
    (box(11.34, -5.15, 11.99, -5.05), (11.99, -5.15), (11.34, -5.15), (11.99, -5.80)),  # guest toilet
]
WINDOWS = [
    box(4.57, 0.0, 6.32, 0.20),        # kitchen
    box(13.26, 0.0, 15.08, 0.20),      # bedroom
    box(15.92, -5.28, 16.12, -4.53),   # bathroom
    box(7.14, -0.36, 9.60, -0.26),     # living -> balcony
    box(10.20, -0.36, 12.22, -0.26),    # former bedroom -> balcony
    box(1.95, -1.42, 2.95, -1.10),     # service room -> laundry
]
for cut, *_ in DOORS:
    if cut is not None:
        walls = walls.difference(cut)
for w in WINDOWS + SHAFTS:
    walls = walls.difference(w)

# closets
CLOSETS = [box(9.86, -4.10, 11.74, -3.50), box(13.85, -3.70, 15.92, -3.10),
           box(10.02, -5.63, 10.75, -5.05)]
