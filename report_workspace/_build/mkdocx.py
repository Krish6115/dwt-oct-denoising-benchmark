import sys, json
sys.path.insert(0, ".")
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from tables import T
from meta import REFS, MISSING_REFS, CORR, QUESTIONS
from content import CH, DIAGRAMS
import build  # regenerates md files and FIG/PLACE (module-level)
from build import FIG, TAB, PLACE, cited, uncited, M

YEL, GRY, BLU, RED = "FFF2CC", "EDEDED", "DDEBF7", "FCE4D6"
d = Document()
sec = d.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
for a in ("left_margin","right_margin"): setattr(sec, a, Cm(2.2))
sec.top_margin = sec.bottom_margin = Cm(2.2)
st = d.styles
st["Normal"].font.name = "Calibri"; st["Normal"].font.size = Pt(10.5)
st["Normal"].element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
for n, sz in (("Heading 1",18),("Heading 2",13),("Heading 3",11)):
    h = st[n]; h.font.name = "Calibri"; h.font.size = Pt(sz); h.font.bold = True; h.font.color.rgb = RGBColor(0x1F,0x2A,0x44)
    h.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
    h.paragraph_format.space_before = Pt(14 if n!="Heading 3" else 8); h.paragraph_format.space_after = Pt(4); h.paragraph_format.keep_with_next = True

def shade(cell, hexcol):
    tcPr = cell._tc.get_or_add_tcPr(); sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hexcol); tcPr.append(sh)
def para(text="", bold=False, italic=False, size=None, align=None, color=None):
    p = d.add_paragraph(); r = p.add_run(text); r.bold = bold; r.italic = italic
    if size: r.font.size = Pt(size)
    if color: r.font.color.rgb = RGBColor.from_string(color)
    if align: p.alignment = align
    return p
def box(label, lines, fill):
    t = d.add_table(rows=1, cols=1); t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.style = "Table Grid"
    c = t.rows[0].cells[0]; shade(c, fill)
    p = c.paragraphs[0]; r = p.add_run(label); r.bold = True; r.font.size = Pt(9)
    for ln in lines:
        q = c.add_paragraph(); rr = q.add_run(ln); rr.font.size = Pt(9.5)
        q.paragraph_format.space_after = Pt(1)
    d.add_paragraph().paragraph_format.space_after = Pt(2)
def student(what, lines=None):
    box("STUDENT WRITING REQUIRED", [f"[{what}]"] + (lines or []), YEL)
def instr(lines): box("WRITING INSTRUCTIONS (delete when done)", lines, BLU)
def evid(lines): box("EVIDENCE (where to look)", ["- " + l for l in lines], GRY)
def warn(lines): box("CAUTION", lines, RED)
def table(header, rows, widths=None, fs=8, hfill="D9E2F3"):
    t = d.add_table(rows=1, cols=len(header)); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(header):
        c = t.rows[0].cells[i]; shade(c, hfill); c.text = ""
        r = c.paragraphs[0].add_run(str(h)); r.bold = True; r.font.size = Pt(fs)
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""; r = cells[i].paragraphs[0].add_run(str(v)); r.font.size = Pt(fs)
    tr = t.rows[0]._tr; trPr = tr.get_or_add_trPr(); th = OxmlElement("w:tblHeader"); th.set(qn("w:val"), "true"); trPr.append(th)
    if widths:
        t.autofit = False
        for i, w in enumerate(widths): t.columns[i].width = Cm(w)
        for row in t.rows:
            for i, w in enumerate(widths): row.cells[i].width = Cm(w)
    d.add_paragraph().paragraph_format.space_after = Pt(2)
    return t
def tbl(key, caption_no=None):
    t = T[key]
    n = len(t["header"]); fs = 8 if n <= 6 else 7
    para(f"Table [number it yourself]: {t['title']}", bold=True, size=9)
    table(t["header"], t["rows"], fs=fs)
    para(f"Source: {t['source']}." + (f" {t['note']}" if t["note"] else ""), italic=True, size=8)
def pb(): d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

# ================= FRONT MATTER
para("PLACEHOLDER - TITLE PAGE", bold=True, size=9, color="C00000")
para("Amrita Vishwa Vidyapeetham", bold=True, size=18, align=WD_ALIGN_PARAGRAPH.CENTER)
para("Amrita School of Computing, Bengaluru", size=13, align=WD_ALIGN_PARAGRAPH.CENTER)
para("Department of Computer Science and Engineering", size=13, align=WD_ALIGN_PARAGRAPH.CENTER)
para("")
para("Project title (from the paper; confirm it is the official title):", italic=True, size=9, align=WD_ALIGN_PARAGRAPH.CENTER)
para("Comparative Evaluation of Wavelet Thresholding Strategies for Noise Modelling and Denoising of OCT Images", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER)
para("")
table(["Field","Value","Source / status"], [
 ["Course name / code","[TO BE FILLED - not found in folder]","Missing"],
 ["Team member 1","Hima Sagar B  | roll no. [VERIFY]","Name from paper p1; roll number not verified"],
 ["Team member 2","Siva Rama Krishna Reddy Padala  | roll no. [VERIFY]","Name from paper p1; BL.EN.U4CSE23241 appears in the paper - confirm whose it is"],
 ["Faculty guide","Prof. Tripty Singh | designation [TO BE FILLED]","Paper p1; designation missing"],
 ["Submission month / year","[TO BE FILLED]","Missing"],
 ["University template","[Attach official template; reformat this scaffold to it]","Missing"],
], widths=[4,7,5.5], fs=9)
pb()
para("Certificate", bold=True, size=14); student("Certificate text as required by the university template; signatories and designations to be filled in")
para("Declaration", bold=True, size=14); student("Declaration written by you, including any university-required statement on originality and AI use")
para("Acknowledgement", bold=True, size=14); student("Acknowledgement written by you")
para("Abstract", bold=True, size=14); student("Abstract - write last, after chapters 7 and 8", ["Check list for later: problem, data (17 pairs, pseudo-ground-truth), method grid, key dataset-wise findings, limitations. No state-of-the-art claim."])
para("Table of Contents", bold=True, size=14)
p = d.add_paragraph(); r = p.add_run()
for tag, txt in (("begin",None),("instr",' TOC \\o "1-3" \\h \\z \\u '),("separate",None),("text","Right-click here and choose Update Field to build the table of contents."),("end",None)):
    if tag == "text": r2 = p.add_run(txt)
    elif tag == "instr":
        it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = txt; r._r.append(it)
    else:
        fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), tag); r._r.append(fc)
para("List of Figures", bold=True, size=14); student("Generate from your final captions (Insert > Caption > Insert Table of Figures)")
para("List of Tables", bold=True, size=14); student("Generate from your final captions")
para("Abbreviations", bold=True, size=14)
table(["Abbreviation","Expansion (check against your usage)"], [[a,b] for a,b in [("OCT","Optical coherence tomography"),("SD-OCT","Spectral-domain OCT"),("DWT","Discrete wavelet transform"),("MSBTD","[expand from the dataset paper after verifying it]"),("MSE / PSNR / SSIM","[as used in metrics.py]"),("CNR / ENL","Contrast-to-noise ratio / equivalent number of looks"),("MAD","Median absolute deviation"),("SURE","Stein's unbiased risk estimate"),("ROI","Region of interest"),("[add more]","[add more]")]], widths=[4,12.5], fs=9)
pb()

# ================= CHAPTERS
DWT_FIG = {  # which generated tables go where
 "4.1":["dims"], "4.13":["counts"], "5.7":["repro"], "3.6":["runtime"], "6.6":["integrity"],
 "7.1":[], "7.2":["noisy_A"], "7.3":["methods_A","paired_A"], "7.4":["best_vs_mean"], "7.5":["B_cond"],
 "7.6":["A_wavelet"], "7.7":["A_level"], "7.8":["A_threshold_mode"], "7.9":["A_threshold_strategy"], "7.10":["B_factors"],
 "7.11":["A_homo","hom_csv","hom_diag"], "7.12":["msbtd"], "7.13":["roi","roi_corr"],
}
def sec_num(title): return title.split()[0]
for ch, secs in CH:
    d.add_heading(ch, level=1)
    if ch.startswith("Chapter 8"):
        warn(["Checklist only. Do not paste anything generated here into the conclusion."])
    for s, ins, ev in secs:
        d.add_heading(s, level=2)
        num = sec_num(s)
        if ins: instr(ins)
        if ev: evid(ev)
        # special content
        if ch.startswith("Chapter 2") and num == "2.3":
            table(["#","Paper (as listed in IEEE paper; verification status)","Method","Dataset","Noise type","Metrics","Strengths","Limitations"],
                  [[f"[{n}]", f"{e}  ({s_})", "", "", "", "", "", ""] for n,e,s_,f in REFS], widths=[0.9,4.6,1.6,1.6,1.5,1.6,2.2,2.2], fs=7)
            warn(["Blank cells are deliberate: fill only after reading each paper. [5] has an author-list error; [13]-[20] are not cited in the IEEE paper and [13]-[20] are not fully verified (see Appendix A)."])
        if ch.startswith("Chapter 4") and num == "4.14":
            for did, what, src, note in DIAGRAMS:
                para(f"Figure [number]: {did} - PLACEHOLDER", bold=True, size=10)
                box("DIAGRAM PLACEHOLDER (draw this yourself)", [f"Content to show: {what}", f"Facts come from: {src}", f"Note: {note}", "[Insert your own drawing here; caption written by you]"], YEL)
            para("Module import graph facts (for D4):", bold=True, size=9)
            table(["Module","Imports from src.*"], [[k, ", ".join(v["src_imports"]) or "-"] for k,v in M.items() if k.endswith(".py") and v["src_imports"]], widths=[6,10.5], fs=8)
        if ch.startswith("Chapter 5") and num == "5.3":
            table(["File","Classes","Functions (from AST of the actual files)","Lines","Your 1-sentence purpose"],
                  [[k, ", ".join(c[0] for c in v["classes"]) or "-", ", ".join(v["functions"]) or "-", v["nonblank_lines"], "[YOU]"] for k,v in M.items() if v["nonblank_lines"]>1], widths=[3.2,2.2,7.2,1.1,3], fs=7)
            para("Result CSV columns (_RESULT_FIELDS): dataset_id, experiment_type, noise_type, noise_level, wavelet, level, threshold_mode, threshold_strategy, homomorphic, method, MSE, PSNR, SSIM, CNR, ENL, edge_preservation, runtime_sec, error.", size=9, italic=True)
        if ch.startswith("Chapter 5") and num == "5.4":
            evid(["Paste the YAML in Appendix B; explain each key yourself. Experiment config grid: wavelets haar, db2, db4, db8, sym4, sym8; levels 1-4; modes hard/soft; strategies visu/sure/bayes; homomorphic false/true (Track A only); baselines Gaussian sigma 1,2 and median 3,5; seed 42.", "Validation config: datasets [1,5,10]; haar/db4/sym4; levels 2,3; visu/bayes; reduced noise levels."])
        if ch.startswith("Chapter 6") and num == "6.3":
            table(["ID","Check (what was actually done)","Evidence","Observed (from files)","Type","Expected / pass criterion (YOU)"], [
             ["V1","Validation batch on datasets 1, 5, 10 with reduced grid (24 DWT combos)","configs/validation_config.yaml; results/tables/validation_review.md","Expected rows from config: 618 (150 Track A + 468 Track B). Validation outputs were later superseded by the full run; recomputed from the full run: 144 Track A DWT rows with PSNR mean 19.3785, matching validation_review.md","Validation check","[YOU]"],
             ["V2","Reference and denoised images forced to same [0,1] float domain","validation_review.md s.3; src/metrics.py evaluate_all","Documented by the team's review; not independently tested here","Validation check (review)","[YOU]"],
             ["V3","No resizing/cropping: shapes preserved","validation_review.md s.3; src/metrics.py _validate_pair","Dataset 1 (520,970), dataset 5 (550,950), dataset 10 (540,960) as stated in the review; MSBTD .mat shapes equal reference shapes for all 17 (A04)","Validation check","[YOU]"],
             ["V4","Track B uses averaged reference as clean image and evaluates against it","validation_review.md s.3; src/experiment_runner.py","Documented by review","Validation check (review)","[YOU]"],
             ["V5","Full run: error column empty, no NaN/inf, no duplicate keys","A07_csv_integrity.csv","Track A 4,964 rows, Track B 40,256 rows; 0 error rows, 0 NaN, 0 inf, 0 duplicates; no level capping","Validation check (added audit)","[YOU]"],
             ["V6","Recomputation of sampled stored rows with the project code","A08_reproducibility_summary.csv","96 sampled rows recomputed; max |diff| about 1e-14","ADDED by this audit (not part of original project)","[YOU]"],
             ["V7","Best-value reproduction: summary_best.csv entries re-derived from the full CSVs","A02_best_value_reproduction.csv","All 10 entries reproduced exactly","ADDED by this audit","[YOU]"],
            ], widths=[0.9,4.2,3.4,5,2.2,2.2], fs=7)
            warn(["There is NO formal unit-test suite (no pytest/unittest files) and NO custom UI in the project. Do not label V1-V7 as unit tests. The MATLAB GUI in 'P_code_Final_Code for publication' is the dataset authors' original MSBTD software, not ours."])
        for k in DWT_FIG.get(num, []):
            tbl(k)
        if ch.startswith("Chapter 7") and num in ("7.1","7.4"):
            evid(["Per-dataset tables: A02_trackA_oracle_best_per_dataset.csv, A03_trackA_protocol_per_dataset.csv, A01_trackA_noisy_input_per_dataset.csv"])
        if not ch.startswith("Chapter 8") and not (ch.startswith("Chapter 2") and num=="2.3") and not (ch.startswith("Chapter 4") and num=="4.14"):
            student(f"Write section {num} in your own words")
    pb()

# ================= References
d.add_heading("References", level=1)
instr(["Use IEEE style, numbered by first appearance in YOUR report. Only list references you cite.", "Verified status below refers to bibliographic records only."])
student("Final reference list written by you")
d.add_heading("Appendix A - Reference verification (working table)", level=2)
table(["#","Entry in IEEE paper","Status","Finding / action","Cited in paper?"], [[f"[{n}]", e, s_, f, "yes" if n in cited else "NO"] for n,e,s_,f in REFS], widths=[0.9,5,2.6,6.2,1.5], fs=7)
para("Not in the paper's reference list but needed (not yet publisher-verified):", bold=True, size=9)
table(["Reference","Why / status"], [[a,b] for a,b in MISSING_REFS], widths=[7.5,9], fs=7)
d.add_heading("Appendix B - Configuration files", level=2)
evid(["configs/experiment_config.yaml", "configs/validation_config.yaml"]); student("Paste the YAML files here as code listings")
d.add_heading("Appendix C - Relevant code excerpts", level=2)
instr(["Choose short excerpts (wavelet_denoise, compute_*_threshold, evaluate_all, ROI definitions). Quote file and function name for each."]); student("Selected excerpts")
d.add_heading("Appendix D - Additional result tables", level=2)
for k in ["methods_A","paired_A","hom_diag","integrity","roi_peak"]:
    pass
tbl("roi_peak"); tbl("A_homo"); tbl("repro")
d.add_heading("Appendix E - Existing experiment summaries", level=2)
evid(["results/tables/final_experiment_summary.md (NOTE: its aggregate statistics pool all configurations and rows; do not present them as dataset-level means)", "results/tables/summary_best.csv (single best rows)", "results/tables/validation_review.md"])
d.add_heading("Appendix F - Figure and screenshot inventory", level=2)
table(["ID","File","Type","Source","Recommended placement","Note"], [list(r) for r in FIG], widths=[1,4,2.8,2.8,3,3], fs=7)
d.add_heading("Appendix G - Placeholders for later material", level=2)
student("Screenshots / presentation slides / hardware specification supplied later", ["None have been provided."])
pb()

# ================= Appendix H, I (working)
d.add_heading("Working Appendix - Discrepancies and open items (delete before submission)", level=1)
d.add_heading("H. Discrepancies: paper vs code vs CSV", level=2)
table(["ID","Location","Issue","Action"], [[c[0], c[1], c[3], c[5]] for c in CORR], widths=[1,3,7.5,5], fs=7)
d.add_heading("I. Unresolved questions", level=2)
table(["#","Question","What is known"], [[i+1,q,a] for i,(q,a) in enumerate(QUESTIONS)], widths=[0.8,9,6.7], fs=8)
d.add_heading("J. Rules to keep in the text", level=2)
for r in ["Averaged images = high-SNR reference / pseudo-ground-truth.","No state-of-the-art claim.","Research gap narrow and supported by reviewed papers.","Six wavelet FAMILIES inside one algorithm, not six algorithms.","Parameter combinations (144 DWT) differ from completed evaluations (45,220 rows).","Best observed row differs from the 17-dataset mean.","Synthetic-noise results are not clinical performance.","Disclose CNR/ENL/ROI and homomorphic limitations.","Where paper, code and CSV disagree, the code and verified CSV results are primary evidence."]:
    d.add_paragraph(r, style="List Bullet")
# footer page numbers
fp = sec.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = fp.add_run()
for tag, txt in (("begin",None),("instr"," PAGE "),("end",None)):
    if tag == "instr":
        it = OxmlElement("w:instrText"); it.set(qn("xml:space"),"preserve"); it.text = txt; r._r.append(it)
    else:
        fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), tag); r._r.append(fc)
d.core_properties.title = "Project report scaffold (no generated prose)"; d.core_properties.author = ""
out = "/mnt/user-data/outputs/report_workspace/01_Report_Scaffold.docx"
d.save(out); print("saved", out)
