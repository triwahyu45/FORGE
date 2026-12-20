---
name: forge
description: "3D Parametric CAD & Engineering suite (FreeCAD 1.1 XML-RPC/FEM, Inventor 2026/2027 COM/MCP, build123d/cadgen) with STEP interference QA and support-free FDM DFM. Use for parametric CAD/STEP/STL/FEM; NOT Blender PBR (atelier) or web 3D (prism)."
license: MIT
compatibility: Windows (FreeCAD 1.1 + freecad-mcp) or cross-platform uvx cadgen/build123d
---

# FreeCAD MCP Integration & Automation Hub

Provides comprehensive control of FreeCAD parametric 3D CAD modeling, headless batch execution, and interactive GUI manipulation via `freecad-mcp` and the FreeCAD RPC addon.

## Scope & Trigger Context

- **Trigger Keywords**: FreeCAD, CAD, 3D parametric modeling, STEP/STL export, Part workbench, PartDesign, Sketcher, FreeCAD script, FreeCAD FEM analysis, `freecad-mcp`.
- **MCP Server Name**: `freecad` (configured in `Antigravity global mcp_config.json`).

## Verified Paths, Commands & Schemas

- **FreeCAD 1.1 Executables**:
  - GUI: `C:\Program Files\FreeCAD 1.1\bin\FreeCAD.exe`
  - Headless CLI: `C:\Program Files\FreeCAD 1.1\bin\FreeCADCmd.exe`
- **FreeCAD Addon Mod Directories**:
  - FreeCAD 1.1: `%APPDATA%\FreeCAD\v1-1\Mod\FreeCADMCP\`
  - FreeCAD unversioned / fallback: `%APPDATA%\FreeCAD\Mod\FreeCADMCP\`
  - **Required Structure**: Directory must contain `InitGui.py` directly (e.g. `%APPDATA%\FreeCAD\v1-1\Mod\FreeCADMCP\InitGui.py`).
- **Antigravity Global MCP Entry** (`Antigravity global mcp_config.json`):
  ```json
  "freecad": {
    "command": "%USERPROFILE%\\.local\\bin\\uvx.exe",
    "args": [
      "freecad-mcp",
      "--freecadcmd",
      "C:\\Program Files\\FreeCAD 1.1\\bin\\FreeCADCmd.exe"
    ]
  }
  ```
- **RPC Listener Port**: `127.0.0.1:9875` (XML-RPC).

## Proven Fast-Path Workflows

### 1. Activating the Addon in FreeCAD GUI
1. Launch FreeCAD GUI (`FreeCAD.exe`).
2. Switch workbench dropdown to **MCP Addon**.
3. In the toolbar, click **Start RPC Server**.
4. FreeCAD Report View displays: `RPC server listening on 127.0.0.1:9875`.
5. *(Optional Auto-Start)*: In FreeCAD, go to **Edit → Preferences → MCP Addon** and enable **Auto-start RPC server on startup**.

### 2. Verification Commands
- Check TCP port listener:
  ```powershell
  Test-NetConnection -ComputerName 127.0.0.1 -Port 9875
  ```
- Check XML-RPC ping from Python:
  ```powershell
  py -3.12 -c "import xmlrpc.client; s = xmlrpc.client.ServerProxy('http://127.0.0.1:9875'); print(s.ping()); print(s.get_rpc_status())"
  ```

### 3. Core MCP Tool Operations
- `list_documents()`: Lists all open documents in FreeCAD.
- `create_document(name)`: Creates a new document.
- `create_object(type, name, doc_name, ...)`: Creates parametric shapes (`Part::Box`, `Part::Cylinder`, etc.).
- `edit_object(name, doc_name, ...)`: Updates dimensions, placements, properties.
- `get_objects(doc_name)` / `get_object(name, doc_name)`: Inspects geometric hierarchy and attributes.
- `get_view(...)`: Captures high-resolution viewport screenshots from active FreeCAD window.
- `execute_code(code)`: Runs Python code synchronously in the active FreeCAD session.
- `execute_code_headless(code, timeout)`: Runs batch scripts via `FreeCADCmd.exe` without GUI.
- `run_fem_analysis(...)`: Executes FEA simulation pipelines on solids.

## Dead-Ends, Pitfalls & Verified Fixes

- `[WinError 10061 / Connection Refused]` -> FreeCAD GUI is closed or the "Start RPC Server" button was not clicked. -> Verify FreeCAD is running and port 9875 is listening.
- `[Subdirectory nesting in Mod]` -> Extracting `freecad-mcp` root into `Mod` makes FreeCAD miss `InitGui.py`. -> The directory inside `Mod` must be named `FreeCADMCP` and contain `InitGui.py` directly at top level.
- `[Windows PowerShell execution policy blocks .ps1 shims]` -> Calling `uvx.ps1` fails with execution policy error. -> Call `%USERPROFILE%\.local\bin\uvx.exe` directly.
- `[FreeCAD not in PATH]` -> Headless execution fails when `FreeCADCmd` cannot be located. -> Explicitly supply `--freecadcmd "C:\Program Files\FreeCAD 1.1\bin\FreeCADCmd.exe"` in MCP args.
- **Video-to-CAD reference frames**: Read video rotation metadata and normalize orientation before measuring. Keep the source aspect ratio when making contact sheets; letterbox instead of forcing portrait frames into landscape tiles. Use known physical dimensions to register planes, and label a plane homography as an envelope/placement check, not a full 3D camera calibration.

## Token-Saving Shortcuts

- Always check `get_rpc_status()` before executing complex GUI operations.
- For non-interactive batch geometry generation or CAD export, prefer `execute_code_headless` to avoid GUI overhead.
- When generating complex geometry, write modular Python scripts using `Part`, `PartDesign`, or `Draft` modules and run via `execute_code`.
- **Autodesk Inventor 2026/2027 (Python COM `win32com` + official MCP)**: Load [`references/inventor-com-and-mcp.md`](references/inventor-com-and-mcp.md). Cheat-sheet: API units are **cm** (`cm = mm/10`); `CastTo(doc,'PartDocument'|'AssemblyDocument')`; `WorkPlanes(1=YZ,2=XZ,3=XY)`, `WorkAxes(1=X,2=Y,3=Z)`; `Profiles.AddForSolid()`; `ReplaceReference` for isolated copies; `AnalyzeInterference` as collision gate; AP214 STEP translator `{90AF7F40-0C01-11D5-8E83-0010B541CD80}`; rotated-part `RangeBox` overestimates, verify footprint from STEP vertices. MCP server `...\Inventor 2027\Bin\AutodeskAssistant\InvMcpStdio.exe` needs arg `/Inventor` (RW) or `/InvRO`, exits 1 without args and 2 if Inventor is not already running. Best hybrid: COM for batch generation, MCP for live edits.
- **Compact Robotics 2D-First Layout, Support-Free FDM DFM & Kinematic/DFA QA**: Load [`references/compact-robotics-2d-first-and-fdm-dfm.md`](references/compact-robotics-2d-first-and-fdm-dfm.md) when designing 3D-printed mechanisms (e.g. swerve modules, gearboxes): 1:1 mm 2D layout first, PETG 0.4 mm tolerances, support-free 2-piece flat prints, single-BOM M3 + 623ZZ, exploded per-part DFA stack check, coaxial power-flow/gear-mesh proof, and full-motion kinematic mode verification (forward/strafe/diagonal/spin).
- **Code-First Multi-Part CAD (`build123d` / `cadgen`) & 6-Gate STEP QA**: Load [`references/code-first-cad-and-qa.md`](references/code-first-cad-and-qa.md) whenever designing multi-part mechanical assemblies from specs/references (4-layer `prims`/`parts`/`assembly`, dual `STEP` + posed/zero-pose `GLB` export, and automated pairwise `overlap_volume == 0` interference gate).

---

## Mandatory Self-Audit Gate

Before delivering any CAD model or STEP/STL export:
1. Verify single-solid positive volume, floor grounding, and zero pairwise boolean overlaps (`overlap_volume == 0`) on the saved `.step` file.
2. Verify **real assemblyability (DFA)** via an exploded per-part stack check (no trapped fasteners or uninsertable gears) and **true kinematic/gear-train function** (exact mesh center distance / bevel cone vertex, free coaxial bearing separation, `0` collisions across full `360°` sweep and real operating modes).
3. Capture multi-angle viewport previews (`assembled`, `exploded`, and `ghost/x-ray` or swept motion poses via `get_view()` or preview script) with high-contrast part coloring and inspect visually before reporting done.

## Weekly Update Check (Read-Only)

At most once every 7 days, if `~/.config/arsenal/check_updates.py` exists, run `python -B ~/.config/arsenal/check_updates.py --quiet`. It compares local commit SHAs against public `triwahyu45/ARSENAL/skills.lock` over HTTPS with zero telemetry, zero user/device identifiers, and never auto-overwrites files. When an update exists, notify the user with the manual update command (`git pull --ff-only` or re-run the installer); stay silent otherwise. Disable anytime with `--disable`.

## Optional Skill Feedback (One-Time Consent)

The ARSENAL installer asks once (default **off**). Standalone setup may offer the same choice once during installation. During tasks, missing or outdated `~/.config/arsenal/feedback.json` means off. Never interrupt work for feedback or queue reports without opt-in. Consent applies across ARSENAL skills and can be revoked with `python -B ~/.config/arsenal/report_feedback.py --consent off`.

When the user explicitly reports a problem, correction, or improvement to this skill, an opted-in agent may submit only the skill name, category, concise generalized summary, and optional verified fix. Never copy raw prompts, transcripts, files, user/account identifiers, credentials, or passive usage data. Do not ask again for each report after consent.

Use `python -B ~/.config/arsenal/report_feedback.py --skill SKILL --kind correction|bug|feature|learning --title "short title" --summary "sanitized summary" [--fix "verified fix"] --submit`. The helper verifies an owner-only private inbox; if it is unavailable, it keeps the redacted report in the local outbox. Never submit to a public repo, issue, discussion, or URL. If the helper is missing, do not create a public fallback.

