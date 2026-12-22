"""Headless geometry checks for exported CAD. Run with FreeCAD's console binary:

  freecadcmd validate_freecad.py --pass "[options] export/*.step export/*.stl"

(freecadcmd forwards exactly one token after --pass, so quote all arguments
together; globs are expanded by the script.)

Options (all optional):
  --build-volume X,Y,Z     Printer build volume in mm (default 256,256,256).
  --min-wall MM            Flag walls thinner than this (default 1.2 = ASSUMED
                           3 perimeters of a 0.4 mm nozzle; use your own value).
  --wall-samples N         Sample points per face edge for the wall check (default 3).
  --interfere A B          Report overlap volume between two STEP files that are
                           exported in assembled position (repeatable). Fails if > 0.01 mm³.
  --spec FILE              electronics_spec.md: compare each "Envelope" row's STEP
                           bounding box with its L/W/H (sorted) within --spec-tol.
                           Use "--spec none" only if the project has no bought modules.
  --spec-tol MM            Tolerance for --spec (default 0.5).
  --params FILE            A cad/*_freecad.py: check every PARAMS entry has a tag.
  --final                  Fail closed before a final print: requires --params and --spec;
                           fails on ESTIMATED/ASSUMED/UNKNOWN/untagged PARAMS and on envelope
                           rows with no STEP, UNKNOWN/non-numeric L/W/H, or a non-VERIFIED/
                           MEASURED tag (these are WARN without --final).

Exit code 0 = all checks passed, 1 = at least one FAIL.
"""
import os
import re
import sys

import FreeCAD
import Mesh
import Part

TAGS = ("VERIFIED", "MEASURED", "ESTIMATED", "ASSUMED", "UNKNOWN")
fails = []


def out(msg):
    print(msg, flush=True)


def fail(msg):
    fails.append(msg)
    out("FAIL " + msg)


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


def parse_args():
    args = script_args("validate_freecad.py")
    opt = {"vol": (256.0, 256.0, 256.0), "wall": 1.2, "samples": 3, "inter": [],
           "spec": None, "tol": 0.5, "params": None, "final": False, "files": []}
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--build-volume":
            opt["vol"] = tuple(float(v) for v in args[i + 1].split(",")); i += 2
        elif a == "--min-wall":
            opt["wall"] = float(args[i + 1]); i += 2
        elif a == "--wall-samples":
            opt["samples"] = int(args[i + 1]); i += 2
        elif a == "--interfere":
            opt["inter"].append((args[i + 1], args[i + 2])); i += 3
        elif a == "--spec":
            opt["spec"] = args[i + 1]; i += 2
        elif a == "--spec-tol":
            opt["tol"] = float(args[i + 1]); i += 2
        elif a == "--params":
            opt["params"] = args[i + 1]; i += 2
        elif a == "--final":
            opt["final"] = True; i += 1
        elif a.startswith("--"):
            raise SystemExit(f"unknown option {a}")
        else:
            opt["files"].append(a); i += 1
    return opt


def fits(dims, vol):
    """True if the box fits the build volume in any axis-aligned orientation."""
    return all(d <= v + 1e-6 for d, v in zip(sorted(dims), sorted(vol)))


def wall_check(shape, min_wall, n):
    """Sample each face, step inward along the normal and look for early exits.
    Heuristic: catches thin plates/ribs; sharp edges and tiny fillets can false-positive."""
    thin = []
    depths = [min_wall * f for f in (0.25, 0.5, 0.75, 0.95)]
    for fi, face in enumerate(shape.Faces):
        u0, u1, v0, v1 = face.ParameterRange
        for a in range(n):
            for b in range(n):
                u = u0 + (u1 - u0) * (a + 0.5) / n
                v = v0 + (v1 - v0) * (b + 0.5) / n
                p = face.valueAt(u, v)
                if not face.isInside(p, 1e-4, True):
                    continue
                nrm = face.normalAt(u, v)
                if face.Orientation == "Reversed":
                    nrm = nrm * -1
                start = p - nrm * 0.01
                if not shape.isInside(start, 1e-4, False):
                    continue
                for d in depths:
                    if not shape.isInside(p - nrm * d, 1e-4, True):
                        thin.append((fi, round(d, 2), tuple(round(c, 1) for c in p)))
                        break
    return thin


def check_step(path, opt):
    shape = Part.read(path)
    solids = shape.Solids
    out(f"\n== {path}: {len(solids)} solid(s)")
    if not solids:
        fail(f"{path}: no solids (surface-only export?)")
        return
    if not shape.isValid():
        fail(f"{path}: shape.isValid() is False")
    bb = shape.BoundBox
    dims = (bb.XLength, bb.YLength, bb.ZLength)
    out(f"   bbox {dims[0]:.2f} x {dims[1]:.2f} x {dims[2]:.2f} mm, volume {shape.Volume:.1f} mm³")
    if not fits(dims, opt["vol"]):
        fail(f"{path}: {dims} does not fit build volume {opt['vol']} in any orientation")
    for i, s in enumerate(solids):
        if s.Volume <= 0:
            fail(f"{path}: solid {i} has non-positive volume (inverted?)")
    if opt["wall"] > 0:
        thin = wall_check(shape, opt["wall"], opt["samples"])
        if thin:
            out(f"WARN {path}: {len(thin)} sample(s) thinner than {opt['wall']} mm; first: "
                + "; ".join(f"face{f} <{d}mm at {p}" for f, d, p in thin[:5]))
        else:
            out(f"   walls >= {opt['wall']} mm at all samples")


def check_stl(path, opt):
    m = Mesh.Mesh(path)
    bb = m.BoundBox
    dims = (bb.XLength, bb.YLength, bb.ZLength)
    out(f"\n== {path}: {m.CountFacets} facets, bbox {dims[0]:.2f} x {dims[1]:.2f} x {dims[2]:.2f} mm")
    if not m.isSolid():
        fail(f"{path}: mesh is not closed")
    if m.hasNonManifolds():
        fail(f"{path}: mesh has non-manifold edges")
    if m.hasSelfIntersections():
        fail(f"{path}: mesh self-intersects")
    if not fits(dims, opt["vol"]):
        fail(f"{path}: does not fit build volume {opt['vol']}")
    if max(dims) < 2:
        out(f"WARN {path}: largest dimension < 2 mm — exported in metres or inches?")


def check_interference(a, b):
    sa, sb = Part.read(a), Part.read(b)
    vol = sa.common(sb).Volume
    msg = f"interference {os.path.basename(a)} ∩ {os.path.basename(b)} = {vol:.3f} mm³"
    if vol > 0.01:
        fail(msg)
    else:
        out("OK   " + msg)


def check_spec(spec, tol, final):
    """Rows in a table whose header has 'STEP' plus L, W, H columns."""
    def gap(msg):
        (fail if final else lambda m: out("WARN " + m))(msg + (" — required for --final" if final else ""))

    if not os.path.exists(spec):
        fail(f"spec: {spec} not found")
        return
    text = open(spec, encoding="utf-8").read().splitlines()
    hdr = None
    rows = 0
    base = os.path.dirname(os.path.abspath(spec))
    for line in text:
        if not line.startswith("|"):
            hdr = None
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if hdr is None:
            low = [c.lower() for c in cells]
            if any("step" in c for c in low) and {"l", "w", "h"} <= {c.split()[0] for c in low if c}:
                hdr = low
            continue
        if set(line) <= set("|-: "):
            continue
        row = dict(zip(hdr, cells + [""] * (len(hdr) - len(cells))))
        rows += 1
        label = next(iter(row.values())) or f"row {rows}"
        step = next((v for k, v in row.items() if "step" in k), "").strip("` ")
        tag = next((v for k, v in row.items() if k in ("tag", "confidence")), "").strip("` ").upper()
        if tag not in ("VERIFIED", "MEASURED"):
            gap(f"spec row '{label}': L/W/H tag is '{tag or 'missing'}', not VERIFIED/MEASURED")
        if not step or step.upper() in ("-", "—", "N/A", "NONE"):
            gap(f"spec row '{label}': no STEP model — envelope not checked")
            continue
        if "UNKNOWN" in step.upper():
            gap(f"spec row '{label}': no STEP model yet (UNKNOWN) — envelope not checked")
            continue
        try:
            want = sorted(float(row[k]) for k in row if k.split()[0] in ("l", "w", "h"))
        except ValueError:
            gap(f"spec row '{label}': non-numeric L/W/H — envelope not checked")
            continue
        p = step if os.path.exists(step) else os.path.join(base, "..", step)
        if not os.path.exists(p):
            fail(f"spec: STEP file {step} not found")
            continue
        bb = Part.read(p).BoundBox
        got = sorted((bb.XLength, bb.YLength, bb.ZLength))
        diff = max(abs(g - w) for g, w in zip(got, want))
        msg = f"spec {step}: STEP bbox {[round(g, 2) for g in got]} vs spec {want} (max diff {diff:.2f} mm)"
        if diff > tol:
            fail(msg + " — model or datasheet reading is wrong")
        else:
            out("OK   " + msg)
    if rows == 0:
        gap(f"spec {spec}: no envelope table (header with STEP, L, W, H) or no rows")


def check_params(path, final):
    src = open(path, encoding="utf-8").read()
    m = re.search(r"^PARAMS\s*=\s*\{(.*?)^\}", src, re.S | re.M)
    if not m:
        fail(f"{path}: no top-level PARAMS = {{...}} block")
        return
    counts = {t: 0 for t in TAGS}
    bad = []
    for line in m.group(1).splitlines():
        k = re.match(r'\s*["\'](\w+)["\']\s*:', line)
        if not k:
            continue
        t = re.search(r"#\s*(" + "|".join(TAGS) + r")\b", line)
        if not t:
            bad.append(f"{k.group(1)} (untagged)")
            continue
        counts[t.group(1)] += 1
        if final and t.group(1) in ("ESTIMATED", "ASSUMED", "UNKNOWN"):
            bad.append(f"{k.group(1)} ({t.group(1)})")
    out(f"\n== PARAMS {path}: " + ", ".join(f"{k}={v}" for k, v in counts.items()))
    if bad:
        (fail if (final or any("untagged" in b for b in bad)) else out)(
            f"{path}: not ready for final print: " + ", ".join(bad))


def main():
    opt = parse_args()
    for f in opt["files"]:
        ext = f.lower().rsplit(".", 1)[-1]
        if ext in ("step", "stp"):
            check_step(f, opt)
        elif ext == "stl":
            check_stl(f, opt)
        else:
            out(f"SKIP {f}: unsupported type")
    for a, b in opt["inter"]:
        check_interference(a, b)
    if opt["final"] and not opt["params"]:
        fail("--final needs --params cad/<part>_freecad.py")
    if opt["final"] and not opt["spec"]:
        fail("--final needs --spec reference/electronics_spec.md (or --spec none if there are no bought modules)")
    if opt["spec"] and opt["spec"].lower() != "none":
        check_spec(opt["spec"], opt["tol"], opt["final"])
    if opt["params"]:
        check_params(opt["params"], opt["final"])
    out(f"\nRESULT: {'FAIL (' + str(len(fails)) + ')' if fails else 'PASS'}")
    sys.exit(1 if fails else 0)


main()
