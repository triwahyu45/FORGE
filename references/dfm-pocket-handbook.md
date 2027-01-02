# Multi-Process DFM Pocket Handbook (FDM, CNC Anodizing & Sheet Metal)

Quick quantitative lookup distilled from the `@beyond.solid` Dec 2026 DFM series. Pairs with [`cots-fasteners-and-print-gates.md`](cots-fasteners-and-print-gates.md) (ISO hardware, pan-head anti-crack counterbores, embedded magnet `.1/.2/.3` pockets, and compliant bearing bore fins).

---

## 1. FDM Structure & Surface Quality

### Walls Beat Infill for Bending Strength (`Dhc8vCrggR4`)
Peak bending stress concentrates in the outer skin while the core carries minimal load (`5 walls + 10% infill` held **`~22%` more** than `2 walls + 42% infill` at identical weight):
- **Rule:** Add perimeters first (**`4–5 walls`**), then set **`25–40%` infill**.

### Print Orientation & Layer-Grain Load Path (`Dgc0SaLgyfZ`)
Inter-layer bond is the weak spot (like wood grain): brackets printed standing up or flat on their back snap along layer lines at the root corner.
1. **Identify the primary load path first** (where bending/pulling tension peaks).
2. **Orient the part so force runs *along* continuous extruded strands**, never perpendicular across Z layers (e.g., print L-brackets on their **side**).
3. **Fillet/round inside corners** so stress spreads across multiple strands instead of piling on one layer line.
4. If no single orientation satisfies all loads, **split the part** and print each piece along its strongest axis.

### Horizontal Teardrop Holes (`DgwL9WpNg8B`)
Circular horizontal holes print their upper crown in mid-air and sag undersized:
- Give the bore a **`45°` pointed roof** (flatten the apex into a short bridge if vertical clearance is tight).
- Add **`+0.3 mm` bolt clearance** (e.g., `M8 → Ø8.3 mm`) — zero sag, zero supports, zero drilling.

### Hiding Z-Seam Scars — OrcaSlicer / Bambu Studio (`DhDNnUQAat_`)
Every layer start/stop leaves a tiny seam blob:
- Set **Seam position → `Aligned / Back`** to tuck the seam behind the model.
- Use **Seam painting** to hide seams inside natural creases/corners.
- **Avoid `Random`** on smooth surfaces (scatters surface zits everywhere).
- Enable **Scarf joint seam** to feather start/stop transitions smoothly.

---

## 2. FDM Mechanisms & Printed Threads

### Cantilever Snap-Fit Clips (`Dg-EtsKxIcI`)
Max bending strain at the root scales as:

$$\varepsilon_{\max} \approx \frac{1.5 \cdot t \cdot y}{L^2}$$

*(where `t` = arm thickness, `y` = deflection, `L` = arm length)*
- **Taper the arm** to **`~0.5 × t`** at the hook tip to distribute stress evenly.
- **Add a root fillet `>= 0.5 × t`** to remove sharp stress-riser corners.
- **Maximize arm length `L`** (strain drops with `L²`, grows with `t` — thicker arms snap easier).
- **Print lying flat** so bending runs along layer lines, never across Z layers.
- Engage the hook into a **window or slot** in the mating wall.

### FDM Hinge Selection & CAD Matrix (`Dg0EzMSAGEN` + `@wu.lin.han` `Dgr-WAATALd` Joints 16–21)

| Hinge Type | Hardware | Key Geometry & Orientation | Best Use |
| :--- | :--- | :--- | :--- |
| **Pin Hinge (Filament Axle)** | Raw **`1.75 mm` filament** cut flush | 3 coaxial knuckles (`2` outer + `1` center) with aligned through-bore + radial slip clearance; **`180°`** swing. | Cabinet/enclosure doors with near-zero BOM cost. |
| **Cone Pin PIP Hinge** | None (print-in-place) | Opposing **`45°` coaxial cones** inside matching recesses; **`>= 0.3 mm`** radial/axial clearance (`0.5 mm` untuned); print **flat**, zero supports. | Single-print pre-assembled mechanisms. |
| **Knuckle / Piano Hinge** | Single shared pin | Alternating multi-knuckle row flush at rear box-to-lid corner (e.g., `3 + 2` knuckles); **`180°+`** swing, wide load distribution. | Lids, trays, laptop-style shells, bins. |
| **Indexing Hinge (Hirth Face-Ratchet)** | Central bolt + hex locknut + internal spring | Opposing perimeter rings of **`~16–20` symmetric V-teeth** (`~18°–22.5°` steps) pressed together axially by compression spring; crisp tactile clicks under load. | Tripod heads, camera mounts, stepped angle locks. |
| **Friction Hinge (Split-Collar Torque)** | Transverse pinch screw + nut | Smooth shaft clamped by a **split collar block** with clamping ears; screw adjusts holding torque **post-print** (no press-fit tolerance guesswork). | Lamp arms, monitor/display stands, stepless holds. |
| **Living Hinge (Monolithic Flexure)** | None (single piece) | Thin continuous **`0.4–0.6 mm`** web; use **TPU** over PLA/PETG for cycle life; **print on its side** so extruded strands run continuously *across* the fold (never across Z-layer lines). | Clamshell cases, flip-top caps, compliant lids. |

### 3D-Printed Threads — `>= M8` Only (`Dg5OoduAi0Y`)
The first feather-thin thread edge prints as a blob that catches and cross-threads:
- **Bolt lead-in:** **`45°` chamfer `~0.4 mm` under minor Ø** (`M8 ≈ Ø6.1 mm`).
- **Nut lead-in:** **countersink `~0.4 mm` over major Ø** (`M8 ≈ Ø8.4 mm`).
- **Clearance on both parts:** nut **`+0.2–0.4 mm`**, bolt **`-0.1–0.2 mm`** (`0.15–0.3 mm` per side; use the high end for PLA or untuned printers).
- Keep printed threads **`M8` and larger** (use brass heat-set inserts for smaller sizes).

---

## 3. CNC Anodizing & Sheet Metal Bending

### CNC Hardcoat Anodizing Allowance (`DhfzN6DqeYQ`)
Anodizing converts aluminum rather than painting it (~50% inward, ~50% outward). A typical **`~50 µm` hardcoat** adds `~25 µm` per wall and shrinks bore diameter by **`~50 µm`** (enough to jam a `Ø10 H7` `+0/+15 µm` fit):
- **Pre-machine critical bores `+0.05 mm` oversize** before coating, **or** specify **masking**.
- Explicitly call out **after-coating dimensions** on the engineering drawing.

### Sheet Metal Bend Relief & Hole Clearance (`DhF6QhYxXKW`)
Let `T` = sheet thickness and `R` = inside bend radius:
- **Corner bend relief notch:** **`Width >= T`**, **`Depth >= T + R`** (prevents corner tearing at bend ends).
- **Hole-to-bend edge distance:** **`>= 2.5·T + R`** (prevents round holes stretching into ovals during bending).
