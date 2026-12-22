"""Tolerance coupon: one strip of test holes around a nominal diameter.

  freecadcmd tolerance_coupon_freecad.py --pass "--name m3_insert --nominal 4.0 \
      --below 0.2 --above 0.3 --step 0.1 --depth 6 [--out export/coupons]"

Makes holes from nominal-below to nominal+above in `step` increments. Quote all
arguments as one string: freecadcmd forwards only one token after --pass.

Print it in the real material/orientation, then test-fit the real part (insert,
screw, pin, bearing) and record results with the fit-check skill.
Hole i (from the left) has i+1 dimples in front of it; the strip's left end has
a notch. Outputs <out>/coupon_<name>.step and .stl.
"""
import os
import sys

import FreeCAD
import Import
import MeshPart
import Part

V = FreeCAD.Vector


def script_args(script):
    """Args after the script name. freecadcmd forwards only ONE token after --pass,
    so pass everything as one quoted string: --pass "--opt 1 export/*.step"."""
    import glob
    import shlex
    me = next(i for i, a in enumerate(sys.argv) if a.endswith(script))
    out = []
    for tok in sys.argv[me + 1:]:
        if tok == "--pass":
            continue
        for t in shlex.split(tok):
            out.extend(sorted(glob.glob(t)) or [t] if any(c in t for c in "*?[") else [t])
    return out


ARGS = script_args("tolerance_coupon_freecad.py")


def arg(name, default):
    return ARGS[ARGS.index(name) + 1] if name in ARGS else default


name = arg("--name", "coupon")
nominal = float(arg("--nominal", "3.0"))
below, above, inc = (float(arg(k, d)) for k, d in (("--below", "0.2"), ("--above", "0.3"), ("--step", "0.1")))
steps = [round(-below + inc * i, 4) for i in range(int(round((below + above) / inc)) + 1)]
depth = float(arg("--depth", "6"))
out = arg("--out", os.path.join(os.getcwd(), "export", "coupons"))

pitch = max(nominal + max(steps), 0) + 4.0
length = pitch * len(steps) + 4.0
width = nominal + max(steps) + 10.0
height = depth + 1.0  # 1 mm floor; through-holes would hide bottom elephant-foot effects

body = Part.makeBox(length, width, height)
for i, s in enumerate(steps):
    x = 2.0 + pitch * (i + 0.5)
    y = width / 2 + 2.0
    body = body.cut(Part.makeCylinder((nominal + s) / 2, depth, V(x, y, height - depth)))
    for k in range(i + 1):  # index dimples
        dx = (k - i / 2) * 1.2
        body = body.cut(Part.makeSphere(0.4, V(x + dx, 2.0, height)))
body = body.cut(Part.makeBox(1.5, 3, height, V(0, 0, 0)))  # left-end notch
body = body.removeSplitter()
if not body.isValid():
    raise RuntimeError("coupon geometry invalid")

os.makedirs(out, exist_ok=True)
doc = FreeCAD.newDocument("coupon")
obj = doc.addObject("Part::Feature", f"coupon_{name}")
obj.Shape = body
doc.recompute()
step = os.path.join(out, f"coupon_{name}.step")
Import.export([obj], step)
MeshPart.meshFromShape(Shape=body, LinearDeflection=0.01, AngularDeflection=0.2, Relative=False).write(step[:-5] + ".stl")
print(f"coupon {name}: holes " + ", ".join(f"#{i + 1}={nominal + s:.2f}mm" for i, s in enumerate(steps)), flush=True)
print(f"wrote {step} and .stl ({length:.1f} x {width:.1f} x {height:.1f} mm)", flush=True)
