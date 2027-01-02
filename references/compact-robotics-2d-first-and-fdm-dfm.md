# Compact Robotics CAD: 2D-First Layout + Support-Free FDM DFM

Load when designing a compact 3D-printed mechanism (e.g. coaxial differential swerve module, small drivetrain, gearbox) before/while modeling in 3D CAD.

## 1. 2D-first parametric prototyping (before any 3D CAD)
1. Build a **1:1 mm 2D interactive layout** (HTML/SVG or matplotlib with sliders) driven by one `params.json`.
2. Check in 2D, in this order: **competition/envelope footprint at ANY rotation** (use circumscribed circle / max radial vertex, not AABB) -> **motor body & rear connector/cable clearance** (>= 8 mm behind motor/encoder pins) -> **Z stack-up** (side elevation with every part's Z-range) -> **ground clearance & ramp breakover** (lowest solid vs floor must exceed the ramp breakover clearance computed from wheelbase + ramp angle) -> **gear center distances** and tooth phase.
3. Verify every cylinder/ring/motor/cable clearance numerically in Python (pairwise distance / overlap checks) and fail the build on any violation; only then hand `params.json` to the 3D builder.
4. Prefer low-profile layouts (wheel inside the ring gears, horizontal tangential motors) over tall side-spur drops; ground clearance and total height are usually the binding constraints.

## 2. Support-free FDM DFM checklist (0.4 mm nozzle, PETG)
- **Print flat**: every part has one large flat face for the bed. Split carriers/housings/ring gears into **2-piece halves** bolted with M3 so nothing needs supports.
- **Overhang <= 45 deg** everywhere; use chamfers/teardrop holes instead of horizontal bridges; truss/lightening cutouts as triangles or 45 deg slots.
- **Gear orientation**: teeth facing UP (bevel/face gears) with the gear's flat back on the bed; helical/spur gears print with axis vertical.
- **Module**: `m >= 1.0-1.25 mm` (strong, printable at 0.4 mm). Crossed-helical 45 deg pairs need verified center distance, hand/angle, pitch diameters and zero tooth-phase interference.
- **PETG tolerances**: M3 clearance hole **3.4 mm**; M3 hex-nut trap **5.65 mm** flat-to-flat (insert from side/top, depth ~2.6 mm); gear **backlash 0.22 mm**; radial print clearance **0.25 mm**; motor mounts with **slotted M3 holes (±0.5 mm)** so mesh can be tuned after printing.
- **Single-BOM hardware**: standardize on M3 bolts + M3 nuts and one bearing size (e.g. `623ZZ` 3x10x4) across the whole robot (rollers, axles). Fewer SKUs = faster assembly and spares.
- **Flat top deck**: counterbored flush M3 heads, 20x20 mm M3 grid, cable slots; mount encoders/sensors under the deck so the top stays free for electronics.
- Estimate filament (lightweight trusses ~180-220 g for a 3-module base) and confirm each part fits the printer bed (e.g. 220x220 mm).

- **Audit added material in assembly coordinates.** Recover the print-to-assembly transform before making a support-free gusset. Clip the trial taper to the actual shoulder footprints, subtract the original part, then check the added volume against surrounding solids and cable/pin passage witnesses. Record the original seating contact separately from new interference. A short, one-sided snap-lip cantilever is assessed by its projection, while a bridge needs anchors at both ends.
- **Bound rotation-invariant clearances once.** For coaxial neighbors, bound the trial with its radius and Z envelope. Use conservative radial and axial bounds from CAD faces to exclude separated parts over the entire rotation. Use exact pose checks on the remaining moving parts and label lower bounds separately from measured minimum distances.

## 3. Coaxial differential (two-motor) math
- Two motors drive two coaxial rings (outer/inner); wheel speed ∝ difference, steering ∝ sum. With ring teeth `Z_ring_outer/inner`, motor pinion `Z_motor_pinion`, wheel bevel `Z_wheel_bevel`:
  `total_drive_reduction = (Z_ring_outer / Z_motor_pinion) / (Z_ring_inner / Z_wheel_bevel)`
- Target reduction from the required wheel speed: `v = pi * D_wheel * rpm_wheel / 60`; e.g. 43 mm wheel at ~500 rpm ≈ 1.13 m/s. `rpm_wheel = rpm_motor_loaded / reduction` (use loaded, not no-load, rpm).
- **Torque doubling**: both motors contribute to drive when driving straight (`tau_wheel ≈ 2 * tau_motor * reduction * eta`), giving roughly 2x the torque of a single-motor-per-axis design at the same ratio; steering uses the differential component.
- Verify with a numeric script (ratio, rpm, speed, torque) and re-check after any tooth-count change.

## 4. Assemblyability (DFA), True Gear-Train & Live Kinematic Verification
Never declare a mechanism "done" from a static zero-interference check alone. Before finalizing any drivetrain or moving assembly, verify all 4 pillars:

1. **Exploded Per-Part Assemblyability (DFA — "Can it actually be built?")**:
   - Verify a clean **axial exploded stack** (top-down or side-in) with explicit insertion order: flat plates/brackets sandwich gears and bearings with accessible bolts/standoffs — **zero trapped fasteners, zero unreachable screws, zero captive gears that cannot be inserted**.
   - Design **modular drop-in sub-assemblies** (e.g., independent corner swerve pods, recessed central electronics bay, removable top deck/acrylic cover, accessible power switch / E-stop) so any module can be serviced without tearing down the whole robot.
2. **True Gear-Train & Coaxial Power-Flow Proof ("Do the gears really work?")**:
   - **Coaxial separation**: When two motions share one axis (e.g., independent drive shaft running inside a hollow steering tube via bearings, or coaxial dual rings), verify independent bearing support and radial/axial clearance so the inner shaft spins freely with zero rubbing or binding.
   - **Real mesh geometry**: Verify exact pitch-circle center distances (`CD = m*(Z1+Z2)/2`), bevel cone-vertex intersection (`Z_pinion : Z_gear`), or timing-belt center distance (`GT2` pulley pitch + belt loop), plus realistic FDM tooth sizing (`m >= 1.0–1.25 mm` compact, `m = 1.5–2.0 mm` heavy duty).
   - **X-Ray / Ghost power-flow trace**: Ghost the outer housing and trace each actuator branch independently from motor shaft to output (e.g., Branch A: Steer Motor -> Spur/Belt -> Steer Gear -> Fork; Branch B: Drive Motor -> Belt/Pinion -> Coaxial Shaft -> Bevel -> Wheel).
3. **Full-Motion Kinematic Validation ("Does it actually run?")**:
   - Lock the base/chassis (`Grounded = True`), constrain every moving joint properly (including `RotateRotate` / gear ratios), and sweep **all real operating modes**:
     - **Module level**: Full `0°–360°` continuous steering sweep + full `360°` wheel/pinion spin (check set-screws, collars, cables, and forks at `0°/90°/180°/270°` = `0` collisions).
     - **Robot level**: Verify every locomotion mode (e.g., holonomic/swerve: Forward, Sideways/Strafe, Diagonal, In-Place Spin, and Simultaneous Spin-While-Driving).
4. **Mandatory 3-View Visual Inspection**:
   - Always inspect: (a) **Assembled high-contrast multi-angle** (distinct colors for frame, gears, motors, tires, hardware), (b) **Exploded per-part stack** (proving assembly order), and (c) **Ghost/X-Ray or swept motion poses** (proving internal gear mesh & clearance).

## 5. CuraEngine 5.14+ Direct-Drive PETG Slicing & Per-Layer G-Code QA
Verified lessons for high-reliability, low-waste PETG slicing (apply as general rules, re-measure on each machine):

- **Layer-0 mid-plane recess trap**: CuraEngine samples Layer 0 at `layer_height_0 / 2`. A slight bottom recess sitting just above that plane drops all bottom `SKIN` silently, making Layer 1 bridge in mid-air. Always compare horizontal cross-section areas just below and above `layer_height_0 / 2`; flatten the recess in CAD **or** increase `layer_height_0` per-part (then re-verify ceiling/pocket Z shifts).
- **Brimless wide parts vs tiny-base brim**: High bed heat (`85–90 °C` PETG) plus hot nozzle squish closes narrow `~0.20 mm` brim gaps into welded seams. Drop brim entirely on wide flat parts (keep `3×` outer injected skirt for priming), set `support_brim_enable=False`, `brim_location="outside"`, `material_flow_layer_0=100%`, and keep brim only on tiny-base/tall parts (use `~0.35 mm` easy-peel gap, or wider `6 mm` brim for `<20 mm²` footprints).
- **Cura 5.14+ fan & support verification traps**:
  - Set `skin_support_fan_speed` equal to max part fan (its default `100%` spikes silently on skin paths).
  - Verify **zero `M106`** inside `;LAYER:0` — tiny brimless parts can emit mid-ramp cooling fan lines on Layer 0; clamp Layer 0 to `M107`.
  - When parsing G-code, filter out `Z-hop` travel elevations so they are not misread as interleaved `0.02 mm` support layers.
  - After changing `layer_height` on any supported gear/housing (e.g. `0.14 -> 0.16 mm`), verify **every** horizontal overhang Z band still has `SUPPORT-INTERFACE` segments — a small height bump can silently drop an entire upper shelf's tree support.
- **Bolt-bore protection & 1-layer sacrificial bridge membrane**:
  - With `support_type="everywhere"`, add explicit `anti_overhang_mesh` blockers plus post-slice XY keepout clipping inside small bolt bores and assert `0` hits per bore.
  - For internal hex/counterbore steps over a smaller bore where flipping worsens bed contact, add a **1-layer sacrificial bridge membrane** (thickness = 1× `layer_height`, `wall_line_count=1`, `skin_outline_count=0`, `bridge_settings_enabled=True`) so the slicer deposits straight two-sided anchored chords instead of floating concentric rings; drill/punch out cleanly during assembly.
- **Fast-safe PETG flow & stringing balance**:
  - Prefer `cubic` infill over `gyroid` for print speed, higher travel speed (`210–220 mm/s`), modest `Z-hop` (`0.2 mm`), and capped `combing` (`10–15 mm`) to snap stringing oozes — **note:** `cubic` still crosses itself in the same layer like `grid`, so switch to **`gyroid` / `cross-hatch`** if nozzle scraping hits infill (wall scraping still needs Z-hop, flow, and overhang-cooling checks).
  - Match nozzle temperature to actual volumetric flow and thermistor behavior: running near PETG's floor (`~230 °C`) starves fast `100+ mm/s` extrusion into dashed blobs; tune upward to the lowest smooth continuous flow point, and avoid running PTFE-lined hotends continuously above `250 °C` on multi-hour prints.
  - Before trusting external chamfer/gusset edits, run full assembly interference & rotating-sweep checks — a 45° gusset that clears moving parts can still clash with a static housing neighbor.
  - Keep firmware/printer checks grounded in the official vendor wiki: note bed-before-nozzle heat ordering on startup, check for nozzle-throat/PTFE leaks when dark scorched specks appear, avoid directional external room fans during printing, and cool bed gently before removing PETG parts.

## 6. 3D-Printed Capstan Drive (Zero-Backlash Cable Reduction)
Ideal for backdrivable, quiet, zero-backlash robotic joints (quasi-direct-drive arms, gimbals, pan/tilt, haptic rigs) using a NEMA stepper/BLDC motor + Dyneema/braided steel cable + 3D-printed drum:

- **Effective Pitch-Diameter Reduction Ratio:**
  $$N = \frac{D_{\text{drum}} + d_{\text{cable}}}{d_{\text{pinion}} + d_{\text{cable}}}$$
  *(always include cable thickness $d_{\text{cable}}$ — ignoring it skews small-pinion ratios significantly!)*
- **Capstan (Eytelwein) Hold Equation:**
  $$T_{\text{load}} \le T_{\text{hold}}\,e^{\mu\theta}$$
  where $\mu$ is cable-to-drum friction (printed polymer groove + Dyneema/braided steel) and $\theta$ is total wrap angle in **radians** (e.g., `3–5` wraps around the threaded/grooved pinion so $e^{\mu\theta}$ prevents slip without crushing bearings).
- **FDM Design Checklist (Zero-Backlash, Serviceable):**
  1. **Threaded/grooved pinion sleeve** (printed accent sleeve over motor shaft + set-screw/D-cut) keeps cable wraps from climbing or overlapping.
  2. **Two-groove drum + internal anchor/tensioner pocket** (e.g. trapped nut / wedge block / spring idler) so one cable pulls CW and the opposing leg pulls CCW with positive preload ($T_{\text{slack}} > 0$ under peak acceleration).
  3. **Dual-bearing carrier sandwich** (upper/lower flanged plates bolted on corner standoffs around central drum bearings + outer lightening trusses) keeps radial cable preload strictly inside the housing, sparing the motor shaft.
  4. **Serviceability:** expose cable anchor pocket on the top face so slack can be re-tensioned without disassembling the whole stack.
  5. **Pitfalls:** cable creep/stretch over time (pre-stretch braided line & allow tensioner travel), sharp drum exit edges fraying strands (fillet groove exits), and low-temperature PLA deforming under sustained preload + motor heat (prefer **PETG/ABS/ASA/PA-CF**).

## 7. Experimental Support-Free Wave Overhangs (`OrcaSlicer-WaveOverhangs`)
Alternative slicer toolpath for **up to 90° horizontal cantilevers** with **zero supports** (up to **39% less plastic** in the 2026 SSRN study, `doi.org/10.2139/ssrn.6640458`; reel `@printfixes` `DhXTKMUBM3I`).

- **Tool & Setting:** Separate free fork **`dennisklappe/OrcaSlicer-WaveOverhangs`** (AGPL-3.0, port of `stmcculloch/PrusaSlicer-WaveOverhangs`, pluggable Andersons + Kaiser LaSO algorithms) → enable **`Use wave overhangs`** (Win/Mac/Linux).
- **How It Actually Works (Supported Seed → Outward Ripples):** Never starts in floating empty air — the nozzle starts on the **supported anchor edge/pillar** (e.g., central column or wall) and extrudes **concentric curved wavefront rings outward** into open air. Each new ring adheres laterally to the previous solid ring (*"ripples on a pond"*), morphing around corners and holes with **no minimum angle threshold** (works on mild 50° lips up to 90° shelves).
- **When to Use vs Standard Support-Free CAD:**
  - **Use Wave Overhangs** for small, decorative, or one-piece **PLA** prototypes where support scars or splitting parts are unacceptable.
  - **Keep Section 2 Split/45° Chamfer DFM** for **functional PETG/ABS/ASA/PA-CF robotics parts** (high strength, accurate mating faces, repeatable slicing).
- **Critical Material & Physics Guardrails (Experimental Alpha):**
  - **PLA + 100% part cooling fan required:** each ring must freeze rigid before the next pass anchors laterally. **PETG, ABS, and PC are likely to fail** (PETG cools too slowly and delaminates under max fan).
  - **Slow & warp-prone on large spans:** thermal gradients, layer reheating, and nozzle pressure curl wide cantilevers upward — start with small overhangs and tune from the ~40 exposed expert parameters (log/compare results at `waveoverhangs.com`).

## 8. Smooth Curved Top Surfaces — OrcaSlicer `Z Contouring` (`ZAA`)
Micro-non-planar top-surface slicing in **OrcaSlicer 2.4+** that eliminates harsh stair-stepping on **upward-facing** domes, ramps, and organic shells without full unconstrained non-planar toolpaths (reel `@printfixes` `DhO17UiBeKi`, 2026-12-22).

- **Path:** OrcaSlicer 2.4+ → **Expert mode → Print Settings → Quality → `Z contouring`**.
- **How It Works:** Dynamically modulates Z within the normal horizontal layer stack on eligible upward-facing curved/sloped surfaces so molten beads hug the real 3D mesh contour instead of flat stacked steps.
- **Core Settings Keys:**
  - **`zaa_minimize_perimeter_height`** (*Minimize Wall Height Angle*, ~`35°` default): trims top-surface perimeter heights so edges blend smoothly across steeper slopes.
  - **`zaa_min_z`** (*Minimum Z Height*): lower values give smoother curves (thinner local layers); higher values stay closer to nominal layer height for safer nozzle clearance.
  - **`zaa_dont_alternate_fill_direction`**: keeps fill direction consistent across contoured top layers for cleaner visual finish.
- **Limits & Safety:** Works on **upward-facing curves only** (never undersides). Substantially smoother, though mirror/paint finishes still need light sanding. Keep `zaa_min_z` conservative on parts with tall adjacent walls or bulky toolheads/cooling ducts (no full 3D toolhead collision simulator is run), and inspect the G-code preview before printing.

## 9. Support-Free Clean Bridging Trio (Bambu Studio / OrcaSlicer / PrusaSlicer)
Fixes sagging/spaghetti horizontal bridge undersides without supports by combining **all 3 settings together** (source: `@elir.studio` `DhqZN_8obYP`, 2027-01-01; baseline PLA tuning with Bambu defaults in brackets):

| Setting | Value (PLA) | Bambu Studio (`Advanced` ON) | OrcaSlicer / PrusaSlicer |
| :--- | :--- | :--- | :--- |
| **1. More Air (Bridge Fan)** | **`100%`** *(was `50%`)* | `Filament › Cooling › Part cooling fan › Fan speed for overhang` | Orca: `Cooling › Overhangs and external bridges fan speed` · Prusa: `Cooling › Bridges fan speed` |
| **2. Slow Down (Bridge Speed)** | **`~25 mm/s`** *(was `50`)* | `Process › Speed › Other layers speed › Bridge` | Orca: `Speed › Overhang speed › Bridge, External` · Prusa: `Speed › Bridges` |
| **3. Less Plastic (Bridge Flow)** | **`~0.90`** *(was `1.0`)* | `Process › Quality › Advanced › Bridge flow` | Orca: `Quality › Bridging › Bridge flow ratio` · Prusa: `Advanced › Flow › Bridge flow ratio` |

- **Why all 3 together:** max air freezes molten strands before gravity drops them; `~25 mm/s` gives the fan time to solidify each bridge chord; `~0.90` flow pulls a lighter, taut straight strand across the span.
- **Material caveat:** `100%` fan targets **PLA**; for **PETG** moderate bridge cooling (`~50–80%` to avoid delamination) and for **ABS/ASA** keep cooling minimal inside an enclosure.
