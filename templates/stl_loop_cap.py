"""Reusable trimesh STL helper:
  1. Seal small open boundary loops (e.g. OCCT R=0.6–0.7mm fillet seam gaps) into a watertight solid.
  2. Report bed contact area, >45° overhang area, and honest print mode (SUPPORT_FREE_OK vs TREE_SUPPORT).

Usage:
  python -B stl_loop_cap.py path/to/part.stl --repair
  python -B stl_loop_cap.py path/to/dir/
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path
import numpy as np
import trimesh


def cap_open_loops(mesh: trimesh.Trimesh) -> tuple[trimesh.Trimesh, int]:
    """Chain directed open half-edges into closed loops and fan-cap each loop cleanly."""
    f = mesh.faces
    directed = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    edge_set = set(map(tuple, directed))
    open_he = [(u, v) for (u, v) in edge_set if (v, u) not in edge_set]
    if not open_he:
        return mesh, 0

    nxt: dict[int, list[int]] = defaultdict(list)
    for u, v in open_he:
        nxt[v].append(u)
    used: set[tuple[int, int]] = set()
    loops: list[list[int]] = []
    for u, v in open_he:
        if (u, v) in used:
            continue
        loop = [v, u]
        used.add((u, v))
        cur = u
        while True:
            cands = [w for w in nxt[cur] if (w, cur) not in used]
            if not cands:
                break
            w = cands[0]
            used.add((w, cur))
            if w == loop[0]:
                break
            loop.append(w)
            cur = w
        loops.append(loop)

    verts = mesh.vertices.tolist()
    faces = mesh.faces.tolist()
    for loop in loops:
        if len(loop) < 3:
            continue
        centroid = np.array([verts[i] for i in loop]).mean(axis=0).tolist()
        c_idx = len(verts)
        verts.append(centroid)
        n = len(loop)
        for i in range(n):
            faces.append([loop[i], loop[(i + 1) % n], c_idx])

    repaired = trimesh.Trimesh(vertices=np.array(verts), faces=np.array(faces), process=True)
    trimesh.repair.fix_normals(repaired)
    trimesh.repair.fix_winding(repaired)
    return repaired, len(loops)


def report_printability(path: Path, repair: bool = False) -> None:
    m = trimesh.load(path, force="mesh")
    capped = 0
    if repair and not m.is_watertight:
        m2, capped = cap_open_loops(m)
        if m2.is_watertight and m2.body_count == 1 and m2.volume > 0:
            m2.export(path)
            m = m2
    zc = m.triangles_center[:, 2]
    n = m.face_normals
    a = m.area_faces
    bed = float(a[(n[:, 2] < -0.95) & (zc < m.bounds[0, 2] + 0.15)].sum())
    ovh45 = float(a[(n[:, 2] < -0.7071) & (zc > m.bounds[0, 2] + 0.25)].sum())
    adhesion = "brim" if bed < 100.0 else "none"
    mode = "TREE_SUPPORT" if ovh45 > 150.0 else "SUPPORT_FREE_OK"
    print(
        f"{path.name:30s} wt={str(m.is_watertight):5s} bodies={m.body_count} "
        f"zmin={m.bounds[0,2]:6.3f} bed={bed:6.1f} ovh45={ovh45:6.1f} "
        f"adh={adhesion:4s} mode={mode}" + (f" (capped={capped})" if capped else "")
    )


def main() -> None:
    p = argparse.ArgumentParser(description="Seal micro STL fillet seam loops and report overhang status")
    p.add_argument("target", help="STL file or directory of STLs")
    p.add_argument("--repair", action="store_true", help="Cap open boundary loops and overwrite if watertight")
    args = p.parse_args()
    t = Path(args.target)
    files = sorted(t.glob("*.stl")) if t.is_dir() else [t]
    for fp in files:
        report_printability(fp, repair=args.repair)


if __name__ == "__main__":
    main()
