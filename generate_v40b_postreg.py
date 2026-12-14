#!/usr/bin/env python3
"""v4.0b Post-Registration PDF generator. Reads the registered outputs
(v40b_prereg_results.json, written by run_v40b_prereg.py on seeds 350-449) and the
pre-registration analytic expectation. No simulation is run here."""
import os, io, json, hashlib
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
DOI = '10.5281/zenodo.25177633'
PRE = '10.5281/zenodo.25147235'
V40_POST = '10.5281/zenodo.25116853'
V40_PRE = '10.5281/zenodo.25037192'
DATE = '2026-12-14'
AUTHOR = 'Won Shik Paik'

R = json.load(open(os.path.join(_DIR, 'v40b_prereg_results.json')))
AN = json.load(open(os.path.join(_DIR, 'analytic_expectations_v40b.json')))
PS, AG = R['per_seed'], R['aggregate']
CFG = R['config']['configurations']
PRED = {p['id']: p for p in R['predictions']}
VERDICT = R['overall_verdict']
MD5 = {f: hashlib.md5(open(os.path.join(_DIR, f), 'rb').read()).hexdigest()
       for f in ('v40b_prereg_results.json', 'v40b_prereg_per_seed.csv', 'v40b_prereg_prediction_scorecard.csv',
                 'run_v40b_prereg.py')}


def col(c, k, arm='M', x=0):
    return np.array([np.nan if r[k] is None else float(r[k]) for o in PS[c] for r in o['rows']
                     if r['arm'] == arm and r['x'] == x])


def rho(c, e='0.970', arm='M', x=0):
    return col(c, f'ul2sho_{e}', arm, x) / col(c, 'ul_full', arm, x)


def A(c, k, x=0):
    return AG[f'cfg={c},arm=M,x={x}'][k]


SEM = lambda v: float(np.std(v, ddof=1) / np.sqrt(len(v)))
dA = col('A0.1', 'ffitho_0.970') - col('A1', 'ffitho_0.970')
dB = {s: col('B' + s, 'ffitho_0.970') - col('A' + s, 'ffitho_0.970') for s in ('0.5', '0.25', '0.1')}
BOVER = {c: float((col(c, 'B_full') > 2.25).mean()) for c in CFG}
TMED = {c: float(np.median(col(c, 't_full'))) for c in CFG}

# ── styles (as v4.0) ──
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
sH1 = ParagraphStyle('H1', fontName=FONTB, fontSize=13, leading=16, textColor=BLUE, spaceBefore=7*mm, spaceAfter=3*mm, keepWithNext=1)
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
lp, ffit, epss = "λ<sub>pos</sub>", "f<sub>fit</sub>", "ε*"
ULf, UL2, ell = "UL<sub>full</sub>", "UL<sub>2s</sub>", "ℓ"
t1ho, rhoho, ffho, e1ho = "t<sub>1</sub><super>ho</super>", "ρ<super>ho</super>", "f<sub>fit</sub><super>ho</super>", "ε<sub>1</sub><super>ho</super>"
X0 = "X/X<sub>0</sub>"
nb, nf = "N<sub>conv</sub>", "N<sub>fit</sub>"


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


def pc(v, d=2):
    return f"{(v - 1) * 100:+.{d}f}%"


CA = ['A1', 'A0.5', 'A0.25', 'A0.1']
CB = ['B0.5', 'B0.25', 'B0.1']
SS = [1.0, 0.5, 0.25, 0.1]


def fig():
    fig, ax = plt.subplots(1, 3, figsize=(7.4, 2.6), dpi=200)
    a = ax[0]
    nb = [A(c, 'n_conv_base') for c in CA]; nf = [A(c, 'n_fitho_0.970') for c in CA]
    a.plot(SS, nb, 'o-', color='#1f4e79', ms=3.5, lw=1.3, label=r'$N_{conv}$ (arm A)')
    a.plot(SS, nf, 's--', color='#c0504d', ms=3.2, lw=1.2, label=r'$N_{fit}$ (arm A, 3% ho)')
    a.set_xscale('log'); a.set_yscale('log'); a.set_xticks(SS); a.set_xticklabels(['1', '0.5', '0.25', '0.1'])
    a.set_xlabel('material scale s', fontsize=7); a.set_ylabel('candidates per seed', fontsize=7)
    a.set_title('(a) counts', fontsize=7.5, loc='left'); a.legend(fontsize=5.5, frameon=False); a.tick_params(labelsize=6)
    a = ax[1]
    for cs, colr, lab, off in ((CA, '#1f4e79', 'arm A', -0.015), (['A1'] + CB, '#c0504d', 'arm B', 0.015)):
        s = [1.0] + [float(c[1:]) for c in cs[1:]] if cs[0] == 'A1' and cs is not CA else [float(c[1:]) for c in cs]
        y = [A(c, 'ffitho_0.970') for c in cs]
        e = [SEM(col(c, 'ffitho_0.970')) for c in cs]
        a.errorbar(np.array(s) * (1 + off), y, yerr=e, fmt='o-', color=colr, ms=3, lw=1.1, capsize=2, label=lab)
    a.axhspan(A('A1', 'ffitho_0.970') - 0.02, A('A1', 'ffitho_0.970') + 0.02, color='#999999', alpha=0.15, lw=0,
              label='±0.02 around A1')
    a.set_xscale('log'); a.set_xticks(SS); a.set_xticklabels(['1', '0.5', '0.25', '0.1']); a.set_ylim(0.79, 0.87)
    a.set_xlabel('material scale s', fontsize=7); a.set_ylabel(r'$f_{fit}^{ho}$ (3% budget)', fontsize=7)
    a.set_title(r'(b) fraction to the full fit', fontsize=7.5, loc='left'); a.legend(fontsize=5.3, frameon=False, loc='lower left')
    a.tick_params(labelsize=6)
    a = ax[2]
    b = [A(c, 'B_full') for c in CA]; S = [A(c, 'S_full') / A('A1', 'S_full') for c in CA]
    u = [col(c, 'ul_full').mean() / col('A1', 'ul_full').mean() for c in CA]
    a2 = a.twinx()
    a.plot(SS, b, 'o-', color='#7f6000', ms=3.5, lw=1.3, label=r'mean $B_{full}$')
    a.axhline(2.25, color='#7f6000', lw=0.7, ls=':')
    a.text(0.105, 2.3, 'B = 2.25', fontsize=5.3, color='#7f6000')
    a2.plot(SS, S, 's--', color='#2a7a4c', ms=3, lw=1.1, label=r'$S_{full}$ / A1')
    a2.plot(SS, u, '^:', color='#555555', ms=3, lw=1.1, label=r'$UL_{full}$ / A1')
    a.set_xscale('log'); a.set_xticks(SS); a.set_xticklabels(['1', '0.5', '0.25', '0.1']); a.set_ylim(0, 2.6)
    a2.set_ylim(0.8, 1.2)
    a.set_xlabel('material scale s (arm A)', fontsize=7); a.set_ylabel(r'mean $B_{full}$', fontsize=7)
    a2.set_ylabel('relative to A1', fontsize=7)
    a.set_title('(c) full-tag optimum', fontsize=7.5, loc='left'); a.tick_params(labelsize=6); a2.tick_params(labelsize=6)
    h1, l1 = a.get_legend_handles_labels(); h2, l2 = a2.get_legend_handles_labels()
    a.legend(h1 + h2, l1 + l2, fontsize=5.3, frameon=False, loc='upper right')
    fig.tight_layout()
    bb = io.BytesIO(); fig.savefig(bb, format='png'); plt.close(fig); bb.seek(0)
    return bb


OUT = os.path.join(_DIR, 'ALP-ttbar_Toy-MC_v4.0b_Post-Registration_FCC-ee-Motivated-Material-Budget-Scan-'
                   f'of-Two-Stage-Discriminator-in-Simplified-LHCb-VELO-Geometry-Results_{DATE}.pdf')
doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=20*mm, rightMargin=20*mm, topMargin=18*mm, bottomMargin=18*mm,
                        title='ALP-ttbar Toy MC v4.0b Post-Registration', author=AUTHOR)
S = []
S.append(P("ALP → e<super>+</super>e<super>−</super> Toy MC v4.0b — Post-Registration", sTitle))
S.append(P("FCC-ee-Motivated Material-Budget Scan (X/X<sub>0</sub> × 1, 0.5, 0.25, 0.1) of the Two-Stage Discriminator "
           "in the Simplified LHCb VELO Geometry — Results", sSubMain))
S.append(P(f"{AUTHOR} (Independent Researcher, Auckland, New Zealand)&nbsp;&nbsp;|&nbsp;&nbsp;DOI: {DOI}"
           f"&nbsp;&nbsp;|&nbsp;&nbsp;{DATE}<br/>Pre-registration: DOI {PRE}", sSub))
S.append(HRFlowable(width="100%", thickness=0.5, color=GREY)); S.append(Spacer(1, 4*mm))

f1, f01 = A('A1', 'ffitho_0.970'), A('A0.1', 'ffitho_0.970')
S.append(P("1. Abstract", sH1))
S.append(P(
    f"The v4.0b pre-registration (DOI {PRE}) kept the 17 MeV ALP and scaled the material of the simplified LHCb VELO "
    f"geometry of v4.0 by "
    f"s = 1, 0.5, 0.25 and 0.1, motivated by the much thinner vertex detectors studied for FCC-ee. Arm A changes only "
    f"the conversion probability; arm B also scales the multiple-scattering term by √s. The registered run on new "
    f"seeds 350–399 (calibration 400–449) passed all three gates. Lighter material reduces the number of conversion "
    f"candidates almost exactly in proportion (N<sub>conv</sub> {A('A1', 'n_conv_base'):,.0f} → "
    f"{A('A0.1', 'n_conv_base'):,.0f} per seed) but leaves the fraction sent to the full fit unchanged "
    f"(f<sub>fit</sub> {f1:.4f} → {f01:.4f}). The 3% held-out cost stays between "
    f"{pc(min(A(c, 'rhoho_0.970') for c in CFG))} and {pc(max(A(c, 'rhoho_0.970') for c in CFG))} in all seven "
    f"configurations, and scaling multiple scattering as well changes f<sub>fit</sub> by less than 0.01. Contrary to "
    f"C3, the full-tag background rises as material falls ({A('A1', 'B_full'):.2f} → {A('A0.1', 'B_full'):.2f}): the "
    f"UL proxy is 3/S while B ≤ 2.25, so the optimiser spends the lower background on a looser cut and gains signal "
    f"(+{(A('A0.1', 'S_full') / A('A1', 'S_full') - 1) * 100:.0f}%); with the full-tag threshold re-optimised at "
    f"each scale, the mean toy UL proxy is "
    f"{(1 - col('A0.1', 'ul_full').mean() / col('A1', 'ul_full').mean()) * 100:.1f}% lower at s = 0.1 than at s = 1."))
S.append(P(
    f"<b>Verdict: {VERDICT}</b> — C1, C2 and C4 confirmed; C3 refuted. Secondary S1–S6 all confirmed; diagnostic D1 "
    f"refuted, D2 confirmed. In this toy the material budget changes how many candidates reach the full fit, not the "
    f"share of them: with the same normalised position score and the 3% budget, f<sub>fit</sub> stays at "
    f"{f1 * 100:.2f}% → {f01 * 100:.2f}%. A modified stage-1 score is a candidate for reducing the full-fit fraction "
    f"at the same retention target; this is a hypothesis for a later study, not a result of v4.0b.", sGreen))

S.append(P("2. Registration and Execution", sH1))
rows = [["Pre-registration", f"DOI {PRE}, published 2026-12-13; PDF md5 48c5d4ca1da90235fe89bdde76234b7c"],
        ["Registered runner", f"run_v40b_prereg.py, md5 {MD5['run_v40b_prereg.py']} (as archived)"],
        ["Run", f"started 2026-12-13 13:18:48 UTC, after publication; runtime {R['runtime_s']:.0f} s; spawn workers"],
        ["Seeds", "G0: 250–299 (calibration 300–349); evaluation 350–399, calibration 400–449"],
        ["Outputs (md5)", f"results.json {MD5['v40b_prereg_results.json']}; per_seed.csv "
                          f"{MD5['v40b_prereg_per_seed.csv']}; scorecard.csv {MD5['v40b_prereg_prediction_scorecard.csv']}"],
        ["Deviations", "none: no code, margin, seed or prediction was changed after publication"]]
S.append(table(H(["Item", "Value"]), [[P(a, sTDL), P(b, sTDL)] for a, b in rows], [34*mm, 136*mm]))
g = R['gates']
S.append(P(
    f"<b>Gates.</b> G0 PASS: configuration A1 reproduced all {g['g0']['n_rows']} published v4.0 VELO rows "
    f"({g['g0']['n_mismatches']} mismatches, maximum relative deviation {g['g0']['max_rel_deviation']:g}; every "
    f"(seed, arm, x) once, j = i + 50). G1 PASS for all seven configurations (worker state and MS term exact, counts "
    f"consistent, UL bound, held-out thresholds from the calibration seeds). G2 PASS: worst ceiling fraction "
    f"{g['g2']['worst_fraction']:.2f} (limit 0.05)."))

S.append(P("3. Results", sH1))
rows = []
for c in CFG:
    rows.append([P(c, sTDB), P(f"{A(c, 'n_conv_base'):,.0f}", sTD), P(f"{A(c, 'w_conv_base'):.1f}", sTD),
                 P(f"{A(c, 'ffitho_0.970'):.4f}", sTD), P(f"{A(c, 'n_fitho_0.970'):,.0f}", sTD),
                 P(pc(A(c, 'rhoho_0.970')), sTD), P(pc(A(c, 'rhoho_0.980')), sTD),
                 P(f"{A(c, 'eps1ho_0.970') * 100:.2f}%", sTD), P(f"{A(c, 'B_full'):.2f}", sTD),
                 P(f"{A(c, 'S_full'):.0f}", sTD)])
S.append(table(H(["Config.", "N<sub>conv</sub>", "W<sub>conv</sub>", "f<sub>fit</sub><super>ho</super>",
                  "N<sub>fit</sub><super>ho</super>", "ρ<super>ho</super><sub>0.97</sub>", "ρ<super>ho</super><sub>0.98</sub>",
                  "ε<sub>1</sub><super>ho</super>", "B<sub>full</sub>", "S<sub>full</sub>"]), rows,
               [16*mm, 17*mm, 16*mm, 17*mm, 17*mm, 18*mm, 18*mm, 17*mm, 16*mm, 18*mm]))
S.append(P("Table 1. Means over seeds 350–399, arm M, x = 0; held-out threshold at the 3% budget unless stated. "
           "N<sub>conv</sub>: MC count of base conversion candidates; W<sub>conv</sub>: its weighted yield; "
           "N<sub>fit</sub> = f<sub>fit</sub>·N<sub>conv</sub>. Costs are mean per-seed ratios UL<sub>2s</sub>/UL<sub>full</sub> − 1.", sCap))
S.append(RLImage(fig(), width=170*mm, height=170*mm * 2.6 / 7.4))
S.append(P("Figure 1. (a) Conversion candidates and candidates sent to the full fit fall in proportion to the material "
           "(arm A). (b) The fraction sent to the full fit is flat in s for arm A and slightly lower for arm B; error "
           "bars are standard errors over 50 seeds; the band is the C1/C4 margin around A1. (c) As material falls, the "
           "full-tag optimum moves to a looser cut: mean background rises towards the B = 2.25 edge of the 3/S regime, "
           "signal rises and the UL proxy improves.", sCap))

S.append(P("3.1 Prediction Scorecard", sH2))


def fmt(v):
    if isinstance(v, list):
        return ", ".join(f"{t:.4f}" if abs(t) < 10 else f"{t:,.0f}" for t in v)
    return "–" if v is None else f"{v:.4f}"


rows = [[P(p['id'], sTDB), P(p['tier'], ParagraphStyle('ti', parent=sTD, fontSize=7)), P(p['criterion'].replace('<', '&lt;').replace('>', '&gt;'), sTDL),
         P(fmt(p['value']), sTDL), P(p['status'], ParagraphStyle('st', parent=sTDB, fontSize=7))] for p in R['predictions']]
S.append(table(H(["ID", "Tier", "Criterion", "Value(s)", "Status"]), rows, [9*mm, 19*mm, 60*mm, 55*mm, 27*mm]))
S.append(P("Table 2. The registered scorecard (v40b_prereg_prediction_scorecard.csv), values as written by the runner. "
           "C1 lists f<sub>fit</sub>(A0.1), f<sub>fit</sub>(A1) and their difference; C2 and S2 list the seven configurations "
           "in the order A1, A0.5, A0.25, A0.1, B0.5, B0.25, B0.1; C4 and S4 list s = 0.5, 0.25, 0.1.", sCap))

S.append(P("4. Interpretation", sH1))
for t in [
    f"<b>C1 — the fraction sent to the full fit does not depend on the material.</b> The difference "
    f"{f01 - f1:+.4f} is a twentieth of the margin; per seed it is {dA.mean():+.4f} ± {np.std(dA, ddof=1):.4f} (sd), "
    f"so the mean is known to ±{SEM(dA):.4f}. This was expected from the construction: the tag's conversion density "
    f"divides each band's X/X<sub>0</sub> by the sum, so λ<sub>pos</sub> and the stage-1 threshold are identical at "
    f"every s, and only the sampling of conversions changes. The result therefore confirms the implementation more "
    f"than it reveals new physics, and it holds at every budget (f<sub>fit</sub> at 0.98: "
    f"{A('A1', 'ffitho_0.980'):.3f} → {A('A0.1', 'ffitho_0.980'):.3f}; at 0.965: {A('A1', 'ffitho_0.965'):.3f} → "
    f"{A('A0.1', 'ffitho_0.965'):.3f}).",
    f"<b>S1, S5 — fewer candidates.</b> N<sub>fit</sub> falls from {A('A1', 'n_fitho_0.970'):,.0f} to "
    f"{A('A0.1', 'n_fitho_0.970'):,.0f} per seed; the weighted-yield ratio {PRED['S5']['value']:.4f} matches the analytic "
    f"{AN['scales']['0.1']['ratio_to_s1']:.4f}. The whole reduction in full fits comes from the first factor of "
    f"N<sub>fit</sub> = f<sub>fit</sub>·N<sub>conv</sub>.",
    f"<b>C3 refuted — the optimiser spends the gain.</b> The prediction assumed the full-tag selection would keep a "
    f"similar cut and so select less background. The registered UL proxy is max(3, 2√B)/S: while a seed's B ≤ 2.25 "
    f"the limit is 3/S and background costs nothing. With fewer conversions the scan therefore loosens the cut "
    f"(median threshold {TMED['A1']:.0f} → {TMED['A0.1']:.0f}), accepts background up to near the edge and gains "
    f"signal: S<sub>full</sub> {A('A1', 'S_full'):.0f} → {A('A0.1', 'S_full'):.0f}, UL<sub>full</sub> "
    f"{col('A1', 'ul_full').mean() * 1e3:.2f} × 10<super>−3</super> → {col('A0.1', 'ul_full').mean() * 1e3:.2f} × 10<super>−3</super>. The share of seeds with "
    f"B<sub>full</sub> &gt; 2.25 rises from {BOVER['A1'] * 100:.0f}% to {BOVER['A0.1'] * 100:.0f}%. The direction of C3 "
    f"was set without considering this response of the optimiser; the refutation is reported as it stands. A "
    f"background comparison at a fixed full-tag threshold would test the intended question and is left to a later "
    f"pre-registration.",
    f"<b>C2, S2, S6, D2 — the operating point is stable.</b> The 3% cost ranges from "
    f"{pc(min(A(c, 'rhoho_0.970') for c in CFG))} to {pc(max(A(c, 'rhoho_0.970') for c in CFG))}, the 2% cost from "
    f"{pc(min(A(c, 'rhoho_0.980') for c in CFG))} to {pc(max(A(c, 'rhoho_0.980') for c in CFG))}; retention is "
    f"{A('A1', 'eps1ho_0.970') * 100:.2f}% in arm A at every s (the signal sample and the thresholds are identical) "
    f"and within 0.02 percentage points of that in arm B.",
    f"<b>C4, S4 — multiple scattering: detectable, not practical.</b> Arm B lowers f<sub>fit</sub> by "
    f"{-dB['0.5'].mean():.4f}, {-dB['0.25'].mean():.4f} and {-dB['0.1'].mean():.4f} at s = 0.5, 0.25, 0.1. Because the "
    f"two arms share the conversion positions, these shifts are resolved (standard errors "
    f"{SEM(dB['0.5']):.4f}–{SEM(dB['0.1']):.4f}) and grow with decreasing s, as expected from a better angular "
    f"resolution for soft tracks; but they are at most about a third of the pre-set equivalence margin, and the cost moves by "
    f"under 0.1 percentage points.",
    f"<b>D1 — overlay.</b> At x = 400 the 3% cost is {pc(A('A0.1', 'rhoho_0.970', 400))} at s = 0.1 against "
    f"{pc(A('A1', 'rhoho_0.970', 400))} at s = 1: no reduction. The overlay inflates the resolution of signal and "
    f"conversions alike, and the cost is driven by the signal removed by stage 1, which does not depend on s.",
]:
    S.append(P(t, sBody))
rows = []
for x in (0, 25, 50, 100, 200, 400):
    rows.append([P(str(x), sTD)] + [P(v, sTD) for v in (
        pc(A('A1', 'rhoho_0.970', x)), pc(A('A0.1', 'rhoho_0.970', x)), f"{A('A1', 'ffitho_0.970', x):.4f}",
        f"{A('A0.1', 'ffitho_0.970', x):.4f}", f"{A('A1', 'B_full', x):.2f}", f"{A('A0.1', 'B_full', x):.2f}")])
S.append(table(H(["x", "ρ<super>ho</super> A1", "ρ<super>ho</super> A0.1", "f<sub>fit</sub> A1", "f<sub>fit</sub> A0.1",
                  "B<sub>full</sub> A1", "B<sub>full</sub> A0.1"]), rows, [16*mm] + [25.6*mm] * 6))
DX = max(abs(A('A0.1', 'rhoho_0.970', x) - A('A1', 'rhoho_0.970', x)) for x in (0, 25, 50, 100, 200, 400))
S.append(P(f"Table 3. Overlay scan, arm M, 3% held-out budget. f<sub>fit</sub> rises with x by about the same amount "
           f"in both configurations; the cost difference between s = 1 and s = 0.1 is at most {DX * 100:.2f} percentage "
           f"points and vanishes at x = 400.", sCap))

S.append(P("5. Possible Implications", sH1))
for t in [
    "• <b>Computing.</b> In this toy the number of full vertex fits scales with the material budget, because the "
    "number of conversions does; the two-stage scheme removes the same share of them at every s. For a detector ten "
    "times lighter the full-fit load from conversions is about ten times smaller with or without stage 1. Whether "
    "stage 1 then still saves time depends on the cost condition of v4.0: c<sub>pos</sub>/c<sub>fit</sub> &lt; "
    "1 − f<sub>fit</sub> ≈ 0.17, now applied to a much smaller absolute load.",
    "• <b>Stage-1 design (hypothesis).</b> Under uniform material scaling with the same normalised position score "
    "and the 3% budget, f<sub>fit</sub> stayed at about 0.83. A modified stage-1 score (for example with a cheap "
    "kinematic term) is a candidate for reducing the full-fit fraction at the same retention target; v4.0b does not "
    "test this.",
    "• <b>Sensitivity.</b> After re-optimising the full-tag threshold at each material scale, the mean toy UL proxy "
    "was 12.5% lower at s = 0.1 than at s = 1; the full-tag signal rose from 686 to 786, so this is not a comparison "
    "at fixed full-tag signal retention (the 3% held-out budget applies to stage 1). The gain comes from a looser "
    "full-tag cut, not from a cheaper pre-selection. This is the toy's version of the familiar "
    "statement that conversions limit low-mass displaced e<super>+</super>e<super>−</super> searches near material.",
    "• <b>Pre-registration practice.</b> Predictions about a selected quantity (here the background after an "
    "optimised cut) must account for the response of the optimiser; predictions about quantities at a fixed "
    "operating point are easier to state correctly.",
]:
    S.append(P(t, sBullet))

S.append(P("6. Interpretive Limits", sH1))
for t in [
    "• The layout is the simplified LHCb VELO of v4.0 (one line of flight at η = 2, azimuth averaged), not an FCC-ee "
    "vertex detector; only the material budget is scaled towards FCC-ee values, and the RF foil is scaled too.",
    "• The invariance of f<sub>fit</sub> follows from the normalised conversion density of the tag; a tag with "
    "absolute rather than normalised material weights, or a non-uniform change of material, could behave differently.",
    "• Arm B scales one effective multiple-scattering term by √s, without the Highland logarithm or per-layer scattering.",
    "• f<sub>fit</sub> and N<sub>fit</sub> are toy proxies for the number of full fits, not CPU time; the UL proxy is "
    "not an analysis sensitivity, and its 3/S regime drives the C3 result.",
    "• The toy's tt̄ photon spectrum is that of the earlier hadron-collider toy; FCC-ee plans tt̄ running at a "
    "representative √s ≈ 365 GeV with a threshold scan [F1]. Nothing here is calibrated to any detector.",
]:
    S.append(P(t, sBullet))

S.append(P("7. Future Directions", sH1))
S.append(P("Plan only: criteria, margins and validation of later studies are fixed in their own pre-registrations.", sBox))
for t in [
    "• <b>v4.1 — back to the VELO (unchanged plan of the v4.0 post-registration).</b> With the v4.0 layout fixed, "
    "compare the position-only tag, the full tag and the two-stage method at ε* = 0.98 and 0.97 across the overlay "
    "settings, with the longitudinal fit term in three variants.",
    "• <b>v4.2 — VELO-like response.</b> Vertex resolution and the nearly field-free region, one change at a time; then "
    "an η scan.",
    "• <b>From this detour.</b> (i) Report background and signal at a fixed full-tag threshold alongside the optimised "
    "values; (ii) a stage-1 score with a kinematic term, to move f<sub>fit</sub> itself; (iii) a non-uniform material "
    "change (thinner modules, unchanged foil, or the reverse), where the normalised density does change.",
]:
    S.append(P(t, sBullet))

S.append(P("8. Archived Files", sH1))
S.append(P(
    "This record contains the registered outputs (v40b_prereg_results.json, v40b_prereg_per_seed.csv, "
    "v40b_prereg_prediction_scorecard.csv, registered_run.log), generate_v40b_postreg.py, and the complete "
    "pre-registration package unchanged (run_v40b_prereg.py, logic tests and output, analytic expectations, closure and "
    "smoke logs, superseded/ first-build logs, v4.0–v3.2 modules and reference data, frozen/). A rerun should be made in "
    "a separate unzipped copy, because the runner overwrites the registered outputs; it should reproduce every per-seed "
    "value, but the results JSON also records run and per-seed timing, so its MD5 can differ. The PDF generators use "
    "the DejaVu fonts at their Linux path."))

S.append(P("9. DOI Chain", sH1))
chain = [("<b>v4.0b post-reg</b>", DOI, f"Material-budget scan — results ({VERDICT}) (this document)"),
         ("v4.0b prereg", PRE, "FCC-ee-motivated material-budget scan in the simplified LHCb VELO geometry"),
         ("v4.0 post-reg", V40_POST, "Two-stage discriminator in a simplified Run 3 LHCb VELO geometry — results (SUPPORTED)"),
         ("v4.0 prereg", V40_PRE, "Two-stage discriminator at a 3% loss budget in a simplified Run 3 LHCb VELO geometry")]
S.append(table(H(["Version", "DOI", "Description"]), [[P(a, sTDB if a.startswith('<b>') else sTD), P(b, sTD), P(c, sTDL)]
                                                       for a, b, c in chain], [28*mm, 50*mm, 92*mm]))

REFS = ["[E1] J. Alimena et al., arXiv:2610.38932 [hep-ph] (2026).",
        "[F1] FCC Collaboration, Future Circular Collider Feasibility Study Report, Volume 1, arXiv:2505.00272 (2025).",
        "[F3] A. Ilg, F. Palla, Design, performance and future prospects of vertex detectors at the FCC-ee, arXiv:2506.02675 (2025).",
        "[F4] A. Ilg, A. Macchiolo, F. Palla, The vertexing challenge at FCC-ee, arXiv:2502.04071 (2025).",
        "[F7] The IDEA detector concept for FCC-ee, arXiv:2502.21223 (2025).",
        "[V1] LHCb Collaboration, The LHCb Upgrade I, JINST 19 (2024) P05065, arXiv:2305.10515.",
        "[V3] M. Alexander et al., Mapping the material in the LHCb vertex locator using secondary hadronic interactions, "
        "JINST 13 (2018) P06008, arXiv:1803.07466.",
        "[L1] LHCb Collaboration, Search for A′ → μ<super>+</super>μ<super>−</super> decays, Phys. Rev. Lett. 124 (2020) "
        "041801, arXiv:1910.06926.",
        "[P1] Particle Data Group, Review of Particle Physics: Passage of particles through matter (multiple scattering).",
        f"[I1] {AUTHOR}, v4.0b pre-registration, DOI: {PRE}. [I2] {AUTHOR}, v4.0 post-registration, DOI: {V40_POST}."]
S.append(KeepTogether([P("10. References", sH1), P(REFS[0])]))
for r in REFS[1:]:
    S.append(P(r))
S.append(Spacer(1, 5*mm)); S.append(HRFlowable(width="100%", thickness=0.5, color=GREY))
S.append(P(f"Registered run on seeds 350–449 after publication of the pre-registration (DOI {PRE}). Post-registration DOI {DOI}.", sFoot))
doc.build(S)
print(OUT)
