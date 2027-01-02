# COTS Fasteners, Print Gates & MuJoCo-Ready Export

Clean-room mechanical standards for parametric CAD, FDM-printable robot assemblies, COTS sourcing, and simulation-ready mesh handoff.

---

## 1. Metric Mating Tables

### ISO 4762 Socket Head Cap Screws (SHCS)

| Thread | Close Clear Ø | Normal Clear Ø (ISO 273) | Counterbore Ø × Depth | Tap Drill Ø |
| :--- | :---: | :---: | :---: | :---: |
| **M2 × 0.4** | `2.2 mm` | `2.4 mm` | `4.4 × 2.4 mm` | `1.6 mm` |
| **M2.5 × 0.45** | `2.7 mm` | `2.9 mm` | `5.4 × 2.9 mm` | `2.05 mm` |
| **M3 × 0.5** | `3.2 mm` | `3.4 mm` | `6.5 × 3.5 mm` | `2.5 mm` |
| **M4 × 0.7** | `4.3 mm` | `4.5 mm` | `8.0 × 4.5 mm` | `3.3 mm` |
| **M5 × 0.8** | `5.3 mm` | `5.5 mm` | `10.0 × 5.5 mm` | `4.2 mm` |
| **M6 × 1.0** | `6.4 mm` | `6.6 mm` | `11.0 × 6.5 mm` | `5.0 mm` |
| **M8 × 1.25** | `8.4 mm` | `9.0 mm` | `14.5 × 8.6 mm` | `6.8 mm` |

#### Plastic Enclosure Anti-Crack Rule & Embedded Magnet Pockets (`@beyond.solid`)
- **No Countersunk (Conical) Screws in Plastic (`Dhkv-5XqxUi`):** Conical screw heads act as radial wedges driving outward hoop stress that splits 3D-printed/plastic covers (often days later under creep). Use **pan-head or flat-bearing SHCS** pressing straight down; for flush seating, cut a **flat counterbore pocket** **`+0.5 mm` wider** and **`+0.2 mm` deeper** than the screw head (e.g., M3 pan head `Ø6 × 2.4 mm` → Hole **`Ø3.4 mm`**, Pocket **`Ø6.5 mm × 2.6 mm` deep**).
- **Hidden Neodymium Magnet Pockets (`DhiUZmFAbrU`, `.1 / .2 / .3` Rule):**
  - **Press fit:** hole **`D + 0.1 mm`**.
  - **Print-in-place (embedded pause):** pocket **`D + 0.2 mm` wide** and **`H + 0.2 mm` deep** → pause right before the roof bridge layer, drop the magnet in (use a non-magnetic brass nozzle or a dot of CA glue so hardened-steel nozzles cannot pull the magnet out), and resume printing over a `≥ 0.4–0.6 mm` roof.
  - **Glue fit:** hole **`D + 0.3 mm`** (clearance for adhesive flow).
  - **Polarity check:** mark and verify every magnet against a master jig before seating — one flipped magnet makes mating halves repel.

### Tapered Brass Heat-Set Inserts (Thermoplastics)

| Thread | Insert Length | FDM Hole Ø | Min Boss OD | Min Hole Depth |
| :--- | :---: | :---: | :---: | :---: |
| **M2 × 0.4** | `3.8 mm` | `3.2 mm` | `6.4 mm` | `4.8 mm` |
| **M2.5 × 0.45** | `4.0 mm` | `3.6 mm` | `7.2 mm` | `5.0 mm` |
| **M3 × 0.5** | `5.7 mm` | `4.0 mm` | `8.0 mm` | `6.7 mm` |
| **M4 × 0.7** | `8.1 mm` | `5.6 mm` | `10.4 mm` | `9.5 mm` |
| **M5 × 0.8** | `9.5 mm` | `6.4 mm` | `12.0 mm` | `11.0 mm` |

### Common ISO 15 Deep-Groove Ball Bearings

| Bearing | Bore `d` | OD `D` | Width `B` | Housing Shoulder Max Ø | Shaft Shoulder Min Ø |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **625ZZ / 625-2RS** | `5.0 mm` | `16.0 mm` | `5.0 mm` | `13.6 mm` | `7.4 mm` |
| **608ZZ / 608-2RS** | `8.0 mm` | `22.0 mm` | `7.0 mm` | `19.6 mm` | `10.0 mm` |
| **6806-2RS** | `30.0 mm` | `42.0 mm` | `7.0 mm` | `40.0 mm` | `32.0 mm` |

#### Compliant Press-Fit Bearing Bore Fins (Tolerance-Proof FDM Pattern)
Source: `@sovynx3d` (`DhLGLQ8gwiM`, 2026-12-20). Replaces rigid circular bearing bores (which jam or crack when filament spools or printers drift `-0.08` to `+0.15 mm`) with flexing cantilevered inner fins:
- **3-Step Parametric CAD Pattern (Fusion / FreeCAD / `build123d` / Inventor):**
  1. **T-Shaped Relief Slot Sketch:** concentric arc cavity behind the bore wall + radial entry cut splitting the arc into **2 opposing cantilevered fin arms**. Baseline starting dims (`0.4 mm` nozzle): **`Fin Wall = 1.20 mm`** (~3 perimeters), **`Gap Width = 0.80 mm`**.
  2. **Through Extrude Cut:** cut straight through full bore thickness (demo: `-8.0 mm`).
  3. **Circular Pattern:** **`Quantity = 6` over `360°`** (= 6 T-slots / 12 flexing fin arms anchored by 6 radial bridges).
- **Behavior & Limits:** fins flex outward **`+0.25 mm`** to grip the outer race snugly across spool/printer variation (`test_coupon.stl` dry-fit first!). Keep outer radial ligament thick outside the relief slots (`≥ 2.0 mm`), add a subtle `0.5 mm × 45°` lead-in chamfer for easy bearing press-in, and verify **PETG/ABS/ASA** for sustained preload (PLA creeps under continuous spring stress).
- **Crush Ribs Alternative (Tight Bosses / Injection-Molding Style, `@beyond.solid` `DghxzQ9BvA9`):** When radial space around the bore is too tight for `1.2 mm` fin walls + `0.8 mm` relief slots (where a `0.1 mm` error either lets the outer race spin/wear or cracks the housing and binds/overheats the bearing), model the main bore slightly **oversize** (`+0.1–0.2 mm`) and add **`>= 3` tiny axial crush ribs** around the inside wall (`~0.1–0.2 mm` interference at rib tips). On press-in, only the rib tips deform → concentric, tight fit with zero cracks and zero race pinch. Always add a **lead-in chamfer** (`0.5 mm × 45°`) and **press strictly on the outer bearing ring** (never through the inner ring/balls).

#### Swept Cantilever Toothed Pin-Holes & Flex-Tab Studs (`@stud.academy` / `DhXv7P1yoJi`)
Source: `@stud.academy` (`DhXv7P1yoJi`, `studacademy.net`, 2027-01-02). Solves FDM small-hole shrinkage (*chord cutting* — as the nozzle drags hot filament along a tight inner curve like `Ø5 mm`, the bead pulls inward across the arc so every printer/spool shrinks the bore differently; oversizing cures jams only by rattling on looser printers).
- **12-Tooth Swept Cantilever Bore (Female Pin Hole):**
  - Arrange **12 curved, swept cantilever blade teeth** (`~30°` spacing around `360°`), all curving in the **same rotational direction** (not straight radial ribs).
  - Leave a **crescent-shaped relief pocket** behind each tooth blade and frame the opening with a slight **stepped/beveled circular outer rim**.
  - Set the inscribed tip circle **intentionally slightly undersized**: on a tight printer the blades flex outward into their relief pockets; on a loose printer the spring tips still maintain radial preload on the pin (`zero sanding/scaling`). For horizontal beam pin holes, include sacrificial/built-in support geometry when bridges would sag.
- **Flex-Tab Studs (Male Snap Counterpart) & Universal Modular Grid:**
  - Replace rigid solid cylindrical studs with slotted **flex-tab studs** that yield slightly on insertion and hold snap preload across `0.4 mm` nozzles in PLA, PETG, and ABS *(exact tooth thickness / relief-gap mm are not published on screen — tune via a quick dry-fit test coupon!)*.
  - Keep every modular part inside a **`180 × 180 mm` universal bed ceiling**, and ship a tiny 2-part **`Fit Kit` test coupon** (`1` brick/beam + `1` pin) before users print large assemblies.
- **3-Way FDM Fit Picker:**
  - **Compliant Bore Fins** → medium/large bearing seats with outer wall space (`+0.25 mm` elastic absorption, repeatable swaps).
  - **Crush Ribs** → compact/thin bosses & permanent bearing press-fits.
  - **12-Tooth Swept Pin-Holes + Flex-Tab Studs** → small `~Ø5 mm` pins & modular snap-fit bricks printed across uncalibrated printers.

---

## 2. Pre-Print FDM & Assembly Gates

Check every part **in its print orientation** (not assembly pose) before slicing:

- **Solid integrity:** watertight manifold mesh (`n_solids == 1`, valid B-Rep, positive volume).
- **Bed fit & adhesion:** fits printer bed (allow `90°` XY swap); bottom contact area `≥ 50 mm²` strict (`≥ 25 mm²` minimum).
- **Overhangs (supports OFF):** area steeper than `45°` from vertical stays `≤ 3.5%` strict (`≤ 5%` general ceiling).
- **Structural walls:** hole-wall ligament `≥ 2.0 mm` (verify 8 radial samples around every structural hole).
- **Clearances:** `0.2–0.3 mm` slip clearance on mating FDM joints; `0.0 mm³` pairwise overlap in assembled and full-ROM swept poses (allow `≤ 6 mm³` transient interference only on a compliant snap-catch tooth).
- **Tool & plug access:** clear `Ø8 × 55 mm` screwdriver entry corridor at the assembly step where each screw goes in; verify linear insertion paths and keep-outs for JST/USB plugs.
- **Bed-face text & flat decks:** engrave labels `0.6 mm` deep (never emboss raised text on the bed face); split two-sided decks into flat plates instead of mid-air bridges.
- **Dual STL frames for moving parts:** export `part_print.stl` flat at `z = 0` for print checks and `part_asm_frame.stl` pivot-centered for hinge/joint simulation.
- **PCB/header pin access & global floating fasteners:** run [`../templates/freecad_assembly_audit.py`](../templates/freecad_assembly_audit.py) across every module to verify every pin/header hole has an unobstructed vertical path (clash checks alone miss blocked pins) and every bolt/nut has `AABB gap ≤ 0.1 mm` to a structural solid.
- **Micro-fillet STL seams & honest support labels:** seal open boundary loops on small `R=0.6–0.7 mm` fillets via [`../templates/stl_loop_cap.py`](../templates/stl_loop_cap.py) before running `cad_qa.py --strict`. If CuraEngine CLI crashes on `tree` support (`rc=2`), verify the base slice and explicitly label `TREE_SUPPORT` parts (`+15–30%` estimated time) + `brim` when bed contact `< 100 mm²`.
- **Printer-agnostic slicing notes:** specify bed size, nozzle, layer height, wall count, and infill — avoid locking docs to a single printer brand.

---

## 3. Modular Repair, BOM & Fail-Early Build Checklist

1. **Standard parts first:** pick footprints with `≥ 2` drop-in alternatives (e.g., `SG90 / MG90S / SG92R`, `M3×12` SHCS, standard `5 V / 3 A` USB-C).
2. **One screw size target:** aim for `1` structural screw size (`M3×12`) plus drop-in cradles and keeper clips; split screw lengths explicitly if `> 1` size is unavoidable.
3. **Small swappable adapters:** keep servo cradles, horn adapters, and snap clips small (`1–15 g`) so a tolerance mismatch means reprinting one 15-minute piece instead of the main chassis.
4. **Fail-early sequence (cheapest check first):**
   - `parts_manifest` (voltage/current/alternatives) & BOM `have vs buy` split
   - B-Rep overlap, wall, driver-corridor, insertion & full-ROM sweep (`SF ≥ 1.5–2×`, `≥ 3×` on load-bearing PLA)
   - **`test_coupon.stl`** (~15 min dry-fit: 1 pocket + 1 horn slot + M3 clearance/pilot holes + 1 snap rib) → measure with calipers and tune slip once
   - **Pre-power photo check:** actuator voltage stickers, jumpers, and PSU label
   - **Post-print lay-flat photo check:** count parts, check holes, brims, and stringing
   - **Multimeter check before power:** `V+`/`GND` continuity (no short), PSU voltage & polarity, jumper position
   - **Bench center before bolting:** assign bus IDs one actuator at a time and center every joint before locking horns
   - **In-air boot + 5-min thermal check:** slow sweep, watch `Vin`/`Isum`, verify cases stay `< 55–60 °C`
5. **Plastic-thread rule:** drive self-tapping screws straight and stop the moment they seat snug.
6. **Concise build pack:** pair `plates/*.stl` and `parts/*.step` with a plain README, a `parts_manifest.json`, and a color-coded step sheet (`≤ 6` steps, screw tally per step).

---

## 4. Compliant COTS Sourcing Order (Zero Scraping)

1. **Local parametric & open libraries first:** built-in CAD libraries, ISO/DIN/JEDEC generators, local KiCad/FreeCAD 3D model dirs, and open-source hardware repos.
2. **Official distributor APIs** when user keys are configured via env/OS keychain (never pasted into chat).
3. **Direct official web links** for manual price/stock check or vendor CAD/datasheet download — never scrape or bypass CAPTCHAs.
4. **Explicit local ingest:** validate downloaded vendor `.step`/`.stl`/`.pdf` headers before registering into the workspace assembly.
5. **Honest miss handling:** never substitute an unrelated generic cylinder for a missing proprietary module — ingest the vendor STEP or build from verified datasheet dimensions.

---

## 5. Exporting Printable CAD to MuJoCo Simulation

- **Scale & units:** export binary STL in `mm` with flat base at `z = 0`, then apply `scale="0.001 0.001 0.001"` in MJCF (simulation uses SI meters, kilograms, seconds).
- **Concave cavities:** a single convex hull bridges cups, trays, bins, and handles shut. Flag concavity when `(V_hull - V_mesh) / V_mesh > 0.10`, decompose into convex hulls (prefer `coacd`; fall back to plane-slicing only with warning), and probe every hollow cavity for zero initial penetration.
- **Standard group split:** visual meshes in `group="2"` (`contype="0" conaffinity="0" density="0" mass="0"`), convex collision hulls in `group="3"` (carrying volume-proportional mass + semi-transparent `rgba`), affordance sites in `group="4"`.
- **Unanchored fixtures:** test tabletop bases with `<freejoint>` across realistic friction (`μ = 0.15–0.80`) and keep base slip `≤ 3.0 mm` (add rubber-foot pockets when needed).
- **Rigid vs. passive variants:** mark clearly what is sim-verified vs. physically verified before printing.

---

### OpenUSD and Isaac Sim
- [SimReady Central](https://huggingface.co/blog/nvidia/simready-central-assets-robotics-ai-factories) packages assets against [SimReady Foundation](https://github.com/NVIDIA/simready-foundation) requirements → capabilities → versioned features → profiles. Set stage `metersPerUnit` and `upAxis`, apply `CollisionAPI` to collider prims and `RigidBodyAPI`/`MassAPI` to the applicable bodies, then run `simready-validate` against the target profile. Use the [Isaac Sim 6.3.0 USD asset catalog](https://docs.isaacsim.omniverse.nvidia.com/6.3.0/assets/usd_assets_overview.html) for reference robots and scenes.

---

## 6. Steered Wheel, Knuckle & Linkage CAD Rules (`TITAN` Ackermann Handoff)

When designing steerable front axles for RC cars, rovers, or Ackermann competition robots:
- **Double-shear clevis + rigid kingpin (never a flat hinge):** sandwich the steering knuckle between upper and lower clevis tabs on a shoulder bolt or flanged bearings (`625ZZ`/`608ZZ`) so vertical bumps cannot twist wheel camber.
- **Rear-axle midpoint arm angle:** angle each rear-facing steering arm inward toward the center of the rear axle (`θ = atan2(W/2, L)`) so one rigid tie rod approximates true inner/outer Ackermann steering angles (math/firmware in `TITAN` `references/ackermann-steering-kinematics.md`).
- **Scrub radius & caster:** keep the kingpin axis intersecting the ground close to tire contact center (low servo torque spikes) and tilt top kingpin rearward **`+3°–8°` positive caster** for natural self-centering.
- **Full-lock tie-rod sweep:** verify `±35°` swept CAD poses maintain `≥ 2 mm` clearance against chassis rails, inner rims, and servo horns (`interference == 0`).
