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

## 3. Coaxial differential (two-motor) math
- Two motors drive two coaxial rings (outer/inner); wheel speed ∝ difference, steering ∝ sum. With ring teeth `Z_ring_outer/inner`, motor pinion `Z_motor_pinion`, wheel bevel `Z_wheel_bevel`:
  `total_drive_reduction = (Z_ring_outer / Z_motor_pinion) / (Z_ring_inner / Z_wheel_bevel)`
- Target reduction from the required wheel speed: `v = pi * D_wheel * rpm_wheel / 60`; e.g. 43 mm wheel at ~500 rpm ≈ 1.13 m/s. `rpm_wheel = rpm_motor_loaded / reduction` (use loaded, not no-load, rpm).
- **Torque doubling**: both motors contribute to drive when driving straight (`tau_wheel ≈ 2 * tau_motor * reduction * eta`), giving roughly 2x the torque of a single-motor-per-axis design at the same ratio; steering uses the differential component.
- Verify with a numeric script (ratio, rpm, speed, torque) and re-check after any tooth-count change.
