# Compact QDD Actuator — 5010 stator + 6:1 planetary

**A quasi-direct-drive robot joint built around a 5010 drone-motor stator and a single-stage planetary gearbox, designed from the brief to a checked, assemblable CAD model.**

![CAD](https://img.shields.io/badge/CAD-STEP%20AP214-1d2bd8)
![Parts](https://img.shields.io/badge/parts-10%20custom%20%2B%2012%20bought-1d2bd8)
![Ratio](https://img.shields.io/badge/ratio-6.000%3A1-0f7a3d)
![Torque](https://img.shields.io/badge/peak%20torque-2.22%20N%C2%B7m-0f7a3d)
![Mass](https://img.shields.io/badge/mass-%E2%89%88513%20g-0f7a3d)
![Built with](https://img.shields.io/badge/built%20with-OpenCascade%20%7C%20Python-555)

<p align="center">
  <img src="docs/figures/r_iso.png" alt="Quarter-section render of the QDD actuator" width="620">
</p>

| Ratio | Peak torque | Continuous torque | Backlash | Mass | Envelope |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **6.000 : 1** | **2.22 N·m** (30 A) | **0.74 N·m** (10 A) | **≈ 0.11°** | **≈ 513 g** | **Ø64 × 55 mm** |

Torque density is 4.3 N·m/kg, and the joint stays back-drivable. Every number above is derived step by step in the [design calculations](docs/QDD_Design_Calculations.md).

---

## Contents

1. [The brief](#1-the-brief)
2. [Architecture](#2-architecture)
3. [Gearbox design](#3-gearbox-design)
4. [Load paths](#4-load-paths)
5. [Performance against targets](#5-performance-against-targets)
6. [Bill of materials](#6-bill-of-materials)
7. [Assembly](#7-assembly)
8. [CAD files](#8-cad-files)
9. [Documentation](#9-documentation)
10. [Computational mechanics and ML](#10-computational-mechanics-and-ml)
11. [Rebuilding everything from source](#11-rebuilding-everything-from-source)
12. [Repository layout](#12-repository-layout)
13. [Limitations and next steps](#13-limitations-and-next-steps)
14. [Revision history](#14-revision-history)

---

## 1. The brief

> Design a compact quasi-direct-drive (QDD) actuator based on a 5010 stator motor integrated with a planetary gearbox. Cover the gearbox design (ratio, module, tooth counts, number of planets), the mechanical and CAD architecture (housing, shaft and carrier, bearings and load path, ease of assembly and manufacture) and performance (backlash, stiffness, weight, thermal). Deliver a CAD model and brief design calculations.

The brief was turned into measurable targets before any part was designed:

| Target | Value | Why |
| --- | --- | --- |
| Peak output torque | ≥ 2.0 N·m | What a 4–10:1 QDD stage can give this motor; sized for a small leg joint |
| Continuous output torque | ≥ 0.7 N·m | Set by heat in a closed housing, not the 40 A drone rating |
| Efficiency | ≥ 95% | Needed to stay back-drivable |
| Output backlash | ≤ 0.2° | ≤ 0.35 mm of play at the tip of a 100 mm link |
| Envelope | Ø ≤ 65 × L ≤ 55 mm | Gearbox no wider than the Ø53 motor bell |
| Mass | ≤ 550 g | Keeps torque density near 4 N·m/kg |

The motor is a **5010 stator, 12N14P, 750 KV**, used frameless. Its torque constant is K<sub>t</sub> = 60 / (2π · 750) = **0.0127 N·m/A**, so the motor gives 0.382 N·m at a 30 A peak.

## 2. Architecture

<p align="center">
  <img src="docs/figures/section_labels.png" alt="Labelled half-section of the CAD assembly" width="860">
</p>

- **Frameless motor.** Only the stator is bought. The steel rotor bell, shaft and housings are custom, so the sun gear sits directly on the motor shaft with no coupling.
- **Sun in, ring held, carrier out.** This gives the largest ratio from one gear set (1 + Z<sub>r</sub>/Z<sub>s</sub>), and the output turns the same way as the motor.
- **Three bearing systems.**
  - 2 × 686ZZ carry the rotor, spaced 13.5 mm apart to hold the 0.3 mm magnet air gap.
  - 2 × MR105ZZ run inside each planet.
  - One thin-section 61806 carries the output, preloaded by a Ø42 wave spring.
- **Cantilevered carrier.** The gap between planets is only 4.54 mm, too small for two-plate posts, so the Ø5 pins are pressed into one 7075 plate.
- **Lathe-friendly parts.** Every custom part is a turned profile plus drilled holes; there is no 5-axis machining.

## 3. Gearbox design

<p align="center">
  <img src="docs/figures/gears.png" alt="Gear stage from the CAD model" width="620">
</p>

| Parameter | Sun | Planet (× 3) | Ring |
| --- | :---: | :---: | :---: |
| Teeth | 15 | 30 | 75 (internal) |
| Module / pressure angle | 0.6 mm / 20° | 0.6 mm / 20° | 0.6 mm / 20° |
| Profile shift x | +0.30 | −0.30 | −0.30 |
| Pitch Ø (mm) | 9.00 | 18.00 | 45.00 |
| Tip Ø (mm) | 10.56 | 18.84 | 43.44 (inner) |
| Root Ø (mm) | 7.86 | 16.14 | 46.14 (outer) |
| Face width (mm) | 8.5 | 8 | 9 |
| Material | 20MnCr5, case-hardened, ground | 20MnCr5, case-hardened, ground | 42CrMo4, nitrided |

**How the numbers were chosen**

The ratio has to fall in a window. Torque sets the lower limit; the ring, which must fit inside the Ø53 bell (pitch Ø ≤ 45 mm), sets the upper limit:

```math
i \ge \frac{T_{out}}{T_{peak}\,\eta} = \frac{2.0}{0.382 \times 0.97} = 5.4
\qquad
i_{max} = 1 + \frac{45/m}{Z_s}
```

| Module | Max ratio | Verdict |
| --- | :---: | --- |
| 0.5 mm | 7.0 | Passes, but smaller teeth |
| **0.6 mm** | **6.0** | **Chosen: stronger teeth, lower reflected inertia (36×)** |
| 0.8 mm | 4.7 | Fails the torque target |

<p align="center">
  <img src="docs/figures/ratio.png" alt="Ratio window by module" width="620">
</p>

The planetary fitting rules then fix the tooth counts and number of planets:

```math
Z_p = \frac{Z_r - Z_s}{2} = 30, \qquad
a = \frac{m (Z_s + Z_p)}{2} = 13.5\ \mathrm{mm}, \qquad
\frac{Z_s + Z_r}{n} = \frac{90}{3} = 30\ \checkmark
```

Four planets fail the assembly rule (90/4 = 22.5), and their tips would overlap. Three planets leave a 4.54 mm gap between neighbours and centre the floating sun so that they share load evenly. Zero-sum profile shift removes undercut on the 15-tooth sun while keeping the centre distance at exactly 13.5 mm.

**Strength at 30 A peak**

Both checks include overload, dynamic and load-distribution factors, which together multiply the load by 2.73.

| Check | Sun | Planet | Ring |
| --- | :---: | :---: | :---: |
| Root bending (Lewis), safety factor | 4.3 | 3.8 | 5.4 |
| Root bending (FE re-check, [§10](#10-computational-mechanics-and-ml)) | 3.9 | **2.5** | — |
| Surface contact (Hertz), safety factor | 1.8 (sun–planet mesh) | — | 4.0 (planet–ring mesh) |

At the 10 A continuous current, the sun–planet contact safety factor rises to 3.1.

## 4. Load paths

<p align="center">
  <img src="docs/figures/load_paths.png" alt="Torque, reaction and leg-load paths on the CAD section" width="860">
</p>

| Path | Route | Size |
| --- | --- | --- |
| ① Torque | Magnets → bell → shaft → sun → 3 planets → pins → carrier → flange | 2.22 N·m out |
| ② Ring reaction | Ring → press fit + 3 Ø3 dowels → mid housing → robot frame | 1.91 N·m (5 × motor torque) |
| ③ Leg load | Flange → carrier hub → 61806 → front housing → register + 6 × M3 → mid housing → frame | 200 N at 30 mm (assumed) |

**Leg loads never pass through the gear teeth**, so a kick to the leg cannot misalign the mesh.

## 5. Performance against targets

| Target | Required | Achieved | Result |
| --- | --- | --- | :---: |
| Peak output torque | ≥ 2.0 N·m | 2.22 N·m | ✅ |
| Continuous output torque | ≥ 0.7 N·m | 0.74 N·m | ✅ |
| Efficiency | ≥ 95% | ≈ 97% (one stage) | ✅ |
| Output backlash | ≤ 0.2° | 0.106° | ✅ |
| Envelope | Ø ≤ 65 × 55 mm | Ø64 × ≈ 55 mm | ✅ |
| Mass | ≤ 550 g | ≈ 513 g (CAD) | ✅ |
| Winding temperature at 10 A | ≤ 100 °C | 69–84 °C at 40 °C ambient | ✅ |

**Backlash.** The play in the two meshes, 0.025 mm each, is divided by twice the centre distance:

```math
\theta \approx \frac{j_{sp} + j_{pr}}{2a} = \frac{0.025 + 0.025}{27} = 1.85\ \mathrm{mrad} = 0.106^\circ
```

**Stiffness.** Pin bending (0.33 µm) and tooth deflection (0.22 µm) together add about 0.003° at the output, roughly 30 times less than the backlash. The main compliance is tilt in the output bearing, which the wave spring reduces.

**Thermal.** The housing has no fins, because fins would push it past Ø64. Its outer area is about 0.017 m², so R<sub>th</sub> = 1/(hA) = 3.9–5.9 K/W. The 7.5 W of copper loss at 10 A gives a 29–44 K rise.

<p align="center">
  <img src="docs/figures/thermal.png" alt="Winding temperature against continuous current" width="620">
</p>

## 6. Bill of materials

**Custom parts**

| # | Part | Material | Process | Mass (g) |
| --- | --- | --- | --- | ---: |
| 01 | Mid housing (stator hub, rotor bearing seats, ring seat) | 6061-T6 | Turned + drilled | 81.1 |
| 02 | Rear cover (4.5 mm wall) | 6061-T6 | Turned + drilled | 64.5 |
| 03 | Front housing (61806 seat, register) | 6061-T6 | Turned + drilled | 75.4 |
| 04 | Sun gear + Ø6 shaft (one piece) | 20MnCr5 | Turned, hobbed, case-hardened, ground | 10.1 |
| 05 | Rotor bell with Ø10 hub | 1018 steel | Turned + 5 vent windows | 26.3 |
| 06 | Ring gear, 75T internal | 42CrMo4 | Shaped or wire-EDM, nitrided | 38.5 |
| 07 | Planet gear, 30T (× 3) | 20MnCr5 | Hobbed, case-hardened, ground | 3 × 10.1 |
| 08 | Carrier (5.5 mm plate, 3 lightening holes) | 7075-T6 | Turned + drilled | 32.1 |
| 09 | Output flange | 7075-T6 | Turned + drilled | 9.5 |
| 10 | Shaft spacer, Ø6 × Ø7.6 × 1.5 | Steel | Turned | 0.2 |

**Bought parts**

| # | Part | Qty |
| --- | --- | :---: |
| B01–B03 | 5010 stator (12N, wound) + 14 N52 arc magnets | 1 set |
| B04 | 686ZZ bearing, 6 × 13 × 5 | 2 |
| B05 | MR105ZZ bearing, 5 × 10 × 4 | 6 |
| B06 | 61806 thin-section bearing, 30 × 42 × 7 | 1 |
| B07 | Wave spring, Ø42 | 1 |
| B08 | Hardened pin Ø5 × 14 (ISO 8734) | 3 |
| B09 | Dowel pin Ø3 × 8 (ISO 8734) | 3 |
| B10 | M3 × 20 socket head cap screw (ISO 4762) | 6 |
| B11 | M2.5 × 25 socket head cap screw | 6 |
| B12 | M2.5 × 6 socket head cap screw | 3 |
| — | Retaining compound (stator and bell hub) | — |

Total mass from the CAD solids is **≈ 513 g**: the custom parts are about 368 g and the bought parts about 145 g.

The fits are not stored in the STEP files. They are listed in the [design calculations, §6.2](docs/QDD_Design_Calculations.md#62-fits-and-tolerances). The rule is that the bearing race which turns relative to the load gets the interference fit.

## 7. Assembly

<p align="center">
  <img src="docs/figures/r_explode.png" alt="Exploded view in assembly order" width="900">
</p>

1. Press the rear 686 into the hub from the rear and the front 686 from the front, each against its bore step.
2. Bond the stator onto the Ø26 hub.
3. Slip the spacer onto the shaft, then slide the shaft in from the front through both bearings, sun last.
4. Press the bell's hub onto the rear end of the shaft with retaining compound. The shaft is now located in both directions.
5. Fit the rear cover with 6 × M2.5 × 25.
6. Press in the ring gear and drive the three dowels.
7. Press the pins into the carrier and two MR105 into each planet, then slide the planets onto the pins.
8. Lower the carrier into the ring, turning it until all three planets mesh. The assembly condition guarantees they will.
9. Drop the wave spring and 61806 into the front housing and bolt it on its register with 6 × M3 × 20. Fit the flange to the carrier with 3 × M2.5 × 6.

Everything goes in along one axis and nothing is trapped. The gearbox opens from the front without disturbing the motor.

## 8. CAD files

All geometry is in [`cad/step/`](cad/step), modelled to the dimensions in the calculations. There are no placeholder shapes: the gears have true involute profiles with profile shift, and the bearings have races, balls and shields.

| File | Contents |
| --- | --- |
| [`00_QDD_assembly.step`](cad/step/00_QDD_assembly.step) | Named assembly, 46 instances, already positioned |
| `01_mid_housing.step` … `10_shaft_spacer.step` | Custom parts |
| `B01_stator_5010_12N.step` … `B12_screw_M2.5x6_SHCS.step` | Bought parts |

**Conventions:** units are mm. The Z axis is the actuator axis, with the output toward +Z. z = 0 is near the rear face of the bell.

**Opening the files**

- **SolidWorks:** File → Open → `00_QDD_assembly.step` and choose *Assembly*. The part names come through. Assign *6061-T6*, *7075-T6* and *Alloy Steel* to the parts to get the mass properties.
- **Fusion 360 / FreeCAD / Onshape:** import `00_QDD_assembly.step` directly.
- **Individual parts:** each STEP file is in assembly position, so inserting them at the origin rebuilds the assembly.

**Verification** ([`cad/interference_report.json`](cad/interference_report.json)): every pair of solids was checked for overlap.

| Check | Result |
| --- | --- |
| Overlaps | None, apart from screws in tapped holes (threads are modelled at tap-drill size) |
| Sun–planet / planet–ring clearance | 0.012 mm per flank, no overlap |
| Planet–planet gap | 4.54 mm |
| Rotor bell to every fixed part | ≥ 0.5 mm (coils 0.7 mm) |
| Magnet–stator air gap | 0.29 mm |

## 9. Documentation

| Document | What it is |
| --- | --- |
| [**Design calculations**](docs/QDD_Design_Calculations.md) ([PDF](docs/QDD_Design_Calculations.pdf)) | Full step-by-step calculations in eight steps: motor data, ratio, gear geometry, strength, bearings, parts and fits, performance, final spec |
| [**Design decisions**](docs/QDD_Design_Decisions.pdf) (PDF) | All 37 decisions in the order they were taken, each with its reasons, formulas and the meaning of every symbol, illustrated with CAD figures |
| [`docs/explainers/`](docs/explainers) | Interactive visual explainers for Steps 1–5, written during the design. Download them and open in a browser. The calculations file holds the final numbers. |

## 10. Computational mechanics and ML

The gear stage is analysed in a companion repository: [**gear-tooth-fea-ml**](https://github.com/AdItYa-Qua/gear-tooth-fea-ml).

The gear teeth are generated by simulating the rack cutter, solved with 2D quadratic finite elements and checked against ISO 6336-3. A physics-informed Gaussian process is trained on 416 FE runs (0.13 % error), and NSGA-II then optimises the planetary stage.

| Finding | Value |
| --- | --- |
| ISO 6336-3 method B vs FE, ordinary teeth | ISO ≈ 7 % conservative |
| ISO 6336-3 method B vs FE, undercut teeth | ISO **under-predicts by up to 10 %** |
| Planet bending SF (Lewis → FE) | 3.8 → **2.5**; Lewis misses the fillet stress concentration |
| Sun bending SF (Lewis → FE) | 4.3 → 3.9 |
| This 15/30/75 stage vs the optimal front | within **1–4 %** at the same ratio |

Contact (SF 1.8) still governs, so the design remains safe.

## 11. Rebuilding everything from source

The CAD, checks, renders, figures and PDF are all generated by scripts.

```bash
pip install -r requirements.txt
python -m playwright install chromium

python cad/scripts/export_step.py          # build geometry → cad/step/*.step (+ section data)
python cad/scripts/check_interference.py   # pairwise overlap + clearance + mass → cad/interference_report.json (≈ 3 min)
python cad/scripts/mesh.py                 # tessellate for rendering → render/mesh_*.json
python render/shot.py                      # three.js renders → render/r_*.png, docs/figures/r_iso.png, r_explode.png
python docs/scripts/make_figures.py        # section labels, load paths, gear view, charts → docs/figures/
python docs/scripts/make_decision_sheet.py # → docs/QDD_Design_Decisions.pdf
```

All the geometry lives in [`cad/scripts/build.py`](cad/scripts/build.py): revolved profiles, involute gear profiles and parametric bearings and screws, built with OpenCascade through `cadquery-ocp`. Change a dimension there and re-run the chain.

`make_decision_sheet.py` uses the DejaVu fonts from `/usr/share/fonts/truetype/dejavu/` (Linux). Point the font path elsewhere on other systems.

## 12. Repository layout

```
.
├── README.md
├── requirements.txt
├── cad/
│   ├── step/                       # 23 STEP files: assembly + 10 custom + 12 bought
│   ├── scripts/
│   │   ├── build.py                # all geometry (OpenCascade)
│   │   ├── export_step.py          # STEP export + named assembly
│   │   ├── check_interference.py   # overlap, clearance and mass report
│   │   └── mesh.py                 # tessellation for rendering
│   └── interference_report.json
├── docs/
│   ├── QDD_Design_Calculations.md  # full calculations (also as PDF)
│   ├── QDD_Design_Calculations.pdf
│   ├── QDD_Design_Decisions.pdf    # 37 decisions with reasons and figures
│   ├── figures/                    # renders and charts used here and in the PDF
│   ├── explainers/                 # interactive step pages (HTML)
│   └── scripts/                    # figure and PDF generators
└── render/
    ├── render.html                 # three.js scene used for the renders
    └── shot.py                     # headless screenshots via Playwright
```

## 13. Limitations and next steps

- **Untested assumptions.** KV (±10% on cheap motors), winding resistance and the 97% efficiency are assumed. They should be measured on the real motor, and all torque figures scale with KV.
- **Thermal.** Still-air cooling limits continuous current to 10 A. Run a 30-minute bench test at 10 A to confirm the 69–84 °C estimate.
- **Output bearing under large leg moments.** The 61806 passes for the assumed 200 N at 30 mm. A thin crossed-roller bearing in the same space is the upgrade if real loads are higher.
- **Contact safety factor of 1.8** on the sun–planet mesh at peak current. It is acceptable for short bursts. A wider face or a harder finish would raise it.
- **Further mass savings.** Pocket the mid-housing flange between the bolts and thin the rear cover wall.
- **Encoder.** The Ø6 shaft end inside the rear cover is ready for a diametric magnet and an AS5047P board.

## 14. Revision history

| Version | Change |
| --- | --- |
| v1 | First CAD release: housings, gears, carrier, bearings |
| v2 | Exact geometry throughout: involute gears, modelled bearings and screws. The M2.5 rear cover replaced fins to fit within Ø64. Added the spacer sleeve, the carrier shoulder on the 61806 inner race only, and moved the dowels clear of the screw holes. |
| v3 | **Assemblability fix.** The shaft had larger features on both ends, so it could not pass through the Ø6 bearings, and the front bearing was trapped behind a lip. The shaft is now a plain Ø6 with the sun on one end. The bell carries its own Ø10 hub, pressed on afterwards, and the front bearing seat opens toward the gearbox. The bell disc was thinned to give 0.5 mm running clearance. Mass is now ≈ 513 g. |

---

<sub>Designed for the RoboKing Mechanical & CAD Intern design task, December 2026.</sub>
