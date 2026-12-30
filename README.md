# Apartment D in 3D

An interactive 3D model of an apartment, built from its floor plan. It runs in the browser, on desktop and mobile.

**Live demo:** https://federicovigi.github.io/apartment-3d/

![The 3D model seen from above](docs/screenshot.png)

- **Model:** drag to rotate, scroll or pinch to zoom, and tap a room to walk in.
- **Plan:** the view from above, with room sizes.
- **Walk:** move with the arrow keys, W/A/S/D or the on-screen buttons, and drag to look around. Tap the small plan to jump to another spot.
- **Settings:** ceiling height, beam drop, cut walls, fixtures and the demolished wall.

## Files

| Path | What it is |
|---|---|
| `index.html` | The 3D viewer. This is the page GitHub Pages serves. |
| `plan/apartment-d.dxf` | The 2D plan in metres, with layers. It opens in AutoCAD, LibreCAD or QCAD. |
| `plan/apartment-d.png` | A preview of the 2D plan. |
| `tools/plan.py` | The geometry: walls, doors, windows, closets and shafts. |
| `tools/build_dxf.py` | Draws the DXF and its preview. |
| `tools/build_viewer.py` | Puts the geometry into the viewer and writes `index.html`. |
| `tools/viewer.template.html` | The viewer's layout, styles and code. |

## Run it locally

Open `index.html` in a browser. It needs an internet connection, because Three.js and the font load from a CDN.

## Change the plan

Edit `tools/plan.py` for walls and openings, or `tools/viewer.template.html` for the viewer. Don't edit `index.html` directly, because the build overwrites it. Then rebuild:

```sh
pip install -r requirements.txt
python tools/build_dxf.py
python tools/build_viewer.py
```

Beam, fixtures and room names in the 3D view are set in the template, not in `plan.py`.

## Accuracy

Most horizontal measurements come from the dimensions written on the original plan. These parts are estimates:

- **Heights:** the plans give none. The ceiling (2.60 m), doors (2.05 m) and window sills are typical values.
- **Beam and column:** the 0.35 m beam drop and the 0.15 m column width are approximate.
- **Openings:** some door and window positions were measured from photos of the plans, so they can be off by about 10 cm.
- **Fixtures:** they are placed from a sales brochure and only show the layout.

Measure on site before you buy or build anything.
