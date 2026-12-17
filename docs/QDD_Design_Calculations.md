# QDD actuator design calculations — 5010 stator + 6:1 planetary

16 December 2026 · [Design decisions (PDF)](QDD_Design_Decisions.pdf) · [Back to README](../README.md)

## Step 1 — Problem definition, motor data and design targets

The actuator must turn a 750 KV 5010 stator into a back-drivable joint that delivers about 2.2 N·m peak at the output, inside an envelope of Ø64 × 55 mm. Every later number traces back to the targets and assumptions in this step.

### 1.1 What the brief asks, in engineering terms

| Brief wording | Engineering meaning | Reason |
| --- | --- | --- |
| "Quasi-Direct Drive" | One low ratio (4–10:1), high efficiency, back-drivable | Motor current must stay a usable measure of joint torque. Reflected inertia grows with the ratio squared. |
| "5010 stator motor" | Frameless integration: our own shaft, rotor and housing around the stator | Lets the sun gear be cut on the rotor shaft: no coupling, shorter stack, fewer parts. |
| "Integrated with a planetary gearbox" | Motor and gearbox share one housing and one axis | A planetary is coaxial, so the output stays on the motor axis. |
| "Compact" | Gearbox no wider than the motor bell; overall Ø ≤ 65 mm, length ≤ 55 mm | The motor already sets the diameter; the gearbox should not add to it. |
| Deliverable | CAD (per-part and assembly .3mf, native and STEP kept) plus this document | A .3mf mesh carries no tolerances, so every fit and tolerance is stated here. |

### 1.2 Motor data (confirmed)

| Parameter | Value | Source | Used for |
| --- | --- | --- | --- |
| Stator size | 50 × 10 mm | Product drawing; [Fabtolab](https://www.fabtolab.com/brushless-motor-high-torque-750kv) | Rotor and housing sizing |
| Slots / poles | 12N14P | [Kitsguru](https://kitsguru.com/products/5010-750kv-high-torque-brushless-motor-for-drone) | Rotor magnet count (14) |
| KV | 750 rpm/V | Motor label; [Fabtolab](https://www.fabtolab.com/brushless-motor-high-torque-750kv) | Torque constant |
| Rotor bell OD | Ø53 ± 0.3 mm | Product drawing | Housing bore ≥ Ø55 (1 mm radial clearance) |
| Maximum current | 40 A | [Kitsguru](https://kitsguru.com/products/5010-750kv-high-torque-brushless-motor-for-drone) | Sets the 30 A design peak |
| Motor mass | 80–112 g, varies by seller | Seller listings | Mass estimate: 100 g used |
| Original shaft | Ø4 mm | Product drawing | Not used: replaced by a custom Ø6 shaft carrying the sun gear |

### 1.3 Derived motor quantities

**Torque constant.** For a brushless motor in SI units, the torque constant equals the back-EMF constant. KV is in rpm per volt, so convert rpm to rad/s and invert:

```math
K_t = \frac{60}{2\pi \cdot K_V} = \frac{9.549}{750} = 0.0127\ \mathrm{N\cdot m/A}
```

Reason for using it: it is the standard first estimate. Real values differ by 10–15% depending on how phase current is defined in the driver, so a bench test should confirm it.

**Peak motor torque.** The design peak is 30 A, 75% of the 40 A rating, leaving margin for driver and supply limits. Peaks are short bursts only.

```math
T_{peak} = K_t \cdot I_{peak} = 0.0127 \times 30 = 0.382\ \mathrm{N\cdot m}
```

**Continuous motor torque.** Drone ratings assume propeller airflow; a closed actuator has none, so continuous current is limited by heat. Copper loss with an estimated line-to-line resistance of 0.1 Ω (phase 0.05 Ω, from similar 5010 windings such as [RCTimer 5010](https://rctimer.com/-p0132.html)) and an assumed housing thermal resistance of 2.5 K/W:

```math
P_{cu} = 1.5\, I^2 R_{ph} \qquad \Delta T \approx P_{cu} \cdot R_{th}
```

| Current | Copper loss | Temperature rise | Verdict |
| --- | --- | --- | --- |
| 10 A | 7.5 W | ≈ 19 K | Safe for continuous running |
| 20 A | 30 W | ≈ 75 K | Too hot for continuous running |

Decision: design continuous current = 10 A, giving 0.0127 × 10 = 0.127 N·m at the motor. It is conservative because both the resistance and the thermal resistance are estimates; measuring the winding resistance would refine it.

### 1.4 Design targets

| Target | Value | Reason |
| --- | --- | --- |
| Gear ratio | Single stage, 4–10:1 | The QDD range; chosen in Step 2. |
| Peak output torque | ≥ 2.0 N·m | 0.382 × 6 × 0.97 = 2.2 N·m at a 6:1 ratio. |
| Continuous output torque | ≥ 0.7 N·m | 0.127 × 6 × 0.97 = 0.74 N·m. |
| Efficiency | ≥ 95% | One mesh stage loses about 1–3%; high efficiency keeps the joint back-drivable. |
| Backlash | ≤ 0.2° at the output | On a 100 mm link this is ≤ 0.35 mm of tip play. |
| Envelope | Ø ≤ 65 mm, length ≤ 55 mm | Bell Ø53 plus housing walls; the gearbox must fit inside this diameter. |
| Mass | ≤ 550 g | Gives ≥ 4 N·m/kg peak torque density; checked with CAD mass properties in Step 7. |
| Manufacture | Machined aluminium housings; hobbed, ground, case-hardened steel gears; standard bearings and fasteners | This is a design study, not a print. Standard parts keep the custom part count low. |
| Assembly | Every part stacks along one axis from the rear or the front | No special tools, and the unit can be serviced. |

### 1.5 Assumptions

| Assumption | Value | Why it is reasonable | Effect if wrong |
| --- | --- | --- | --- |
| Torque constant | 0.0127 N·m/A from KV | Standard relation | All torques scale with it |
| Peak current | 30 A | Below the 40 A rating | Higher current means rechecking gear strength (Step 4) |
| Continuous current | 10 A | Thermal estimate above | Changes continuous torque only |
| Winding resistance | ≈ 0.1 Ω line to line | Similar 5010 windings | Changes the thermal limit only |
| Gear efficiency | 0.97 per stage | Typical for a single spur planetary stage | Output torque ± 3% |
| Gear material | 20MnCr5 case-hardened, allowable bending 300 MPa | Conservative for this steel | Changes the gear safety factor |
| External load on the output | 200 N radial, 30 mm from the output bearing | The brief gives none; typical for a small leg link | Sizes the output bearing (Step 5) |
| Ambient temperature | 25–40 °C | Indoor robot | Changes the thermal margin |
| Stator bore | Ø26 mm | Not published; to be measured | Sets the hub and shaft sizes (Step 6) |

### 1.6 Where each brief item is answered

| Brief item | Step |
| --- | --- |
| Target ratio, module, tooth counts, number of planets | Steps 2 and 3 |
| Gear strength | Step 4 |
| Bearing selection and load path | Step 5 |
| Compact housing, shaft and carrier design, ease of assembly and manufacture | Step 6 |
| Backlash, structural stiffness, weight, thermal dissipation | Step 7 |
| CAD model | Separate .3mf files, per part and assembly |

## Step 2 — Topology and gear ratio

Decision: a single-stage planetary with the sun as input, the ring held fixed and the carrier as output, at exactly 6.000:1. The torque target needs at least 5.4:1, and the gear geometry inside the Ø53 bell allows at most 6:1, so 6:1 is the only ratio that satisfies both.

### 2.1 Why a planetary reducer

| Reducer type | Typical ratio | Efficiency | Back-drivable | Backlash | Verdict |
| --- | --- | --- | --- | --- | --- |
| Single-stage planetary | 3–10:1 | 95–98% | Yes | Low (one mesh stage) | Chosen |
| Two-stage planetary | 15–50:1 | ≈ 92% | Reduced | Two stages add up | Rejected: ratio too high for QDD |
| Cycloidal | 10–100:1 | 80–90% | Poor at high ratio | Near zero | Rejected: poor back-drivability, hard to make |
| Strain wave (harmonic) | 30–160:1 | 60–80% | No | Zero | Rejected: not back-drivable |
| Belt or capstan | 1–10:1 | ≈ 95% | Yes | Very low | Rejected: offset pulleys make the unit bigger, not coaxial |

The planetary wins on three counts. It is coaxial, so the output stays on the motor axis. Its load is shared by three planets, so the gears are small for the torque. One stage has one tooth-mesh loss, so efficiency stays near 97% and the joint can be pushed back by hand.

### 2.2 Which member is held

All planetary arrangements follow the Willis equation, where ω is speed and Z is tooth count:

```math
\frac{\omega_s - \omega_c}{\omega_r - \omega_c} = -\frac{Z_r}{Z_s}
```

Setting one member to zero speed gives the three useful arrangements (with Zs = 15 and Zr = 75):

| Held | Input → output | Ratio | Verdict and reason |
| --- | --- | --- | --- |
| Ring | Sun → carrier | 1 + Zr/Zs = **6.0** | Chosen: highest single-stage ratio; output turns the same way as the motor; the output sits near the axis on a compact bearing. |
| Carrier | Sun → ring | −Zr/Zs = −5.0 | Rejected: one unit of ratio less, output reversed, and the large rotating ring needs a large bearing. |
| Sun | Ring → carrier | 1 + Zs/Zr = 1.2 | Rejected: almost no reduction. |

With the ring held (ωr = 0) the Willis equation becomes:

```math
i = \frac{\omega_s}{\omega_c} = 1 + \frac{Z_r}{Z_s}
```

### 2.3 Choosing the ratio value

Three limits set the ratio.

**Lower limit, from torque.** The output must reach the 2.0 N·m target from Step 1:

```math
i \ge \frac{T_{out}}{T_{motor} \cdot \eta} = \frac{2.0}{0.382 \times 0.97} = 5.4
```

**Upper limit, from geometry inside the bell.** The ring must fit inside the Ø53 bell. At the module chosen in Step 3 (0.6 mm) that caps the ring at 75 teeth (pitch Ø45, outside ≈ Ø52 with a 2.5 mm steel rim). The sun cannot go below about 15 teeth: smaller suns need more than +0.3 profile shift to avoid undercut, which makes tooth tips pointed and the sun too weak. So:

```math
i_{max} = 1 + \frac{75}{15} = 6.0
```

**Upper limit, from QDD.** Reflected inertia grows with the ratio squared, and friction seen at the joint grows with it too. Above about 10:1 the joint stops being back-drivable, so 10:1 is the outer QDD limit.

| Limit | Value | Source of the limit |
| --- | --- | --- |
| Torque target | i ≥ 5.4 | Step 1 target of 2.0 N·m |
| Geometry inside the bell | i ≤ 6.0 | Ring ≤ 75 teeth, sun ≥ 15 teeth at m 0.6 |
| QDD behaviour | i ≤ 10 | Reflected inertia and friction |

The window is 5.4 to 6.0. Choosing exactly 6.0 (15 / 75 teeth) gives the most torque the envelope allows.

For comparison, the MIT Mini Cheetah actuator also uses a single 6:1 planetary stage ([humanoid.guide](https://humanoid.guide/planetary-gearbox-humanoid-joints/)), and the Unitree A1 uses 9.1:1 ([Weston Robot](https://westonrobot.github.io/docs-legacy/robot_user_guide/unitree/a1.html)).

### 2.4 What 6:1 delivers

| Quantity | Value | Working |
| --- | --- | --- |
| Peak output torque | 2.22 N·m | 0.382 × 6 × 0.97 |
| Continuous output torque | 0.74 N·m | 0.127 × 6 × 0.97 |
| Reflected rotor inertia | 36 × rotor inertia | 6² |
| Output speed, no load at 24 V | ≈ 3,000 rpm | 750 × 24 ÷ 6 |
| Direction | Same as the motor | Carrier turns with the sun |

Speed is not a limit: 3,000 rpm at no load is far more than a leg joint needs, so the ratio is set by torque and geometry alone.

### 2.5 One stage, not two

A second stage would raise torque but break the QDD intent. Efficiency would fall from about 97% to about 92%, backlash would come from two stages instead of one, and reflected inertia at 20:1 would be 400 × the rotor inertia instead of 36 ×.

## Step 3 — Gear geometry and planetary checks

Decision: module 0.6 mm, 20° pressure angle, sun 15 / planet 30 / ring 75 teeth, three planets, zero-sum profile shift (+0.3 / −0.3 / −0.3), centre distance 13.500 mm, face width 8 mm. All three planetary checks pass, and both meshes have a contact ratio above 1.2.

### 3.1 Module and pressure angle

The ratio of 6 needs Zr = 5 Zs, and the sun needs at least 15 teeth (3.4), so the ring has at least 75 teeth. The ring's pitch circle must stay at about Ø45 to fit inside the Ø53 bell with a 2.5 mm steel rim. So:

```math
m \le \frac{d_{ring}}{Z_r} = \frac{45}{75} = 0.6\ \mathrm{mm}
```

0.6 is the largest standard module (ISO 54 series: 0.5, 0.6, 0.8, 1.0) that fits. The largest module that fits gives the thickest, strongest teeth. The next size, 0.8, puts the ring root at Ø61.5, wider than the motor.

Pressure angle 20° is the standard: cutters are available, and it balances tooth root strength against the radial (separating) force on the bearings.

### 3.2 Tooth counts and the three planetary checks

| Check | Rule | Our numbers | Result |
| --- | --- | --- | --- |
| Coaxial | Zp = (Zr − Zs) / 2, a whole number | (75 − 15) / 2 = 30 | Pass |
| Assembly | (Zs + Zr) / n, a whole number | (15 + 75) / 3 = 30 | Pass |
| Neighbour | 2a · sin(π/n) > planet tip Ø | 2 × 13.5 × sin 60° = 23.38 > 18.84 mm | Pass, gap 4.54 mm |

Coaxial: across a diameter the ring's pitch circle equals the sun's plus two planets', so Zr = Zs + 2Zp. Otherwise sun and ring would not share an axis.

Assembly: equally spaced planets must each find the sun's teeth and the ring's teeth lined up at the same time. That only happens when the total tooth count divides by the number of planets.

Neighbour: adjacent planets must not touch. Their centres are a chord of the 13.5 mm circle apart.

Centre distance, the radius at which the planet pins sit:

```math
a = \frac{m\,(Z_s + Z_p)}{2} = \frac{0.6 \times 45}{2} = 13.5\ \mathrm{mm} = \frac{m\,(Z_r - Z_p)}{2}
```

### 3.3 Why three planets

- **Four planets cannot be equally spaced:** (15 + 75) / 4 = 22.5 is not a whole number. This is a hard fail.
- **Three planets share load by themselves:** three contact points define a position, so the floating sun centres itself and each planet carries about a third. With four, small errors leave one planet carrying more than half.
- **The neighbour gap at four planets would be only 0.25 mm** (19.09 − 18.84), too small for manufacturing tolerance.

### 3.4 Undercut and profile shift

A gear cut by a rack-shaped tool is undercut (its root scooped out) when it has fewer teeth than:

```math
Z_{min} = \frac{2\,(1 - x)}{\sin^2 \alpha}
```

With no shift (x = 0), Zmin = 17.1, so a 15-tooth sun would be undercut and weak. Shifting the cutter outward by x = +0.3 gives Zmin = 12.0, so 15 teeth are safe. The shift also thickens the root, which matters because the sun is the smallest, most heavily cycled gear.

The shift must not make the tip pointed. Sun tip thickness after the shift is 0.30 mm = 0.50 m, above the usual 0.25 m minimum.

Zero-sum shift keeps the centre distance at exactly 13.5 mm: the sun's teeth get thicker by the same amount the planets' get thinner.

| Mesh | Shift sum | Effect |
| --- | --- | --- |
| Sun–planet | xs + xp = +0.3 − 0.3 = 0 | Centre distance stays 13.5 mm |
| Planet–ring | xr − xp = −0.3 + 0.3 = 0 | Centre distance stays 13.5 mm |

The planet at x = −0.3 needs Zmin = 22.2; it has 30 teeth, so it is safe.

### 3.5 Gear dimensions

| mm | Sun 15T | Planet 30T | Ring 75T (internal) |
| --- | --- | --- | --- |
| Profile shift x | +0.30 | −0.30 | −0.30 |
| Pitch Ø = m·Z | 9.00 | 18.00 | 45.00 |
| Tip Ø | 10.56 | 18.84 | 43.44 (inner) |
| Root Ø | 7.86 | 16.14 | 46.14 (outer) |
| Base Ø = pitch × cos 20° | 8.46 | 16.91 | 42.29 |

Formulas: tip = m(Z + 2 + 2x) for external gears; root = m(Z − 2.5 + 2x). For the ring, tip = m(Z − 2 + 2x) and root = m(Z + 2.5 + 2x).

### 3.6 Contact ratio

```math
\varepsilon = \frac{\sqrt{r_{a1}^2 - r_{b1}^2} \pm \sqrt{r_{a2}^2 - r_{b2}^2} \pm a \sin\alpha}{\pi\, m \cos\alpha}
```

| Mesh | Contact ratio | Meaning |
| --- | --- | --- |
| Sun–planet | 1.52 | Two tooth pairs share the load 52% of the time |
| Planet–ring | 2.14 | At least two pairs always in contact |

Both exceed 1.2, the usual minimum for smooth, quiet running. The internal mesh is higher because the ring wraps around the planet.

### 3.7 Face width

Face width 8 mm, so b/m = 13.3, inside the usual 8–16 range for spur gears. Wider faces gain little because small misalignment stops the full width carrying load. 8 mm also matches two 4 mm-wide planet bearings side by side (Step 5).

### 3.8 Backlash allowance

Target circular backlash 0.025 mm per mesh, made by thinning the teeth slightly in manufacture (centre distance stays nominal). Its effect at the output is checked in Step 7.

## Step 4 — Tooth strength

Decision: the gears pass with margin at the 30 A peak. The weakest point is surface contact on the sun–planet mesh (safety factor 1.8), not tooth bending (4.3 on the sun). Both are above their usual minimums of 1.5 and 2.0, so module 0.6 and face width 8 mm stay.

### 4.1 Load on the teeth

Peak motor torque is 0.382 N·m (Step 1). It acts on the sun's pitch circle (Ø9 mm) and is shared by three planets:

```math
F_t = \frac{2T}{d_s} = \frac{2 \times 0.382}{0.009} = 84.9\ \mathrm{N} \qquad F_{mesh} = \frac{F_t}{3} \times K_\gamma = \frac{84.9}{3} \times 1.25 = 35.4\ \mathrm{N}
```

Kγ = 1.25 is the load-sharing factor. Three planets with a floating sun share load well, but manufacturing errors still leave one planet carrying more than a third; 1.25 is a conservative allowance.

### 4.2 Why the sun is checked first

- It has the smallest teeth (15 teeth, Ø9 mm).
- It meshes with three planets, so each sun tooth is loaded 2.5 times per motor turn (3 planets × 5/6 relative speed).
- The planet sees a lower stress but **reversed bending**: the sun loads one flank and the ring loads the other. Reversed bending lowers its allowable stress to about 70%.
- The ring's internal teeth are thicker at the root, so it is the least loaded.

### 4.3 Correction factors

The Lewis equation assumes a steady, evenly spread load. Three factors correct it:

| Factor | Value | Reason |
| --- | --- | --- |
| Ko, overload | 1.5 | A legged robot lands and hits things: moderate shock. |
| Kv, dynamic | 1.4 | Peak torque happens at low speed (stall, impact), so tooth-error dynamics are mild. 1.4 covers pitch-line speeds up to about 2 m/s for ground gears. |
| Km, load distribution | 1.3 | An 8 mm face with small misalignment does not load evenly across its width. |
| Combined | 1.5 × 1.4 × 1.3 = **2.73** | Applied to every stress below. |

At top speed (about 8.5 m/s at the sun's pitch line, no load) the torque is near zero, so the low-speed peak is the governing case.

### 4.4 Bending stress (Lewis)

```math
\sigma_b = \frac{F_{mesh}}{b \, m \, Y} \times K_o K_v K_m
```

Y is the Lewis form factor from standard tables for 20° full-depth teeth. The profile shift on the sun thickens its root, so the 15-tooth table value is conservative.

| Gear | Y | Lewis stress | With factors | Allowable | Safety factor |
| --- | --- | --- | --- | --- | --- |
| Sun 15T | 0.290 | 25.4 MPa | 69.4 MPa | 300 MPa | **4.3** |
| Planet 30T | 0.359 | 20.5 MPa | 56.0 MPa | 210 MPa (70%, reversed bending) | **3.8** |
| Ring 75T | 0.435 | 16.9 MPa | 46.2 MPa | 250 MPa (nitrided) | **5.4** |

Working for the sun: 35.4 / (8 × 0.6 × 0.29) = 25.4 MPa, then × 2.73 = 69.4 MPa, and 300 / 69.4 = 4.3.

**FE re-check of the root stress.** Lewis treats the tooth as a plain cantilever and ignores the stress concentration in the root fillet. A later 2D finite-element study of the generated teeth found larger root stress factors, which is the stress for F = 1 N on a 1 mm × 1 mm tooth:

- **Sun:** 3.80, against 1/Y = 3.45 for Lewis
- **Planet:** 4.18, against 2.79 for Lewis. The negative profile shift thins its root.

With the same loads and factors the results are:

| Gear | Lewis SF | FE SF |
| --- | --- | --- |
| Sun | 4.3 | 3.9 (76.5 MPa) |
| Planet | 3.8 | **2.5** (84.1 MPa) |

The planet is now the governing gear in bending. The design still passes, and contact (safety factor 1.8) remains the limit overall.

### 4.5 Surface contact stress (pitting)

Teeth can also fail by surface fatigue where they touch. The contact (Hertz) stress, AGMA form:

```math
\sigma_c = C_p \sqrt{\frac{F_{mesh} \, K_o K_v K_m}{d_1 \, b \, I}} \qquad I = \frac{\cos\phi \sin\phi}{2} \cdot \frac{m_G}{m_G \pm 1}
```

Cp = 191 √MPa for steel on steel. mG is the tooth ratio of the pair (+ for external, − for internal), and d1 is the smaller gear's pitch diameter.

| Mesh | mG | I | Contact stress | Allowable | Safety factor |
| --- | --- | --- | --- | --- | --- |
| Sun–planet (external) | 2.0 | 0.107 | 676 MPa | 1,200 MPa (carburized) | **1.8** |
| Planet–ring (internal) | 2.5 | 0.268 | 302 MPa | 1,200 MPa | **4.0** |

The sun–planet contact is the limiting check. It passes the usual 1.5 minimum. It also sees 30 A only in short bursts: at the 10 A continuous current the stress falls to 390 MPa (safety factor 3.1), which is what governs pitting life.

The internal mesh is far less stressed because a convex planet tooth sits inside a concave ring tooth, spreading the contact.

### 4.6 What this means for the design

- Module 0.6 and face width 8 mm are confirmed. Diameter set the module (Step 3), and strength confirms it with margin.
- Gears must be case-hardened and ground: the contact stress needs a hard surface, and grinding keeps Kv and Km at the values used.
- If the actual peak current is raised above 30 A, recheck 4.5 first, because contact stress is the closest to its limit.

## Step 5 — Bearings and load path

Decision: four standard bearing positions, all with static safety factors of 3 or more. Gear forces stay inside the gearbox. External leg loads go straight from the output flange through one thin-section bearing into the housing, so they never pass through the gear teeth.

### 5.1 Bearing selection

| Position | Bearing | Size (mm) | Dynamic / static rating | Reason |
| --- | --- | --- | --- | --- |
| Rotor shaft, 2 off | 686ZZ | 6 × 13 × 5 | 1.08 / 0.44 kN ([NSK via RS](https://uk.rs-online.com/web/p/ball-bearings/0644239)) | Fits the Ø6 shaft inside the Ø26 stator hub. Spaced 13.5 mm apart to hold the 0.3 mm air gap. |
| Inside each planet, 2 off | MR105ZZ | 5 × 10 × 4 | 0.43 / 0.17 kN ([NSK](https://www.nsk.com/sg-en/engineering/mf105zzmc3-apn.html)) | Two side by side fill the 8 mm face. Planet rim left around them is 3.07 mm (about 5 × module). |
| Output | 61806 thin-section | 30 × 42 × 7 | 4.1–4.5 / 2.9–3.4 kN ([SKF / FAG via RS](https://uk.rs-online.com/web/p/ball-bearings/2076960)) | Large bore and only 6 mm of radial section: carries leg loads without making the housing wider. |
| Output preload | Wave spring | Ø42 | — | Pushes the outer race axially to take out internal play. |

All are deep-groove ball bearings: cheap, sealed, catalogue parts, and low friction, which keeps the joint back-drivable.

### 5.2 Planet bearing check

The sun and ring both push each planet in the same direction, so its pin carries twice the mesh force. The two radial (separating) components point opposite ways and cancel.

```math
F_{pin} = 2 F_{mesh} = 2 \times 35.4 = 70.7\ \mathrm{N} \qquad F_{bearing} = \frac{70.7}{2} = 35.4\ \mathrm{N}
```

| Check | Load | Rating | Result |
| --- | --- | --- | --- |
| Static, peak with 1.5 shock factor | 53 N | 168 N | s0 = 3.2 (need ≥ 1.5) |
| Life at 10 A continuous | 11.8 N | 430 N | L10 = (430 / 11.8)³ ≈ 48,000 million revolutions |

The life is far beyond any robot's service life, so the planet bearings are sized by space, not by load.

### 5.3 Output bearing check

The brief gives no external load, so Step 1 assumed 200 N radial acting 30 mm in front of the bearing, which makes a 6 N·m tilting moment. A single-row bearing resists that moment with ball loads on opposite sides of its pitch diameter (dm = 36 mm). As an approximation:

```math
F_{eq} \approx F_r + \frac{2M}{d_m} = 200 + \frac{2 \times 6}{0.036} = 533\ \mathrm{N}
```

| Check | Load | Rating | Result |
| --- | --- | --- | --- |
| Static, with 1.5 shock factor | 800 N | 2.9 kN (lowest catalogue value) | s0 = 3.6 |

Strength is fine. Stiffness is the weak point: a single deep-groove bearing lets the carrier tilt within its internal clearance under moment. The wave-spring preload reduces this. If the leg's moment loads turn out larger, the upgrade is a thin crossed-roller bearing of the same bore, which carries radial, axial and moment loads in one ring.

### 5.4 Rotor bearings

With three planets equally spaced, the gear forces on the floating sun cancel, so the 686 pair carries almost no gear load. Its job is stiffness: keeping the rotor concentric so the 0.3 mm magnet air gap does not close. Spacing the two bearings 13.5 mm apart inside the stator hub gives a stable base for the 4.5 mm-long sun overhang.

### 5.5 Load paths

| Path | Route | Why it is arranged this way |
| --- | --- | --- |
| Torque (input to output) | Motor → sun → three planets → pins → carrier → output flange | Shortest route; three parallel paths share the load. |
| Reaction torque | Planets → ring → three Ø3 dowels and press fit → mid housing → robot frame | The ring is held, so it must pass 5 × the motor torque into the housing. |
| External leg load | Output flange → carrier hub → 61806 → front housing → 6 × M3 → mid housing → robot frame | Bypasses the gear teeth, so leg loads cannot misalign the mesh. |
| Rotor | Magnet bell → shaft → 686 pair → stator hub → mid housing | Keeps the air gap and the sun position independent of output loads. |

### 5.6 Small parts in the load path

| Part | Load | Stress | Comment |
| --- | --- | --- | --- |
| Ring dowels, 3 × Ø3 | Ring torque = 5 × 0.382 = 1.91 N·m at r = 26 mm → 73.5 N, 24.5 N each | Shear 3.5 MPa | Negligible; the dowels stop the press fit creeping. |
| Planet pins, Ø5 | 70.7 N each | Shear 3.6 MPa | Negligible in shear; bending is checked in Step 7. |
| Front bolts, 6 × M3 | 6 N·m moment on a 28.5 mm radius → about 70 N on the worst bolt | Far below the ≈ 2.9 kN proof load of an M3 class 8.8 bolt | Sized for assembly, not load. |

## Step 6 — Housing, shaft, carrier and assembly

Decision: ten custom parts (the nine below plus a 1.5 mm shaft spacer), every one a turned (lathe) profile plus drilled holes, assembled along one axis from the rear and the front. Everything else is a catalogue part. The envelope is Ø64 × about 55 mm.

### 6.1 Custom parts

| Part | Material | Key features | Reason for the material and shape |
| --- | --- | --- | --- |
| Mid housing | 6061-T6 aluminium | Stator hub (Ø26 outside, Ø13 bearing bores), flange, Ø52 ring seat | One part carries the stator, the rotor bearings and the ring, so they stay coaxial. Aluminium is light and conducts heat out of the stator. |
| Sun gear + rotor shaft | 20MnCr5, case-hardened | Plain Ø6 shaft: two k5 journals, 15-tooth sun cut on the front end, rear end carries the bell hub | The sun's root (Ø7.86) is too small for a bore and key, so gear and shaft are one piece. Hard case for tooth contact, tough core for the shaft. |
| Rotor bell | Low-carbon steel (1018) | Cup, Ø53 outside, 14 magnets inside, Ø10 hub with a Ø6 bore pressed on the shaft | It must be magnetic: it is the return path for the magnets' flux. |
| Ring gear | 42CrMo4, nitrided | 75 internal teeth, Ø52 outside | Nitriding hardens with almost no distortion, which suits a thin ring. |
| Planet gear (×3, one design) | 20MnCr5, case-hardened | 30 teeth, Ø10 bore for two MR105 | Same steel as the sun for matched wear. |
| Carrier | 7075-T6 aluminium | 5.5 mm plate with three Ø5 pin holes on a 13.500 mm radius, three Ø6 lightening holes, hub and shoulder for the 61806 inner race | Highest-strength common aluminium; the pins, not the carrier, take the gear loads. |
| Output flange | 7075-T6 aluminium | 6 × M2.5 holes for the robot link; clamps the bearing's inner race | A separate part lets the 61806 slide onto the carrier hub before the flange closes it. |
| Front housing | 6061-T6 aluminium | Ø42 bearing bore, retaining lip, wave-spring pocket | Holds the output bearing and closes the gearbox. |
| Rear cover | 6061-T6 aluminium | Cup around the bell, 4.5 mm wall, 6 × M2.5 through-holes, no fins | Guards the spinning bell. Fins were dropped: with the M2.5 holes in the wall they would push the outside past Ø64. |

### 6.2 Fits and tolerances

A .3mf file stores only shape, so these fits are specified here. The rule for bearings: the ring that turns relative to the load direction gets an interference fit; the ring that does not can be a sliding fit.

| Joint | Fit | Reason |
| --- | --- | --- |
| 686 outer race in stator hub | Ø13 H7 | Outer race is still and the load direction is still: a sliding fit is enough and eases assembly. |
| 686 inner race on shaft | Ø6 k5 | The inner race turns under a still load: a light interference stops it creeping. |
| MR105 outer race in planet bore | Ø10 N7 | The planet turns while the pin load stays still, so the outer race needs interference. |
| MR105 inner race on pin | Ø5 h6 | The pin does not turn relative to the load: sliding fit. |
| 61806 outer race in front housing | Ø42 M7 | The leg load turns with the output, so relative to the outer race it rotates: tighter fit. |
| 61806 inner race on carrier hub | Ø30 j6 | The inner race turns with the load: transition fit, clamped axially by the flange. |
| Ring gear in mid housing | Ø52 H7/p6 plus 3 × Ø3 dowels | Press fit holds it; dowels stop slow creep from the reaction torque. |
| Planet pins in carrier | Ø5 P7 holes, on 13.500 ± 0.01 mm | Pin position sets the centre distance; error here becomes backlash or jamming. |
| Stator on hub | Ø26 H7/g6 plus retaining compound | Bonded rather than pressed, so the laminations are not distorted. |
| Bell hub on shaft | Ø6 H7/p6 over 5 mm, plus retaining compound | Transmits the 0.38 N·m motor torque without a key; the compound alone holds several N·m. |
| Mid to front housing | Ø register (spigot), H7/h6 | Keeps the ring gear and output bearing on the same axis when bolted. |

### 6.3 Carrier: cantilevered

The pins are pressed into one carrier plate and stick out to carry the planets. A two-plate carrier would be stiffer, but its connecting posts must pass between the planets, where the gap is only 4.54 mm, leaving posts under 3.5 mm thick. With the 8 mm face and low pin load (70.7 N), a cantilever is enough; Step 7 checks its deflection.

The plate is 5.5 mm thick, so each pin is held over 1.1 × its diameter, keeping it square to the plate. A shoulder on the carrier touches only the 61806 inner race, so the turning carrier never rubs the still outer race. Three Ø6 lightening holes sit between the pins.

### 6.4 Shaft

- Ø6 k5 journals for the two 686 bearings, 13.5 mm apart.
- A step in the bore behind each 686 and a Ø6 × Ø7.6 × 1.5 mm spacer fix it axially: the bell hub pushes the rear bearing forward onto its step, and the sun pushes the spacer and front bearing back onto theirs.
- The rear end is a plain Ø6. Only one end can be larger than the bearing bore, so the shaft slides in from the front and the bell’s Ø10 hub is pressed on afterwards. The shaft end can carry a diametric magnet for an encoder.
- The sun overhangs 4.5 mm in front of the front bearing and is left free to float a little, so the three planets share load evenly.

### 6.5 Assembly order

1. Press the rear 686 into the hub from the rear and the front 686 from the front, each against its bore step.
2. Bond the stator onto the hub against its shoulder.
3. Press the ring gear into its seat and drive in the three dowels.
4. Slip the spacer onto the shaft and slide the shaft in from the front through both bearings; press the bell’s hub onto the rear end with retaining compound.
5. Bolt on the rear cover (6 × M2.5 × 25) and fit the optional encoder board.
6. Press the pins into the carrier; press two MR105 into each planet; slide the planets onto the pins.
7. Lower the carrier into the ring, turning it slightly until all three planets mesh. The assembly condition (Step 3) guarantees they can.
8. Drop the wave spring and the 61806 into the front housing; bolt it to the mid housing on its register (6 × M3 × 20).
9. Bolt the output flange to the carrier hub, clamping the bearing's inner race.

Every part goes in along the axis, nothing is trapped, and the gearbox can be opened from the front without disturbing the motor.

### 6.6 Manufacture

- Housings, carrier and flange are revolved profiles: turned on a lathe, then drilled. No 5-axis milling.
- Sun and planets are hobbed, case-hardened, then ground.
- The ring is shaped (gear shaper) or wire-EDM cut, then nitrided.
- Bearings, dowels, pins, wave spring, magnets, stator and screws are all bought.

## Step 7 — Performance: backlash, stiffness, weight and heat

Decision: the design meets every Step 1 target. Output backlash is about 0.11° (target ≤ 0.2°), the CAD mass is about 513 g (target ≤ 550 g), and the winding stays at or below about 84 °C at the 10 A continuous current.

### 7.1 Backlash

With the sun and ring held still, the carrier can rock through a small angle set by the play in the two meshes. Each mesh has the 0.025 mm design backlash from Step 3:

```math
\theta_{out} \approx \frac{j_{sp} + j_{pr}}{2a} = \frac{0.025 + 0.025}{2 \times 13.5} = 1.85\ \mathrm{mrad} = 0.106^\circ
```

On a 100 mm link that is 0.19 mm of play at the tip. The measures that keep it there:

- **One stage:** only one set of meshes contributes.
- **Zero-sum profile shift:** centre distance stays at its nominal 13.5 mm, so no extra play is designed in.
- **Tight pin positions:** 13.500 ± 0.01 mm, H7 bores, ground gears (ISO quality 6–7).
- **Floating sun:** it centres itself between the planets instead of being held off-centre.
- **Preloaded output bearing:** the wave spring removes axial play at the output.

### 7.2 Structural stiffness

**Planet pin bending.** Each pin is a cantilever from the carrier plate to the centre of the planet, 4.5 mm away:

```math
\delta = \frac{F L^3}{3 E I} = \frac{70.7 \times 4.5^3}{3 \times 210\,000 \times \pi \times 5^4 / 64} = 0.33\ \mu\mathrm{m}
```

That is an output twist of 0.33 µm / 13.5 mm = 0.0014°, negligible next to the backlash.

**Tooth deflection.** Typical spur mesh stiffness is about 20 N/mm/µm of face width, so 160 N/µm for the 8 mm face. At 35.4 N per mesh that is 0.22 µm, also negligible.

**Where the real compliance is.** The output bearing under the 6 N·m leg moment (Step 5) tilts within its internal clearance far more than the gears deflect. The wave-spring preload and the short distance from flange to bearing keep this small; a crossed-roller bearing is the upgrade path.

Other stiffness choices: aluminium walls at least 2.5 mm thick; the register between mid and front housings keeps them coaxial under load.

### 7.3 Weight

Masses from the final CAD solids (volume × density):

| Part | Mass (g) |
| --- | --- |
| Mid housing (6061) | 81 |
| Front housing (6061) | 75 |
| Stator and windings | 75 |
| Rear cover, 4.5 mm wall (6061) | 65 |
| Ring gear (steel) | 39 |
| Carrier with lightening holes (7075) | 32 |
| Planets × 3 (steel) | 30 |
| Rotor bell with hub (steel) | 26 |
| Screws × 15 | 18 |
| 61806 bearing | 23 |
| Sun and shaft (steel) | 10 |
| Output flange (7075) | 10 |
| Magnets × 14 | 9 |
| MR105 × 6, 686 × 2, pins, dowels, wave spring, spacer | 20 |
| **Total** | **≈ 513** |

Peak torque density is 2.22 N·m / 0.513 kg = 4.3 N·m/kg. The carrier already has three lightening holes. The three housings are 43% of the mass, so the next saving is pocketing the mid-housing flange between the bolts and thinning the rear cover wall.

### 7.4 Thermal

Almost all the heat is I²R loss in the copper. It flows: windings → stator iron → aluminium hub (bonded with thermally conductive retaining compound) → mid-housing flange → outer walls → air. The spinning bell also stirs the air inside the rear cover.

The outside surface (cylinder Ø64 × 55 mm and two end faces, no fins) is about 0.017 m². With still-air convection plus radiation, h ≈ 10–15 W/m²K:

```math
R_{th} = \frac{1}{h A} = 3.9 \text{ to } 5.9\ \mathrm{K/W}
```

| Current | Copper loss | Temperature rise | Winding at 40 °C ambient |
| --- | --- | --- | --- |
| 10 A continuous | 7.5 W | 29–44 K | 69–84 °C |
| 30 A peak (bursts only) | 67.5 W | would reach 260–400 K if held | Only seconds allowed |

The 10 A continuous rating holds, with at least 16 °C to spare at the hot end. The Step 1 estimate of 2.5 K/W was optimistic; this check uses the final housing's real surface area, without fins.

### 7.5 Results against the Step 1 targets

| Target | Required | Achieved | Result |
| --- | --- | --- | --- |
| Peak output torque | ≥ 2.0 N·m | 2.22 N·m | Pass |
| Continuous output torque | ≥ 0.7 N·m | 0.74 N·m | Pass |
| Efficiency | ≥ 95% | ≈ 97% (one stage) | Pass |
| Backlash | ≤ 0.2° | ≈ 0.11° | Pass |
| Envelope | Ø ≤ 65, length ≤ 55 mm | Ø64 × ≈ 55 mm | Pass, at the limit on length |
| Mass | ≤ 550 g | ≈ 513 g | Pass |

## Step 8 — Final specification

A 5010-based quasi-direct-drive actuator with a single-stage 6:1 planetary gearbox: 2.22 N·m peak, 0.74 N·m continuous, about 0.11° backlash, Ø64 × 55 mm, about 513 g.

### 8.1 Specification

| Item | Value |
| --- | --- |
| Motor | 5010 stator, 12N14P, 750 KV, Kt 0.0127 N·m/A, frameless in a custom housing |
| Gearbox | Single-stage planetary: sun input, ring held, carrier output |
| Ratio | 6.000 : 1 (1 + 75/15) |
| Gears | m 0.6 mm, 20°, sun 15 / planet 30 (×3) / ring 75, face 8 mm |
| Profile shift | +0.30 / −0.30 / −0.30 (zero-sum), centre distance 13.500 mm |
| Checks | Coaxial 30 ✓, assembly 90/3 = 30 ✓, neighbour gap 4.54 mm ✓, contact ratio 1.52 / 2.14 ✓ |
| Strength (30 A) | Bending SF 4.3 sun / 3.8 planet / 5.4 ring by Lewis (FE re-check: 3.9 sun / 2.5 planet); contact SF 1.8 sun–planet / 4.0 planet–ring |
| Peak output torque | 2.22 N·m (30 A) |
| Continuous output torque | 0.74 N·m (10 A, thermally limited) |
| Efficiency | ≈ 97% |
| Reflected rotor inertia | 36 × rotor inertia |
| Output backlash | ≈ 0.11° |
| Bearings | 2 × 686ZZ (rotor), 6 × MR105ZZ (planets), 1 × 61806 (output) + wave spring |
| Envelope | Ø64 × ≈ 55 mm |
| Mass | ≈ 513 g (from CAD) |
| Winding temperature at 10 A | ≈ 69–84 °C at 40 °C ambient |

### 8.2 Bought parts

| Item | Qty |
| --- | --- |
| 5010 stator (wound) and 14 arc magnets | 1 set |
| 686ZZ bearing, 6 × 13 × 5 | 2 |
| MR105ZZ bearing, 5 × 10 × 4 | 6 |
| 61806 bearing, 30 × 42 × 7 | 1 |
| Wave spring, Ø42 | 1 |
| Hardened pin Ø5 × 14 | 3 |
| Dowel pin Ø3 × 8 | 3 |
| M3 × 20 socket head screws (front housing) | 6 |
| M2.5 × 25 socket head screws (rear cover) | 6 |
| M2.5 × 6 socket head screws (flange to carrier) | 3 |
| Retaining compound (stator and bell hub) | 1 |
| AS5047P encoder and diametric magnet (optional) | 1 |

### 8.3 CAD dimension checklist

| Part | Dimensions to model |
| --- | --- |
| Sun + shaft | 15T m0.6 x+0.3 (tip Ø10.56, root Ø7.86), face 8.5; Ø6 journals 13.5 mm apart; plain Ø6 rear end |
| Planet ×3 | 30T m0.6 x−0.3 (tip Ø18.84, root Ø16.14), face 8, Ø10 bore |
| Ring | 75T internal m0.6 x−0.3 (tip Ø43.44, root Ø46.14), OD Ø52, width 9 |
| Carrier | Plate Ø40 × 5.5 mm, 3 × Ø6 lightening holes, 3 × Ø5 holes on r = 13.500, hub Ø30 × 7 mm |
| Mid housing | Hub Ø26 outside, Ø13 bores; ring seat Ø52; outside Ø64; register to front housing |
| Front housing | Ø42 bore × 7 deep, lip Ø36, outside Ø64 |
| Rear cover | Inside Ø55 (1 mm gap round the Ø53 bell), outside Ø64, 4.5 mm wall, no fins |
| Rotor bell | Outside Ø53, magnet ring inside, Ø10 hub with Ø6 press bore |
| Output flange | Ø34 × 4 mm, 6 × M2.5 on Ø24 |

### 8.4 Deliverables

- [ ] Per-part .3mf files and one assembly .3mf
- [ ] Native CAD files and a STEP of the assembly kept alongside
- [ ] Interference check passed (no overlaps except screws in tapped holes; bell at least 0.5 mm from every fixed part)
- [ ] This calculation document, with fits from 6.2 (the .3mf files carry no tolerances)
