# 2D Drawing → Native Parametric 3D Job Pipeline (`FORGE` Reference)

> Pattern distilled from the `mastercad.id` Alpha v4 workflow reel (`DhUHTURxxXI`): decouple **declarative feature specs** from **CAD-specific API scripts** so one verified job builds cleanly as a human-editable native part in Inventor, SolidWorks, or FreeCAD.

## Why Declarative Job Specs Beat Raw One-Off CAD Scripts

| Approach | Strength / Weakness |
| :--- | :--- |
| **Raw one-off CAD script** | AI rewrites API boilerplate (`TransientObjects`, `Profiles.AddForSolid`, `SetThroughAllExtent`) from scratch per app; fragile and skips sketch/volume checks unless hand-written every time. |
| **Declarative job (`Name \| Op \| Spec`) + backend adapter** | AI only fills verified dimensions and feature ops; one shared job targets Inventor COM, SolidWorks, or FreeCAD; sketch-lock and volume-diff QA run automatically on every build. |

## 5-Step Workflow

1. **Read & Lock 2D Dimensions First**
   - Extract overall height/footprint, diameters (`Ø`), bolt-hole counts & PCD, wall thickness, thread callouts (e.g., `G 3/4`), fillets (`R`), chamfers, and angled-face orientations directly from the 2D drawing before creating geometry.
   - Note projection standard and scale (`mm · 1:1`, first- vs third-angle). Confirm any missing or ambiguous dimension with the user before building.
2. **Author the Declarative Feature Table (PascalCase Naming)**
   - Order features so history stays clean and rebuild-safe: **Base/Foot → Primary Body/Revolve → Bosses/Flanges/Ports → Internal Cuts/Bores → Fastener Holes & Patterns → Fillets/Chamfers → Threads**.
   - Pair singular seed cuts with plural pattern features (`FootBolt` → `FootBolts`, `FlangeBolt` → `FlangeBolts`); suffix edge treatments with `Blend` or `Chamfer` (e.g., `PipeBlend`, `EndChamfer`).
   - Example table:
     | Name | Op | Spec |
     | :--- | :--- | :--- |
     | `Foot` | `extrude` | rectangular base, 4-corner profile |
     | `Body` | `revolve` | stepped profile around central axis |
     | `Pipe` | `extrude` | circle `R15`, `18 mm` |
     | `PortLeft` | `cut` | circle `R7.5`, `55 mm` |
     | `FootBolt` | `cut` | `Ø10`, depth `10 mm` |
     | `FootBolts` | `pattern_circular` | `4x`, `PCD 70` |
     | `PipeBlend` | `fillet` | `R4` |
     | `EndChamfer` | `chamfer` | `1 mm` |
     | `PipeThread` | `thread` | `G 3/4` |
3. **Execute Feature-by-Feature Into Native Part**
   - Pass the job to the selected CAD adapter (Inventor COM / SolidWorks / FreeCAD `PartDesign`) and log build duration per feature (`k/N`).
   - Keep **every feature named** in the browser/history tree so engineers can inspect, suppress, or edit any step manually afterward.
4. **Automated Sketch-Lock Audit**
   - Inspect every sketch after build: confirm **all sketches are fully constrained** (`N/N sketches locked`, total dimension count recorded) so geometry cannot drift unexpectedly on future parameter edits.
5. **Automated Volume-Delta Gate & Handoff**
   - Compare the native solid's measured volume against the analytical/drawing reference volume (flag anything above `0.1%` discrepancy; tight benchmark is `<= 0.01%`).
   - Deliver the **native editable file** (`.ipt` / `.sldprt` / `.FCStd`) alongside `.step` export and a concise build summary (feature count, sketch-lock count, volume delta, build time).

## Quick Example Patterns
- **Valve / Housing:** `18` named features (`Foot`, `Body`, `Flange`, `Pipe`, `Relief`, `ThreadLand`, `Bore`, `PortLeft/Right`, `FootBolt/s`, `FlangeBolt/s`, `PipeBlend`, `FlangeBlend`, `ShoulderChamfer`, `EndChamfer`, `PipeThread`) with `12/12` fully constrained sketches.
- **Splined Shaft (`45` grooves):** Model base revolve + single groove cut seed + circular pattern (`45x`) rather than sketching 45 teeth manually.
- **Angled-Hole Bracket:** Build primary stepped body first → construct datum/work plane on the sloped face → sketch and cut transverse bore → audit sketch lock.

## QA Checklist
- [ ] All dimensions traced back to the 2D drawing (zero guessed radii/depths).
- [ ] History tree ordered logically with PascalCase feature names (zero anonymous `Extrusion1`/`Sketch7`).
- [ ] `N/N` sketches reported fully constrained (no floating lines).
- [ ] Volume delta measured and reported against analytical/reference target.
- [ ] Native editable CAD file opens cleanly in the target CAD app and exports valid `.step`.
