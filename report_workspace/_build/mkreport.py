import sys, re, json, ast, os, subprocess
sys.path.insert(0, ".")
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import paperx
from tables import T
from meta import REFS, MISSING_REFS, CORR, QUESTIONS
M = json.load(open("/tmp/modules.json"))
PAGES = json.load(open("/tmp/report_pages.json")) if os.path.exists("/tmp/report_pages.json") else {}
FIGD = "/tmp/figs/"; PROJ = "/tmp/work/proj/"
GUIDE = "Prof. Tripty Singh"

# ---------------------------------------------------------------- text prep
t = paperx.text
for cap in [
 "Duke MSBTD Dataset (17 Clinical Volumes) Raw Single B-Scan", ]: pass
def cut(a, b):  # remove from a through b inclusive
    global t
    i = t.index(a); j = t.index(b, i) + len(b); t = t[:i] + " " + t[j:]
cut("Duke MSBTD Dataset (17 Clinical Volumes)", "image-quality and clinical/contrast metrics.")
cut("Fig. 2. Representative", "from the Duke MSBTD dataset.")
cut("Fig. 3. Synthetic noise generation", "controlled OCT denoising experiments.")
cut("Fig. 4. Illustration of the foreground", "ROI-based CNR evaluation.")
cut("DUKE SDOCT 2012 BENCHMARK DATASET", "(synthetic benchmarking).")
cut("TABLE I EXPERIMENTAL FACTORS", "Metrics MSE, PSNR, SSIM, CNR, ENL")
cut("TABLE II CHARACTERISTICS", "Primary application OCT image denoising")
t = re.sub(r"\s+", " ", t)
EQ = {
 1: "I —DWT→ W —Tλ→ Ŵ —IDWT→ Î",
 2: "D = { (I_i^raw, I_i^ref) } , i = 1, …, 17",
 3: "Y = X + N", 4: "N ~ N(0, σ²)", 5: "Y = X(1 + N)", 6: "Y = X(1 + N)", 7: "Z = log(Y + ε)", 8: "X̂ = exp(Ẑ)",
 9: "I —DWT→ {LL, LH, HL, HH}",
 10: "η_H(w, λ) = w if |w| ≥ λ;  0 if |w| < λ",
 11: "η_S(w, λ) = sgn(w)(|w| − λ) if |w| ≥ λ;  0 if |w| < λ",
 12: "λ_univ = σ √(2 ln N)",
 13: "Î = IDWT(L̂L, L̂H, ĤL, ĤH)",
 14: "MSE = (1/MN) Σ_{i=1..M} Σ_{j=1..N} [ I(i,j) − Î(i,j) ]²",
 15: "PSNR = 10 log10( MAX_I² / MSE )",
 16: "( I_i^raw, I_i^ref ),  i = 1, …, 17",
 17: "I_source → I_float → I_normalized",
 18: "I_i^raw → Denoising Method → Î_i", 19: "I_i^ref",
 20: "I_i^raw → Wavelet Denoising → Î_i → I_i^ref",
 21: "I_i^ref → Noise Injection → I_i^noisy → Wavelet Denoising → Î_i",
}
REPL = [  # garbled equation text in the extraction -> markers
 (r"I DWT − − − → W Tλ − − → ˆ︂ W IDWT − − − − → ˆ︁ I, \(1\)", "⟦1⟧"),
 (r"D = \{︁\(︁ Iraw i , Iref i \)︁\}︁17 i=1 , \(2\)", "⟦2⟧"),
 (r"Y = X \+ N, \(3\)", "⟦3⟧"), (r"N ∼ N\(0, σ2 \), \(4\)", "⟦4⟧"),
 (r"Y = X\(1 \+ N\), \(5\)", "⟦5⟧"), (r"Y = X\(1 \+ N\), \(6\)", "⟦6⟧"),
 (r"Z = log\(Y \+ ϵ\), \(7\)", "⟦7⟧"), (r"ˆ︁ X = exp\( ˆ︁ Z\)\. \(8\)", "⟦8⟧"),
 (r"I DWT − − − → \{LL, LH, HL, HH\}\. \(9\)", "⟦9⟧"),
 (r"ηH\(w, λ\) = \{︄ w, if \|w\| ≥ λ, 0, if \|w\| < λ\. \(10\)", "⟦10⟧"),
 (r"ηS\(w, λ\) = \{︄ sgn\(w\)\(\|w\| − λ\), if \|w\| ≥ λ, 0, if \|w\| < λ\. \(11\)", "⟦11⟧"),
 (r"λuniv = σ √ 2 ln N, \(12\)", "⟦12⟧"),
 (r"ˆ︁ I = IDWT \(︂ ˆ︂ LL, ˆ︃ LH, ˆ︃ HL, ˆ︃ HH \)︂ \. \(13\)", "⟦13⟧"),
 (r"MSE = 1 MN M ∑︂ i=1 N ∑︂ j=1 \[︂ I\(i, j\) − ˆ︁ I\(i, j\) \]︂2 \. \(14\)", "⟦14⟧"),
 (r"PSNR = 10 log10 \(︃ MAX2 I MSE \)︃ , \(15\)", "⟦15⟧"),
 (r"\(︁ Iraw i , Iref i \)︁ , i = 1, \. \. \. , 17, \(16\)", "⟦16⟧"),
 (r"Isource → Ifloat → Inormalized, \(17\)", "⟦17⟧"),
 (r"Iraw i −→ Denoising Method −→ ˆ︁ Ii, \(18\)", "⟦18⟧"), (r"followed by comparison with Iref i , \(19\)", "followed by comparison with ⟦19⟧"),
 (r"Iraw i → Wavelet Denoising → ˆ︁ Ii → Iref i \. \(20\)", "⟦20⟧"),
 (r"Iref i → Noise Injection → Inoisy i → Wavelet Denoising → ˆ︁ Ii\. \(21\)", "⟦21⟧"),
]
for a, b in REPL:
    t, n = re.subn(a, b, t)
    assert n == 1, a
INL = [("Iraw i", "I_i^raw"), ("Iref i", "I_i^ref"), ("Inoisy i", "I_i^noisy"), ("ˆ︁ Ii", "Î_i"), ("ˆ︁ I", "Î"), ("Isource", "I_source"), ("Ifloat", "I_float"), ("Inormalized", "I_normalized"), ("MAXI", "MAX_I"), ("ˆ︂ W", "Ŵ")]
for a, b in INL: t = t.replace(a, b)
assert "︁" not in t, re.findall(r".{30}︁.{20}", t)[:3]

def seg(a, b=None):
    i = t.index(a); j = t.index(b, i) if b else len(t)
    return t[i:j].strip()
def paras(s, starts=()):
    """split into items: ('p', text) / ('eq', n) at ⟦n⟧ markers and at paragraph starters"""
    for st in starts: s = s.replace(st, "§§" + st, 1) if st in s else (_ for _ in ()).throw(KeyError(st))
    s = re.sub(r"⟦(\d+)⟧", r"§§⟦\1⟧§§", s)
    s = re.sub(r" (?=\d\) [A-Z][A-Za-z\- ]+:)", " §§", s)
    items = []
    for chunk in s.split("§§"):
        chunk = chunk.strip()
        if not chunk: continue
        m = re.fullmatch(r"⟦(\d+)⟧", chunk)
        items.append(("eq", int(m.group(1))) if m else ("p", chunk))
    return items

# ---------------------------------------------------------------- docx helpers
d = Document()
sec = d.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.left_margin = Cm(3.0); sec.right_margin = Cm(2.5); sec.top_margin = Cm(2.5); sec.bottom_margin = Cm(2.5)
TW = 15.5  # text width cm
st = d.styles
FONT = "Times New Roman"
st["Normal"].font.name = FONT; st["Normal"].font.size = Pt(12)
st["Normal"].element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
st["Normal"].paragraph_format.line_spacing = 1.3; st["Normal"].paragraph_format.space_after = Pt(6)
for n, sz, sb in (("Heading 1", 20, 0), ("Heading 2", 14, 14), ("Heading 3", 12, 10)):
    h = st[n]; h.font.name = FONT; h.font.size = Pt(sz); h.font.bold = True; h.font.color.rgb = RGBColor(0, 0, 0)
    h.element.rPr.rFonts.set(qn("w:eastAsia"), FONT); h.element.rPr.rFonts.set(qn("w:ascii"), FONT); h.element.rPr.rFonts.set(qn("w:hAnsi"), FONT)
    for a in ("w:asciiTheme","w:hAnsiTheme","w:eastAsiaTheme","w:cstheme"):
        rf = h.element.rPr.rFonts
        if rf.get(qn(a)) is not None: del rf.attrib[qn(a)]
    h.paragraph_format.space_before = Pt(sb); h.paragraph_format.space_after = Pt(6); h.paragraph_format.keep_with_next = True
cap = st["Caption"]; cap.font.name = FONT; cap.font.size = Pt(10.5); cap.font.bold = False; cap.font.italic = False; cap.font.color.rgb = RGBColor(0, 0, 0)
cap.paragraph_format.keep_with_next = False; cap.paragraph_format.space_after = Pt(10)

REG = {"head": [], "fig": [], "tab": []}
cnt = {"fig": {}, "tab": {}}
CH = ["0"]
FIGMAP = {}   # paper Fig. n -> our label
def shade(cell, hexcol):
    tcPr = cell._tc.get_or_add_tcPr(); sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hexcol); tcPr.append(sh)
def fixrefs(s):
    for k, v in FIGMAP.items(): s = re.sub(rf"\bFig\. {k}\b", v, s)
    s = s.replace("Table II", "Table 4.1").replace("Table I.", "Table 4.2.")
    return s
def para(text="", bold=False, italic=False, size=None, align=None, color=None, after=None, keep=False, style=None):
    p = d.add_paragraph(style=style)
    if NB[0]: p.paragraph_format.page_break_before = True; NB[0] = False
    if text:
        r = p.add_run(text); r.bold = bold; r.italic = italic
        if size: r.font.size = Pt(size)
        if color: r.font.color.rgb = RGBColor.from_string(color)
    if align is not None: p.alignment = align
    if after is not None: p.paragraph_format.space_after = Pt(after)
    if keep: p.paragraph_format.keep_with_next = True
    return p
NB = [False]
def pb(): NB[0] = True
def H1(title, newpage=True):
    REG["head"].append((1, title)); h = d.add_heading(title, 1)
    if (newpage and REG["head"][:-1]) or NB[0]: h.paragraph_format.page_break_before = True
    NB[0] = False
def H2(title): REG["head"].append((2, title)); d.add_heading(title, 2)
def H3(title): d.add_heading(title, 3)
def box(label, lines, fill, size=10):
    tb = d.add_table(rows=1, cols=1); tb.alignment = WD_TABLE_ALIGNMENT.CENTER; tb.style = "Table Grid"
    c = tb.rows[0].cells[0]; shade(c, fill)
    p = c.paragraphs[0]; r = p.add_run(label); r.bold = True; r.font.size = Pt(size - 1); p.paragraph_format.space_after = Pt(2); p.paragraph_format.line_spacing = 1.0
    for ln in lines:
        q = c.add_paragraph(); rr = q.add_run(ln); rr.font.size = Pt(size); q.paragraph_format.space_after = Pt(1); q.paragraph_format.line_spacing = 1.05
    sp = d.add_paragraph(); sp.paragraph_format.space_after = Pt(2)
def student(what, lines=None, ev=None):
    L = [what] + (lines or [])
    if ev: L.append("Evidence: " + "; ".join(ev))
    box("STUDENT-WRITTEN TEXT REQUIRED", L, "FFF2CC")
def flag(txt): 
    p = d.add_paragraph(); r = p.add_run("CHECK: " + txt); r.italic = True; r.font.size = Pt(9.5); r.font.color.rgb = RGBColor(0xC0, 0, 0)
    p.paragraph_format.space_after = Pt(6)
MATH = re.compile(r"(_\{[^}]*\}|_[A-Za-z]+|\^[A-Za-z0-9]+)")
def mruns(p, text, italic=False, font=None):
    for part in MATH.split(text):
        if not part: continue
        if part[0] in "_^" and MATH.fullmatch(part):
            r = p.add_run(part[1:].strip("{}")); r.font.subscript = part[0] == "_"; r.font.superscript = part[0] == "^"
        else: r = p.add_run(part)
        r.italic = italic
        if font: r.font.name = font
def ptext(txt, tag):
    p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if NB[0]: p.paragraph_format.page_break_before = True; NB[0] = False
    mruns(p, fixrefs(txt))
    if tag:
        r = p.add_run(f"  ⟨paper {tag}⟩"); r.font.size = Pt(7.5); r.font.color.rgb = RGBColor(0x80, 0x80, 0x80)
def eq(n):
    p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    mruns(p, EQ[n] + f"        ({n})", italic=True, font="Cambria Math")
    p.paragraph_format.space_before = Pt(4); p.paragraph_format.space_after = Pt(8)
def render(items, tag):
    for k, v in items:
        if k == "p": ptext(v, tag)
        else: eq(v)
def figure(path, caption, width=TW, note=None):
    ch = CH[0]; cnt["fig"][ch] = cnt["fig"].get(ch, 0) + 1
    lab = f"Figure {ch}.{cnt['fig'][ch]}"
    p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.keep_with_next = True; p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(path, width=Cm(width))
    c = d.add_paragraph(style="Caption"); c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = c.add_run(lab + ". "); r.bold = True; c.add_run(caption)
    REG["fig"].append((lab, caption))
    if note: flag(note)
    return lab
def table(header, rows, widths=None, fs=9, caption=None, source=None):
    if caption:
        ch = CH[0]; cnt["tab"][ch] = cnt["tab"].get(ch, 0) + 1
        lab = f"Table {ch}.{cnt['tab'][ch]}"
        c = d.add_paragraph(style="Caption"); c.paragraph_format.keep_with_next = True; c.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = c.add_run(lab + ". "); r.bold = True; c.add_run(caption); c.paragraph_format.space_after = Pt(4)
        REG["tab"].append((lab, caption))
    tb = d.add_table(rows=1, cols=len(header)); tb.style = "Table Grid"; tb.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(header):
        c = tb.rows[0].cells[i]; shade(c, "D9E2F3"); c.text = ""
        r = c.paragraphs[0].add_run(str(h)); r.bold = True; r.font.size = Pt(fs)
        c.paragraphs[0].paragraph_format.line_spacing = 1.0; c.paragraphs[0].paragraph_format.space_after = Pt(0)
    for row in rows:
        cells = tb.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""; r = cells[i].paragraphs[0].add_run(str(v)); r.font.size = Pt(fs)
            cells[i].paragraphs[0].paragraph_format.line_spacing = 1.0; cells[i].paragraphs[0].paragraph_format.space_after = Pt(0)
    trPr = tb.rows[0]._tr.get_or_add_trPr(); th = OxmlElement("w:tblHeader"); th.set(qn("w:val"), "true"); trPr.append(th)
    for row in tb.rows:
        trp = row._tr.get_or_add_trPr(); cs = OxmlElement("w:cantSplit"); cs.set(qn("w:val"), "true"); trp.append(cs)
    if widths:
        tb.autofit = False
        sc = TW / sum(widths); widths = [w * sc for w in widths]
        for i, w in enumerate(widths): tb.columns[i].width = Cm(w)
        for row in tb.rows:
            for i, w in enumerate(widths): row.cells[i].width = Cm(w)
    if source:
        p = d.add_paragraph(); r = p.add_run(source); r.italic = True; r.font.size = Pt(8.5); p.paragraph_format.space_after = Pt(8)
    else:
        d.add_paragraph().paragraph_format.space_after = Pt(4)
def gtable(key, widths=None, fs=8):
    x = T[key]; n = len(x["header"])
    src = f"Source: {x['source']}." + (f" {x['note']}" if x["note"] else "")
    table(x["header"], x["rows"], widths=widths, fs=fs if n <= 6 else 7, caption=x["title"], source=src)
def mono(text, size=7.5):
    for ln in text.split("\n"):
        p = d.add_paragraph(); r = p.add_run(ln if ln else " "); r.font.name = "Consolas"; r.font.size = Pt(size)
        r._r.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
        p.paragraph_format.space_after = Pt(0); p.paragraph_format.line_spacing = 1.0
def src_of(file, func):
    s = open(PROJ + file, encoding="utf-8").read(); tr = ast.parse(s); lines = s.split("\n")
    for n in ast.walk(tr):
        if isinstance(n, ast.FunctionDef) and n.name == func:
            return "\n".join(lines[n.lineno - 1:n.end_lineno])
    raise KeyError(func)
def leader_line(txt, page, indent=0, bold=False):
    p = d.add_paragraph(); p.paragraph_format.left_indent = Cm(indent); p.paragraph_format.space_after = Pt(2); p.paragraph_format.line_spacing = 1.1
    p.paragraph_format.tab_stops.add_tab_stop(Cm(TW), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
    r = p.add_run(f"{txt}\t{page}"); r.bold = bold; r.font.size = Pt(11)

# ---------------------------------------------------------------- references from paper
rawr = paperx.raw[paperx.raw.index("REFERENCES"):]
rl = [l.replace("\f", "").rstrip() for l in rawr.split("\n")][1:]
ro = []
for l in rl:
    if ro and ro[-1].endswith("-") and l and l[0].islower():
        a = ro[-1][:-1]; w1 = re.findall(r"[A-Za-z]+$", a); w2 = re.findall(r"^[A-Za-z]+", l)
        j = (w1[0] + w2[0]).lower() if w1 and w2 else ""
        ro[-1] = (a + l) if j in paperx.vocab else (a + "-" + l); continue
    ro.append(l)
rt = re.sub(r"\s+", " ", " ".join(ro))
rt = rt.replace("Dual blind- spot", "Dual blind-spot")
REFTXT = {int(m.group(1)): m.group(2).strip() for m in re.finditer(r"\[(\d+)\] (.*?)(?=\s\[\d+\] |$)", rt)}
assert sorted(REFTXT) == list(range(1, 21)), sorted(REFTXT)

# ================================================================= FRONT MATTER
NAME1, NAME2 = "Hima Sagar B", "Siva Rama Krishna Reddy Padala"
para("AMRITA VISHWA VIDYAPEETHAM", bold=True, size=18, align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
para("Amrita School of Computing, Bengaluru", size=13, align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
para("Department of Computer Science and Engineering", size=13, align=WD_ALIGN_PARAGRAPH.CENTER, after=40)
para("PROJECT REPORT", bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, after=14)
para("Comparative Evaluation of Wavelet Thresholding Strategies for Noise Modelling and Denoising of OCT Images", bold=True, size=18, align=WD_ALIGN_PARAGRAPH.CENTER, after=30)
para("Submitted by", italic=True, size=12, align=WD_ALIGN_PARAGRAPH.CENTER, after=6)
para(f"{NAME1}  (Roll No. BL.EN.U4CSE23014)", size=13, align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
para(f"{NAME2}  (Roll No. BL.EN.U4CSE23241)", size=13, align=WD_ALIGN_PARAGRAPH.CENTER, after=24)
para("Under the guidance of", italic=True, size=12, align=WD_ALIGN_PARAGRAPH.CENTER, after=6)
para(f"{GUIDE}", size=13, align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
para("Department of Computer Science and Engineering", size=12, align=WD_ALIGN_PARAGRAPH.CENTER, after=24)
box("TITLE PAGE - STILL NEEDED FROM YOU (delete this box when done)", [
    "- Course name and course code: not found in the project folder.",
    f"- Official designation of {GUIDE}: not found.",
    "- Submission month and year: not found.",
    "- Roll numbers: taken from the IEEE paper's e-mail addresses (bl.en.u4cse23014 and bl.en.u4cse23241, in author order). Confirm that each belongs to the person shown and that the full names are as registered.",
    "- Official university report template: none found in the folder. This layout (A4, Times New Roman 12 pt, 1.3 spacing) is a neutral default; reformat if the template differs."], "FCE4D6", 9.5)
pb()
H1("Certificate", newpage=False)
student("Certificate text as required by the university template, with the signatory names and designations (guide, head of department, examiners).", ["Guide name must be spelled: Tripty Singh."])
H1("Declaration")
student("Declaration written by the team members in their own words, including any originality / AI-use statement required by the university.")
H1("Acknowledgement")
student("Acknowledgement written by the team members.")
H1("Abstract")
ptext(paperx.P("Optical Coherence Tomography (OCT) is an advanced", "CNR and ENL metrics."), "Abstract")
flag("P08: this abstract says the averaged images \"are considered ground truth\". The project rules require \"high-SNR reference images\" / \"pseudo-ground-truth\". The abstract is the paper's own text; the team must decide how to re-word it. It also does not mention the Gaussian/median baselines, dataset-wise averages, or the homomorphic finding.")
p = para("", after=4); r = p.add_run("Index Terms—"); r.bold = True; p.add_run(paperx.P("Optical Coherence Tomography (OCT), OCT Denoising", "Retinal Imaging.")); 
pb()
OLD = json.load(open("/tmp/report_reg.json")) if os.path.exists("/tmp/report_reg.json") else {"head": [], "fig": [], "tab": []}
def pg(key): return PAGES.get(key, "")
para("Table of Contents", bold=True, size=16, after=8)
for lvl, title in OLD["head"]:
    if title in ("Certificate", "Declaration", "Acknowledgement", "Abstract"): continue
    leader_line(title, pg("H|" + title), indent=0 if lvl == 1 else 0.8, bold=(lvl == 1))
pb()
para("List of Figures", bold=True, size=16, after=8)
for lab, c in OLD["fig"]: leader_line(f"{lab}. {c[:105]}{'…' if len(c) > 105 else ''}", pg("F|" + lab), 0)
pb()
para("List of Tables", bold=True, size=16, after=8)
for lab, c in OLD["tab"]: leader_line(f"{lab}. {c[:105]}{'…' if len(c) > 105 else ''}", pg("T|" + lab), 0)
pb()
para("List of Abbreviations", bold=True, size=16, after=8)
table(["Abbreviation", "Expansion"], [[a, b] for a, b in [
 ("OCT", "Optical Coherence Tomography"), ("SD-OCT", "Spectral-Domain OCT"), ("MSBTD", "Multiscale Sparsity Based Tomographic Denoising (as written in the paper)"),
 ("DWT / IDWT", "Discrete Wavelet Transform / inverse DWT"), ("SNR", "Signal-to-Noise Ratio"), ("MSE", "Mean Squared Error"), ("PSNR", "Peak Signal-to-Noise Ratio"),
 ("SSIM", "Structural Similarity Index Measure"), ("CNR", "Contrast-to-Noise Ratio"), ("ENL", "Equivalent Number of Looks"), ("SURE", "Stein's Unbiased Risk Estimate"),
 ("ROI", "Region of Interest"), ("MAD", "Median Absolute Deviation"), ("GAN", "Generative Adversarial Network"), ("CNN", "Convolutional Neural Network")]], widths=[3, 12.5], fs=10)
flag("Abbreviations are taken from the IEEE paper's usage; add any others you use in your own text.")

# ================================================================= CHAPTER 1
CH[0] = "1"
H1("Chapter 1  Introduction")
H2("1.1 OCT Background")
ptext(paperx.P("Optical Coherence Tomography (OCT) is a minimally", "[2] [4]."), "§I")
H2("1.2 OCT Imaging and Retinal B-Scans")
student("Explain in your own words what an SD-OCT B-scan is and what the retinal layers visible in Figure 4.2 correspond to.", ["The paper only states that SD-OCT \"permits high-resolution retinal B-scan images, in which specific layers of the retina can be seen clearly\" (quoted in 1.1)."], ["Figure 4.2 (dataset_pair.png)", "results/dataset_inventory.csv (image sizes 940-990 x 508-552 px, uint8)"])
H2("1.3 OCT Noise and the Denoising Problem")
ptext(paperx.P("Even with high spatial resolution", "retention of structural information [9]."), "§I")
ptext(paperx.P("Several approaches have been explored", "to enhance OCT restoration."), "§I")
H2("1.4 Motivation")
ptext(paperx.P("Wavelet based denoising provides", "[6] [10] [11]."), "§I")
H2("1.5 Problem Statement")
ptext(paperx.P("The Duke MSBTD dataset is used to systematically", "[8] [10] [12]."), "§I")
student("Write the problem statement as a precise statement in your own words (which factors are varied, what is measured, against which reference).", ["Use the paper's wording above as the source; mention that the reference is a high-SNR averaged image (pseudo-ground-truth)."], ["configs/experiment_config.yaml"])
H2("1.6 Project Objectives")
student("List the objectives as you understand them (derive them from the paper's Introduction and Section III-L).", ["Each objective should map to a result in Chapter 7."])
H2("1.7 Scope")
student("State the scope and what is outside it.", ["Facts: 17 Duke SD-OCT B-scan pairs; six wavelet families inside one denoising method (not six algorithms); synthetic noise added to the averaged images; no clinical validation; no deep-learning training."], ["README.md", "Table 4.2 (experimental factors)"])
H2("1.8 Project Contributions")
student("State the contributions you can support with the evidence in Chapter 7.", ["Do not claim novelty or superiority beyond the narrow gap you support in Chapter 2."])
H2("1.9 Organisation of the Report")
student("One short paragraph per chapter (write last).")

# ================================================================= CHAPTER 2
CH[0] = "2"
H1("Chapter 2  Literature Review")
H2("2.1 Reviewed Literature")
lit_starts = ["Abbasi et al. [1] proposed", "The problem of inner retinal cyst", "A thorough systematic review", "Jovanov and Philips [4]", "To overcome the practical challenge", "Lu et al. [6] proposed", "Yang et al. [7] explored", "Li et al. [8] proposed", "Zhao et al. [9] proposed", "Yang et al. [10] proposed", "Zhang et al. [11] proposed", "Bepery et al. [12] presented", "Overall, the surveyed"]
LIT = {}
for a, b in zip(lit_starts[:-1], lit_starts[1:]): LIT[a] = seg(a, b)
groups = [("2.1.1 Wavelet-based methods", ["Abbasi et al. [1] proposed", "The problem of inner retinal cyst", "Li et al. [8] proposed", "Zhang et al. [11] proposed"]),
          ("2.1.2 Classical and volumetric denoising", ["Abbasi et al. [1] proposed", "Jovanov and Philips [4]"]),
          ]
H3("Literature survey of the IEEE paper, in the paper's order")
flip = {"Lu et al. [6] proposed": "P02: the reference list gives Yao et al. as first author of [6] (Lu is the last author). Correct the in-text name after checking the publisher record.",
        "Zhao et al. [9] proposed": "P03: the reference list gives Qian and Meng for [9]. Correct the in-text name after checking the publisher record.",
        "A thorough systematic review": "Verify the numbers (41 of 95) against the full text of [3]; only the bibliographic record of [3] was checked."}
for a in lit_starts[:-1]:
    ptext(LIT[a], "§II")
    if a in flip: flag(flip[a])
ptext(seg("Overall, the surveyed", "The literature suffers"), "§II")
H2("2.2 Research-Method Comparison")
table(["Ref.", "Paper (as listed in the IEEE paper)", "Method", "Dataset", "Noise type", "Metrics", "Strengths", "Limitations"],
      [[f"[{n}]", REFTXT[n].split(", doi")[0][:120] + ("…" if len(REFTXT[n].split(', doi')[0]) > 120 else ""), "", "", "", "", "", ""] for n in range(1, 21)],
      widths=[0.9, 4.6, 1.5, 1.4, 1.4, 1.4, 1.7, 1.7], fs=7, caption="Comparison of the reviewed papers (to be completed by the team)",
      source="Blank columns are deliberate: complete them only after reading each paper. Entries [13]-[20] appear in the reference list but are never cited or discussed in the IEEE paper.")
student("Complete the comparison table and add a short student-written explanation of the comparison.", ["For [13]-[20] write your own summary after reading, or remove them from the list (see correction item P05)."], ["analysis/outputs/reference_verification.csv"])
H2("2.3 Dataset and Evaluation-Metric Comparison")
student("Compare the datasets and metrics used by the reviewed papers (from the table above).")
H2("2.4 Wavelet-Based Methods and Classical Denoising Methods")
student("Group the reviewed papers into wavelet-based and classical methods in your own words.", ["The paper's survey text above covers [1], [2], [4], [8], [11] for the wavelet/frequency-domain side."])
H2("2.5 Deep-Learning and Self-Supervised Approaches")
student("Group the deep-learning and self-supervised papers in your own words.", ["Paper text above covers [3], [5]-[7], [9], [10], [12]."])
H2("2.6 Research Gap and Motivation")
ptext(seg("The literature suffers", "III. METHODOLOGY"), "§II")
flag("The gap statement is the paper's own. It must stay narrow (\"the literature reviewed in this paper does not show...\"), as it does. Do not extend it to a claim that no work exists.")
student("Add your own motivation paragraph linking the gap to the experiments in Chapters 4-7.")

# ================================================================= CHAPTER 3
CH[0] = "3"
H1("Chapter 3  System Analysis")
H2("3.1 Existing Approaches")
student("Describe existing approaches using your Chapter 2 findings and the dataset authors' MSBTD software.", ["The MATLAB code in 'P_code_Final_Code for publication' is the dataset authors' original MSBTD software, not a project user interface of ours."], ["P_code_Final_Code for publication/README.txt"])
H2("3.2 Problem Analysis")
student("Analyse the problem: why the choice of wavelet basis, level, mode and threshold rule matters, and what could go wrong (over-smoothing, reference limitations).")
H2("3.3 Proposed System")
ptext(paperx.P("The proposed study presents a systematic evaluation", "as reference images."), "§III")
ptext(paperx.P("The complete methodology consists of", "quantitative image-quality evaluation."), "§III")
H2("3.4 Functional Requirements")
student("List the functional requirements you can trace to the code.", ["main.py command-line modes: --inspect, --single, --track-a, --track-b, --full, --summary, --config (functions cmd_inspect, cmd_single, cmd_track_a, cmd_track_b, cmd_full, cmd_summary)."], ["main.py", "README.md"])
H2("3.5 Non-Functional Requirements")
student("List non-functional requirements (reproducibility, determinism, no resizing or cropping, runtime).", ["Measured per-evaluation runtimes: see Table 5.3."], ["analysis/outputs/A07_runtime_summary.csv", "analysis/outputs/A08_reproducibility_summary.csv"])
H2("3.6 Hardware and Software Requirements")
box("FACTS FROM THE PROJECT", ["Python libraries: see requirements.txt (listed in Section 5.2).", "Hardware used for the full run: NOT recorded in the project. Add the specification of the machine used."], "EDEDED")
student("Write the software and hardware requirements.", ["Machine specification must come from you."])
H2("3.7 Feasibility Analysis")
student("Technical, operational and economic feasibility, based on measured runtimes and the open-source toolchain.", ["Recorded runtime sums: Table 5.3."])

# ================================================================= CHAPTER 4
CH[0] = "4"
FIGMAP.update({"1": "Figure 4.1", "2": "Figure 4.2", "5": "Figure 4.3", "3": "Figure 4.4", "4": "Figure 4.7"})
H1("Chapter 4  System Design and Methodology")
H2("4.1 Overall System Architecture")
s = seg("A. Overall Experimental Architecture", "B. Dataset Preparation").replace("A. Overall Experimental Architecture", "").strip()
render(paras(s, ["For multiplicative speckle processing", "where I denotes"]), "§III-A")
figure(FIGD + "p_fig1-04.png", "Overall OCT wavelet denoising and benchmarking framework architecture. The framework consists of two input tracks, a core wavelet denoising engine, classical and dictionary-based benchmark baselines, and quantitative evaluation using image-quality and clinical/contrast metrics.", 14.5,
       note="P08/P10: this figure (IEEE paper Fig. 1, reproduced from the PDF) labels the averaged image \"Ground Truth\" and \"17 Clinical Volumes\", and its last core step reads \"Exp-Transform & Range Clipping [0, 1]\" whereas the code rescales the homomorphic output by min-max (see Sections 4.8 and 7.11). The MSBTD box is a benchmark whose results are compared in Section 7.12 only from pre-computed outputs. Decide with your guide whether to redraw this figure.")
student("Explain the architecture in your own words, following Figure 4.1 and the code (src/experiment_runner.py).", ["Cover: data input, two tracks, preprocessing, DWT engine, baselines, metrics, result storage."], ["main.py", "src/experiment_runner.py (run_track_a, run_track_b)"])

H2("4.2 Duke MSBTD Dataset")
ptext(seg("IV. MATERIALS AND DATASET", "A. Duke MSBTD Dataset").replace("IV. MATERIALS AND DATASET", "").strip(), "§IV")
H3("Dataset origin")
ptext(seg("A. Duke MSBTD Dataset", "B. Dataset Composition").replace("A. Duke MSBTD Dataset", "").strip().replace(" It's crucial", " It's crucial"), "§IV-A")
for it in [("p", None)]: pass
flag("P07: the dataset paper (Fang et al., 2012) is named in the text but is missing from the reference list. P08: the text defines the averaged images as high-SNR reference images / pseudo-ground-truth references, which is the terminology this report uses.")
H3("Dataset composition")
render(paras(seg("B. Dataset Composition", "C. Dataset Characteristics").replace("B. Dataset Composition", "").strip().replace("TABLE II", "TABLE II"), ["The images in our dataset"]), "§IV-B")
table(["Parameter", "Description"], [["Dataset", "Duke MSBTD"], ["Modality", "Spectral-Domain OCT (SD-OCT)"], ["Primary datasets", "17"], ["Image type", "Grayscale retinal OCT B-scans"], ["Input image", "Raw/Test OCT image"], ["Reference image", "Averaged high-SNR OCT image"], ["File format", "TIFF"], ["Original MSBTD results", "Available in supplied dataset"], ["Original software", "Supplied MATLAB implementation"], ["Primary application", "OCT image denoising"]],
      widths=[5, 10.5], fs=10, caption="Characteristics of the Duke MSBTD dataset used in this study (IEEE paper, Table II)")
ptext(seg("C. Dataset Characteristics", "D. Dataset Preparation and Pairing").replace("C. Dataset Characteristics", "").strip().replace("Table II", "Table 4.1"), "§IV-C")
figure(FIGD + "dataset_pair.jpg", "Representative raw/test and corresponding high-SNR averaged OCT images from the Duke MSBTD dataset.", 15.5,
       note="The panel titles inside this image read \"(b) Averaged Reference (High-SNR Ground Truth)\" (P08). The image is generated by scripts/generate_dataset_pair_figure.py from real dataset images (dataset 1).")
box("PROJECT FACTS (from analysis/outputs, verified)", [
    "- 17 main datasets, each with a raw and an averaged TIFF; image sizes: heights 508-552 px, widths 940-990 px (analysis A01 / dataset_inventory.csv).",
    "- MATLAB-format MSBTD output (.mat, variable DA) exists for all 17 datasets (analysis A04); extra .mat/.tif files in the Distant and Unregistered sub-folders were not evaluated.",
    "- The dataset Readme states the averaged image is also used to train the MSBTD dictionary: the MSBTD comparison in Section 7.12 is therefore not blind."], "EDEDED", 9.5)
H3("Rationale for dataset selection")
ptext(seg("G. Rationale for Dataset Selection", "V. CONCLUSION").replace("G. Rationale for Dataset Selection", "").strip(), "§IV-G")
student("Add your own explanation of the dataset (acquisition, 17 subjects/eyes, what 'averaged' means for the reference) from the dataset paper after you have verified and cited it.", ev=["Sparsity_SDOCT_DATASET_2012/Readme.txt"])

H2("4.3 Dataset Preparation")
render(paras(seg("B. Dataset Preparation", "C. Noise Modelling").replace("B. Dataset Preparation", "").strip(), ["where I_i^raw denotes"]), "§III-B")
render(paras(seg("D. Dataset Preparation and Pairing", "E. Reference Image Considerations").replace("D. Dataset Preparation and Pairing", "").strip(), ["When you’re working with image pairs", "No unreported resizing, geometric"]), "§IV-D")
render(paras(seg("E. Reference Image Considerations", "F. Experimental Data Tracks").replace("E. Reference Image Considerations", "").strip(), ["The Duke MSBTD acquisition framework", "The relationship between", "This reference-image strategy"]), "§IV-E")
student("Explain the preparation in your own words using the code: how raw/reference pairs are discovered and checked.", ["src/dataset_loader.py: DatasetEntry, discover_datasets, load_image_uint8, load_image_float, load_msbtd_mat; src/dataset_inspection.py: inspect_image, generate_inventory."], ["results/dataset_inventory.csv"])

H2("4.4 Track A: Real OCT Denoising")
s = seg("F. Experimental Data Tracks", "2) Track B: Controlled Synthetic Noise").replace("F. Experimental Data Tracks", "").strip()
render(paras(s, ["For Track A, the raw/test"]), "§IV-F")
H2("4.5 Track B: Synthetic-Noise Experiments")
s = seg("2) Track B: Controlled Synthetic Noise", "G. Rationale for Dataset Selection")
render(paras(s, ["The resulting output"]), "§IV-F")
figure(FIGD + "p_fig5-08.png", "Bifurcated experimental evaluation methodology mapping Track A (real clinical data) and Track B (synthetic benchmarking).", 15.5,
       note="P13: this figure (IEEE paper Fig. 5, reproduced from the PDF) gives 144 and 2,304 configurations per dataset. These are DWT parameter combinations; the completed evaluations per dataset are larger (Table 4.3). It is not referred to in the paper's text: refer to Figure 4.3 here yourself.")

H2("4.6 Noise Models")
render(paras(seg("C. Noise Modelling", "1) Gaussian Noise").replace("C. Noise Modelling", "").strip(), []), "§III-C")
H3("4.6.1 Gaussian noise")
render(paras(seg("1) Gaussian Noise", "2) Speckle Noise"), ["where X denotes", "where σ controls", "Multiple Gaussian"]), "§III-C")
H3("4.6.2 Speckle noise")
render(paras(seg("2) Speckle Noise", "3) Poisson Noise"), ["where N represents", "Conventional wavelet"]), "§III-C")
H3("4.6.3 Poisson noise")
ptext(seg("3) Poisson Noise", "4) Salt-and-Pepper Noise"), "§III-C")
H3("4.6.4 Salt-and-pepper noise")
ptext(seg("4) Salt-and-Pepper Noise", "D. Homomorphic Transformation for Speckle"), "§III-C")
figure(FIGD + "noise_models.jpg", "Synthetic noise generation framework used for controlled OCT denoising experiments.", 15.5,
       note="Generated by scripts/generate_noise_models_figure.py (dataset 1 reference with the noise models). The paper's text does not refer to Figure 4.3 by number beyond the paper's \"Fig. 3\" caption; cite it as Figure 4.4 here.")
box("NOISE-MODEL FACTS FROM configs/experiment_config.yaml", [
    "- Gaussian sigma: 0.01, 0.03, 0.05, 0.10.  Speckle variance: 0.01, 0.03, 0.05, 0.10.  Poisson peak: 1, 10, 100, 1000.  Salt-and-pepper amount: 0.01, 0.03, 0.05, 0.10  (16 conditions).",
    "- Random seed 42, re-seeded for every dataset x noise x level; one noise realisation per condition (analysis A07 / src/noise_models.py).",
    "- Table 4.3 (Section 4.18) lists the reconciled experiment counts."], "EDEDED", 9.5)
student("Explain the four noise models and their parameters in your own words, from src/noise_models.py (add_gaussian_noise, add_speckle_noise, add_poisson_noise, add_salt_and_pepper_noise, add_noise).")

H2("4.7 Preprocessing")
student("Explain preprocessing in your own words: loading, conversion to floating point, normalisation to [0, 1], validation, no resizing or cropping.", ["Equation (17) and the 'No unreported resizing' statement are in Section 4.3."], ["src/preprocessing.py: validate_image, normalize_to_float, float_to_uint8, log_transform, exp_transform"])

H2("4.8 Optional Homomorphic Transformation")
render(paras(seg("D. Homomorphic Transformation for Speckle", "E. Two-Dimensional Discrete Wavelet Transform").replace("D. Homomorphic Transformation for Speckle", "").strip(), ["the logarithmic transformation is expressed as"]) , "§III-D")
flag("P10 (discrepancy): in src/wavelet_denoising.py the homomorphic branch computes log(x + 1e-7), thresholds in the log domain, applies exp() and then rescales the result to [0, 1] by min-max, whereas the standard branch clips to [0, 1] (the paper's Fig. 1 says 'Range Clipping'). In Track A the homomorphic runs average 14.5 dB PSNR against 24.5 dB for the standard runs (Section 7.11). Diagnostics are in analysis/outputs/A05_*.csv; no corrected experiment has been run.")
student("Describe the homomorphic branch as implemented, using the code, and state the discrepancy and its measured effect accurately.", ["Do not present a proposed fix as an experimental result."], ["src/wavelet_denoising.py (wavelet_denoise)", "analysis/outputs/A05_homomorphic_summary.csv"])

H2("4.9 Two-Dimensional Discrete Wavelet Transform")
render(paras(seg("E. Two-Dimensional Discrete Wavelet Transform", "F. Wavelet Families").replace("E. Two-Dimensional Discrete Wavelet Transform", "").strip(), ["The LL subband contains", "The low-frequency subband", "For the multi-level"]), "§III-E")
figure(FIGD + "wavelet_decomp.jpg", "Wavelet decomposition (db4, 3 levels) of dataset 1: approximation and horizontal/vertical/diagonal detail sub-bands per level (results/demo/wavelet_decomposition.png).", 13.5,
       note="Generated by the project's own run of main.py --single (src/visualization.py plot_wavelet_decomposition) on dataset 1; the paper has no such figure. Refer to it in 4.9/4.10.")
H2("4.10 LL, LH, HL and HH Subbands")
student("Explain the four sub-bands in your own words with reference to Figure 4.5 and Equation (9).", ["The paper's text for this is in Section 4.9 (paragraphs beginning 'The LL subband...')."])
H2("4.11 Wavelet Families: Haar, db2, db4, db8, sym4 and sym8")
render(paras(seg("F. Wavelet Families", "G. Wavelet Coefficient Thresholding").replace("F. Wavelet Families", "").strip().replace("• Haar, • Daubechies: db2, db4, db8, • Symlets: sym4, sym8.", "• Haar  • Daubechies: db2, db4, db8  • Symlets: sym4, sym8."), ["These bases have varying"]), "§III-F")
box("NOTE", ["The six wavelet families are six values of one factor inside one DWT denoising method; they are not six separate algorithms."], "EDEDED")
H2("4.12 Decomposition Levels 1-4")
student("Explain decomposition levels 1-4 in your own words.", ["The paper's sentence: 'The study considers decomposition Levels 1-4, if the corresponding image dimensions allow the chosen decomposition depth' (Section 4.9).", "Verified: no (dataset, wavelet) pair needed level capping in the full run (analysis A07)."], ["src/wavelet_denoising.py: get_max_level, validate_level"])
H2("4.13 Hard and Soft Thresholding")
render(paras(seg("G. Wavelet Coefficient Thresholding", "H. Threshold-Selection Strategies").replace("G. Wavelet Coefficient Thresholding", "").strip(), ["Let w denote", "Conversely, the soft", "The main difference"]), "§III-G")
figure(FIGD + "hard_soft.jpg", "Hard and soft thresholding functions (generated from the formulas by scripts/generate_thresholding_figure.py).", 14.5,
       note="No paper figure exists for this; the project figure is a plot of Equations (10) and (11). Cite it in 4.13.")
H2("4.14 VisuShrink, SureShrink and BayesShrink")
render(paras(seg("H. Threshold-Selection Strategies", "I. Wavelet Reconstruction").replace("H. Threshold-Selection Strategies", "").strip(), ["1) VisuShrink", "where σ represents", "2) SureShrink", "3) BayesShrink", "The three strategies"]), "§III-H")
flag("P12: the paper says N is 'the number of coefficients considered by the implementation'; in src/thresholding.py compute_visu_threshold N is the total number of image pixels. The noise estimate is sigma = median(|HH1|)/0.6745 (the paper's Fig. 1) via estimate_noise_sigma. SureShrink in the code is a custom sparsity heuristic that falls back to the universal threshold; check this against the cited definition before calling it SureShrink in the report.")
student("Explain the three threshold rules in your own words from src/thresholding.py (compute_visu_threshold, compute_sure_threshold, compute_bayes_threshold).")
H2("4.15 Inverse DWT and Reconstruction")
render(paras(seg("I. Wavelet Reconstruction", "J. Baseline Methods").replace("I. Wavelet Reconstruction", "").strip(), ["The homomorphic speckle branch", "The resulting image"]), "§III-I")
H2("4.16 Baseline Methods")
render(paras(seg("J. Baseline Methods", "K. Quantitative Evaluation Metrics").replace("J. Baseline Methods", "").strip().replace("• Gaussian filtering, • Median filtering.", "• Gaussian filtering  • Median filtering"), ["The baselines are for comparison", "The original Duke MSBTD software"]), "§III-J")
box("BASELINE FACTS (configs/experiment_config.yaml, src/baselines.py)", ["- Gaussian filter sigma 1 and 2; median filter sizes 3 and 5 (functions gaussian_filter_denoise, median_filter_denoise).", "- Baselines are run on the same images, references and metrics as the DWT configurations (analysis A03)."], "EDEDED", 9.5)
H2("4.17 Evaluation Metrics")
render(paras(seg("K. Quantitative Evaluation Metrics", "L. Experimental Design").replace("K. Quantitative Evaluation Metrics", "").strip().replace("The main variables are briefly presented below: Table I.", ""), ["1) Mean Squared Error", "Lower MSE", "2) Peak Signal-to-Noise Ratio", "where MAX_I", "Higher PSNR", "3) Structural Similarity Index", "Thus, in addition", "4) Contrast-to-Noise Ratio", "5) Equivalent Number of Looks", "The computation of CNR"]), "§III-K")
figure(FIGD + "cnr_roi.jpg", "Illustration of the foreground and background regions used for ROI-based CNR evaluation.", 14.5,
       note="P19/P20 (important): this illustration (IEEE paper Fig. 4) was drawn by create_figure_7_mock in generate_figures.py and does NOT show the ROI boxes used in the experiments (signal rows 156:364, background rows 10:78, columns 192:776, the same pixel boxes for all 17 datasets). It also labels ENL with background statistics while the code uses the signal ROI. Do not use it as evidence of the ROI placement.")
box("METRIC DEFINITIONS AS IMPLEMENTED (src/metrics.py; verify before quoting)", [
    "- PSNR uses data range 1.0; SSIM uses scikit-image defaults; edge preservation = Pearson correlation of Sobel gradient magnitudes of reference and denoised image.",
    "- CNR = |mu_s - mu_b| / sqrt(sigma_s^2 + sigma_b^2) over the signal and background ROIs; ENL = mu_s^2 / sigma_s^2 over the signal ROI, computed on the denoised image only.",
    "- Limitation (analysis A06): the signal box is not homogeneous (mean coefficient of variation of the reference signal box 0.29; on average 61% of its pixels are at or below the 95th percentile of the background box), and ENL correlates 0.98 (Spearman) with PSNR across configurations. ENL must not be described as a reliable homogeneous-region measure here."], "EDEDED", 9.5)
flag("P15: the paper defines MSE, PSNR and SSIM but gives no formulas for CNR, ENL or edge preservation (edge preservation appears only in Fig. 1). Add them from the code. 'Equation 14-15' above are the paper's.")
student("Write the metric explanations and formulas yourselves (MSE, PSNR, SSIM, edge preservation, CNR, ENL) and the ROI limitations paragraph.", ev=["analysis/outputs/A06_*.csv"])

H2("4.18 Experimental Design")
s = seg("L. Experimental Design", "M. Algorithmic Processing Procedure").replace("L. Experimental Design", "").strip()
s = s.replace("The main variables are briefly presented below: Table I.", "The main variables are briefly presented below: Table I. [[TBL]]")
items = paras(s, ["In Track A, each OCT", "In Track B, an average", "This is done to ensure"])
for k, v in items:
    if k == "p" and "[[TBL]]" in v:
        ptext(v.replace("[[TBL]]", "").strip(), "§III-L")
        table(["Factor", "Values"], [["Dataset", "Duke MSBTD, 17 datasets"], ["Wavelet", "Haar, db2, db4, db8, sym4, sym8"], ["Decomposition level", "1, 2, 3, 4"], ["Threshold mode", "Hard, Soft"], ["Threshold strategy", "VisuShrink, SureShrink, BayesShrink"], ["Real OCT track", "Native raw/test OCT"], ["Synthetic noise", "Gaussian, Speckle, Poisson, Salt-and-Pepper"], ["Metrics", "MSE, PSNR, SSIM, CNR, ENL"]],
              widths=[5, 10.5], fs=10, caption="Experimental factors considered in the denoising study (IEEE paper, Table I)")
        flag("P14: Table I omits the homomorphic on/off factor (Track A ran both modes), the baselines, and edge preservation, which the code reports.")
    elif k == "p": ptext(v, "§III-L")
    else: eq(v)
H3("Algorithmic processing procedure")
steps = re.split(r" (?=\d{1,2}\) )", seg("M. Algorithmic Processing Procedure", "N. Reproducibility and Experimental Control").replace("M. Algorithmic Processing Procedure", "").strip())
ptext(steps[0], "§III-M")
for sline in steps[1:]:
    p = d.add_paragraph(); p.paragraph_format.left_indent = Cm(1.0); p.paragraph_format.space_after = Pt(2); p.add_run(sline)
d.add_paragraph()
gtable("counts", widths=[4.5, 2.5, 2.5, 6], fs=8)
student("Explain the experimental design in your own words, separating (a) parameter combinations (144 DWT combinations) from (b) completed evaluations (Table 4.3), and describe the selection protocols used in Chapter 7 (best per dataset, single fixed configuration, leave-one-dataset-out, paper default db4/L3/soft/Bayes).", ev=["analysis/outputs/A07_count_reconciliation.csv", "A03_*.csv"])

# ================================================================= CHAPTER 5
CH[0] = "5"
H1("Chapter 5  Implementation")
H2("5.1 Development Environment")
ptext(seg("N. Reproducibility and Experimental Control", "The experiments are parametrized").replace("N. Reproducibility and Experimental Control", "").strip(), "§III-N")
student("Describe your development environment: operating system, Python version, editor, version control.", ["The project is a git repository (20 commits by Krish6115 on 2026-11-09 in the local log). Python version and hardware are not recorded in the project."], [".git/logs/HEAD"])
H2("5.2 Python Libraries and Dependencies")
req = open(PROJ + "requirements.txt").read().strip().split("\n")
table(["requirements.txt entry"], [[r] for r in req if r.strip() and not r.strip().startswith(("#", "="))], widths=[15.5], fs=10, caption="Python dependencies listed in requirements.txt")
student("Explain what each library is used for in the project.")
H2("5.3 Main Program")
box("FACTS (main.py)", ["Functions: cmd_inspect, cmd_single, cmd_track_a, cmd_track_b, cmd_full, cmd_summary, main.", "Flags: --inspect, --single, --track-a, --track-b, --full, --summary, --config."], "EDEDED", 9.5)
student("Explain how the program is run and what each mode does.", ev=["main.py", "README.md"])
H2("5.4 Source-Code Modules")
table(["File", "Classes", "Functions (from the actual source files)", "Lines", "Purpose"],
      [[k, ", ".join(c[0] for c in v["classes"]) or "-", ", ".join(v["functions"]) or "-", v["nonblank_lines"], ""] for k, v in M.items() if v["nonblank_lines"] > 1],
      widths=[3.2, 2.2, 7.5, 1.1, 3], fs=7, caption="Source-code modules and their functions (extracted from the code)", source="The 'Purpose' column is for the team to complete in its own words.")
student("Write one or two sentences per module on its purpose and how the modules call each other.", ["Import relationships between src modules are in analysis (module import graph) and can be read from the 'import' lines of each file."])
H2("5.5 Configuration Files")
student("Explain each key of configs/experiment_config.yaml and configs/validation_config.yaml.", ["Full listings are in Appendix B."], ["configs/experiment_config.yaml", "configs/validation_config.yaml"])
H2("5.6 Experiment Execution")
gtable("runtime", widths=[1.6, 3.8, 1.5, 1.6, 1.6, 1.6, 1.8], fs=8)
student("Describe how the full run was executed and how long it took.", ["Recorded runtime_sec values are in Table 5.3; the machine specification is not recorded."], ["src/experiment_runner.py: run_track_a, run_track_b, generate_summary"])
H2("5.7 Result Storage")
box("FACTS", ["CSV columns (_RESULT_FIELDS in src/experiment_runner.py): dataset_id, experiment_type, noise_type, noise_level, wavelet, level, threshold_mode, threshold_strategy, homomorphic, method, MSE, PSNR, SSIM, CNR, ENL, edge_preservation, runtime_sec, error.", "Files: results/tables/full_track_a_results.csv (4,964 rows) and full_track_b_results.csv (40,256 rows); ResultWriter class writes rows."], "EDEDED", 9.5)
student("Explain the result-storage design in your own words.")
H2("5.8 Reproducibility")
ptext(seg("The experiments are parametrized", "The results are") + " recorded in result tables to enable reproducible comparisons across all 17 data sets.", "§III-N")
gtable("repro", widths=[2.5, 3, 6, 3], fs=9)
student("Explain how the experiments can be reproduced (seed, configuration, commands) and what the recompute check showed.", ev=["analysis/outputs/A08_*.csv", "analysis/outputs/A09_source_manifest.csv"])
H2("5.9 Implementation Details from the Actual Code")
student("Explain the key implementation details using the code excerpts in Appendix C (wavelet_denoise, thresholds, ROI definition, CNR/ENL).")

# ================================================================= CHAPTER 6
CH[0] = "6"
H1("Chapter 6  Testing and Validation")
H2("6.1 Validation Methodology")
box("WHAT EXISTS", ["There is a validation BATCH (configs/validation_config.yaml, reviewed in results/tables/validation_review.md) and a full experimental run. There is NO formal unit-test suite and no custom project user interface.", "The MATLAB interface in 'P_code_Final_Code for publication' is the dataset authors' original MSBTD software, not ours."], "FCE4D6", 10)
student("Describe the validation methodology in your own words, without calling the checks unit tests.")
H2("6.2 Validation Dataset")
student("Describe the validation dataset: datasets 1, 5 and 10 with a reduced grid (haar/db4/sym4, levels 2-3, hard/soft, VisuShrink/BayesShrink; reduced noise levels).", ev=["configs/validation_config.yaml"])
H2("6.3 Test-Case Table")
table(["ID", "Check (as actually performed)", "Evidence", "Observed", "Type"], [
 ["V1", "Validation batch on datasets 1, 5, 10 with the reduced grid (24 DWT combinations)", "configs/validation_config.yaml; validation_review.md", "Config implies 618 evaluations (150 Track A + 468 Track B). The validation outputs were later superseded by the full run; recomputed from the full-run rows, the 144 Track A DWT rows have PSNR mean 19.3785, matching validation_review.md", "Validation check"],
 ["V2", "Reference and denoised images in the same [0,1] float domain", "validation_review.md s.3; src/metrics.py evaluate_all", "Reported in the team's review; not independently tested", "Validation check (review)"],
 ["V3", "No resizing or cropping; shapes preserved", "validation_review.md s.3; src/metrics.py _validate_pair", "Dataset 1 (520, 970), dataset 5 (550, 950), dataset 10 (540, 960) per the review; MSBTD .mat shapes equal reference shapes for all 17 (A04)", "Validation check"],
 ["V4", "Track B evaluates against the uncorrupted averaged reference", "validation_review.md s.3; src/experiment_runner.py", "Reported in the review", "Validation check (review)"],
 ["V5", "Full run: no error rows, NaN, inf or duplicate keys", "analysis A07_csv_integrity.csv", "0 errors, 0 NaN, 0 inf, 0 duplicates; no level capping", "Audit check (added by team's later audit)"],
 ["V6", "Re-computation of sampled stored rows with the project code", "analysis A08", "96 rows; maximum absolute difference about 1e-14", "Audit check (added)"],
 ["V7", "Best values in summary_best.csv re-derived from the full CSVs", "analysis A02_best_value_reproduction.csv", "All 10 entries reproduced exactly", "Audit check (added)"]],
 widths=[0.9, 4.2, 3.5, 5.2, 2.5], fs=8, caption="Validation checks and audit checks (not formal unit tests)", source="V5-V7 were added during the report audit; they are not part of the original project and must be described as such.")
student("Add expected results / pass criteria in your own words. Do not add test cases that were not run.")
H2("6.4 Image-Pair Validation")
student("Describe how raw/reference pairs are matched and validated.", ev=["src/dataset_loader.py: discover_datasets", "src/metrics.py: _validate_pair"])
H2("6.5 Dimension and Range Validation")
student("Describe shape and intensity-range checks.", ["Facts: dimensions unchanged (V3); all metrics computed in the [0, 1] domain with PSNR data range 1.0."], ["validation_review.md section 3"])
H2("6.6 Numerical Stability Checks")
student("Describe numerical-stability checks you can support.", ["Facts: log(x + 1e-7) in the homomorphic branch; 5.5% of raw pixels are exactly 0 and map to -16.1; the homomorphic output before rescale exceeds 1 (maximum 1.5-4.2 in the diagnostic configs), see analysis A05. No NaN or inf in the stored results."], ["analysis/outputs/A05_*.csv", "A07_csv_integrity.csv"])
H2("6.7 NaN and Error Checks")
gtable("integrity", widths=[2, 9, 3], fs=8)
H2("6.8 Full Experimental Execution")
student("Describe the full experimental run and its error count.", ["Facts: 45,220 evaluations (4,964 + 40,256), 0 error rows; see Table 4.3."], ["results/tables/final_experiment_summary.md"])
H2("6.9 Testing Limitations")
student("State the limitations of the testing.", ["Include: no formal unit tests; validation outputs superseded by the full run; reference is a pseudo-ground-truth; one noise realisation per condition; hardware not recorded."])

# ================================================================= CHAPTER 7
CH[0] = "7"
H1("Chapter 7  Results and Discussion")
box("HOW TO READ THIS CHAPTER", [
    "All tables are generated from the project's result CSVs by the calculation scripts in report_workspace/analysis. Unless stated, values are the mean +/- SD ACROSS THE 17 DATASETS (each dataset first averaged over the other factors), not over thousands of configurations.",
    "'Best observed' means one row; 'fixed best' means a single configuration applied to all datasets; 'oracle' means chosen per dataset using the reference. Synthetic-noise results are not clinical performance."], "EDEDED", 9.5)
H2("7.1 Dataset Description and Experimental Counts")
gtable("dims", widths=[5, 3, 3], fs=9)
student("Describe the dataset and the experimental counts (see Table 4.3), in your own words.")
H2("7.2 Noisy-Input Baseline")
gtable("noisy_A", widths=[3.5, 5, 3, 3], fs=9)
student("Interpret whether denoising improves the images over the noisy input (Track A and, per condition, Track B: Table 7.6).", ev=["analysis/outputs/A01_*.csv"])
H2("7.3 Gaussian-Filter and Median-Filter Comparison")
gtable("methods_A", widths=[4.2, 3.3, 2.1, 1.8, 1.9, 1.6, 1.6, 1.6], fs=7)
gtable("paired_A", widths=[3.8, 3.8, 1.2, 2.5, 1.9, 2.3], fs=7)
flag("The Gaussian/median baselines have only 4 candidates against 144 DWT candidates, the best fixed DWT configuration (sym8, level 4, soft, SureShrink) sits at the maximum level tested, and Gaussian sigma=2 at the maximum sigma tested. State this asymmetry. The paper's default db4/L3/soft/Bayes configuration is below Gaussian sigma=2 on all 17 datasets.")
student("Write the comparison, separating the oracle (per-dataset best) from the single fixed configuration and the paper default.", ev=["analysis/outputs/A03_trackA_*.csv"])
H2("7.4 Track A Results")
gtable("best_vs_mean", widths=[5, 2.5, 8], fs=8)
student("Write the Track A results, distinguishing the best observed single row from dataset-level means.", ev=["analysis/outputs/A02_trackA_*.csv", "results/tables/summary_best.csv"])
figure(FIGD + "demo_result.jpg", "Dataset 1, db4 / level 3 / soft / BayesShrink: reference, noisy input, denoised image and residual (results/demo/demo_result.png).", 14,
       note="Qualitative example from main.py --single (PSNR 25.87, SSIM 0.4770 as printed on the figure). It shows one configuration on one dataset, not a typical or best result. Refer to Figure 7.1 in your text.")
figure(FIGD + "trackA_ex.jpg", "Track A example, dataset 1, haar / level 1 / hard / VisuShrink (results/figures/track_a/ds1_haar_L1_hard_visu.png).", 14,
       note="The project saved Track A panels for haar L1 hard VisuShrink (all 17 datasets) and datasets 1, 5, 10 at L2; this is one of them (PSNR 21.91, SSIM 0.1926 on the figure), which is not a best-performing configuration. Refer to Figure 7.2 in your text.")
figure(FIGD + "method_comp.jpg", "Method comparison on dataset 1: reference, noisy input, Gaussian sigma=1, median 3x3 and wavelet db4 (results/demo/method_comparison.png).", 15.5,
       note="The panel titles are small in the project figure; check readability in print. Refer to Figure 7.3 in your text.")
H2("7.5 Track B Results")
gtable("B_cond", widths=[1.5, 1, 1.1, 1.1, 2.6, 1.1, 2.6, 1.1, 1.1, 1.3], fs=6.5)
flag("In the lowest-noise conditions (Gaussian sigma 0.01 and Poisson peak 1000) the best fixed DWT configuration has LOWER mean PSNR than the noisy input itself. For salt-and-pepper noise a 3x3 median filter outperforms every DWT configuration (about 5 dB or more). Each condition uses a single noise realisation (seed 42) per dataset.")
figure(FIGD + "trackB_ex.jpg", "Track B example, dataset 1, Gaussian noise (sigma 0.05), haar / level 4 / soft / BayesShrink (results/figures/track_b/ds1_gaussian_0.05.png).", 14,
       note="One of 16 saved Track B panels (all dataset 1). PSNR 32.55, SSIM 0.6879 on the figure. Refer to Figure 7.4 in your text.")
student("Write the Track B results by noise condition, noting that synthetic-noise performance is not clinical performance.", ev=["analysis/outputs/A03_trackB_protocol_summary.csv", "A02_trackB_config_means.csv"])
H2("7.6 Results by Wavelet Family")
gtable("A_wavelet", widths=[2.2, 2.6, 2.6, 2.6, 2.6, 2.6], fs=8)
H2("7.7 Results by Decomposition Level")
gtable("A_level", widths=[2.2, 2.6, 2.6, 2.6, 2.6, 2.6], fs=8)
H2("7.8 Results by Thresholding Mode")
gtable("A_threshold_mode", widths=[2.2, 2.6, 2.6, 2.6, 2.6, 2.6], fs=8)
H2("7.9 Results by Threshold-Selection Method")
gtable("A_threshold_strategy", widths=[2.2, 2.6, 2.6, 2.6, 2.6, 2.6], fs=8)
student("Write Sections 7.6-7.9 (Track A tables above; Track B in 7.10): what differs and what does not (the six wavelet families differ by under 0.1 dB in mean PSNR).", ev=["analysis/outputs/A02_trackA_factor_tables.csv"])
H2("7.10 Results by Noise Type")
gtable("B_factors", widths=[2.2, 3, 2.5, 3, 2.5], fs=7)
for lab, f, c, w in [("psnr_by_noisetype_trackB", "", "PSNR by noise type, Track B: distribution over all Track B result rows (project figure results/figures/analysis/psnr_by_noisetype_trackB.png)", 13),
                     ("psnr_by_wavelet_trackB", "", "PSNR by wavelet family, Track B: distribution over all Track B result rows (psnr_by_wavelet_trackB.png)", 13),
                     ("ssim_by_wavelet_trackB", "", "SSIM by wavelet family, Track B: distribution over all Track B result rows (ssim_by_wavelet_trackB.png)", 13),
                     ("psnr_by_level_trackB", "", "PSNR by decomposition level, Track B: distribution over all Track B result rows (psnr_by_level_trackB.png)", 13),
                     ("psnr_by_mode_trackB", "", "PSNR by thresholding mode, Track B: distribution over all Track B result rows (psnr_by_mode_trackB.png)", 13),
                     ("psnr_by_strategy_trackB", "", "PSNR by threshold-selection method, Track B: distribution over all Track B result rows (psnr_by_strategy_trackB.png)", 13),
                     ("psnr_trackA_vs_trackB", "", "Best observed PSNR per dataset for Track A and Track B (project figure psnr_trackA_vs_trackB.png)", 11)]:
    note = None
    if lab == "psnr_by_noisetype_trackB":
        note = "These seven box plots were produced by the project's own code from the full Track B CSV. They pool every result row (datasets x noise levels x configurations), so they show the spread of individual runs, NOT dataset-level means, and mix noise levels. Use the dataset-level tables for conclusions and describe these plots as run-level distributions. Cite each figure by its number in the text (7.5-7.11)."
    if lab == "psnr_trackA_vs_trackB": note = "Each point is the BEST configuration found per dataset (an oracle selection), so it overstates what one fixed configuration achieves (compare Table 7.3)."
    figure(FIGD + lab + ".png", c, w, note=note)
student("Write the noise-type findings, and refer to the figures above (7.5-7.11) where you use them.", ev=["analysis/outputs/A02_trackB_factor_tables.csv"])
H2("7.11 Homomorphic versus Standard DWT")
gtable("A_homo", widths=[2.2, 2.6, 2.6, 2.6, 2.6, 2.6], fs=8)
gtable("hom_csv", widths=[3, 5, 5], fs=8)
gtable("hom_diag", widths=[2.4, 1.6, 2.2, 2.2, 1.6, 2.2, 2.4], fs=7)
flag("The homomorphic branch is worse than the standard branch in PSNR in every one of the 144 x 17 paired runs. The causes shown by the diagnostics are implementation-specific (min-max rescale after exp(), the 1e-7 offset on zero pixels, thresholding in the log domain). The 'DIAG' columns are diagnostics, not experiments, and must not be presented as results.")
student("Write the homomorphic findings, stating the discrepancy with the paper's description ('range clipping') accurately.", ev=["analysis/outputs/A05_*.csv"])
H2("7.12 MSBTD Comparison")
gtable("msbtd", widths=[4.2, 0.8, 2.2, 2.1, 2.1, 2.1, 2.1], fs=7)
student("Write the MSBTD comparison, stating that it uses the dataset's pre-computed outputs (all 17 exist), is not blind (dictionary training used the averaged image), and depends on the intensity-scaling protocol (min-max vs native).", ev=["analysis/outputs/A04_*.csv"])
H2("7.13 Metric-Wise Analysis")
gtable("roi", widths=[7, 2.5, 2.5, 2.5], fs=8)
gtable("roi_corr", widths=[3, 3, 3.5, 3], fs=8)
student("Write the metric-wise analysis including the CNR/ENL limitations (fixed, non-homogeneous ROI boxes; ENL tracks PSNR).", ev=["analysis/outputs/A06_*.csv"])
H2("7.14 Interpretation of the Results")
student("Interpret the results in your own words, using dataset-level means rather than single best values.")
H2("7.15 Limitations and Observations")
student("State the limitations: pseudo-ground-truth reference; non-homogeneous ROIs; one noise realisation; optimum at the grid edge (level 4, sigma 2); asymmetric tuning (144 vs 4 candidates); homomorphic implementation; MSBTD not blind; no clinical validation.")

# ================================================================= CHAPTER 8
CH[0] = "8"
H1("Chapter 8  Conclusion and Future Work")
H2("8.1 Summary of Project Findings")
cs = seg("V. CONCLUSION", "R EFERENCES") if "R EFERENCES" in t else t[t.index("V. CONCLUSION"):]
cs = cs[len("V. CONCLUSION"):].strip()
i0 = cs.index("Note that I’ve kept"); j0 = cs.index("more accessible and human-like.") + len("more accessible and human-like.")
cs = (cs[:i0] + cs[j0:]).replace("  ", " ")
parts = [cs[:cs.index("The experimental results demonstrate")], cs[cs.index("The experimental results demonstrate"):cs.index("Overall, the study demonstrates")], cs[cs.index("Overall, the study demonstrates"):cs.index("Future work may")], cs[cs.index("Future work may"):]]
ptext(parts[0].strip(), "§V"); flag("P01: the two-sentence AI-style note that follows this paragraph in the paper's Conclusion (\"Note that I've kept the technical terms...\") has been omitted here. Delete it from the paper as well.")
ptext(parts[1].strip(), "§V")
flag("P17/P18: the findings paragraph is the paper's own wording. Check each claim against the dataset-level tables of Chapter 7: 'deeper levels and soft thresholding' is supported by Tables 7.7-7.10 (soft > hard; level 4 > 1-3), but the paper's 'soft-thresholding strategies' conflates the mode (hard/soft) with the strategy (VisuShrink/SureShrink/BayesShrink). The paper gives no results section or numbers to support these statements.")
ptext(parts[2].strip(), "§V")
H2("8.2 Contributions")
student("State the contributions you can support with Chapter 7 evidence.")
H2("8.3 Limitations")
student("State limitations (see Section 7.15).")
H2("8.4 Future Directions")
ptext(parts[3].strip(), "§V")
student("Add further future-work directions supported by this project's own findings.", ["Examples supported by the audit: corrected homomorphic variant evaluated as a separate labelled experiment; homogeneous ROIs; more noise realisations; baselines/levels beyond the grid edge; a blind MSBTD comparison."])

# ================================================================= REFERENCES + APPENDICES
CH[0] = "R"
H1("References")
flag("These are the 20 entries of the IEEE paper's reference list, verbatim. Reference [5]'s author list differs from the publisher record (P04); [13]-[20] are never cited in the paper (P05) and are only partly verified (P06); the dataset paper (Fang et al., 2012) and the thresholding references are missing (P07). Resolve these before submission.")
for n in range(1, 21):
    p = d.add_paragraph(); p.paragraph_format.left_indent = Cm(1.0); p.paragraph_format.first_line_indent = Cm(-1.0); p.paragraph_format.space_after = Pt(4)
    p.add_run(f"[{n}]  {REFTXT[n]}").font.size = Pt(11)
H2("Verification status of the references")
table(["#", "Status", "Finding / action"], [[f"[{n}]", s_, f] for n, e, s_, f in REFS], widths=[1, 3.5, 11], fs=8, caption="Reference verification status (bibliographic records only)", source="Content claims about each paper were not checked against full texts.")
CH[0] = "A"
H1("Appendix A  Configuration Files")
for fn in ["configs/experiment_config.yaml", "configs/validation_config.yaml"]:
    H2(fn); mono(open(PROJ + fn, encoding="utf-8").read().rstrip())
H1("Appendix B  Relevant Source-Code Excerpts")
flag("Excerpts are copied unchanged from the project files at the time of the audit; the SHA-256 of each file is in analysis/outputs/A09_source_manifest.csv.")
for fn, fu in [("src/wavelet_denoising.py", "wavelet_denoise"), ("src/thresholding.py", "estimate_noise_sigma"), ("src/thresholding.py", "compute_visu_threshold"), ("src/thresholding.py", "compute_sure_threshold"), ("src/thresholding.py", "compute_bayes_threshold"), ("src/metrics.py", "compute_cnr"), ("src/metrics.py", "compute_enl"), ("src/roi_tools.py", "get_default_rois")]:
    H2(f"{fn}: {fu}"); mono(src_of(fn, fu))
H1("Appendix C  Additional Result Tables")
gtable("roi_peak", widths=[2, 3, 3, 3.5, 3.5], fs=8)
H1("Appendix D  Existing Experiment Summaries")
box("EXISTING FILES", ["results/tables/final_experiment_summary.md: its aggregate statistics pool every row of both tracks; do not present them as dataset-level means.", "results/tables/summary_best.csv: single best rows (reproduced exactly in analysis A02).", "results/tables/validation_review.md: review of the 3-dataset validation batch."], "EDEDED", 10)
H1("Appendix E  Project-Folder Architecture Diagrams")
flag("P22: these three diagrams exist in figures/ but are generated by script (generate_figures.py / generate_figures_8_9.py), which may conflict with the instructor's rule on diagrams; they also use the label 'Ground Truth'. They are included for completeness only. Confirm provenance before keeping them.")
figure(FIGD + "arch_proj.jpg", "Project-folder version of the overall architecture (figures/overall_architecture.png).", 10)
figure(FIGD + "tracks_proj.jpg", "Project-folder version of the Track A / Track B methodology (figures/track_a_track_b.png).", 14)
figure(FIGD + "dexp_proj.jpg", "Project-folder diagram of the dataset and experimental tracks (figures/dataset_experimental_tracks.png).", 14)
H1("Appendix F  Placeholders for Additional Screenshots and Presentation Material")
student("Screenshots, presentation slides or other material supplied later.", ["None were found in the project folder. The MATLAB MSBTD GUI is original dataset software; any screenshot of it must be labelled as such."])

d.core_properties.title = "Project Report - Comparative Evaluation of Wavelet Thresholding Strategies for Noise Modelling and Denoising of OCT Images"
d.core_properties.author = ""
# footer page numbers
fp = sec.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = fp.add_run()
for tag, txt in (("begin", None), ("instr", " PAGE "), ("end", None)):
    if tag == "instr":
        it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = txt; r._r.append(it)
    else:
        fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), tag); r._r.append(fc)
OUT = "/mnt/user-data/outputs/report_workspace/08_Project_Report_Draft.docx"
d.save(OUT); json.dump(REG, open("/tmp/report_reg.json", "w")); print("saved", OUT, len(REG["head"]), len(REG["fig"]), len(REG["tab"]))
