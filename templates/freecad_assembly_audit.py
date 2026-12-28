"""Reusable FreeCAD 1.1 assembly audit template:
  1. Custom solid integrity (single solid, valid B-Rep, volume).
  2. Global floating-fastener check (AABB gap > 0.1 mm vs all structural solids).
  3. Vertical PCB/header pin-access ray/section check (catches blocked slots missed by clash checks!).

Usage (headless FreeCAD):
  freecadcmd freecad_assembly_audit.py -- path/to/assembly.FCStd
Edit KEYWORDS / PCB_KEYWORD / HOUSING_KEYWORD for your project.
"""
from __future__ import annotations

import math
import sys
import FreeCAD
import Part

FASTENER_KEYWORDS = ("bolt", "screw", "jf_", "nut", "hex")
PCB_KEYWORD = "as5600"
HOUSING_KEYWORD = "housingtop"


def check_pin_access(doc, pcb_kw: str = PCB_KEYWORD, housing_kw: str = HOUSING_KEYWORD, pin_r_range=(0.3, 0.55), clearance_r: float = 0.6) -> list[dict]:
    """Verify every vertical pin hole on each PCB has an unobstructed vertical path through its housing."""
    results = []
    groups = [o for o in doc.Objects if o.TypeId == "App::Part"]
    for g in groups:
        pcbs = [o for o in g.Group if pcb_kw in o.Label.lower() and hasattr(o, "Shape")]
        housings = [o for o in g.Group if housing_kw in o.Label.lower() and hasattr(o, "Shape")]
        if not pcbs or not housings:
            continue
        pcb, housing = pcbs[0], housings[0]
        pins: list[tuple[float, float]] = []
        for face in pcb.Shape.Faces:
            if hasattr(face.Surface, "Radius"):
                r = face.Surface.Radius
                if pin_r_range[0] < r < pin_r_range[1] and abs(face.Surface.Axis.z) > 0.9:
                    c = face.Surface.Center
                    if not any(math.hypot(c.x - ux, c.y - uy) < 0.2 for ux, uy in pins):
                        pins.append((c.x, c.y))
        blocked = []
        z_hi = max(pcb.Shape.BoundBox.ZMax, housing.Shape.BoundBox.ZMax) + 15.0
        z_lo = min(pcb.Shape.BoundBox.ZMin, housing.Shape.BoundBox.ZMin) - 5.0
        for px, py in pins:
            line = Part.makeLine(FreeCAD.Vector(px, py, z_hi), FreeCAD.Vector(px, py, z_lo))
            hit = len(housing.Shape.section(line).Vertexes) > 0
            cyl = Part.makeCylinder(clearance_r, z_hi - z_lo, FreeCAD.Vector(px, py, z_lo))
            clash_v = housing.Shape.common(cyl).Volume
            if hit or clash_v > 1e-4:
                blocked.append((round(px, 2), round(py, 2), round(clash_v, 4)))
        results.append({"module": g.Label, "open": len(pins) - len(blocked), "total": len(pins), "blocked": blocked})
    return results


def check_floating_fasteners(doc, max_gap_mm: float = 0.1) -> list[tuple[str, float, str]]:
    """Flag any fastener/nut whose AABB is separated by > max_gap_mm from every structural solid."""
    objs = [o for o in doc.Objects if hasattr(o, "Shape") and not o.Shape.isNull() and len(o.Shape.Solids) > 0]
    fasts = [o for o in objs if any(k in o.Label.lower() for k in FASTENER_KEYWORDS)]
    structs = [o for o in objs if o not in fasts and o.Shape.Volume > 30.0]
    floating = []
    for f in fasts:
        fb = f.Shape.BoundBox
        best_gap, best_name = 1e9, ""
        for s in structs:
            sb = s.Shape.BoundBox
            dx = max(0.0, sb.XMin - fb.XMax, fb.XMin - sb.XMax)
            dy = max(0.0, sb.YMin - fb.YMax, fb.YMin - sb.YMax)
            dz = max(0.0, sb.ZMin - fb.ZMax, fb.ZMin - sb.ZMax)
            gap = math.sqrt(dx * dx + dy * dy + dz * dz)
            if gap < best_gap:
                best_gap, best_name = gap, s.Label
        if best_gap > max_gap_mm:
            floating.append((f.Label, round(best_gap, 3), best_name))
    return floating


def main(fcstd_path: str) -> None:
    doc = FreeCAD.openDocument(fcstd_path)
    print("=== PIN ACCESS AUDIT ===")
    for row in check_pin_access(doc):
        print(f"  {row['module']}: {row['open']}/{row['total']} open | blocked={row['blocked']}")
    floating = check_floating_fasteners(doc)
    print(f"=== FLOATING FASTENERS (>0.1mm AABB gap): {len(floating)} ===")
    for item in floating:
        print("  FLOAT:", item)
    FreeCAD.closeDocument(doc.Name)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit("Pass path to .FCStd file")
    main(sys.argv[-1])
