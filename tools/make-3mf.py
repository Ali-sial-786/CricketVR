"""Packs the printable STLs into ready-to-slice 3MF files for a 256 x 256 mm
bed (Bambu Lab A1 / P2S). Each part stays a separate object, so you can set
per-part settings (e.g. 100 % infill on the bolt and clip) in the slicer.

Usage: python3 tools/make-3mf.py   (needs: pip install trimesh lxml networkx)
"""
from pathlib import Path
import trimesh

ROOT = Path(__file__).resolve().parents[1]
STL = ROOT / "hardware/bat-handle/stl"
OUT = ROOT / "hardware/bat-handle/3mf"

# (stl name, centre x, centre y) on a 256 x 256 plate, already print-oriented
PLATES = {
    "cricketvr_bat_all_parts.3mf": [
        ("frame", 95, 175),
        ("handle", 205, 175),
        ("bolt", 65, 85),
        ("clip", 125, 85),
    ],
    "cricketvr_fit_test.3mf": [("fit_test_rings", 128, 128)],
}


def place(name, cx, cy):
    mesh = trimesh.load(STL / f"{name}.stl")
    lo, hi = mesh.bounds
    mesh.apply_translation([cx - (lo[0] + hi[0]) / 2, cy - (lo[1] + hi[1]) / 2, -lo[2]])
    lo, hi = mesh.bounds
    assert lo[0] >= 2 and lo[1] >= 2 and hi[0] <= 254 and hi[1] <= 254 and hi[2] <= 250, f"{name} off the plate"
    return mesh


OUT.mkdir(parents=True, exist_ok=True)
for filename, parts in PLATES.items():
    scene = trimesh.Scene()
    boxes = []
    for name, cx, cy in parts:
        mesh = place(name, cx, cy)
        boxes.append((name, mesh.bounds))
        scene.add_geometry(mesh, node_name=name, geom_name=name)
    # parts must not overlap on the plate
    for i, (a, ba) in enumerate(boxes):
        for b, bb in boxes[i + 1:]:
            gap = max(bb[0][0] - ba[1][0], ba[0][0] - bb[1][0], bb[0][1] - ba[1][1], ba[0][1] - bb[1][1])
            assert gap > 5, f"{a} and {b} are too close ({gap:.1f} mm)"
    scene.export(OUT / filename)
    print(f"{filename}: {', '.join(n for n, *_ in parts)}")
