#!/usr/bin/env python3
"""v4.3 Post-Registration PDF generator. Reads the registered outputs written by run_v43_prereg.py
(v43_prereg_results.json, v43_registered_closure.json), the pre-freeze pilot, the published v4.2 results
and the exploratory Geant4 files in exploratory_geant4/. Changes nothing in the registered package."""
import os, io, json, hashlib, csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
                                HRFlowable, KeepTogether, Image as RLImage)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily

_DIR = os.path.dirname(os.path.abspath(__file__))
DOI = os.environ.get('V43POST_DOI', '10.5281/zenodo.PENDING')
FORUM = os.environ.get('G4_FORUM_URL', '')
PRE = '10.5281/zenodo.25652702'
V42_POST = '10.5281/zenodo.25637333'
V42_PRE = '10.5281/zenodo.25590694'
V41B_POST = '10.5281/zenodo.25548836'
BUG = '10.5281/zenodo.25737413'
DATE = '2027-01-01'
AUTHOR = 'Won Shik Paik'
G4D = os.path.join(_DIR, 'exploratory_geant4')


def J(f):
    return json.load(open(os.path.join(_DIR, f)))


def md5(f):
    return hashlib.md5(open(os.path.join(_DIR, f), 'rb').read()).hexdigest()


R = J('v43_prereg_results.json'); RCL = J('v43_registered_closure.json'); PIL = J('v43_pilot_results.json')
V42 = J('v42_prereg_results.json')
A = R['analysis']; C = A['cells']; BT = A['bootstrap']; KG = R['config']['k_grid']
PREDS = {p['id']: p for p in R['predictions']}; VERDICT = R['overall_verdict']
G2 = R['gates']['g2']['values']
G44 = J('exploratory_geant4/G4-4/g4_4_comparison.json')['lists']
G44B = J('exploratory_geant4/G4-4b/g4_4b_analysis.json')
G4CR = J('exploratory_geant4/G4-4c/g4_4c_prerun_reference.json')['values']
G44C = J('exploratory_geant4/G4-4c/g4_4c_interim_comparison.json')['rows']


def rcsv(f):
    return list(csv.DictReader(open(os.path.join(G4D, 'G4-4d_G4-4e', f))))


REC = {r['variant']: r for r in rcsv('recheck_output.csv')}
G4DS = rcsv('G4-4d_versions_and_TestEm5_summary.csv')
F6 = rcsv('Bernard2018_Fig6_nuclear_digitised.csv')

# ── styles (as v4.1b) ──
for name, path in [('DejaVu', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'),
                   ('DejaVu-Bold', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'),
                   ('DejaVu-Italic', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf'),
                   ('DejaVu-BoldItalic', '/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf')]:
    pdfmetrics.registerFont(TTFont(name, path))
registerFontFamily('DejaVu', normal='DejaVu', bold='DejaVu-Bold', italic='DejaVu-Italic', boldItalic='DejaVu-BoldItalic')
FONT, FONTB, FONTI = 'DejaVu', 'DejaVu-Bold', 'DejaVu-Italic'
BLUE = HexColor('#2c5f8a'); GREY = HexColor('#888888'); LTGREY = HexColor('#dddddd')
WHITE = HexColor('#ffffff'); LTYELLOW = HexColor('#fff8e1'); LTGREEN = HexColor('#e8f5e9')
sTitle = ParagraphStyle('T', fontName=FONTB, fontSize=16, leading=20, textColor=BLUE, alignment=TA_CENTER, spaceAfter=4*mm)
sSub = ParagraphStyle('S', fontName=FONT, fontSize=10, leading=13, textColor=GREY, alignment=TA_CENTER, spaceAfter=6*mm)
sSubMain = ParagraphStyle('SM', parent=sSub, fontSize=11, textColor=BLUE)
sH1 = ParagraphStyle('H1', fontName=FONTB, fontSize=13, leading=16, textColor=BLUE, spaceBefore=5*mm, spaceAfter=2.5*mm, keepWithNext=1)
sH2 = ParagraphStyle('H2', fontName=FONTB, fontSize=11, leading=14, textColor=BLUE, spaceBefore=4*mm, spaceAfter=2*mm, keepWithNext=1)
sBody = ParagraphStyle('B', fontName=FONT, fontSize=9, leading=12, alignment=TA_JUSTIFY, spaceAfter=2*mm)
sBullet = ParagraphStyle('Bu', parent=sBody, leftIndent=6*mm, firstLineIndent=-3*mm, spaceAfter=1.5*mm)
sCap = ParagraphStyle('C', fontName=FONTI, fontSize=8, leading=10, textColor=GREY, spaceAfter=3*mm, alignment=TA_JUSTIFY)
sFoot = ParagraphStyle('F', fontName=FONTI, fontSize=7.5, leading=10, textColor=GREY, alignment=TA_CENTER, spaceBefore=3*mm)
sBox = ParagraphStyle('Bx', parent=sBody, backColor=LTYELLOW, borderPadding=4, spaceBefore=2*mm, spaceAfter=4*mm)
sGreen = ParagraphStyle('G', parent=sBody, backColor=LTGREEN, borderPadding=4, spaceBefore=2*mm, spaceAfter=4*mm)
sTH = ParagraphStyle('TH', fontName=FONTB, fontSize=8, leading=10, textColor=WHITE)
sTD = ParagraphStyle('TD', fontName=FONT, fontSize=8, leading=10, alignment=TA_CENTER)
sTDL = ParagraphStyle('TDL', fontName=FONT, fontSize=8, leading=10, alignment=TA_LEFT)
sTDB = ParagraphStyle('TDB', fontName=FONTB, fontSize=8, leading=10, alignment=TA_CENTER)
Rc, Rn = "R<sub>cat</sub>", "R<sub>null</sub>"
ULs, ULj = "UL<sub>single</sub>", "UL<sub>joint</sub>"
sz = "σ<sub>z</sub>"
C1c, C2c, C3c = '#257de0', '#f47230', '#00b894'


def P(t, s=sBody):
    return Paragraph(t, s)


def H(c):
    return [P(x, sTH) for x in c]


def table(h, rows, w):
    t = Table([h] + rows, colWidths=w, repeatRows=1)
    t.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), BLUE), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                           ('GRID', (0, 0), (-1, -1), 0.4, LTGREY),
                           ('ROWBACKGROUNDS', (0, 1), (-1, -1), [WHITE, HexColor('#f7f9fc')]),
                           ('TOPPADDING', (0, 0), (-1, -1), 2), ('BOTTOMPADDING', (0, 0), (-1, -1), 2)]))
    return t


def ck(k, x):
    return f'{k:g},{x}'


def png(fig):
    bb = io.BytesIO(); fig.savefig(bb, format='png'); plt.close(fig); bb.seek(0)
    return bb


INK, INK2, GRID, NULLC, SHADE = '#191919', '#666666', '#e6e6e6', '#8c8c8c', '#f2f2f2'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 7, 'text.color': INK, 'axes.labelcolor': INK2,
                     'xtick.color': INK2, 'ytick.color': INK2, 'axes.edgecolor': '#bbbbbb', 'axes.linewidth': 0.6})


def _clean(a, ygrid=True):
    for sp in ('top', 'right'):
        a.spines[sp].set_visible(False)
    a.tick_params(labelsize=6.5, length=2.5, width=0.6)
    if ygrid:
        a.yaxis.grid(True, color=GRID, lw=0.6); a.set_axisbelow(True)




Rp = "R′<sub>null</sub>"


def fig1():
    fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.6), dpi=220, gridspec_kw=dict(width_ratios=[1.6, 1]))
    a = ax[0]; k = np.array(KG)
    r100 = np.array([C[ck(q, 100)]['R_cat'] for q in KG]); r0 = np.array([C[ck(q, 0)]['R_cat'] for q in KG])
    f100 = np.array([C[ck(q, 100)]['R_cat_floor'] for q in KG]); m100 = np.array([C[ck(q, 100)]['R_cat_M2'] for q in KG])
    hf, = a.plot(k, f100, color=NULLC, lw=1.0, ls=':', marker='s', ms=2.8, zorder=2)
    hm, = a.plot(k, m100, color=C1c, lw=0.9, ls=(0, (4, 2)), alpha=0.7, zorder=2)
    h0, = a.plot(k, r0, color=C2c, lw=1.4, marker='o', ms=3.8, mec='white', mew=0.8, zorder=3)
    h1, = a.plot(k, r100, color=C1c, lw=1.6, marker='o', ms=4.2, mec='white', mew=0.8, zorder=4)
    for (q, x), col in (((0.25, 100), C1c), ((0.5, 100), C1c), ((1.0, 100), C1c), ((1.0, 0), C2c)):
        bt = BT[ck(q, x)]
        a.vlines(q * (1.05 if x == 0 else 1.0), bt['R_lo95'], bt['R_hi95'], color=col, lw=1.1, alpha=0.85, zorder=3)
    a.axhline(1, color=INK2, lw=0.6)
    a.legend([h1, h0, hm, hf], ['R_cat, x = 100 (model background)', 'R_cat, x = 0 (model background)',
                                'M2 variant, x = 100', 'floor-based (v4.2 method), x = 100'],
             fontsize=6.0, frameon=False, loc='lower right', handlelength=2.2)
    a.set_xscale('log'); a.minorticks_off(); a.set_xticks(KG); a.set_xticklabels([f'{q:g}' for q in KG])
    a.set_xlim(0.22, 1.75); a.set_ylim(0.68, 1.04)
    a.set_xlabel('resolution scale k (≈ σ_z in mm)', fontsize=6.8); a.set_ylabel('R_cat = UL_joint / UL_single', fontsize=6.8)
    a.set_title('(a) registered category ratio (lower is better)', fontsize=7, loc='left', color=INK)
    _clean(a)
    b = ax[1]
    cells = [ck(q, x) for q in KG for x in (0, 100)]
    b.axhspan(0.95, 1.05, color=SHADE, zorder=0)
    for i, cc in enumerate(cells):
        b.plot(i, G2[cc], 'o', color=C1c if cc.endswith(',100') else C2c, ms=4, mec='white', mew=0.7)
    b.axhline(1, color=INK2, lw=0.6)
    b.set_xticks(range(len(cells))); b.set_xticklabels([c_.replace(',', '\n') for c_ in cells], fontsize=5.4)
    b.set_ylim(0.93, 1.07); b.set_ylabel("R′_null", fontsize=6.8)
    b.set_title("(b) gate G2: information-free reference", fontsize=7, loc='left', color=INK)
    b.text(0.02, 0.04, 'shaded: |R′_null − 1| < 0.05', transform=b.transAxes, fontsize=5.6, color=INK2)
    _clean(b)
    fig.tight_layout(w_pad=1.8)
    return png(fig)


def fig2():
    fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.5), dpi=220)
    a = ax[0]
    for pl, col, lab in (('FTFP_BERT', C2c, 'Geant4 11.5, FTFP_BERT (LPM)'), ('FTFP_BERT_EMZ', C1c, 'Geant4 11.5, FTFP_BERT_EMZ (5D)')):
        L = sorted([r for r in G44[pl].values() if r['angle_deg'] == 0], key=lambda r: r['E_GeV'])
        a.plot([r['E_GeV'] for r in L], [r['mass_exit_MeV_pct'][2] for r in L], 'o-', color=col, ms=3.5, lw=1.3, label=lab)
    L = sorted([r for r in G44['FTFP_BERT'].values() if r['angle_deg'] == 0], key=lambda r: r['E_GeV'])
    a.plot([r['E_GeV'] for r in L], [r['toy_ms_only_mass_MeV_pct'][2] for r in L], '--', color=NULLC, lw=1.1, label='toy, multiple scattering only')
    a.set_xscale('log'); a.set_xlabel('photon energy (GeV)', fontsize=6.8); a.set_ylabel('median pair mass after 0.9 mm Si (MeV)', fontsize=6.8)
    a.set_ylim(0, 12); a.legend(fontsize=5.8, frameon=False, loc='upper left')
    a.set_title('(a) G4-4: pair mass, no detector response', fontsize=7, loc='left', color=INK); _clean(a)
    b = ax[1]
    ar = sorted([(float(r['Eprime_MeV']) + 1.022, float(r['q68_MeV_c'])) for r in F6 if r['target'] == 'Ar'])
    ar = [t for t in ar if 50 < t[0] < 3e5]
    b.plot([t[0] for t in ar], [t[1] for t in ar], '-', color=NULLC, lw=2, label='Bernard (2018), Fig. 6, Ar')
    for part, ver, col, mk in (('B1', '10.7.4', C2c, 'o'), ('A0', '11.5.0', C1c, 's')):
        d = sorted([(float(r['E_MeV']), float(r['q68_MeV_c'])) for r in G4DS if r['part'] == part and r['version'] == ver])
        b.plot([t[0] for t in d], [t[1] for t in d], mk + '-', color=col, ms=3.5, lw=1.3,
               label=f'Geant4 {ver.replace("10.7.4", "10.7.p04")}, 5D direct sampling')
    b.set_xscale('log'); b.set_yscale('log'); b.set_xlabel('photon energy (MeV)', fontsize=6.8); b.set_ylabel('q68 (MeV/c)', fontsize=6.8)
    b.set_ylim(0.2, 15); b.legend(fontsize=5.8, frameon=False, loc='upper left')
    b.set_title('(b) G4-4c/4d: recoil momentum, 5D model, Ar', fontsize=7, loc='left', color=INK); _clean(b)
    fig.tight_layout(w_pad=1.8)
    return png(fig)


OUT = os.path.join(_DIR, 'ALP-ttbar_Toy-MC_v4.3_Post-Registration_Pre-Specified-Background-Model-for-Near-Far-Material-'
                   f'Categories-in-Joint-Dielectron-Mass-Fit-in-Simplified-LHCb-VELO-Geometry-Results_{DATE}.pdf')
doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=20*mm, rightMargin=20*mm, topMargin=18*mm, bottomMargin=18*mm,
                        title='ALP-ttbar Toy MC v4.3 Post-Registration', author=AUTHOR)
c = lambda q, x: C[ck(q, x)]
b25, b05, b11, b10 = BT['0.25,100'], BT['0.5,100'], BT['1,100'], BT['1,0']
g2max = max(abs(v - 1) for v in G2.values()); g2cell = max(G2, key=lambda k_: abs(G2[k_] - 1))
pil_g2 = max(abs(v - 1) for v in PIL['gates']['g2']['values'].values())
v42c = V42['analysis']['cells']
gp = lambda q, x: c(q, x)['shape_gof_p']
S = []
S.append(P("ALP → e<super>+</super>e<super>−</super> Toy MC v4.3 — Post-Registration", sTitle))
S.append(P("A Pre-Specified Background Model for Near/Far Material Categories in a Joint Dielectron Mass Fit in a "
           "Simplified LHCb VELO Geometry — Results", sSubMain))
S.append(P(f"{AUTHOR} (Independent Researcher, Auckland, New Zealand)&nbsp;&nbsp;|&nbsp;&nbsp;DOI: {DOI}"
           f"&nbsp;&nbsp;|&nbsp;&nbsp;{DATE}<br/>Pre-registration: DOI {PRE}", sSub))
S.append(HRFlowable(width="100%", thickness=0.5, color=GREY)); S.append(Spacer(1, 4*mm))

S.append(P("1. Abstract", sH1))
S.append(P(
    f"v4.1b and v4.2 found that splitting candidates into near and far material categories lowers the expected upper "
    f"limit after the material-tag cut, but with nearly empty background templates the result depended on a per-bin "
    f"floor. The v4.3 pre-registration (DOI {PRE}) replaced the floor by a background model fixed in advance: a Jeffreys "
    f"cut efficiency per category times the seed-averaged uncut mass template. On 100 new seeds (1100–1199; calibration "
    f"1200–1249) all gates passed. Without a floor the gain survives and depends on the resolution: with the pile-up "
    f"overlay (x = 100) {Rc} = {c(0.25, 100)['R_cat']:.3f}, {c(0.5, 100)['R_cat']:.3f}, {c(1, 100)['R_cat']:.3f} and "
    f"{c(1.5, 100)['R_cat']:.3f} at k = 0.25, 0.5, 1 and 1.5. The bootstrap 95% upper bounds are "
    f"{b25['R_hi95']:.3f}, {b05['R_hi95']:.3f} and {b11['R_hi95']:.3f} at k = 0.25, 0.5 and 1, so the gain is resolved "
    f"even at the toy resolution; at k = 1.5 it is gone. Without overlay the k = 1 gain is not resolved "
    f"(upper bound {b10['R_hi95']:.3f})."))
S.append(P(
    f"<b>Verdict: {VERDICT}</b> — all eight predictions confirmed (C1–C4 core, S1–S3 secondary, D1 diagnostic). "
    f"<b>Main reading:</b> the near/far gain of v4.1b and v4.2 is not a floor artefact where simulated background survives the cut; "
    f"the floor did, however, create a spurious 7% gain at k = 1.5 ({Rc} floor-based {c(1.5, 100)['R_cat_floor']:.3f} "
    f"against {c(1.5, 100)['R_cat']:.3f} with the model). <b>Caveats:</b> the cut sculpts the near mass shape at fine "
    f"resolution, outside the registered S3 test; G2 passed with a margin of {0.05 - g2max:.3f}. An exploratory Geant4 "
    f"track (not registered) checked the toy's zero-mass conversion pairs and found a problem in Geant4's 5D conversion "
    f"model, reported separately (DOI {BUG}).", sGreen))

S.append(P("Notation", sH2))
nt = [["k", "resolution scale of v4.2: σ<sub>z</sub> → k σ<sub>z</sub> (k = 1 is the toy, median σ<sub>z</sub> ≈ 1 mm)"],
      ["x", "pile-up overlay strength of the toy (0 or 100)"],
      ["ε<sub>c</sub>", "Jeffreys cut efficiency (n<sub>cut,c</sub> + ½)/(n<sub>all,c</sub> + 1) of category c = near, far"],
      ["model background", "ε<sub>c</sub> × seed-averaged uncut mass template of category c; no floor"],
      [Rc, "UL<sub>joint</sub>/UL<sub>single</sub> with the model background (lower is better)"],
      [Rp, "the same ratio with the model background split between near and far in proportion to the signal: the "
            "information-free reference (1 by construction, up to toy noise)"],
      ["floor-based", "v4.2 method: cut templates with a per-bin floor of 0.05"],
      ["M2", "variant with the shape taken from the smoothed cut counts (7 pseudo-counts)"],
      ["q<sub>68</sub>", "Geant4 track only: 68% containment of the recoil momentum |k − p<sub>+</sub> − p<sub>−</sub>|"]]
S.append(table(H(["Symbol", "Meaning"]), [[P(a_, sTDB), P(b_, sTDL)] for a_, b_ in nt], [28*mm, 142*mm]))

S.append(P("2. Registration and Execution", sH1))
env = R['environment']; g0 = R['gates']['g0']
rows = [["Pre-registration", f"DOI {PRE}, published 2026-12-27; PDF md5 d60d0430b6b113241999364641c95836; archive md5 "
                             "4ecfebd2bd867e6dfc68ea85aed40a1d"],
        ["Registered runner", f"run_v43_prereg.py md5 {md5('run_v43_prereg.py')}, run from a fresh unzip of the published archive"],
        ["Run", f"started 2026-12-27 11:47:59 UTC after publication, finished 13:28 UTC; runtime {R['runtime_s']:.0f} s on "
                "2 cores; a restart of the hosting session during the run did not stop the process"],
        ["Environment", f"Python {env['python']}, NumPy {env['numpy']}, SciPy {env['scipy']}"],
        ["Seeds", "evaluation 1100–1199, calibration 1200–1249 (both new); excluded 50–1049 and the pilot 1300–1313"],
        ["Outputs (md5)", f"results.json {md5('v43_prereg_results.json')}; templates.csv {md5('v43_prereg_templates.csv')}; "
                          f"scorecard {md5('v43_prereg_prediction_scorecard.csv')}; registered_closure.json "
                          f"{md5('v43_registered_closure.json')}; registered_run.log {md5('registered_run.log')}"],
        ["Deviations", "none in code, seeds, tolerances or predictions"]]
S.append(table(H(["Item", "Value"]), [[P(a_, sTDL), P(b_, sTDL)] for a_, b_ in rows], [32*mm, 138*mm]))
S.append(P(
    f"<b>Gates.</b> G0 PASS: {g0['n_values']} v4.2 template values reproduced with {g0['n_mismatches']} mismatches. "
    f"G1 PASS (structure, every uncut bin filled). Prediction and verdict rules were fixed in advance [N1]. G2 PASS: the largest deviation |{Rp} − 1| is {g2max:.4f} at "
    f"(k, x) = ({g2cell.replace(',', ', ')}), below the tolerance 0.05 but larger than in the pilot ({pil_g2:.3f})."))
thr = A['thresholds']
S.append(P("Calibrated thresholds t (x = 0 / x = 100): " + "; ".join(f"k = {q:g}: {thr[ck(q, 0)]:g} / {thr[ck(q, 100)]:g}"
                                                                   for q in KG) + ".", sBody))

S.append(P("3. Results", sH1))
rows = []
for q in KG:
    a_, b_ = c(q, 0), c(q, 100)
    pv = lambda v: '–' if v is None else (f'{v:.2g}' if v < 0.01 else f'{v:.2f}')
    rows.append([f'{q:g}', f"{a_['B_model_total']:.2f} / {b_['B_model_total']:.2f}", f"{a_['R_cat']:.4f}",
                 f"{b_['R_cat']:.4f}", f"{b_['R_cat_floor']:.4f}", f"{b_['R_cat_M2']:.4f}", f"{G2[ck(q, 100)]:.4f}",
                 f"{pv(a_['shape_gof_p'][0])} / {pv(a_['shape_gof_p'][1])}", f"{pv(b_['shape_gof_p'][0])} / {pv(b_['shape_gof_p'][1])}"])
S.append(table(H(["k", "B model (0 / 100)", f"{Rc} x = 0", f"{Rc} x = 100", "floor-based x = 100", "M2 x = 100",
                  f"{Rp} x = 100", "G-test p x = 0 (near / far)", "G-test p x = 100 (near / far)"]),
               [[P(t_, sTD) for t_ in r_] for r_ in rows], [12*mm, 19*mm, 16*mm, 17*mm, 19*mm, 16*mm, 17*mm, 27*mm, 27*mm]))
S.append(P("Table 1. Registered cells (seeds 1100–1199). B model: total model background after the cut. G-test: cut "
           "shape against the uncut shape per category; – means fewer than 20 counts (not evaluated).", sCap))
S.append(RLImage(fig1(), width=165*mm, height=165*mm * 2.6 / 7.2))
S.append(P(f"Figure 1. (a) Registered {Rc} against k at x = 0 and 100 with paired-bootstrap 95% ranges (registered cells "
           f"only), the M2 variant (dashed) and the floor-based ratio of v4.2 (dotted). (b) {Rp} in all eight cells; the "
           "shaded band is the G2 tolerance.", sCap))
bt_rows = [[f"{q:g}, {x}", f"{c(q, x)['R_cat']:.4f}", f"{BT[ck(q, x)]['R_median']:.4f}",
            f"[{BT[ck(q, x)]['R_lo95']:.4f}, {BT[ck(q, x)]['R_hi95']:.4f}]", f"{BT[ck(q, x)]['n_failed']} / {BT[ck(q, x)]['n']}"]
           for q, x in ((0.25, 100), (0.5, 100), (1.0, 100), (1.0, 0))]
S.append(table(H(["k, x", f"{Rc} point", "median", "95% range", "failed / draws"]),
               [[P(t_, sTD) for t_ in r_] for r_ in bt_rows], [24*mm, 28*mm, 28*mm, 50*mm, 30*mm]))
S.append(P("Table 2. Paired bootstrap, 200 replicates (seed 43201), with ε<sub>c</sub>, the shape and the ratio recomputed "
           "in each replicate; reported only for the four registered cells.", sCap))

S.append(P("3.1 Prediction scorecard", sH2))
def fmt(v):
    v = v if isinstance(v, list) else [v]
    return ', '.join((f"{t:.2g}" if abs(t) < 0.01 else f"{t:.3f}") if len(v) > 3 else f"{t:.4f}" for t in v)
sc = [[p['id'], p['tier'], P(p['criterion'].replace('<', '&lt;').replace('>', '&gt;'), sTDL),
       P(fmt(p['value']), sTDL), p['status']] for p in R['predictions']]
S.append(table(H(["ID", "Tier", "Criterion", "Value", "Status"]),
               [[P(r_[0], sTDB), P(r_[1], sTDL), r_[2], r_[3], P(r_[4], sTDB)] for r_ in sc],
               [10*mm, 22*mm, 66*mm, 46*mm, 26*mm]))
S.append(P(f"Table 3. Values are rounded for display; the decision used values rounded to 10 decimals. S3 lists the "
           f"near and far p-values at (1, 0) and (1, 100); D1 the released/cut ratio in every cell. Overall verdict: {VERDICT}.", sCap))

S.append(P("4. Interpretation", sH1))
S.append(P("The paragraphs below are descriptive analysis of the registered outputs, not registered predictions.", sBox))
for t in [
    f"<b>The gain is not a floor artefact.</b> With a background model that has no floor, the joint near/far fit still "
    f"lowers the expected limit by {100 * (1 - c(0.25, 100)['R_cat']):.0f}% at k = 0.25 and "
    f"{100 * (1 - c(1, 100)['R_cat']):.0f}% at k = 1 (x = 100). Where simulated background survives the cut, model and floor "
    f"agree closely: {c(1, 100)['R_cat']:.4f} against {c(1, 100)['R_cat_floor']:.4f} at k = 1, x = 100 (S2).",
    f"<b>Where the floor misled.</b> At k = 1.5 almost no background survives the cut. The model then gives "
    f"{c(1.5, 0)['R_cat']:.3f} and {c(1.5, 100)['R_cat']:.3f} (no information, C3), while the floor-based method gives "
    f"{c(1.5, 0)['R_cat_floor']:.3f} and {c(1.5, 100)['R_cat_floor']:.3f}: a spurious gain of about 7%. This is the "
    f"artefact that v4.2 identified with its R<sub>null</sub> reference; v4.3 removes it.",
    f"<b>Resolution sets the gain (C2).</b> At x = 100 the ratio rises monotonically, {c(0.25, 100)['R_cat']:.3f} → "
    f"{c(1, 100)['R_cat']:.3f} → {c(1.5, 100)['R_cat']:.3f}. At x = 0 the k = 0.5 value ({c(0.5, 0)['R_cat']:.3f}) lies "
    f"slightly below the k = 0.25 value ({c(0.25, 0)['R_cat']:.3f}); this cell is not part of the registered ordering.",
    f"<b>The toy resolution (C4, S1).</b> At k = 1 the gain is resolved with the overlay (upper bound "
    f"{b11['R_hi95']:.3f}) and not without it ({b10['R_hi95']:.3f}). In v4.2 the same cell had a floor-based ratio of "
    f"{v42c['1,100']['R_cat']:.3f} on seeds 900–999; here the floor-based ratio is {c(1, 100)['R_cat_floor']:.3f} on "
    f"seeds 1100–1199. Seed-to-seed spread of the sparse background remains large compared with the gain.",
    f"<b>Shape sculpting at fine resolution.</b> S3 tests the background-model assumption (the cut does not change the "
    f"mass shape) only at k = 1, where no significant shape difference was detected (smallest p = {min(gp(1, 0) + gp(1, 100)):.3f}). At k = 0.25 and 0.5 the "
    f"near-category G-test gives p between {min(gp(0.25, 0)[0], gp(0.25, 100)[0], gp(0.5, 0)[0], gp(0.5, 100)[0]):.0e} "
    f"and {max(gp(0.25, 0)[0], gp(0.25, 100)[0], gp(0.5, 0)[0], gp(0.5, 100)[0]):.0e}: there the cut does change the "
    f"near shape. The M2 variant, which takes the shape from the cut counts, gives {c(0.25, 100)['R_cat_M2']:.3f} and "
    f"{c(0.5, 100)['R_cat_M2']:.3f} (against {c(0.25, 100)['R_cat']:.3f} and {c(0.5, 100)['R_cat']:.3f}), so the "
    f"conclusion does not depend on this assumption, but the fine-resolution numbers carry a model uncertainty of a few per cent.",
    f"<b>G2 margin.</b> The information-free reference stayed within 0.05 of 1 in every cell, but reached "
    f"{G2[g2cell]:.4f} at ({g2cell.replace(',', ', ')}), about 1.4 times the largest pilot deviation. Gains of a few per "
    f"cent should therefore not be read from single cells.",
    f"<b>D1.</b> Releasing the full-tag cut makes the joint limit {min(PREDS['D1']['value']):.2f}–"
    f"{max(PREDS['D1']['value']):.2f} times worse: the categories complement the tag and do not replace it.",
]:
    S.append(P(t, sBody))

ems = lambda pl, E: [r for r in G44[pl].values() if r['E_GeV'] == E and r['angle_deg'] == 0][0]['mass_exit_MeV_pct'][2]
S.append(P("5. Exploratory Geant4 Track (not registered)", sH1))
S.append(P("This section is separate from the registered study and plays no part in any gate, prediction or verdict. The "
           "Geant4 [G1] jobs were run in an independent computing environment; the toy reference (G4-4) and the pre-run "
           "reference (G4-4c) were written before the jobs were run. Code, logs and checksums are archived in exploratory_geant4/.", sBox))
for t in [
    f"<b>G4-4 — opening angle and mass of conversion pairs.</b> The toy treats conversion pairs as collinear (zero "
    f"opening angle). Photons of 5–200 GeV on 0.9 mm Si at normal incidence and at η = 2 (Geant4 11.5) gave conversion "
    f"probabilities and energy sharing in line with the toy, and multiple scattering about two thirds of the toy's (the toy is conservative). The pair mass after the slab, which the "
    f"toy obtains only from smearing, depended on the physics list: with FTFP_BERT (BetheHeitlerLPM) the median was "
    f"{ems('FTFP_BERT', 100):.1f} MeV at 100 GeV, close to the toy's multiple-scattering value; with FTFP_BERT_EMZ "
    f"(G4BetheHeitler5DModel) it grew with energy, to {ems('FTFP_BERT_EMZ', 100):.1f} MeV at 100 GeV and "
    f"{ems('FTFP_BERT_EMZ', 200):.1f} MeV at 200 GeV (Figure 2a).",
    f"<b>G4-4b — the cause is the conversion model.</b> Replacing only the conversion model of FTFP_BERT by the 5D model "
    f"reproduced the EMZ result; the official EMZ list and the list assembled in G4-4 gave byte-identical output. The "
    f"recoil momentum q<sub>68</sub> of nuclear conversions at 100 GeV on 0.9 mm Si was {G4CR['C_100GeV']['q68_MeV']:.2f} MeV/c "
    f"with the 5D model, against {G4CR['A_100GeV']['q68_MeV']:.2f} MeV/c with LPM.",
    "<b>G4-4c — comparison with the model reference.</b> Direct sampling of the 5D model in Geant4 11.5 reproduced Fig. 6 of "
    "the model paper [B1] for He, Ar and Rn up to 100 MeV to within 1%, but q<sub>68</sub> rose above it from 1 GeV "
    "(Ar: 0.65 against 0.39 MeV/c at 1 GeV; 7.2 against 0.36 MeV/c at 100 GeV; Figure 2b). Units, precision, target and "
    "the recording method were checked and excluded as causes.",
    f"<b>G4-4d and G4-4e — version comparison.</b> Geant4 10.7.p04, 11.0.3 and 11.1.3 and the 11.2.1 model source agree "
    f"with the reference; 11.2.2 and 11.5.0 do not. A one-line lower limit on a sampled variable in "
    f"G4BetheHeitler5DModel::SampleSecondaries, introduced between 11.2.1 and 11.2.2 as part of floating-point-exception "
    f"protection, switches the behaviour on and off (Ar, 100 GeV: q<sub>68</sub> = {float(REC['11.2.1']['q68']):.3f} and "
    f"{float(REC['11.5.0']['q68']):.3f} MeV/c). The official TestEm5 example shows the same increase. This is documented "
    f"in a separate minimal reproduction report (DOI {BUG})" + (f" and reported on the Geant4 Forum ({FORUM})" if FORUM else
    " and reported to the Geant4 developers") + "; it has not been confirmed by the Geant4 Collaboration.",
    f"<b>Consequence for this series.</b> With the model versions that agree with the reference, the median pair mass at "
    f"100 GeV on Ar is {float(REC['11.2.1']['m50']):.2f} MeV (5D, 11.2.1 source) and about {ems('FTFP_BERT', 100):.0f} MeV "
    f"after 0.9 mm Si with LPM, well below the 10–60 MeV fit window and close to the toy's multiple-scattering value. "
    f"The toy's collinear-pair assumption is therefore a provisionally acceptable approximation for the tested "
    f"configurations, and the registered v4.3 numbers are not changed by the exploratory track. A median alone does not "
    f"validate the tail of the pair-mass distribution inside the 10–60 MeV window; this is left to v4.4. The large pair masses first seen in G4-4 came from the Geant4 issue, not from physics the toy omits.",
]:
    S.append(P(t, sBody))
S.append(RLImage(fig2(), width=165*mm, height=165*mm * 2.5 / 7.2))
S.append(P("Figure 2. (a) Median e<super>+</super>e<super>−</super> mass after 0.9 mm Si at normal incidence for two Geant4 "
           "11.5 physics lists, with the toy's multiple-scattering-only value. (b) q<sub>68</sub> of nuclear conversion on Ar "
           "from direct sampling of the 5D model (200,000 calls per point) against the digitised reference [B1].", sCap))

S.append(P("6. Possible Implications", sH1))
for t in [
    "• <b>The near/far idea survives a floor-free test.</b> In this toy, candidates that pass a material tag still carry "
    "usable position information when σ<sub>z</sub> is about 1 mm or finer, and the gain is resolved at the toy resolution "
    "with pile-up overlay.",
    "• <b>A background model should be fixed in advance.</b> The floor-based method gave a spurious gain where no "
    "background survives; a pre-specified model removed it. Category studies with sparse backgrounds should report both.",
    "• <b>The shape assumption fails at fine resolution.</b> A real analysis would need a control sample large enough "
    "to measure the cut shape directly, or an M2-like variant as standard.",
    "• <b>Independent simulation checks pay off.</b> A small Geant4 cross-check of a toy assumption found an apparent issue "
    "in a widely used simulation toolkit; the toy assumption itself held.",
    "• <b>Scope.</b> These are statements about a toy model motivated by [E1], not sensitivity predictions for LHCb. Section 5.1 of the "
    "v4.2 post-registration (field-free VELO, sub-mrad pairs, σ<sub>z</sub> of tens of mm) still applies.",
]:
    S.append(P(t, sBullet))

S.append(P("7. Interpretive Limits", sH1))
for t in [
    "• One-dimensional line-of-flight geometry at η = 2; material conversions as the only background; the UL is the "
    "pilot's indicator with fixed templates.",
    "• The background model assumes the cut does not change the mass shape; Section 4 shows this fails at k ≤ 0.5.",
    "• The bootstrap reflects the finite seed sample only; G2 shows that toy noise of up to 4% in the ratio is possible.",
    "• The Geant4 checks used single slabs without detector response, magnetic field or reconstruction; their "
    "conclusions about Geant4 are limited to the configurations listed in the separate report.",
]:
    S.append(P(t, sBullet))

S.append(P("8. Future Directions", sH1))
S.append(P("Plan only: criteria and validation of later studies are fixed in their own pre-registrations.", sBox))
for t in [
    "• <b>v4.4 — Geant4 input to the toy.</b> Replace the toy's conversion-pair kinematics by Geant4-generated pairs "
    "(energy sharing, opening angle, multiple scattering) in a VELO-like layer stack, with the input files fixed by MD5 "
    "before the registered run. The pair-mass input must come from a conversion model that agrees with its reference: "
    "BetheHeitlerLPM, or the 5D model from a version without the issue (11.1.3, or 11.2.1 source); the difference "
    "between the two is a systematic. The pair-mass tail inside the 10–60 MeV fit window is checked explicitly, not only the median. Registered question: does the near/far gain survive the Geant4 input?",
    "• <b>Shape control.</b> Use M2, or a cut shape from a larger conversion sample, as the primary background model at "
    "fine resolution.",
    "• <b>Hit-pattern categories.</b> Define near/far by the first module with hits of each track (G4-5), so that "
    "categories may exist at VELO-like conditions.",
    "• <b>Geant4 follow-up.</b> Track the developers' answer on the 5D-model issue and repeat G4-4 with a fixed version "
    "when available.",
    "• <b>FCC-ee</b> remains an open question requiring a dedicated simulation; π<super>0</super> Dalitz pairs and a "
    "two-dimensional geometry remain later candidates.",
]:
    S.append(P(t, sBullet))

S.append(P("9. Files", sH1))
S.append(P(
    "Registered outputs: v43_prereg_results.json, v43_prereg_templates.csv, v43_prereg_prediction_scorecard.csv, "
    "v43_registered_closure.json, registered_run.log, start_utc.txt, end_utc.txt. This report: generate_v43_postreg.py and "
    "this PDF. Pre-registration package, byte-identical to its archive (README renamed README_prereg.md). "
    "exploratory_geant4/: G4-4 (toy reference written before the job, unchanged Geant4 package, comparison scripts and "
    "output), G4-4b (unchanged package, analysis), G4-4c (request, pre-run reference, interim package, comparison; "
    "two wording changes in the archived request file, SHA256 list regenerated), and summary tables of G4-4d/4e. The full "
    "G4-4d/4e data are in the separate report (DOI " + BUG + "). A rerun of the registered study should be made in a "
    "separate unzipped copy because the runner overwrites the registered outputs.",
    ParagraphStyle('BL', parent=sBody, alignment=TA_LEFT)))

S.append(P("10. DOI Chain", sH1))
chain = [("<b>v4.3 post-reg</b>", DOI, "Pre-specified background model — results (this document, SUPPORTED)"),
         ("v4.3 prereg", PRE, "Pre-specified background model for near/far categories"),
         ("Geant4 report", BUG, "G4BetheHeitler5DModel low-recoil suppression — minimal reproduction report"),
         ("v4.2 post-reg", V42_POST, "Vertex-resolution scan — results (PARTIAL)"),
         ("v4.2 prereg", V42_PRE, "Vertex-resolution scan of the near/far categories"),
         ("v4.1b post-reg", V41B_POST, "Near/far material categories — results (SUPPORTED, floor caveat)")]
S.append(table(H(["Version", "DOI", "Description"]), [[P(a_, sTDB if a_.startswith('<b>') else sTD), P(b_, sTD), P(c_, sTDL)]
                                                       for a_, b_, c_ in chain], [28*mm, 50*mm, 92*mm]))
REFS = ["[E1] J. Alimena et al., arXiv:2610.38932 [hep-ph] (2026).",
        "[B1] D. Bernard, A 5D, polarised, Bethe-Heitler event generator for γ → e<super>+</super>e<super>−</super> "
        "conversion, Nucl. Instrum. Meth. A 899 (2018) 85, arXiv:1802.08253.",
        "[G1] S. Agostinelli et al., Geant4 — a simulation toolkit, Nucl. Instrum. Meth. A 506 (2003) 250; J. Allison et al., "
        "IEEE Trans. Nucl. Sci. 53 (2006) 270; J. Allison et al., Nucl. Instrum. Meth. A 835 (2016) 186.",
        "[N1] B. A. Nosek et al., The preregistration revolution, Proc. Natl. Acad. Sci. USA 115 (2018) 2600.",
        f"[I1] {AUTHOR}, v4.3 pre-registration, DOI: {PRE}. [I2] {AUTHOR}, v4.2 post-registration, DOI: {V42_POST}. "
        f"[I3] {AUTHOR}, G4BetheHeitler5DModel minimal reproduction report, DOI: {BUG}."]
S.append(KeepTogether([P("11. References", sH1), P(REFS[0])]))
for r_ in REFS[1:-1]:
    S.append(P(r_))
S.append(KeepTogether([P(REFS[-1]), Spacer(1, 3*mm), HRFlowable(width="100%", thickness=0.5, color=GREY),
                       P(f"Frozen simulation modules unchanged since v3.0 (MD5-verified). This product includes software "
                         f"developed by Members of the Geant4 Collaboration (http://cern.ch/geant4). Post-registration DOI "
                         f"{DOI}; pre-registration DOI {PRE}.", sFoot)]))
doc.build(S)
print(OUT)
