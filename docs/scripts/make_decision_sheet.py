from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]   # repository root
import re
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (Image, SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether, PageBreak)
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

F = '/usr/share/fonts/truetype/dejavu/'
pdfmetrics.registerFont(TTFont('DV', F + 'DejaVuSans.ttf'))
pdfmetrics.registerFont(TTFont('DVB', F + 'DejaVuSans-Bold.ttf'))
pdfmetrics.registerFont(TTFont('DVI', F + 'DejaVuSans-Oblique.ttf'))
pdfmetrics.registerFont(TTFont('DVC', F + 'DejaVuSansCondensed.ttf'))
from reportlab.pdfbase.pdfmetrics import registerFontFamily
registerFontFamily('DV', normal='DV', bold='DVB', italic='DVI', boldItalic='DVB')

INK = colors.HexColor('#14110f'); ACC = colors.HexColor('#1d2bd8'); MUTE = colors.HexColor('#5f6470')
SOFT = colors.HexColor('#f1f2f7'); LINE = colors.HexColor('#d6d9e2'); OKC = colors.HexColor('#0f7a3d')

S = {
 'title': ParagraphStyle('t', fontName='DVB', fontSize=19, leading=23, textColor=INK, spaceAfter=4),
 'sub': ParagraphStyle('s', fontName='DV', fontSize=9.5, leading=13, textColor=MUTE, spaceAfter=10),
 'phase': ParagraphStyle('p', fontName='DVB', fontSize=12.5, leading=16, textColor=ACC, spaceBefore=10, spaceAfter=6),
 'dh': ParagraphStyle('dh', fontName='DVB', fontSize=12, leading=15, textColor=INK, spaceAfter=4),
 'dec': ParagraphStyle('dec', fontName='DV', fontSize=10, leading=14, textColor=INK),
 'cap': ParagraphStyle('cap', fontName='DVI', fontSize=8.5, leading=11, textColor=MUTE, alignment=1),
 'tile': ParagraphStyle('tile', fontName='DV', fontSize=8.5, leading=11, textColor=MUTE, alignment=1),
 'tileb': ParagraphStyle('tileb', fontName='DVB', fontSize=11.5, leading=14, textColor=INK, alignment=1),
 'body': ParagraphStyle('b', fontName='DV', fontSize=9.5, leading=13.5, textColor=INK),
 'bul': ParagraphStyle('bu', fontName='DV', fontSize=9.5, leading=13.5, textColor=INK, leftIndent=12, bulletIndent=2, spaceAfter=1.5),
 'f': ParagraphStyle('f', fontName='DV', fontSize=9.5, leading=16, textColor=INK),
 'w': ParagraphStyle('w', fontName='DV', fontSize=8.8, leading=12.5, textColor=INK),
 'res': ParagraphStyle('r', fontName='DVB', fontSize=9, leading=12.5, textColor=OKC),
 'cell': ParagraphStyle('c', fontName='DV', fontSize=8.3, leading=10.8, textColor=INK),
 'cellb': ParagraphStyle('cb', fontName='DVB', fontSize=8.3, leading=10.8, textColor=INK),
}
story = []
W = A4[0] - 30 * mm

def P(t, s='body'): return Paragraph(t, S[s])

def table(rows, widths, header=True):
    data = [[P(c, 'cellb' if (header and i == 0) else 'cell') for c in r] for i, r in enumerate(rows)]
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    st = [('GRID', (0, 0), (-1, -1), 0.4, LINE), ('VALIGN', (0, 0), (-1, -1), 'TOP'),
          ('LEFTPADDING', (0, 0), (-1, -1), 4), ('RIGHTPADDING', (0, 0), (-1, -1), 4),
          ('TOPPADDING', (0, 0), (-1, -1), 2.5), ('BOTTOMPADDING', (0, 0), (-1, -1), 2.5)]
    if header: st.append(('BACKGROUND', (0, 0), (-1, 0), SOFT))
    t.setStyle(TableStyle(st)); return t

N = [0]
FIG = str(ROOT/'docs/figures')+'/'
def fig(name, width_mm, caption):
    from PIL import Image as PI
    w, h = PI.open(FIG + name).size; wd = width_mm * mm
    return [Spacer(1, 5), Image(FIG + name, width=wd, height=wd * h / w), Spacer(1, 2), P(caption, 'cap')]
def decision(title, decision_text, why=(), formulas=(), result=None, extra=None, figs=()):
    N[0] += 1
    head = Table([[P(f'<font color="#ffffff"><b>D{N[0]}</b></font>', 'body'), P(title, 'dh')]], colWidths=[13 * mm, W - 13 * mm])
    head.setStyle(TableStyle([('BACKGROUND', (0, 0), (0, 0), ACC), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'), ('ALIGN', (0, 0), (0, 0), 'CENTER'),
                              ('LEFTPADDING', (1, 0), (1, 0), 7), ('TOPPADDING', (0, 0), (-1, -1), 3), ('BOTTOMPADDING', (0, 0), (-1, -1), 1)]))
    dbox = Table([[P(f'<b>Decision</b>&nbsp;&nbsp;{decision_text}', 'dec')]], colWidths=[W])
    dbox.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#fff7e0')), ('LINEBEFORE', (0, 0), (0, -1), 3, colors.HexColor('#e0a100')),
                              ('LEFTPADDING', (0, 0), (-1, -1), 8), ('TOPPADDING', (0, 0), (-1, -1), 5), ('BOTTOMPADDING', (0, 0), (-1, -1), 5)]))
    items = PEND[:] + [head, Spacer(1, 4), dbox]; PEND.clear()
    if why:
        items.append(Spacer(1, 4)); items.append(P('<b>Why</b>', 'body'))
        for w in why: items.append(Paragraph(w, S['bul'], bulletText='•'))
    for f, terms in formulas:
        f = re.sub(r' {2,}', ' &nbsp;&nbsp;&nbsp;&nbsp; ', f)
        rows = [[P(f, 'f'), '']]
        if terms:
            rows.append([P('<font color="#5f6470">Symbol</font>', 'w'), P('<font color="#5f6470">Meaning [unit]</font>', 'w')])
            for a, b in terms: rows.append([P(f'<b>{a}</b>', 'w'), P(b, 'w')])
        t = Table(rows, colWidths=[30 * mm, W - 30 * mm - 6])
        st = [('SPAN', (0, 0), (1, 0)), ('BACKGROUND', (0, 0), (-1, 0), SOFT), ('LINEBEFORE', (0, 0), (0, 0), 2.5, ACC),
              ('LEFTPADDING', (0, 0), (-1, -1), 8), ('TOPPADDING', (0, 0), (-1, -1), 2), ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
              ('TOPPADDING', (0, 0), (-1, 0), 6), ('BOTTOMPADDING', (0, 0), (-1, 0), 6), ('VALIGN', (0, 0), (-1, -1), 'TOP')]
        if terms: st += [('LINEBELOW', (0, 1), (-1, -1), 0.3, LINE)]
        t.setStyle(TableStyle(st))
        items += [Spacer(1, 5), t]
    if extra is not None: items += [Spacer(1, 5), extra]
    if result: items += [Spacer(1, 4), P('Result: ' + result, 'res')]
    story.append(KeepTogether(items))
    for f in figs: story.append(KeepTogether(fig(*f)))
    story.append(Spacer(1, 12))

PEND=[]
def phase(t): PEND.append(P(t, 'phase'))

# ------------------------------------------------------------------ title
story += [P('QDD Actuator — Design Decisions and Reasons', 'title'),
          P('5010 stator · single-stage planetary gearbox · decisions in the order they were taken. Each decision uses only what was decided before it. '
            'Formulas are followed by the meaning and unit of every term. Source: QDD actuator design calculations (Steps 1–8) and the final CAD model. 16 December 2026.', 'sub')]

def tiles(vals):
    cells = [[P(v, 'tileb'), ] for v, _ in vals]
    row1 = [P(v, 'tileb') for v, _ in vals]; row2 = [P(t, 'tile') for _, t in vals]
    t = Table([row1, row2], colWidths=[W / len(vals)] * len(vals))
    t.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), SOFT), ('LINEAFTER', (0, 0), (-2, -1), 0.6, colors.white),
                           ('TOPPADDING', (0, 0), (-1, 0), 7), ('BOTTOMPADDING', (0, 1), (-1, 1), 7)]))
    return t
story += fig('r_iso.png', 120, 'Figure 1. Quarter-section of the final CAD assembly (5010 stator, 6:1 planetary, Ø64 housing).')
story += [Spacer(1, 8), tiles([('6.000:1', 'ratio, one stage'), ('2.22 N·m', 'peak output (30 A)'), ('0.74 N·m', 'continuous (10 A)'),
                               ('0.106°', 'output backlash'), ('≈ 513 g', 'mass (CAD)'), ('Ø64 × 55 mm', 'envelope')]),
          Spacer(1, 10), P('<b>How the decisions flow.</b> Read top to bottom: every decision uses only numbers fixed in the decisions before it.', 'body')]
story += fig('flow.png', 180, 'The 37 decisions grouped into seven phases.')
story.append(PageBreak())

# ------------------------------------------------------------------ phase 1
phase('Phase 1 — Reading the brief and fixing the motor')
decision('Interpret the brief as engineering requirements',
 'Build a quasi-direct-drive (QDD) actuator: one low-ratio reduction, back-drivable, with the 5010 stator integrated into our own housing, coaxial gearbox, compact envelope.',
 ['"Quasi-Direct Drive" means the joint must stay back-drivable so that motor current is a usable measure of joint torque and the leg survives impacts. That only works with a single, low reduction ratio.',
  '"5010 stator motor" means the stator is integrated frameless into a custom structure, not a finished motor bolted to a gearbox. This removes a coupling and shortens the stack.',
  '"Compact" means the gearbox should not make the unit wider than the motor itself.',
  'The deliverable is a .3mf CAD model, which stores shape only, so every tolerance and fit is written in the calculation document.'])

decision('Use the 5010 750 KV motor data as given',
 'Stator Ø50 × 10 mm, 12 slots / 14 poles, KV = 750 rpm/V, rotor bell Ø53 ± 0.3 mm, maximum current 40 A, original shaft Ø4 mm.',
 ['These values come from the motor drawing and label and are confirmed by seller listings, so they are fixed inputs, not choices.',
  'Cheap motors vary about ±10% in KV, so every torque figure is stated as scaling with the measured KV.'])

decision('Make the motor frameless with a custom Ø6 shaft',
 'Keep the stator, design our own steel rotor bell, shaft and housing; replace the Ø4 shaft with a Ø6 shaft.',
 ['A custom shaft can carry the gearbox input member directly, so no coupling is needed.',
  'Ø6 gives a stiffer rotor and room for larger standard rotor bearings.'])

decision('Derive the torque constant from KV',
 'Use K<sub>t</sub> = 0.0127 N·m/A.',
 ['For a brushless motor in SI units, the torque constant equals the back-EMF constant; KV is its inverse in rpm per volt.'],
 [('K<sub>t</sub> = 60 / (2π · K<sub>V</sub>) = 9.549 / 750 = <b>0.0127 N·m/A</b>',
   [('K<sub>t</sub>', 'torque constant: motor torque per amp of phase current [N·m/A]'),
    ('K<sub>V</sub>', 'speed constant: no-load speed per volt [rpm/V]'),
    ('60 / 2π', 'converts rpm to rad/s')])])

decision('Set the peak current to 30 A',
 'Design peak current I<sub>peak</sub> = 30 A, used only in short bursts.',
 ['30 A is 75% of the 40 A rating, leaving margin for driver and supply limits.'],
 [('T<sub>peak</sub> = K<sub>t</sub> · I<sub>peak</sub> = 0.0127 × 30 = <b>0.382 N·m</b>',
   [('T<sub>peak</sub>', 'peak motor torque [N·m]'), ('I<sub>peak</sub>', 'peak phase current [A]')])])

decision('Set the continuous current to 10 A (heat-limited)',
 'Design continuous current I<sub>cont</sub> = 10 A, giving 0.127 N·m at the motor.',
 ['Drone ratings assume propeller airflow; a closed actuator has none, so heat, not the 40 A rating, limits continuous current.',
  'With the first estimate of housing thermal resistance (2.5 K/W): 10 A gives about 19 K rise; 20 A gives about 75 K, too hot. 10 A is the conservative choice and is re-checked against the final housing in D34.'],
 [('P<sub>cu</sub> = 1.5 · I<super>2</super> · R<sub>ph</sub>          ΔT = P<sub>cu</sub> · R<sub>th</sub>',
   [('P<sub>cu</sub>', 'copper (I²R) loss in the three-phase winding [W]'), ('I', 'phase current [A]'),
    ('R<sub>ph</sub>', 'phase resistance ≈ R<sub>LL</sub>/2 ≈ 0.05 Ω (estimated from similar 5010 windings) [Ω]'),
    ('R<sub>th</sub>', 'thermal resistance from winding to air [K/W]'), ('ΔT', 'winding temperature rise above ambient [K]'),
    ('1.5', 'factor for sinusoidal currents in three phases')])],
 result='I<sub>cont</sub> = 10 A → P<sub>cu</sub> = 7.5 W; T<sub>cont</sub> = 0.0127 × 10 = 0.127 N·m.')

decision('Fix the design targets',
 'Output peak ≥ 2.0 N·m, continuous ≥ 0.7 N·m, efficiency ≥ 95%, output backlash ≤ 0.2°, envelope Ø ≤ 65 × length ≤ 55 mm, mass ≤ 550 g.',
 ['A QDD ratio band of 4–10:1 turns the 0.382 N·m motor peak into roughly 1.5–3.7 N·m; 2.0 N·m is set as the requirement for a small leg joint.',
  'Backlash ≤ 0.2° keeps the play at the tip of a 100 mm link at or below 0.35 mm.',
  'The bell is Ø53, so with a 1 mm running gap and walls the housing can stay within Ø65.',
  '550 g with 2.0 N·m keeps torque density near 4 N·m/kg.'],
 [('s<sub>tip</sub> = L · tan θ = 100 × tan 0.2° = <b>0.35 mm</b>',
   [('s<sub>tip</sub>', 'play at the end of the link [mm]'), ('L', 'link length [mm]'), ('θ', 'output backlash angle [°]')])])

# ------------------------------------------------------------------ phase 2
phase('Phase 2 — Choosing the reducer and its ratio')
decision('Use a single-stage planetary reducer',
 'Single-stage planetary gearbox.',
 ['Coaxial: the output stays on the motor axis.',
  'Load is shared by several planets, so gears are small for the torque.',
  'One mesh stage: efficiency about 97% and one source of backlash.',
  'Rejected: two-stage planetary (ratio above QDD range, about 92% efficiency, double backlash); cycloidal (poor back-drivability, hard to make); strain-wave/harmonic (not back-drivable); belt/capstan (offset pulleys, not compact or coaxial).'],
 extra=table([['Reducer', 'Typical ratio', 'Efficiency', 'Back-drivable', 'Verdict'],
              ['Single-stage planetary', '3–10:1', '95–98%', 'Yes', 'Chosen'],
              ['Two-stage planetary', '15–50:1', '≈ 92%', 'Reduced', 'Rejected'],
              ['Cycloidal', '10–100:1', '80–90%', 'Poor', 'Rejected'],
              ['Strain wave', '30–160:1', '60–80%', 'No', 'Rejected'],
              ['Belt / capstan', '1–10:1', '≈ 95%', 'Yes', 'Rejected (not coaxial)']],
             [W * 0.26, W * 0.16, W * 0.15, W * 0.17, W * 0.26]))

decision('Hold the ring, drive the sun, take output from the carrier',
 'Sun = input, ring = fixed, carrier = output.',
 ['This arrangement gives the highest reduction from a given set of gears.',
  'The output turns the same way as the motor and sits near the axis, so a compact bearing can carry it.',
  'Carrier held gives −Z<sub>r</sub>/Z<sub>s</sub> (less ratio, reversed output, large rotating ring); sun held gives only 1 + Z<sub>s</sub>/Z<sub>r</sub>.'],
 [('(ω<sub>s</sub> − ω<sub>c</sub>) / (ω<sub>r</sub> − ω<sub>c</sub>) = −Z<sub>r</sub> / Z<sub>s</sub>    with ω<sub>r</sub> = 0  →  <b>i = ω<sub>s</sub> / ω<sub>c</sub> = 1 + Z<sub>r</sub> / Z<sub>s</sub></b>',
   [('ω<sub>s</sub>, ω<sub>c</sub>, ω<sub>r</sub>', 'angular speeds of sun, carrier and ring [rad/s]'),
    ('Z<sub>s</sub>, Z<sub>r</sub>', 'number of teeth on sun and ring [–]'), ('i', 'gear ratio, input speed ÷ output speed [–]')])])

decision('Set the lower limit on the ratio from torque',
 'The ratio must be at least 5.4.',
 ['The output must reach the 2.0 N·m target (D7) from the 0.382 N·m motor peak (D5), assuming about 97% efficiency for one stage.'],
 [('i ≥ T<sub>out</sub> / (T<sub>peak</sub> · η) = 2.0 / (0.382 × 0.97) = <b>5.4</b>',
   [('T<sub>out</sub>', 'required peak output torque [N·m]'), ('η', 'gearbox efficiency [–]')])])

decision('Limit the ring size to fit inside the bell',
 'Ring pitch diameter d<sub>r</sub> ≤ 45 mm.',
 ['The ring must stay within the Ø53 motor bell so the gearbox is no wider than the motor (D1).',
  'A pitch Ø45 ring has a root of about Ø46 and, with a 2.5 mm steel rim, an outside of about Ø52.'])

decision('Use 20° pressure angle and keep the sun at 15 teeth or more',
 'Pressure angle α = 20°; minimum sun Z<sub>s</sub> = 15.',
 ['20° is the standard: cutters are available and it balances root strength against bearing load.',
  'Below about 15 teeth a sun needs more than +0.3 profile shift to avoid undercut, which makes its tips pointed and the gear weak.'],
 [('Z<sub>min</sub> = 2 (1 − x) / sin<super>2</super> α',
   [('Z<sub>min</sub>', 'smallest tooth count cut without undercut [–]'), ('x', 'profile shift coefficient [–]'), ('α', 'pressure angle [°]')])])

decision('Choose module 0.6 mm and ratio 6.000:1 together',
 'Module m = 0.6 mm, ratio i = 6.000, sun Z<sub>s</sub> = 15, ring Z<sub>r</sub> = 75.',
 ['For each standard module the ring can have at most d<sub>r</sub>/m teeth (D11), and with the sun at 15 teeth (D12) that sets the highest ratio.',
  'm = 0.8 cannot reach the 5.4 minimum. m = 0.5 and m = 0.6 both can; 0.6 is chosen because it gives larger, stronger teeth, lower reflected inertia and still meets the torque target.'],
 [('Z<sub>r,max</sub> = d<sub>r</sub> / m      i<sub>max</sub> = 1 + Z<sub>r,max</sub> / Z<sub>s</sub>',
   [('m', 'module: pitch diameter per tooth [mm]'), ('d<sub>r</sub>', 'ring pitch diameter [mm]')])],
 extra=table([['Module m', 'Ring teeth (45/m)', 'Max ratio', 'Meets i ≥ 5.4?', 'Choice'],
              ['0.5 mm', '90', '7.0', 'Yes', 'Weaker teeth'],
              ['0.6 mm', '75', '6.0', 'Yes', 'Chosen'],
              ['0.8 mm', '56', '4.7', 'No', 'Rejected']],
             [W * 0.18, W * 0.22, W * 0.16, W * 0.2, W * 0.24]),
 result='Output 0.382 × 6 × 0.97 = 2.22 N·m peak, 0.74 N·m continuous; reflected inertia 6² = 36 × rotor inertia.',
 figs=[('ratio.png', 150, 'Figure 2. Highest ratio each module can reach inside the Ø45 ring with a 15-tooth sun. Only m = 0.5 and 0.6 clear the 5.4 line.')])

decision('Stay with one stage',
 'No second stage.',
 ['The 6:1 stage already meets the torque target.',
  'A second stage would drop efficiency to about 92%, add a second backlash source and raise reflected inertia from 36 × to 400 × at 20:1, breaking the QDD intent.'],
 [('J<sub>out</sub> = i<super>2</super> · J<sub>rotor</sub>',
   [('J<sub>out</sub>', 'rotor inertia felt at the joint [kg·m²]'), ('J<sub>rotor</sub>', 'rotor inertia at the motor [kg·m²]')])])

# ------------------------------------------------------------------ phase 3
phase('Phase 3 — Gear geometry')
decision('Planet tooth count and centre distance',
 'Planet Z<sub>p</sub> = 30; centre distance a = 13.5 mm.',
 ['Coaxial condition: across a diameter the ring pitch circle equals the sun plus two planets, so sun and ring share an axis.',
  'The centre distance is the radius of the planet pins.'],
 [('Z<sub>p</sub> = (Z<sub>r</sub> − Z<sub>s</sub>) / 2 = (75 − 15) / 2 = <b>30</b>',
   [('Z<sub>p</sub>', 'planet tooth count; must be a whole number [–]')]),
  ('a = m (Z<sub>s</sub> + Z<sub>p</sub>) / 2 = 0.6 × 45 / 2 = <b>13.5 mm</b>  (check: m (Z<sub>r</sub> − Z<sub>p</sub>) / 2 = 13.5)',
   [('a', 'centre distance between sun and planet axes [mm]')])])

decision('Three planets',
 'n = 3 planets, equally spaced at 120°.',
 ['Assembly condition: each planet must meet the sun and ring teeth in phase; 90/3 = 30 is whole, 90/4 = 22.5 is not, so four equal planets are impossible.',
  'Neighbour condition: adjacent planets (tip Ø19.2 before any shift) must not touch; n = 3 leaves 4.2 mm, n = 4 overlaps.',
  'Three contact points centre a floating sun, so each planet carries about a third of the load; with four, one planet can carry more than half.'],
 [('(Z<sub>s</sub> + Z<sub>r</sub>) / n = whole number          2a · sin(π/n) &gt; d<sub>a,p</sub>',
   [('n', 'number of planets [–]'), ('d<sub>a,p</sub>', 'planet tip diameter [mm]'), ('2a · sin(π/n)', 'distance between neighbouring planet centres [mm]')])],
 result='n = 3: 90/3 = 30 ✓; 23.38 mm > 19.2 mm ✓.')

decision('Profile shift +0.30 / −0.30 / −0.30 (zero-sum)',
 'Sun x<sub>s</sub> = +0.30, planet x<sub>p</sub> = −0.30, ring x<sub>r</sub> = −0.30.',
 ['Unshifted, Z<sub>min</sub> = 17.1, so a 15-tooth sun would be undercut. With x = +0.30, Z<sub>min</sub> = 12.0 and the sun is safe; its root also gets thicker.',
  'Giving the planets the opposite shift keeps the shift sum zero, so the centre distance stays exactly 13.5 mm on both meshes.',
  'Checks: sun tip thickness 0.30 mm = 0.5 m (≥ 0.25 m required); planet Z<sub>min</sub> at x = −0.30 is 22.2 &lt; 30.',
  'Planet tip shrinks to Ø18.84, so the neighbour gap becomes 23.38 − 18.84 = 4.54 mm.'],
 [('x<sub>s</sub> + x<sub>p</sub> = 0     x<sub>r</sub> − x<sub>p</sub> = 0     s<sub>a</sub> = d<sub>a</sub> (s/d + inv α − inv α<sub>a</sub>)',
   [('x', 'profile shift coefficient (shift = x · m) [–]'), ('s<sub>a</sub>', 'tooth thickness at the tip [mm]'),
    ('s', 'tooth thickness at the pitch circle = m(π/2 + 2x tan α) [mm]'), ('d, d<sub>a</sub>', 'pitch and tip diameters [mm]'),
    ('inv α', 'involute function tan α − α'), ('α<sub>a</sub>', 'pressure angle at the tip = arccos(d<sub>b</sub>/d<sub>a</sub>)')])])

decision('Gear dimensions',
 'Use the diameters below in CAD and the gear generator.',
 ['They follow directly from m, Z and x; checking the generator output against them catches shift-convention errors.'],
 [('External: d = mZ,  d<sub>a</sub> = m(Z + 2 + 2x),  d<sub>f</sub> = m(Z − 2.5 + 2x),  d<sub>b</sub> = d cos α     Ring: d<sub>a</sub> = m(Z − 2 + 2x),  d<sub>f</sub> = m(Z + 2.5 + 2x)',
   [('d', 'pitch diameter'), ('d<sub>a</sub>', 'tip diameter'), ('d<sub>f</sub>', 'root diameter'), ('d<sub>b</sub>', 'base diameter (start of the involute) [all mm]')])],
 extra=table([['mm', 'Sun 15T', 'Planet 30T', 'Ring 75T (internal)'],
              ['Shift x', '+0.30', '−0.30', '−0.30'], ['Pitch Ø', '9.00', '18.00', '45.00'],
              ['Tip Ø', '10.56', '18.84', '43.44 (inner)'], ['Root Ø', '7.86', '16.14', '46.14 (outer)'],
              ['Base Ø', '8.46', '16.91', '42.29']], [W * 0.22, W * 0.24, W * 0.24, W * 0.3]),
 figs=[('gears.png', 150, 'Figure 3. Gear stage from the CAD model, seen from the output side with the carrier removed.')])

decision('Confirm smooth running with the contact ratio',
 'Accept the geometry: contact ratios 1.52 (sun–planet) and 2.14 (planet–ring).',
 ['Both are above the usual 1.2 minimum, so load passes smoothly from one tooth to the next.'],
 [('ε = [√(r<sub>a1</sub><super>2</super> − r<sub>b1</sub><super>2</super>) ± √(r<sub>a2</sub><super>2</super> − r<sub>b2</sub><super>2</super>) ± a sin α] / (π m cos α)',
   [('ε', 'contact ratio: average number of tooth pairs in mesh [–]'), ('r<sub>a</sub>, r<sub>b</sub>', 'tip and base radii of each gear [mm]'),
    ('±', '+ and + for external pairs; − on the ring term and + on a sin α for the internal pair'), ('π m cos α', 'base pitch [mm]')])])

decision('Face width 8 mm',
 'b = 8 mm.',
 ['b/m = 13.3, inside the usual 8–16 range: wider faces gain little because small misalignment stops the full width carrying load.'],
 [('b / m = 8 / 0.6 = <b>13.3</b>', [('b', 'face width [mm]')])])

decision('Backlash allowance 0.025 mm per mesh',
 'Thin each gear tooth by 0.0125 mm at the pitch circle; keep the centre distance nominal.',
 ['Zero backlash jams with tolerances and heat; 0.025 mm per mesh is small enough to meet the 0.2° target (checked in D35).',
  'The CAD solids confirm it: sun–planet and planet–ring gaps are 0.012 mm with no overlap.'])

decision('Gear materials and finishing',
 'Sun and planets 20MnCr5, case-hardened and ground; ring 42CrMo4, nitrided.',
 ['Tooth contact needs a hard surface over a tough core.',
  'Nitriding hardens with almost no distortion, which suits a thin ring.',
  'Grinding keeps tooth errors small, which matters for the dynamic and load-distribution factors in D23.'])

# ------------------------------------------------------------------ phase 4
phase('Phase 4 — Strength')
decision('Accept the gears after bending and contact checks at 30 A',
 'Keep m = 0.6 mm and b = 8 mm: bending SF 4.3 (sun), 3.8 (planet), 5.4 (ring); contact SF 1.8 (sun–planet), 4.0 (planet–ring).',
 ['The sun is checked first: smallest teeth and 3 meshes.',
  'The planet has reversed bending (sun loads one flank, ring the other), so its allowable is taken as 70%.',
  'Correction factors: overload K<sub>o</sub> = 1.5 (landing impacts), dynamic K<sub>v</sub> = 1.4 (peak torque at low speed, ground gears), load distribution K<sub>m</sub> = 1.3 (8 mm face, small misalignment); product 2.73.',
  'Surface contact on the sun–planet mesh is the limiting check; at the 10 A continuous current its SF rises to 3.1.'],
 [('F<sub>t</sub> = 2 T<sub>peak</sub> / d<sub>s</sub> = 2 × 0.382 / 0.009 = 84.9 N      F<sub>mesh</sub> = F<sub>t</sub> / n × K<sub>γ</sub> = 84.9 / 3 × 1.25 = <b>35.4 N</b>',
   [('F<sub>t</sub>', 'total tangential force at the sun pitch circle [N]'), ('d<sub>s</sub>', 'sun pitch diameter [m]'),
    ('F<sub>mesh</sub>', 'tangential force on one mesh [N]'), ('K<sub>γ</sub>', 'load-sharing factor for unequal planet load [–]')]),
  ('σ<sub>b</sub> = F<sub>mesh</sub> / (b · m · Y) × K<sub>o</sub>K<sub>v</sub>K<sub>m</sub> = 35.4 / (8 × 0.6 × 0.29) × 2.73 = <b>69.4 MPa</b>    SF = σ<sub>allow</sub> / σ<sub>b</sub> = 300 / 69.4 = <b>4.3</b>',
   [('σ<sub>b</sub>', 'root bending stress (Lewis) [MPa]'), ('Y', 'Lewis form factor: 0.290 (15T), 0.359 (30T), 0.435 (75T) [–]'),
    ('K<sub>o</sub>, K<sub>v</sub>, K<sub>m</sub>', 'overload, dynamic and load-distribution factors [–]'), ('σ<sub>allow</sub>', 'allowable bending stress: 300 MPa (sun), 210 MPa (planet), 250 MPa (ring)'), ('SF', 'safety factor [–]')]),
  ('σ<sub>c</sub> = C<sub>p</sub> √( F<sub>mesh</sub> K<sub>o</sub>K<sub>v</sub>K<sub>m</sub> / (d<sub>1</sub> b I) )     I = (cos φ sin φ / 2) · m<sub>G</sub> / (m<sub>G</sub> ± 1)     sun–planet: <b>676 MPa</b>, SF = 1200 / 676 = <b>1.8</b>',
   [('σ<sub>c</sub>', 'surface contact (Hertz) stress [MPa]'), ('C<sub>p</sub>', 'elastic coefficient, 191 √MPa for steel on steel'),
    ('d<sub>1</sub>', 'pitch diameter of the smaller gear [mm]'), ('I', 'geometry factor [–]'), ('φ', 'pressure angle (20°)'),
    ('m<sub>G</sub>', 'tooth ratio of the pair: 2.0 (sun–planet), 2.5 (planet–ring); + external, − internal'), ('1200 MPa', 'allowable contact stress, carburised steel')])])

# ------------------------------------------------------------------ phase 5
phase('Phase 5 — Bearings and load paths')
decision('Choose the bearings',
 'Rotor: 2 × 686ZZ (6×13×5). Each planet: 2 × MR105ZZ (5×10×4) on a Ø5 pin. Output: 1 × 61806 (30×42×7) with a Ø42 wave spring.',
 ['686ZZ fits the Ø6 shaft (D3) inside the stator hub; spaced 13.5 mm apart to hold the magnet air gap.',
  'Two MR105 side by side fill the 8 mm face (D20) and leave a 3.07 mm planet rim (≈ 5 m) inside the Ø16.14 root.',
  '61806 is thin-section: large bore, small radial height, so the housing stays within Ø65.',
  'The wave spring preloads the output bearing to remove its internal play.',
  'All are low-friction, sealed or shielded catalogue parts, which keeps the joint back-drivable.'],
 extra=table([['Bearing', 'Dynamic C / static C<sub>0</sub>', 'Load case', 'Check'],
              ['686ZZ', '1.08 / 0.44 kN', 'Gear forces on the floating sun cancel', 'Stiffness role'],
              ['MR105ZZ', '0.43 / 0.17 kN', '35.4 N each (peak)', 's<sub>0</sub> = 3.2'],
              ['61806', '4.1–4.5 / 2.9–3.4 kN', '200 N at 30 mm (assumed leg load)', 's<sub>0</sub> = 3.6']],
             [W * 0.16, W * 0.26, W * 0.36, W * 0.22]),
 figs=[('section_labels.png', 172, 'Figure 4. Half-section of the CAD assembly through the axis, showing where every bearing and part sits.')])

decision('Check the planet bearings',
 'Accept MR105ZZ.',
 ['Sun and ring push each planet the same way, so the pin carries twice the mesh force; the radial components cancel.'],
 [('F<sub>pin</sub> = 2 F<sub>mesh</sub> = 70.7 N (35.4 N per bearing)     s<sub>0</sub> = C<sub>0</sub> / P<sub>0</sub> = 168 / (35.4 × 1.5) = <b>3.2</b>     L<sub>10</sub> = (C/P)<super>3</super> = (430 / 11.8)<super>3</super> ≈ 48 000 million rev',
   [('F<sub>pin</sub>', 'load on one planet pin [N]'), ('s<sub>0</sub>', 'static safety factor [–]'), ('C<sub>0</sub>', 'basic static load rating [N]'),
    ('P<sub>0</sub>', 'static load including the 1.5 shock factor [N]'), ('L<sub>10</sub>', 'rating life that 90% of bearings reach [million revolutions]'),
    ('C', 'basic dynamic load rating [N]'), ('P', 'equivalent load at the 10 A continuous current [N]')])])

decision('Check the output bearing under the assumed leg load',
 'Accept 61806 for strength; name a thin crossed-roller bearing as the upgrade if leg moments are larger.',
 ['The brief gives no external load, so 200 N radial acting 30 mm in front of the bearing is assumed (a 6 N·m tilting moment).',
  'Strength passes; the weak point is tilt within the bearing clearance, which the wave spring reduces.'],
 [('M = F<sub>r</sub> · e = 200 × 0.030 = 6 N·m      F<sub>eq</sub> ≈ F<sub>r</sub> + 2M / d<sub>m</sub> = 200 + 2 × 6 / 0.036 = 533 N      s<sub>0</sub> = 2900 / (533 × 1.5) = <b>3.6</b>',
   [('M', 'tilting moment on the bearing [N·m]'), ('F<sub>r</sub>', 'radial leg load [N]'), ('e', 'distance from load to bearing [m]'),
    ('d<sub>m</sub>', 'bearing pitch diameter = (30 + 42)/2 = 36 mm'), ('F<sub>eq</sub>', 'approximate equivalent radial load [N]')])])

decision('Route every load path',
 'Torque: motor → sun → 3 planets → pins → carrier → flange. Reaction: planets → ring → 3 dowels + press fit → mid housing → robot frame. Leg load: flange → carrier hub → 61806 → front housing → screws → mid housing → frame.',
 ['Leg loads never pass through the gear teeth, so they cannot misalign the mesh.',
  'The held ring must pass 5 × the motor torque into the housing.'],
 [('T<sub>ring</sub> = T<sub>c</sub> − T<sub>s</sub> = (6 − 1) × 0.382 = <b>1.91 N·m</b>      F<sub>dowel</sub> = T<sub>ring</sub> / (r · 3) = 1.91 / (0.026 × 3) = 24.5 N      τ = F / A = 3.5 MPa',
   [('T<sub>ring</sub>', 'reaction torque on the ring [N·m]'), ('T<sub>c</sub>, T<sub>s</sub>', 'carrier and sun torques [N·m]'),
    ('r', 'dowel pitch radius 26 mm'), ('τ', 'shear stress in one Ø3 dowel [MPa]'), ('A', 'dowel cross-section area [mm²]')])],
 figs=[('load_paths.png', 172, 'Figure 5. The three load paths drawn on the CAD half-section. Torque and ring reaction are shown in the lower half, leg load in the upper half.')])

# ------------------------------------------------------------------ phase 6
phase('Phase 6 — Parts, fits and assembly')
decision('Make the input shaft and sun one piece, located axially',
 'One 20MnCr5 part: a plain Ø6 shaft with two k5 journals 13.5 mm apart and the 15-tooth sun cut on its front end. The bell has its own Ø10 hub, pressed onto the rear end. A step in the bore behind each bearing, plus a Ø6 × Ø7.6 × 1.5 mm spacer between the front bearing and the sun.',
 ['The sun root (Ø7.86) is too small for a bore and key, so the gear is cut on the shaft.',
  'Only one end of the shaft can be larger than Ø6, or it could not pass through the bearings. So the shaft goes in from the front, sun last, and the bell hub is pressed on from the rear afterwards.',
  'Forward: the bell hub pushes the rear bearing’s inner race, and its outer race stops on a bore step. Backward: the sun pushes the spacer onto the front bearing, whose outer race stops on the opposite step. The shaft cannot move either way.',
  'The sun overhangs 4.5 mm in front of the front bearing and floats slightly, so the planets share load evenly.'])

decision('Use a cantilevered carrier',
 'Pins Ø5 × 14 mm pressed 5.5 mm into one 7075-T6 plate on a 13.500 ± 0.01 mm radius; a shoulder that touches only the 61806 inner race; three Ø6 lightening holes.',
 ['A two-plate carrier needs posts between the planets, where the gap is 4.54 mm (D17), leaving posts under 3.5 mm thick.',
  'Pin load is only 70.7 N and the face is 8 mm, so a cantilever is stiff enough (D36).',
  'The shoulder is kept inside the inner race so the rotating carrier never rubs the fixed outer race.',
  'Pin position equals centre distance, so its tolerance sets backlash.'])

decision('Design the housings',
 'Mid housing (6061-T6): stator hub, Ø13 bearing bores with steps, Ø52 ring seat. Front housing (6061-T6): Ø42 bearing bore, lip, wave-spring pocket and a Ø52 register that also clamps the ring. Rear cover (6061-T6): 4.5 mm wall, 1 mm radial gap to the bell. Bell: 1018 steel, Ø53, five vent windows, 14 arc magnets.',
 ['One mid-housing part keeps stator, rotor bearings and ring coaxial; aluminium is light and conducts heat.',
  'The register keeps the ring and output bearing on one axis when bolted.',
  'The bell must be magnetic because it returns the magnet flux.',
  'Every custom part is a lathe profile plus drilled holes: cheap to make.'])

decision('Choose fasteners and dowel positions',
 'Front: 6 × M3×20 socket head screws on r = 28.5 mm into 8 mm deep tapped holes. Rear cover: 6 × M2.5×25 on r = 29.75 mm through the 4.5 mm wall. Flange to carrier: 3 × M2.5×6. Ring dowels at 15°, 135°, 255°.',
 ['An M3 clearance hole does not fit in the rear cover wall between the bell gap and the Ø64 outside, so the cover uses M2.5; it carries no load.',
  'Thread engagement: M3 7.5 mm (2.5 d), M2.5 4 mm (1.6 d), enough for aluminium.',
  'Dowels are moved off the screw angles so the holes do not meet.',
  'Worst front bolt load from the 6 N·m moment is about 70 N, far below an M3 proof load of about 2.9 kN.'])

decision('Specify the fits',
 'The bearing ring that turns relative to the load gets the interference fit; the other ring slides.',
 ['A ring that turns under a fixed load creeps and wears its seat unless it is pressed.',
  'The .3mf files carry no tolerances, so these are specified in the document.'],
 extra=table([['Joint', 'Fit', 'Reason'],
              ['686 outer in hub / inner on shaft', 'Ø13 H7 / Ø6 k5', 'Inner ring turns under a still load'],
              ['MR105 outer in planet / inner on pin', 'Ø10 N7 / Ø5 h6', 'Planet turns, pin load still'],
              ['61806 outer in housing / inner on carrier', 'Ø42 M7 / Ø30 j6', 'Leg load turns with the output'],
              ['Ring in mid housing', 'Ø52 H7/p6 + 3 dowels', 'Holds the 1.91 N·m reaction'],
              ['Planet pins in carrier', 'Ø5 P7 on r 13.500 ± 0.01', 'Sets centre distance'],
              ['Stator on hub', 'Ø26 H7/g6 + compound', 'Bonded; laminations not distorted'],
              ['Bell hub on shaft', 'Ø6 H7/p6 × 5 mm + compound', 'Carries the 0.38 N·m motor torque, no key'],
              ['Mid to front housing', 'Register H7/h6', 'Keeps parts coaxial']],
             [W * 0.36, W * 0.27, W * 0.37]))

decision('Fix the assembly order',
 '(1) Rear 686 into the hub from the rear, front 686 from the front; (2) bond stator; (3) spacer onto the shaft, shaft in from the front through both bearings; (4) press the bell hub onto the rear end; (5) rear cover with 6 × M2.5; (6) press ring, drive dowels; (7) pins into carrier, MR105 into planets, planets onto pins; (8) carrier into ring, turn until all planets mesh; (9) wave spring and 61806 into front housing, bolt on with 6 × M3, flange onto carrier with 3 × M2.5.',
 ['Every part goes in along the axis; nothing is trapped.',
  'The assembly condition (D16) guarantees the three planets drop into mesh.',
  'The gearbox opens from the front without disturbing the motor.'],
 figs=[('r_explode.png', 175, 'Figure 6. Exploded CAD view in assembly order: rear cover → rotor → stator/mid housing → ring → planets → carrier → front housing → flange.')])

# ------------------------------------------------------------------ phase 7
phase('Phase 7 — Performance checks on the final design')
decision('Verify the thermal limit on the final housing',
 'Keep 10 A continuous; no cooling fins.',
 ['Fins would push the outside past Ø64, so the plain housing is used.',
  'Outside area about 0.017 m²; still air with radiation h ≈ 10–15 W/m²K.',
  'Result: 7.5 W gives a 29–44 K rise, so the winding stays at about 69–84 °C at 40 °C ambient, under the 100 °C design limit.'],
 [('R<sub>th</sub> = 1 / (h · A) = 3.9 to 5.9 K/W      ΔT = P<sub>cu</sub> · R<sub>th</sub> = 7.5 × (3.9 to 5.9) = <b>29–44 K</b>',
   [('h', 'convection plus radiation coefficient [W/m²K]'), ('A', 'outside surface area of the housing [m²]')])],
 figs=[('thermal.png', 145, 'Figure 7. Winding temperature against continuous current at 40 °C ambient, for the best and worst thermal-resistance estimate.')])

decision('Verify output backlash',
 'Accept: 0.106° at the output, below the 0.2° target.',
 ['With sun and ring held, the carrier can rock by the play in both meshes.'],
 [('θ ≈ (j<sub>sp</sub> + j<sub>pr</sub>) / (2a) = (0.025 + 0.025) / 27 = 1.85 mrad = <b>0.106°</b>     tip play = 100 mm × 1.85 mrad = 0.19 mm',
   [('θ', 'output backlash angle [rad]'), ('j<sub>sp</sub>, j<sub>pr</sub>', 'circular backlash of sun–planet and planet–ring meshes [mm]'), ('a', 'centre distance [mm]')])])

decision('Verify stiffness',
 'Accept: gear-train deflection is negligible; the output bearing tilt is the main compliance.',
 ['Pin bending and tooth deflection together add about 0.003° at the output, about 30 × smaller than the backlash.'],
 [('δ = F L<super>3</super> / (3 E I) = 70.7 × 4.5<super>3</super> / (3 × 210 000 × π·5<super>4</super>/64) = <b>0.33 µm</b>     tooth: 35.4 / (20 × 8) = 0.22 µm',
   [('δ', 'pin tip deflection [mm]'), ('F', 'pin load [N]'), ('L', 'distance from carrier face to planet centre, 4.5 mm'),
    ('E', 'Young’s modulus of steel, 210 000 MPa'), ('I', 'second moment of area of the pin = πd⁴/64 [mm⁴]'), ('20 N/mm/µm', 'typical spur mesh stiffness per mm of face')])])

decision('Verify mass',
 'Accept: about 513 g from the CAD solids, under the 550 g limit.',
 ['Housings are the largest share; pocketing them is the next saving if needed.'],
 [('ρ<sub>torque</sub> = T<sub>out,peak</sub> / m<sub>total</sub> = 2.22 / 0.513 = <b>4.3 N·m/kg</b>',
   [('ρ<sub>torque</sub>', 'peak torque density [N·m/kg]'), ('m<sub>total</sub>', 'actuator mass [kg]')])],
 extra=table([['Part', 'g', 'Part', 'g'],
              ['Mid housing', '81.1', 'Stator + 12 coils', '75.0'], ['Front housing', '75.4', '14 magnets', '8.5'],
              ['Rear cover', '64.5', '61806 + 2 × 686 + 6 × MR105', '34.7'], ['Ring gear', '38.5', 'Screws (15)', '18.3'],
              ['Carrier', '32.1', 'Pins, dowels, wave spring, spacer', '8.2'], ['3 planets', '30.3', '', ''],
              ['Rotor bell', '26.3', '', ''], ['Sun + shaft', '10.1', '', ''], ['Output flange', '9.5', '<b>Total</b>', '<b>≈ 513</b>']],
             [W * 0.3, W * 0.15, W * 0.4, W * 0.15]))

# ------------------------------------------------------------------ summary
story.append(KeepTogether([P('Final specification','phase'), table([['Item', 'Value'],
 ['Motor', '5010 stator, 12N14P, 750 KV, K<sub>t</sub> 0.0127 N·m/A, frameless'],
 ['Gearbox', 'Single-stage planetary: sun in, ring held, carrier out, 6.000:1'],
 ['Gears', 'm 0.6, 20°, 15 / 30 (×3) / 75, shifts +0.30 / −0.30 / −0.30, a = 13.500 mm, b = 8 mm'],
 ['Torque', '2.22 N·m peak (30 A), 0.74 N·m continuous (10 A)'],
 ['Strength', 'Bending SF 4.3 / 3.8 / 5.4; contact SF 1.8 / 4.0'],
 ['Backlash · stiffness', '≈ 0.11° · gear-train deflection ≈ 0.003°'],
 ['Bearings', '2 × 686ZZ, 6 × MR105ZZ, 1 × 61806 + wave spring'],
 ['Envelope · mass', 'Ø64 × ≈ 55 mm · ≈ 513 g · 4.3 N·m/kg'],
 ['Thermal', 'Winding ≈ 69–84 °C at 10 A continuous, 40 °C ambient']],
 [W * 0.25, W * 0.75])]))

def footer(c, d):
    c.saveState(); c.setFont('DV', 7.5); c.setFillColor(MUTE)
    c.drawString(15 * mm, 9 * mm, 'QDD actuator — design decisions and reasons')
    c.drawRightString(A4[0] - 15 * mm, 9 * mm, f'page {d.page}'); c.restoreState()

doc = SimpleDocTemplate(str(ROOT/'docs/QDD_Design_Decisions.pdf'), pagesize=A4, leftMargin=15 * mm, rightMargin=15 * mm,
                        topMargin=14 * mm, bottomMargin=15 * mm, title='QDD Actuator — Design Decisions and Reasons')
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print('ok', N[0], 'decisions')
