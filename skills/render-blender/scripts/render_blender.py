"""Headless render of CAD-exported meshes (written for Blender 4.2+; tested on 5.2 LTS).

blender -b --factory-startup -P render_blender.py --python-exit-code 1 -- \
    --parts export/mesh/*.glb --mode studio|exploded|lineart --out render/x.png \
    [--size 1600x2400] [--design reference/design_spec.md] [--engine auto|cycles|eevee] \
    [--samples 64] [--explode 25] [--stack] [--view iso|front|top] [--background 12181f]

- Imports only CAD exports (.glb/.gltf/.stl/.obj/.ply); never edits geometry.
- Scene units are mm. glTF is metres by spec; Blender's importer converts it to scene units
  (checked on Blender 5.2). STL/OBJ/PLY from FreeCAD are read as mm. Per-part sizes are printed:
  compare them with the cad-freecad validator's bounding boxes.
- Colours/finishes come from the design_spec.md CMF table (columns: Mesh file, Colour hex, Finish).
- After rendering it reloads the image and fails (exit 1) if size is wrong or the image is blank.
"""
import argparse
import glob
import math
import os
import re
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--parts", nargs="+", required=True)
ap.add_argument("--mode", choices=("studio", "exploded", "lineart"), default="studio")
ap.add_argument("--out", required=True)
ap.add_argument("--size", default="1600x2400")
ap.add_argument("--design", default="reference/design_spec.md")
ap.add_argument("--engine", choices=("auto", "cycles", "eevee"), default="auto")
ap.add_argument("--samples", type=int, default=64)
ap.add_argument("--explode", type=float, default=25.0, help="gap between exploded parts, mm")
ap.add_argument("--stack", action="store_true", help="explode along Z in any mode (e.g. line-art steps)")
ap.add_argument("--view", choices=("iso", "front", "top"), default="iso")
ap.add_argument("--background", default="12181f", help="studio/exploded world colour hex")
a = ap.parse_args(argv)
W, H = (int(v) for v in a.size.lower().split("x"))

FINISH = {  # (metallic, roughness) — art-direction starting points, not material data
    "matte": (0.0, 0.8), "satin": (0.0, 0.5), "gloss": (0.0, 0.2), "silk": (0.0, 0.35),
    "brass": (1.0, 0.3), "steel": (1.0, 0.35), "rubber": (0.0, 0.9), "pcb": (0.0, 0.4),
}


def hex_rgba(h):
    h = h.strip().lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (1.0,)


def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def read_cmf(path):
    """Map mesh basename -> (hex, finish) from the first table with 'mesh' and 'colour/color' columns."""
    cmf = {}
    if not os.path.exists(path):
        print(f"note: {path} not found; using neutral grey", flush=True)
        return cmf
    hdr = None
    for line in open(path, encoding="utf-8"):
        if not line.lstrip().startswith("|"):
            hdr = None
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if hdr is None:
            low = [c.lower() for c in cells]
            if any("mesh" in c for c in low) and any("colo" in c for c in low):
                hdr = low
            continue
        if set(line.strip()) <= set("|-: "):
            continue
        row = dict(zip(hdr, cells))
        mesh = os.path.basename(next((v for k, v in row.items() if "mesh" in k), "").strip("` "))
        col = next((v for k, v in row.items() if "colo" in k), "")
        fin = next((v for k, v in row.items() if "finish" in k), "satin").lower()
        m = re.search(r"#?([0-9a-fA-F]{6})", col)
        if mesh and m:
            cmf[os.path.splitext(mesh)[0]] = (m.group(1), next((f for f in FINISH if f in fin), "satin"))
    return cmf


def set_engine(pref):
    order = {"cycles": ["CYCLES"], "eevee": ["BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"],
             "auto": ["CYCLES", "BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"]}[pref]
    for e in order:
        try:
            bpy.context.scene.render.engine = e
            return e
        except TypeError:
            continue
    raise SystemExit(f"no render engine from {order} available")


def material(name, rgba, finish, emission=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    lin = tuple(srgb_to_linear(c) for c in rgba[:3]) + (1.0,)
    bsdf.inputs["Base Color"].default_value = lin
    met, rough = FINISH[finish]
    bsdf.inputs["Metallic"].default_value = met
    bsdf.inputs["Roughness"].default_value = rough
    if emission:  # flat white fill for line art
        bsdf.inputs["Emission Color"].default_value = (1, 1, 1, 1)
        bsdf.inputs["Emission Strength"].default_value = 1.0
    return mat


# --- scene
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 0.001
scene.unit_settings.length_unit = "MILLIMETERS"

files = sorted({f for p in a.parts for f in (glob.glob(p) or [p])})
if not files:
    raise SystemExit("no part files")
cmf = read_cmf(a.design)
objs = []
for f in files:
    before = set(bpy.data.objects)
    ext = f.lower().rsplit(".", 1)[-1]
    if ext in ("glb", "gltf"):
        bpy.ops.import_scene.gltf(filepath=f)
    elif ext == "stl":
        bpy.ops.wm.stl_import(filepath=f)
    elif ext == "obj":
        bpy.ops.wm.obj_import(filepath=f)
    elif ext == "ply":
        bpy.ops.wm.ply_import(filepath=f)
    else:
        raise SystemExit(f"unsupported {f} (Blender has no STEP import; export a mesh from FreeCAD)")
    new = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
    key = os.path.splitext(os.path.basename(f))[0]
    for o in new:
        # glTF is metres; Blender's importer converts to scene units (mm) when unit scale is set.
        # If a version doesn't, the part arrives ~1000x too small: fix it here.
        if ext in ("glb", "gltf") and max(o.dimensions) < 1.0:
            o.scale = (1000, 1000, 1000)
            o.location = o.location * 1000
        bpy.context.view_layer.objects.active = o
        for s in bpy.context.selected_objects:
            s.select_set(False)
        o.select_set(True)
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        o["part"] = key
    objs += new
    dims = ", ".join(" x ".join(f"{d:.2f}" for d in o.dimensions) for o in new)
    print(f"imported {f}: {len(new)} mesh object(s), {dims} mm (compare with the CAD bbox)", flush=True)

if a.mode == "exploded" or a.stack:
    # Move each input file as one rigid group so multi-mesh .glb parts (PCBs, fastener sets) stay intact.
    def zr(o):
        zs = [(o.matrix_world @ Vector(c)).z for c in o.bound_box]
        return min(zs), max(zs)
    groups = {}
    for o in objs:
        groups.setdefault(o["part"], []).append(o)
    spans = {k: (min(zr(o)[0] for o in g), max(zr(o)[1] for o in g)) for k, g in groups.items()}
    z = 0.0
    for k in sorted(groups, key=lambda k: spans[k][0]):
        zmin, zmax = spans[k]
        for o in groups[k]:
            if o.parent not in groups[k]:  # children follow their moved parent
                o.matrix_world.translation.z += z - zmin
        z += (zmax - zmin) + a.explode
        bpy.context.view_layer.update()

for o in objs:
    hexcol, fin = cmf.get(o["part"], ("9aa0a6", "satin"))
    if a.mode == "lineart":
        m = material(f"white_{o.name}", (1, 1, 1, 1), "matte", emission=True)
    else:
        m = material(f"cmf_{o['part']}", hex_rgba(hexcol), fin)
    o.data.materials.clear()
    o.data.materials.append(m)

# --- framing
bpy.context.view_layer.update()
pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
center, radius = (lo + hi) / 2, (hi - lo).length / 2
direction = {"iso": Vector((1, -1.2, 0.9)), "front": Vector((0, -1, 0.05)), "top": Vector((0, -0.01, 1))}[a.view].normalized()

cam_data = bpy.data.cameras.new("cam")
cam = bpy.data.objects.new("cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
cam_data.clip_start, cam_data.clip_end = 1.0, radius * 20
if a.mode == "lineart":
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = radius * 2.2
    dist = radius * 4
else:
    cam_data.lens = 70
    fov = 2 * math.atan(cam_data.sensor_width / (2 * cam_data.lens)) * min(W, H) / max(W, H)
    dist = radius / math.sin(fov / 2) * 1.1
cam.location = center + direction * dist
cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()

# --- world, lights, engine
world = bpy.data.worlds.new("world")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
r = scene.render
r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100
r.image_settings.file_format = "PNG"
engine = set_engine("eevee" if a.mode == "lineart" and a.engine == "auto" else a.engine)
if engine == "CYCLES":
    scene.cycles.samples = a.samples
if a.mode == "lineart":
    bg.inputs["Color"].default_value = (1, 1, 1, 1)
    scene.view_settings.view_transform = "Standard"
    r.use_freestyle = True
    scene.view_layers[0].use_freestyle = True
    scene.view_layers[0].freestyle_settings.mode = "EDITOR"
    r.line_thickness_mode = "ABSOLUTE"
    r.line_thickness = max(1.0, W / 800)
    fs = scene.view_layers[0].freestyle_settings
    lineset = fs.linesets[0] if fs.linesets else fs.linesets.new("lines")
    if lineset.linestyle is None:  # an empty factory scene has no linestyle -> "strokes set empty"
        lineset.linestyle = bpy.data.linestyles.new("ink")
    lineset.linestyle.color = (0, 0, 0)
    lineset.linestyle.thickness = max(1.0, W / 800)
else:
    bg.inputs["Color"].default_value = hex_rgba(a.background)
    bg.inputs["Strength"].default_value = 0.6
    # Light falloff uses Blender units (1 BU = 1 mm here), so power scales with distance².
    for name, vec, energy in (("key", (1, -1, 1.4), 150.0), ("rim", (-1, 1.2, 1.0), 80.0), ("fill", (-1.2, -0.6, 0.4), 40.0)):
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = energy * radius ** 2
        ld.size = radius
        lo_ = bpy.data.objects.new(name, ld)
        scene.collection.objects.link(lo_)
        lo_.location = center + Vector(vec).normalized() * radius * 3
        lo_.rotation_euler = (center - lo_.location).to_track_quat("-Z", "Y").to_euler()

os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
r.filepath = os.path.abspath(a.out)
print(f"rendering {a.mode} with {engine} at {W}x{H} -> {a.out}", flush=True)
bpy.ops.render.render(write_still=True)

# --- self-check
img = bpy.data.images.load(os.path.abspath(a.out))
w, h = img.size
import numpy as np  # bundled with Blender

px = np.empty(w * h * img.channels, dtype=np.float32)
img.pixels.foreach_get(px)
rgb = px.reshape(-1, img.channels)[:, :3]
spread = float(rgb.std())
ok = (w, h) == (W, H) and spread > 0.01
print(f"CHECK {a.out}: {w}x{h} (want {W}x{H}), pixel std {spread:.3f} -> {'PASS' if ok else 'FAIL'}", flush=True)
if not ok:
    sys.exit(1)
