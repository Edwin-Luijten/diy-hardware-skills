"""Template: parametric enclosure base. Copy to cad/<part>_freecad.py and edit.

Run headless:  freecadcmd cad/<part>_freecad.py
Outputs:       export/<part>.step, export/<part>.stl, export/mesh/<part>.glb (<part> = file name minus _freecad.py)
"""
import os

import FreeCAD
import Import
import MeshPart
import Part

V = FreeCAD.Vector
PART = os.path.basename(__file__).replace("_freecad.py", "").replace(".py", "")  # cad/base_freecad.py -> "base"
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if os.path.basename(ROOT) == ".github" or not os.path.isdir(os.path.join(ROOT, "export")):
    ROOT = os.getcwd()  # running the template in place: write to the current directory

# Every value carries a confidence tag + source (see .github/copilot-instructions.md).
PARAMS = {
    "pcb_l": 50.0,            # UNKNOWN replace from reference/electronics_spec.md
    "pcb_w": 25.0,            # UNKNOWN replace from reference/electronics_spec.md
    "pcb_clear_top": 12.0,    # UNKNOWN tallest part + plug clearance, electronics_spec.md
    "side_gap": 1.0,          # ASSUMED air gap PCB-to-wall
    "wall": 2.0,              # ASSUMED >= 4 perimeters at 0.4 mm nozzle
    "floor": 2.0,             # ASSUMED
    "corner_r": 3.0,          # ASSUMED from design_spec.md radius system
    "chamfer_bottom": 0.6,    # ASSUMED elephant-foot relief
    "insert_hole_d": 4.0,     # ASSUMED CAD value; vendor finished-hole target 4.0 is VERIFIED (cad-freecad/reference/inserts_and_clearances.md). Coupon -> MEASURED
    "insert_depth": 6.2,      # ASSUMED insert length 5.7 + 0.5
    "boss_d": 7.2,            # VERIFIED hole 4.0 + 2 × 1.6 min wall (inserts_and_clearances.md)
}
P = PARAMS


def rounded_box(l, w, h, r):
    box = Part.makeBox(l, w, h)
    vertical = [e for e in box.Edges if abs(e.BoundBox.ZLength - h) < 1e-6]
    return box.makeFillet(r, vertical) if r > 0 else box


def build():
    in_l = P["pcb_l"] + 2 * P["side_gap"]
    in_w = P["pcb_w"] + 2 * P["side_gap"]
    out_l, out_w = in_l + 2 * P["wall"], in_w + 2 * P["wall"]
    h = P["floor"] + P["pcb_clear_top"]

    shell = rounded_box(out_l, out_w, h, P["corner_r"])
    cavity = rounded_box(in_l, in_w, h, max(P["corner_r"] - P["wall"], 0.1))
    cavity.translate(V(P["wall"], P["wall"], P["floor"]))
    body = shell.cut(cavity)

    # Insert bosses in the cavity corners, placed by coordinates (never by Face/Edge index).
    # Overlap them into the walls: exactly tangent cylinders create line contacts and non-manifold meshes.
    inset = P["wall"] + P["boss_d"] / 2 - 0.5
    for x in (inset, out_l - inset):
        for y in (inset, out_w - inset):
            boss = Part.makeCylinder(P["boss_d"] / 2, h - P["floor"], V(x, y, P["floor"]))
            hole = Part.makeCylinder(P["insert_hole_d"] / 2, P["insert_depth"], V(x, y, h - P["insert_depth"]))
            body = body.fuse(boss).cut(hole)
    body = body.removeSplitter()

    # Chamfer bed-facing outer edges: select edges lying in z=0 by bounding box.
    bottom = [e for e in body.Edges if e.BoundBox.ZMax < 1e-6]
    if P["chamfer_bottom"] > 0 and bottom:
        body = body.makeChamfer(P["chamfer_bottom"], bottom)
    return body


def export(shape, name):
    if not shape.isValid() or shape.Volume <= 0:
        raise RuntimeError(f"{name}: invalid solid, not exporting")
    os.makedirs(os.path.join(ROOT, "export", "mesh"), exist_ok=True)
    doc = FreeCAD.newDocument(name)
    obj = doc.addObject("Part::Feature", name)
    obj.Shape = shape
    doc.recompute()
    Import.export([obj], os.path.join(ROOT, "export", f"{name}.step"))
    mesh = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.02, AngularDeflection=0.2, Relative=False)
    mesh.write(os.path.join(ROOT, "export", f"{name}.stl"))
    try:  # glTF keeps names for Blender; fall back to STL if this FreeCAD build lacks it
        Import.export([obj], os.path.join(ROOT, "export", "mesh", f"{name}.glb"))
    except Exception as e:
        print(f"glTF export unavailable ({e}); writing mesh/{name}.stl instead", flush=True)
        mesh.write(os.path.join(ROOT, "export", "mesh", f"{name}.stl"))
    bb = shape.BoundBox
    print(f"exported {name}: {bb.XLength:.2f} x {bb.YLength:.2f} x {bb.ZLength:.2f} mm", flush=True)


export(build(), PART)
