---
name: forge
description: "3D Parametric CAD & Engineering suite (FreeCAD 1.1 XML-RPC/FEM, Inventor 2026/2027 COM/MCP, build123d/cadgen) with STEP interference QA and support-free FDM DFM. Use for parametric CAD/STEP/STL/FEM; NOT Blender PBR (atelier) or web 3D (prism)."
license: MIT
compatibility: FreeCAD 1.1 CLI or freecad-mcp, Python 3.10+, build123d/cadgen
---

# FreeCAD MCP Integration & Automation Hub

Provides comprehensive control of FreeCAD parametric 3D CAD modeling, headless batch execution, and interactive GUI manipulation via `freecad-mcp` and the FreeCAD RPC addon.

## Scope & Trigger Context

- **Trigger Keywords**: FreeCAD, CAD, 3D parametric modeling, STEP/STL export, Part workbench, PartDesign, Sketcher, FreeCAD script, FreeCAD FEM analysis, `freecad-mcp`.
- **MCP Server Name**: `freecad`.

## CLI & MCP Setup

- Run the installed CLI as `FreeCADCmd` or `freecadcmd`. For MCP, use `uvx freecad-mcp` with `--freecadcmd` pointing to the executable when it is outside PATH.
- See [Windows CAD paths](references/windows-cad-paths.md) for FreeCAD 1.1 paths, addon layout, and MCP setup.
- **RPC Listener Port**: `127.0.0.1:9875` (XML-RPC).

## Proven Fast-Path Workflows

### 1. Activating the Addon in FreeCAD GUI
1. Launch FreeCAD GUI.
2. Switch workbench dropdown to **MCP Addon**.
3. In the toolbar, click **Start RPC Server**.
4. FreeCAD Report View displays: `RPC server listening on 127.0.0.1:9875`.
5. *(Optional Auto-Start)*: In FreeCAD, go to **Edit → Preferences → MCP Addon** and enable **Auto-start RPC server on startup**.

### 2. Verification Commands
- Ping the running XML-RPC listener with Python:
  ```sh
  python -c "import xmlrpc.client; s = xmlrpc.client.ServerProxy('http://127.0.0.1:9875'); print(s.ping()); print(s.get_rpc_status())"
  ```

### 3. Core MCP Tool Operations
- `list_documents()`: Lists all open documents in FreeCAD.
- `create_document(name)`: Creates a new document.
- `create_object(type, name, doc_name, ...)`: Creates parametric shapes (`Part::Box`, `Part::Cylinder`, etc.).
- `edit_object(name, doc_name, ...)`: Updates dimensions, placements, properties.
- `get_objects(doc_name)` / `get_object(name, doc_name)`: Inspects geometric hierarchy and attributes.
- `get_view(...)`: Captures high-resolution viewport screenshots from active FreeCAD window.
- `execute_code(code)`: Runs Python code synchronously in the active FreeCAD session.
- `execute_code_headless(code, timeout)`: Runs batch scripts via the FreeCAD CLI without GUI.
- `run_fem_analysis(...)`: Executes FEA simulation pipelines on solids.

## Dead-Ends, Pitfalls & Verified Fixes

- **Connection refused:** Check that FreeCAD is running and its RPC listener has started.
- `[Subdirectory nesting in Mod]` -> Extracting `freecad-mcp` root into `Mod` makes FreeCAD miss `InitGui.py`. -> The directory inside `Mod` must be named `FreeCADMCP` and contain `InitGui.py` directly at top level.
- **Video-to-CAD reference frames**: Read video rotation metadata and normalize orientation before measuring. Keep the source aspect ratio when making contact sheets; letterbox instead of forcing portrait frames into landscape tiles. Use known physical dimensions to register planes, and label a plane homography as an envelope/placement check, not a full 3D camera calibration.
- **Collision-only audit missed blocked PCB pins:** `0 mm³` clash checks do not detect pin holes covered by solid housing plastic. Run vertical `section` + clearance cylinder checks across every module via [`templates/freecad_assembly_audit.py`](templates/freecad_assembly_audit.py) before slicing.
- **Small `R=0.6–0.7 mm` fillets left open STL loops:** OCCT tessellation can leave micro-seams (`watertight: false`) even when B-Rep `isValid()` is `True`. Chain directed open half-edges into loops and fan-cap them cleanly with [`templates/stl_loop_cap.py`](templates/stl_loop_cap.py), then re-verify with `cad_qa.py --strict`.
- **CuraEngine CLI `tree` support crash on Windows (`rc=2`):** Complex meshes can crash CuraEngine CLI when `support_enable=true`. Verify base slices via CLI and honestly flag `TREE_SUPPORT` parts (plus `+15–30%` estimated time) for Cura GUI slicing instead of hiding support needs.

## Token-Saving Shortcuts

- Always check `get_rpc_status()` before executing complex GUI operations.
- For non-interactive batch geometry generation or CAD export, prefer `execute_code_headless` to avoid GUI overhead.
- When generating complex geometry, write modular Python scripts using `Part`, `PartDesign`, or `Draft` modules and run via `execute_code`.
- **Autodesk Inventor 2026/2027 (Python COM `win32com` + official MCP)**: Load [`references/inventor-com-and-mcp.md`](references/inventor-com-and-mcp.md). Cheat-sheet: API units are **cm** (`cm = mm/10`); `CastTo(doc,'PartDocument'|'AssemblyDocument')`; `WorkPlanes(1=YZ,2=XZ,3=XY)`, `WorkAxes(1=X,2=Y,3=Z)`; `Profiles.AddForSolid()`; `ReplaceReference` for isolated copies; `AnalyzeInterference` as collision gate; AP214 STEP translator `{90AF7F40-0C01-11D5-8E83-0010B541CD80}`; rotated-part `RangeBox` overestimates, verify footprint from STEP vertices. MCP server `...\Inventor 2027\Bin\AutodeskAssistant\InvMcpStdio.exe` needs arg `/Inventor` (RW) or `/InvRO`, exits 1 without args and 2 if Inventor is not already running. Best hybrid: COM for batch generation, MCP for live edits.
- **Compact Robotics 2D-First Layout, Support-Free FDM DFM & Kinematic/DFA QA**: Load [`references/compact-robotics-2d-first-and-fdm-dfm.md`](references/compact-robotics-2d-first-and-fdm-dfm.md) when designing 3D-printed mechanisms (e.g. swerve modules, gearboxes): 1:1 mm 2D layout first, PETG 0.4 mm tolerances, support-free 2-piece flat prints, experimental **Wave Overhangs** (`OrcaSlicer-WaveOverhangs`, PLA 100% fan), **`Z Contouring` / ZAA** (OrcaSlicer 2.4+ smooth curved tops), **clean bridging trio**, single-BOM M3 + 623ZZ, exploded per-part DFA stack check, coaxial power-flow/gear-mesh proof, and full-motion kinematic mode verification (forward/strafe/diagonal/spin).
- **Code-First Multi-Part CAD (`build123d` / `cadgen`) & 6-Gate STEP QA**: Load [`references/code-first-cad-and-qa.md`](references/code-first-cad-and-qa.md) whenever designing multi-part mechanical assemblies from specs/references (4-layer `prims`/`parts`/`assembly`, dual `STEP` + posed/zero-pose `GLB` export, and automated pairwise `overlap_volume == 0` interference gate).
- **2D Drawing → Native Parametric 3D Job Pipeline**: Load [`references/drawing-2d-to-native-3d-job.md`](references/drawing-2d-to-native-3d-job.md) and copy [`templates/declarative_part_job.json`](templates/declarative_part_job.json) when rebuilding a 2D engineering drawing into a named, editable native part (declarative `Name | Op | Spec` feature table for Inventor/SolidWorks/FreeCAD, PascalCase history naming, `N/N` fully-constrained sketch audit, and volume-delta QA gate).
- **COTS Fasteners, Print Gates & MuJoCo Export**: Load [`references/cots-fasteners-and-print-gates.md`](references/cots-fasteners-and-print-gates.md) for ISO 4762 SHCS / **pan-head anti-crack / magnet pocket** / heat-set insert / bearing shoulder + **compliant press-fit bore fins**, **crush ribs**, and **12-tooth swept pin-holes + flex-tab studs (`Fit Kit`, `180×180 mm` bed ceiling)**, strict FDM pre-print & screwdriver-access gates, `test_coupon.stl` fail-early build packs, zero-scraping COTS sourcing order, and concave STL-to-MuJoCo hull decomposition rules.
- **Multi-Process DFM Pocket Handbook (FDM / CNC Anodizing / Sheet Metal)**: [`references/dfm-pocket-handbook.md`](references/dfm-pocket-handbook.md) *(4–5 walls > infill, teardrop holes, Z-seam/scarf joint, snap-fit `1.5·t·y/L²`, **6-hinge FDM matrix: filament-pin, cone PIP, knuckle, indexing ratchet, split-collar friction, 0.4–0.6 mm TPU living hinge**, `>=M8` printed thread lead-ins, `+0.05 mm` hardcoat anodizing, & sheet-metal `T+R` / `2.5T+R` rules)*

---

- Export CAD-verified link mass, CoM and inertia tensors in known frames and SI units to build the [TITAN Lagrangian $M(q), G(q)$ model](https://github.com/triwahyu45/TITAN/blob/main/references/lagrangian-hamiltonian-control.md).

## Example Prompt → Output

- *Prompt:* "Design a support-free PETG bracket for an M3-mounted servo and verify printability."
- *Output:* Parametric script + `.step`/`.stl` exports + `python -B scripts/cad_qa.py bracket.stl --strict --json` passing + multi-angle preview PNGs.

## Mandatory Self-Audit Gate

Before delivering any CAD model or STEP/STL export:
1. Verify single-solid positive volume, floor grounding, and zero pairwise boolean overlaps (`overlap_volume == 0`) on the saved `.step` file.
2. Verify **real assemblyability (DFA)** via an exploded per-part stack check (no trapped fasteners or uninsertable gears) and **true kinematic/gear-train function** (exact mesh center distance / bevel cone vertex, free coaxial bearing separation, `0` collisions across full `360°` sweep and real operating modes).
3. Capture multi-angle viewport previews (`assembled`, `exploded`, and `ghost/x-ray` or swept motion poses via `get_view()` or preview script) with high-contrast part coloring and inspect visually before reporting done.
4. Audit exported meshes with [cad_qa.py](scripts/cad_qa.py): `python -B scripts/cad_qa.py part.stl assembly.obj --strict --json`. Check topology and signed volume separately from the strict grounding and degeneracy gate.

Optional support: [Trakteer](https://trakteer.id/triwahyu45) or [Saweria](https://saweria.co/triwahyu45).

## Mode Picker, Checkpoints & Preferences

- **Pick variant first (when unspecified):** Offer one compact numbered choice (e.g. CAD backend (`FreeCAD / Inventor / build123d`), manufacturing process (`FDM / CNC / laser`), and tolerance preset) with a recommended default; skip asking if the user already specified it.
- **Stage checkpoints:** Pause briefly for an `"oke"` before expensive/irreversible steps (full render, CAD export, firmware flash, deploy, or publish) unless the user asked for full autopilot.
- **Save user taste:** After completing a run, note confirmed non-secret preferences/defaults (e.g. chosen style, language, chassis, voice) in `.agents/WORKSPACE_STATE.md` or local notes so future runs stay consistent.
- **End-of-task tag:** Close non-trivial tasks with one short tag: `Skill: FORGE` (or `Skill: FORGE (Updated)` if improved); explain details only when asked.

## Auto-Git (Mandatory for Code Projects)
- Auto `git init` + binary-safe `.gitignore` (large exported `.step`/`.stl`/`.glb` if bloated, temp previews, caches, `.env*`) if missing, and create structured `git commit` (`feat:`/`fix:`/`chore:`) after every verified CAD script/assembly iteration.

## Auto-Fix First

- **Auto-fix first:** When hitting solvable local blockers (GPU/WebGPU/headless fallback flags like `--use-angle=swiftshader`, Windows DPI `device_scale_factor=1`, `EPERM` lock retry, stale sync/lock drift, missing venv path), diagnose, fix, and verify automatically before reporting — never stop to ask back. (Still never bypass auth/anti-bot/security checks or run destructive/paid actions without consent.)

## Updates & Feedback (Optional)

- **Weekly update check (read-only):** At most every 7 days, run `python -B scripts/check_updates.py --quiet` (or `~/.config/arsenal/check_updates.py --quiet` when hub-installed; zero telemetry, never auto-overwrites; disable with `--disable`).
- **Private feedback (opt-in):** Missing/outdated `~/.config/arsenal/feedback.json` means **off**; never interrupt work or send raw prompts, transcripts, files, IDs, or telemetry. Only when the user explicitly reports a skill issue/improvement while opted in, run `python -B scripts/report_feedback.py --skill FORGE --kind correction|bug|feature|learning --title "..." --summary "..." [--fix "..."] --submit` (works standalone or via `~/.config/arsenal/report_feedback.py`; sends redacted summary to owner-only private inbox or local outbox; revoke with `--consent off`).