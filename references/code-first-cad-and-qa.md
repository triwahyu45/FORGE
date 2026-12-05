# Code-First Parametric CAD (`build123d` / `cadgen`) & 6-Gate STEP QA

> **Installed Source Skill**: The full `earthtojake/text-to-cad` CAD skill (MIT — `SKILL.md` + 15 manufacturing/modeling/inspection references including `build123d-modeling.md`, `kinematics.md`, `inspection-and-validation.md`, CNC/printing/sheet-metal guides) is installed locally as sibling skill **`cad`** (`../cad/SKILL.md`). Always load `cad` directly for deep build123d/cadgen syntax and manufacturing rules.

Zero-GUI, reproducible Python parametric CAD workflow (distilled from `earthtojake/text-to-cad`, MIT) for building complex multi-part mechanical assemblies (`10–100+` parts) with automated collision/interference detection and dual CAD + 3D-rig export.

---

## 1. Zero-Install Execution (`uvx`)
Run parametric CAD builds and verification scripts cleanly without polluting global Python environments:
```bash
uvx --no-config --managed-python --python 3.13 --from cadgen python src/assembly_main.py
uvx --no-config --managed-python --python 3.13 --from cadgen python checks/check_assembly.py
```

---

## 2. Reference-First Measurement Blueprint (`reference/measurements.json`)
Before writing a single CAD primitive, measure public reference meshes/URDFs or press-kit specs and lock them in JSON:
- Declare explicit units (`"units": "mm"`), coordinate frame (`"x forward, y left, z up"`), floor plane (`z = 0`), and per-part bounding boxes (`lo`, `hi`, `size`, `body`, `rgb`).
- Every downstream part dimension reads from this single source of truth so changing 1 parameter reshapes the assembly cleanly.

---

## 3. Modular 4-Layer Python CAD Architecture
Split every mechanical assembly by responsibility (never dump 80+ parts into one script):
- `src/lib/prims.py` — Reusable parametric helpers (rounded boxes, cylinders, fasteners, simplified servo bodies, standard material colors).
- `src/lib/parts.py` — One small pure function per physical part with explicit mm dimensions.
- `src/lib/assembly.py` — Groups parts into kinematic bodies and supports `build(posed=True)` (standing/display pose) AND `build(posed=False)` (all joints at zero for rigging/simulation).
- `src/<model>.py` — Entry point with dual export decorators:
  - `STEP/<model>.step` (exact B-Rep NURBS for FreeCAD/SolidWorks/3D printing)
  - `GLB/<model>.glb` (colored posed mesh for **`PRISM`** showroom / **`ATELIER`** render)
  - `GLB/<model>_rig.glb` (zero-pose articulated mesh for **`TITAN`** MuJoCo / Three.js rigging)

---

## 4. Mandatory 6-Gate Automated STEP Verification (`checks/check_<model>.py`)
Always run all 6 quantitative checks directly on the **saved `.step` file** (`read_scene("STEP/<model>.step")`) and iterate until every gate passes:
1. **Envelope vs Spec**: Overall `length / width / height` within `±10%` of target dimensions.
2. **Floor Grounding**: Lowest contact point satisfies `|min_z| < 0.05 mm` (no floating or sinking).
3. **Single-Solid Positive Volume**: Every leaf occurrence has `len(shp.solids()) == 1` and `volume > 0` (rejects open shells or degenerate booleans).
4. **L/R Mirror Symmetry**: Mirrored left/right named parts match bounding-box extents symmetrically across the center plane.
5. **Pairwise Boolean Interference (`overlap_volume`)**: Check every intersecting bounding-box pair with `overlap_volume(a, b)`; fail on any clash `> 60 mm³` (iterate placements/clearances until **0 clashing pairs**).
6. **Multi-Angle Visual Preview**: Render `front`, `back`, and `exploded` snapshots (`preview/`) and inspect via `read_file` to catch orientation mistakes (e.g., inverted visors or backward brackets) that numerical checks alone miss.
