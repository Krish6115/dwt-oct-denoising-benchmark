"""
build_presentation.py -- builds the project presentation (PPTX) on the Amrita School of Computing template.

Chart and table values are read from the result CSVs written by src/paper_results.py and
scripts/extra_results.py (results/paper/tables/*.csv). The reference slides are read from the bibliography of
the paper source (PAPER), so their [n] numbers match the paper.

The template deck passed with --template supplies the master, layouts, title slide (photo, logo, crimson
background), footer bar and the "Thank You" slide. Its title, introduction, objective,
limitations and thank-you slides are reused with their own formatting; the other slides are new ones on
its "Title and Content" layout, styled like its results-table and architecture slides.

Run from the project root:
    python scripts/build_presentation.py --template "<path to AEGIS_Presentation.pptx>"
"""
from __future__ import annotations

import argparse
import copy
import re
import shutil
from datetime import datetime
from pathlib import Path

import pandas as pd
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_MARKER_STYLE, XL_TICK_LABEL_POSITION
from pptx.enum.dml import MSO_LINE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
TAB = ROOT / "results" / "paper" / "tables"
FIG = ROOT / "figures"
PAPER = ROOT / "report_workspace" / "paper_with_results" / "ieee_paper_three_datasets.tex"

# ---- colours used by the template
CRIMSON, DARK = "A4123F", "7A0C2E"
PINK, PINK2, WHITE = "F7E9ED", "FCEEF2", "FFFFFF"
TEXT, GREY, GRID = "2B2B2B", "6B6B6B", "D9D9D9"
ORANGE, LIGHT = "ED7D31", "BFBFBF"
SANS, SERIF = "Calibri", "Georgia"


def rgb(h: str) -> RGBColor:
    return RGBColor.from_string(h)


def load_data() -> dict:
    read = lambda n: pd.read_csv(TAB / f"{n}.csv")
    return {
        "t3": read("table3_trackA_methods").set_index("method"),
        "t4": read("table4_trackA_factors"),
        "t5": read("table5_trackA_homomorphic").set_index("homomorphic"),
        "t6": read("table6_trackB_conditions"),
        "fam": read("extra_wavelet_families"),
        "pair": read("extra_sym8_vs_db8_paired"),
        "marg": read("extra_summary_margins"),
        "tc": read("extra_trackC_cnr_enl"),
        "lvl": read("extra_level_effect"),
    }


# =============================================================== template handling
class Deck:
    # 1-based numbers of the template slides that are reused
    KEEP = {"title": 1, "overview": 2, "intro": 3, "objective": 4, "limits": 12, "thanks": 13}

    def __init__(self, template: Path):
        self.prs = Presentation(str(template))
        slides = list(self.prs.slides)
        self.t = {k: slides[n - 1] for k, n in self.KEEP.items()}
        self.sldnum = next(sh for sh in self.t["overview"].shapes
                           if sh.is_placeholder and sh.placeholder_format.idx == 12)._element
        self.sldnum = copy.deepcopy(self.sldnum)
        lst = self.prs.slides._sldIdLst
        self.ids = {}
        for sld_id, slide in zip(list(lst), slides):
            key = next((k for k, s in self.t.items() if s.part is slide.part), None)
            if key:
                self.ids[key] = sld_id
            else:
                self.prs.part.drop_rel(sld_id.rId)
                lst.remove(sld_id)
        self.prs.part.rename_slide_parts([s.rId for s in lst])
        for s in self.t.values():  # template animations would point at replaced paragraphs
            for tag in ("p:timing", "p:transition"):
                for el in s._element.findall(qn(tag)):
                    s._element.remove(el)
        self.layout = next(l for l in self.prs.slide_layouts if l.name == "Title and Content")
        self.order = []

    def reuse(self, key):
        self.order.append(self.ids[key])
        return self.t[key]

    def new(self, title=None, body=False):
        s = self.prs.slides.add_slide(self.layout)
        self.order.append(self.prs.slides._sldIdLst[-1])
        ph = {p.placeholder_format.idx: p for p in s.placeholders}
        if title is None:
            ph[0]._element.getparent().remove(ph[0]._element)
        else:
            ph[0].text = title
        if not body:
            ph[1]._element.getparent().remove(ph[1]._element)
        s.shapes._spTree.append(copy.deepcopy(self.sldnum))
        return s

    def clone(self, key):
        """New slide carrying a copy of the shapes (and formatting) of a text-only template slide."""
        src = self.t[key]
        s = self.prs.slides.add_slide(self.layout)
        self.order.append(self.prs.slides._sldIdLst[-1])
        tree = s.shapes._spTree
        for sh in list(s.shapes):
            tree.remove(sh._element)
        for sh in src.shapes:
            tree.append(copy.deepcopy(sh._element))
        return s

    def heading(self, slide, title):
        """Replace the body-text heading of a reused template slide with the same crimson title as other slides."""
        lph = next(p for p in self.layout.placeholders if p.placeholder_format.idx == 0)
        slide.shapes.clone_placeholder(lph)
        next(p for p in slide.placeholders if p.placeholder_format.idx == 0).text = title
        body = body_of(slide)
        tf = body.text_frame
        tf._txBody.remove(tf.paragraphs[0]._p)
        while not tf.paragraphs[0].text.strip():
            tf._txBody.remove(tf.paragraphs[0]._p)
        xfrm = body._element.spPr.find(qn("a:xfrm"))
        if xfrm is not None:  # inherit the body position from the layout, below the title
            body._element.spPr.remove(xfrm)

    def finish(self):
        lst = self.prs.slides._sldIdLst
        for el in list(lst):  # drop reused template slides that were not used, and any speaker notes
            part = self.prs.part.related_part(el.rId)
            for rid, rel in list(part.rels.items()):
                if rel.reltype.endswith("/notesSlide"):
                    part.drop_rel(rid)
            if el not in self.order:
                self.prs.part.drop_rel(el.rId)
                lst.remove(el)
        for el in list(lst):
            lst.remove(el)
        for el in self.order:
            lst.append(el)


def body_of(slide):
    return next(p for p in slide.placeholders if p.placeholder_format.idx == 1)


def set_runs(paragraph, texts):
    """Put texts into the paragraph's existing runs, keeping each run's formatting."""
    runs = paragraph.runs
    for i, r in enumerate(runs):
        r.text = texts[i] if i < len(texts) else ""


def repeat_paragraphs(tf, contents, proto=0):
    """Replace all paragraphs of tf with copies of paragraph `proto`, one per string."""
    base = copy.deepcopy(tf.paragraphs[proto]._p)
    body = tf._txBody
    for p in list(tf.paragraphs):
        body.remove(p._p)
    for c in contents:
        body.append(copy.deepcopy(base))
        set_runs(tf.paragraphs[-1], [c])


# =============================================================== references (read from the paper source)
def load_references(tex: Path = PAPER) -> list:
    """[(key, [(text, italic), ...]), ...] in \\bibitem order, which is the paper's [n] numbering."""
    src = tex.read_text(encoding="utf-8")
    src = src.split(r"\begin{thebibliography}")[1].split(r"\end{thebibliography}")[0]

    def plain(t):
        t = t.replace(r'\"{u}', "ü").replace("~", " ").replace("``", "“").replace("''", "”")
        t = re.sub(r"\\url\{([^}]*)\}", r"\1", t)
        t = t.replace(r"\&", "&").replace(r"\_", "_").replace("--", "–")
        return re.sub(r"\s+", " ", t.replace("{", "").replace("}", ""))

    refs = []
    for key, entry in re.findall(r"\\bibitem\{([^}]*)\}(.*?)(?=\\bibitem|\Z)", src, flags=re.S):
        parts = re.split(r"\\emph\{((?:[^{}]|\{[^{}]*\})*)\}", entry.strip())
        runs = [(plain(p), i % 2 == 1) for i, p in enumerate(parts) if p]
        left = [t for t, _ in runs if "\\" in t]
        if left:
            raise ValueError(f"unconverted LaTeX in reference {key}: {left}")
        refs.append((key, runs))
    return refs


# =============================================================== primitives
def text(s, x, y, w, h, paras, anchor="t", name=None):
    """paras: list of dict(t | runs, size, bold, color, align, after, font)."""
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE}[anchor]
    for i, p in enumerate(paras):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[p.get("align", "l")]
        if "after" in p:
            para.space_after = Pt(p["after"])
        for r in p.get("runs") or [dict(t=p["t"])]:
            run = para.add_run()
            run.text = r["t"]
            f = run.font
            f.name = r.get("font", p.get("font", SANS))
            f.size = Pt(r.get("size", p.get("size", 14)))
            f.bold = r.get("bold", p.get("bold", False))
            f.color.rgb = rgb(r.get("color", p.get("color", TEXT)))
    return tb


def box(s, x, y, w, h, fill=PINK, line=CRIMSON, dashed=False, name="Card"):
    shp = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.adjustments[0] = 0.08
    shp.name = name
    if fill:
        shp.fill.solid()
        shp.fill.fore_color.rgb = rgb(fill)
    else:
        shp.fill.background()
    shp.line.color.rgb = rgb(line)
    shp.line.width = Pt(1.25)
    if dashed:
        shp.line.dash_style = MSO_LINE.DASH
    shp.shadow.inherit = False
    return shp


def stat(s, x, y, w, h, value, caption, vsize=24, fill=PINK):
    """Number card as on the template's results slide."""
    box(s, x, y, w, h, fill=fill, name="Stat card")
    text(s, x + 0.1, y + 0.12, w - 0.2, h * 0.52, [dict(t=value, size=vsize, bold=True, color=CRIMSON, align="c")],
         anchor="m")
    text(s, x + 0.15, y + h * 0.62, w - 0.3, h * 0.32, [dict(t=caption, size=11, color=GREY, align="c")], anchor="m")


def note_card(s, x, y, w, h, title, items, size=14, fill=PINK, after=8):
    box(s, x, y, w, h, fill=fill, name="Note card")
    text(s, x + 0.22, y + 0.16, w - 0.44, 0.35, [dict(t=title, size=16, bold=True, color=CRIMSON)])
    text(s, x + 0.22, y + 0.66, w - 0.44, h - 0.8, [dict(t="•  " + i, size=size, after=after) for i in items])


def table(s, x, y, w, rows, col_w, row_h=0.42, font=12.5, hl_rows=(), align=None, name="Table"):
    nr, nc = len(rows), len(rows[0])
    gf = s.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(w), Inches(row_h * nr))
    gf.name = name
    tbl = gf.table
    tot = sum(col_w)
    for j, cw in enumerate(col_w):
        tbl.columns[j].width = Emu(int(Inches(w) * cw / tot))
    for i in range(nr):
        tbl.rows[i].height = Inches(row_h)
        for j in range(nc):
            c = tbl.cell(i, j)
            c.fill.solid()
            c.fill.fore_color.rgb = rgb(CRIMSON if i == 0 else (PINK if i % 2 else WHITE))
            c.margin_left = c.margin_right = Inches(0.1)
            c.margin_top = c.margin_bottom = Inches(0.03)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = c.text_frame.paragraphs[0]
            a = align[j] if align else ("l" if j == 0 else "c")
            p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER}[a]
            r = p.add_run()
            r.text = str(rows[i][j])
            r.font.name = SANS
            r.font.size = Pt(font)
            r.font.bold = i == 0 or i in hl_rows
            r.font.color.rgb = rgb(WHITE if i == 0 else (CRIMSON if i in hl_rows else TEXT))
    return gf


def picture(s, path: Path, x, y, w, h, name="Figure"):
    from PIL import Image
    iw, ih = Image.open(path).size
    sc = min(w / iw, h / ih)
    pw, ph = iw * sc, ih * sc
    pic = s.shapes.add_picture(str(path), Inches(x + (w - pw) / 2), Inches(y + (h - ph) / 2), Inches(pw), Inches(ph))
    pic.name = name
    return pic


def legend_row(s, x, y, items, size=13):
    for label, col in items:
        sw = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y + 0.06), Inches(0.16), Inches(0.16))
        sw.fill.solid()
        sw.fill.fore_color.rgb = rgb(col)
        sw.line.fill.background()
        sw.shadow.inherit = False
        sw.name = "Legend swatch"
        wl = 0.095 * len(label) * size / 12 + 0.15
        text(s, x + 0.24, y, wl, 0.3, [dict(t=label, size=size)])
        x += 0.24 + wl + 0.3


# =============================================================== charts
def _style(ch, legend, size):
    ch.font.name = SANS
    ch.font.size = Pt(size)
    ch.font.color.rgb = rgb(TEXT)
    ch.has_title = False
    ch.has_legend = legend
    if legend:
        ch.legend.position = XL_LEGEND_POSITION.BOTTOM
        ch.legend.include_in_layout = False


def _axes(ch, vmin, vmax, major, fmt, cat_low=False):
    va, ca = ch.value_axis, ch.category_axis
    va.minimum_scale, va.maximum_scale = vmin, vmax
    if major:
        va.major_unit = major
    va.has_major_gridlines = True
    va.major_gridlines.format.line.color.rgb = rgb(GRID)
    va.major_gridlines.format.line.width = Pt(0.5)
    va.format.line.fill.background()
    va.tick_labels.font.color.rgb = rgb(GREY)
    va.tick_labels.number_format = fmt
    va.tick_labels.number_format_is_linked = False
    ca.format.line.color.rgb = rgb(LIGHT)
    ca.has_major_gridlines = False
    if cat_low:
        ca.tick_label_position = XL_TICK_LABEL_POSITION.LOW


def bar_chart(s, x, y, w, h, cats, series, vmin, vmax, major=None, fmt="0.00", axis_fmt="0", horizontal=False,
              legend=False, point_colors=None, gap=55, size=12, label_size=None, cat_low=False, name="Chart"):
    cd = CategoryChartData()
    cd.categories = cats
    for nm, vals, _ in series:
        cd.add_series(nm, [float(v) for v in vals])
    kind = XL_CHART_TYPE.BAR_CLUSTERED if horizontal else XL_CHART_TYPE.COLUMN_CLUSTERED
    gf = s.shapes.add_chart(kind, Inches(x), Inches(y), Inches(w), Inches(h), cd)
    gf.name = name
    ch = gf.chart
    _style(ch, legend, size)
    _axes(ch, vmin, vmax, major, axis_fmt, cat_low)
    plot = ch.plots[0]
    plot.gap_width = gap
    plot.overlap = -5 if len(series) > 1 else 0
    plot.vary_by_categories = False
    for ser, (_, _, col) in zip(plot.series, series):
        ser.format.fill.solid()
        ser.format.fill.fore_color.rgb = rgb(col)
        ser.invert_if_negative = False
    for i, col in enumerate(point_colors or []):
        pt = plot.series[0].points[i]
        pt.format.fill.solid()
        pt.format.fill.fore_color.rgb = rgb(col)
    plot.has_data_labels = True
    dl = plot.data_labels
    dl.number_format = fmt
    dl.number_format_is_linked = False
    dl.font.size = Pt(label_size or size)
    dl.font.name = SANS
    return ch


def line_chart(s, x, y, w, h, cats, series, vmin, vmax, major=1, fmt="0.0", size=13, name="Chart"):
    cd = CategoryChartData()
    cd.categories = cats
    for nm, vals, _ in series:
        cd.add_series(nm, [float(v) for v in vals])
    gf = s.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS, Inches(x), Inches(y), Inches(w), Inches(h), cd)
    gf.name = name
    ch = gf.chart
    _style(ch, True, size)
    _axes(ch, vmin, vmax, major, fmt)
    markers = [XL_MARKER_STYLE.CIRCLE, XL_MARKER_STYLE.SQUARE, XL_MARKER_STYLE.TRIANGLE]
    for k, (ser, (_, _, col)) in enumerate(zip(ch.plots[0].series, series)):
        ser.smooth = False
        ser.format.line.color.rgb = rgb(col)
        ser.format.line.width = Pt(2.5)
        ser.marker.style = markers[k % 3]
        ser.marker.size = 9
        ser.marker.format.fill.solid()
        ser.marker.format.fill.fore_color.rgb = rgb(col)
        ser.marker.format.line.color.rgb = rgb(col)
    return ch


# =============================================================== slides
def build(deck: Deck, D: dict):
    t3, t4, t5, t6 = D["t3"], D["t4"], D["t5"], D["t6"]
    fam, pair, marg, tc, lvl = D["fam"], D["pair"], D["marg"], D["tc"], D["lvl"]

    NOISY = "Noisy input (no denoising)"
    G1, G2 = "gaussian_filter(sigma=1.0)", "gaussian_filter(sigma=2.0)"
    M3, M5 = "median_filter(size=3)", "median_filter(size=5)"
    MEAN144, DB4 = "DWT, mean of 144 configs", "DWT db4/L3/soft/Bayes"
    BEST = "DWT best fixed (sym8/4/soft/sure)"
    MMM, MNAT = "MSBTD (min-max scaled)", "MSBTD (native, /255)"

    def m(k, col="PSNR_mean"):
        return float(t3.loc[k, col])

    best, g2 = m(BEST), m(G2)
    DS = ["duke2012", "srinivasan2014", "octdl"]
    DSN = {"duke2012": "Duke 2012", "srinivasan2014": "Srinivasan 2014", "octdl": "OCTDL"}
    DSC = {"duke2012": CRIMSON, "srinivasan2014": ORANGE, "octdl": "7F7F7F"}

    def margin(n, d):
        return float(marg[(marg.noise == n) & (marg.dataset == d)].margin_dB.iloc[0])

    pr = pair[(pair.metric == "PSNR") & (pair.noise == "all")].set_index("dataset")

    def factor(name, order=None):
        d = t4[t4.factor == name]
        return d.set_index("value").loc[order].reset_index() if order else d

    lv = factor("level")

    refs = load_references()
    keys_in_order = [k for k, _ in refs]
    cite = lambda key: f"[{keys_in_order.index(key) + 1}]"

    # ---------------------------------------------------------------- 1 title (template slide)
    s = deck.reuse("title")
    tf = next(sh for sh in s.shapes if sh.name == "Rectangle 9").text_frame
    ps = tf.paragraphs
    bg = next(sh for sh in s.shapes if sh.name == "Rectangle 4")  # background, as last saved by the student
    bg.left, bg.top, bg.width, bg.height = Emu(-65989), Emu(-150829), Emu(12537649), Emu(7107810)
    # layout as edited by hand by the student: full title, then a left-aligned course / mentor / member block
    set_runs(ps[0], ["Comparative Evaluation of Wavelet Thresholding Strategies for Noise Modelling and Denoising of "
                     "OCT Images"])
    for p in list(ps[1:]):
        tf._txBody.remove(p._p)
    details = [[("23CSE373 ", 18), ("Computer Vision", 16)],
               [("Mentor: Prof. Tripty Singh", 16)],
               [("Member 1: Siva Rama Krishna Reddy Padala	Reg. No: BL.EN.U4CSE23241", 16)],
               [("Member 2: Hima Sagar B	Reg. No: BL.EN.U4CSE23014", 16)]]
    for i, runs in enumerate(details):
        p = tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        p.space_before = Pt(29 if i == 0 else 0)
        pPr = p._p.get_or_add_pPr()
        pPr.set("marL", str(int(Inches(2.822))))
        tabs = pPr.makeelement(qn("a:tabLst"), {})
        tabs.append(tabs.makeelement(qn("a:tab"), {"pos": str(int(Inches(7.012))), "algn": "l"}))
        pPr.insert_element_before(tabs, "a:defRPr", "a:extLst")
        for t_, size in runs:
            r = p.add_run()
            r.text = t_
            r.font.size = Pt(size)
            r.font.color.rgb = rgb(WHITE)

    # ---------------------------------------------------------------- 3 introduction (template slide)
    s = deck.reuse("intro")
    tf = body_of(s).text_frame
    paras = [p for p in tf.paragraphs if p.runs]
    for p, c in zip(paras, [
        "Optical Coherence Tomography (OCT) images the retina in cross-section, but every scan carries speckle noise "
        "that lowers contrast and hides fine layers.",
        "Wavelet thresholding is a classical remedy: structure sits in a few large coefficients, noise in many small "
        "ones. It needs no training data and every parameter can be inspected.",
        "We compare wavelet family, decomposition level, threshold mode and threshold rule systematically, using "
        "classical methods only, on three public OCT databases."]):
        set_runs(p, [c])

    # ---------------------------------------------------------------- related work (from the paper's literature survey)
    c = lambda *ks: ", ".join(cite(k) for k in ks)
    s = deck.new("Related Work")
    table(s, 0.4, 1.2, 12.5, [
        ["Line of work", "References", "What it leaves open for our question"],
        ["Volume-based multiscale filtering", c("Abbasi2023", "Jovanov2024"),
         "2-D wavelet parameters are not separated"],
        ["Wavelets combined with deep learning", c("Darooei2023", "Li2025"),
         "Classical DWT not studied on its own"],
        ["Self-supervised, transformer, GAN, diffusion", c("Ge2024DBSN", "Yao2024", "Qian2025", "YangDiffusion2025",
                                                           "Zhang2026"),
         "More computation, depends on training"],
        ["Review and noise modelling", c("Ahmed2024", "YangPhysics2024"),
         "Protocols and metrics differ; realistic noise matters"],
        ["Multiscale and wavelet denoising / fusion", c("Reddy2024", "Singh2014Restoration", "Singh2014Curvelet",
                                                        "Doke2017", "Nair2018", "Pankaj2018"),
         "Other images or tasks"],
    ], [4.2, 3.2, 5.1], row_h=0.62, font=15, align=["l", "l", "l"])
    box(s, 0.4, 5.25, 12.5, 1.35, name="Gap")
    text(s, 0.7, 5.35, 11.9, 1.15, [dict(runs=[
        dict(t="Gap addressed: ", bold=True, color=CRIMSON, size=17),
        dict(t="in the work reviewed, the effects of wavelet family, level, threshold mode and threshold rule on OCT "
               "are not isolated in one consistent framework.", size=17)])], anchor="m")

    # ---------------------------------------------------------------- 4 objectives (template slide)
    s = deck.reuse("objective")
    ps = [p for p in body_of(s).text_frame.paragraphs]
    full = [p for p in ps[1:] if len(p.runs) >= 2 and p.text.strip()]
    for p, (a, b) in zip(full, [
        ("Wavelet comparison – ", "6 families, levels 1 to 4, hard or soft thresholding and 3 threshold rules: "
                                  "144 configurations per image."),
        ("Benchmarking – ", "against Gaussian and median filters, and the pre-computed MSBTD outputs on Duke, "
                            "using five metrics."),
        ("Generalisation – ", "repeated on two more public databases, Srinivasan 2014 and OCTDL, so conclusions "
                              "do not rest on 17 images.")]):
        set_runs(p, [a, b])
    deck.heading(s, "Project Objective and Deliverables")

    # ---------------------------------------------------------------- 5 datasets
    s = deck.new("Databases")
    table(s, 0.4, 1.15, 12.5, [
        ["Database", "Images used", "Content", "Reference available", "Used for"],
        [f"Duke SD-OCT 2012 {cite('Fang2012')}", "17 pairs", "Raw scan, averaged scan, MSBTD output", "Averaged (high-SNR)",
         "Tracks A and B"],
        [f"Duke Srinivasan 2014 {cite('Srinivasan2014')}", "585 B-scans, 45 volumes", "15 normal, 15 AMD, 15 DME volumes", "None",
         "Tracks B and C"],
        [f"OCTDL {cite('Kulyabin2024')}", "820 images, 820 patients", "7 classes, one random image per patient", "None", "Tracks B and C"],
    ], [3.0, 2.4, 3.4, 2.0, 1.7], row_h=0.52, font=13)
    picture(s, FIG / "dataset_pair.png", 0.4, 3.4, 8.2, 3.45, name="Duke pair")
    note_card(s, 8.9, 3.55, 4.0, 3.15, "Note", [
        "Duke: raw noisy B-scan and its averaged reference (shown)",
        "The averaged image is not truly noise-free",
        "On the two new databases the image itself is the pseudo-reference"], size=14)

    # ---------------------------------------------------------------- 6 configurations (template text style)
    s = deck.new("Wavelet Configurations", body=True)
    tf = body_of(s).text_frame
    items = [("Wavelet families – ", "Haar, db2, db4, db8, sym4, sym8; decomposition levels 1 to 4."),
             ("VisuShrink – ", "one universal threshold from the noise level and image size."),
             ("SureShrink – ", "threshold chosen by minimising Stein's unbiased risk estimate."),
             ("BayesShrink – ", "adaptive threshold from the estimated signal and noise variance of each subband."),
             ("Hard or soft – ", "keep-or-remove, or shrink coefficients towards zero. 6 × 4 × 2 × 3 = 144 "
                                 "configurations.")]
    for i, (a, b) in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(16)
        for t_, sz in ((a, 26), (b, 22)):
            r = p.add_run()
            r.text = t_
            r.font.size = Pt(sz)

    # ---------------------------------------------------------------- 7 pipeline diagram
    s = deck.new("Method Pipeline")
    text(s, 0.4, 1.35, 12.5, 0.4, [dict(t="2-D DWT Thresholding", size=22, bold=True, color=CRIMSON, align="c")])
    text(s, 0.4, 1.82, 12.5, 0.35, [dict(t="Implemented with PyWavelets; the approximation band is left untouched",
                                         size=14, color=GREY, align="c")])
    steps = [("OCT image", "scaled to [0, 1]"), ("2-D DWT", "wavedec2, level 1–4"),
             ("Noise estimate", "σ = median|HH1| / 0.6745"), ("Thresholding", "detail coefficients"),
             ("Inverse DWT", "waverec2, clip"), ("Evaluation", "MSE, PSNR, SSIM, CNR, ENL")]
    bw, gap = 1.82, 0.3
    for i, (a, b) in enumerate(steps):
        x = 0.46 + i * (bw + gap)
        box(s, x, 2.5, bw, 1.55, fill=PINK if i % 2 else PINK2, name="Step")
        text(s, x + 0.08, 2.72, bw - 0.16, 0.4, [dict(t=a, size=16, bold=True, color=CRIMSON, align="c")])
        text(s, x + 0.1, 3.22, bw - 0.2, 0.7, [dict(t=b, size=12.5, align="c")], anchor="m")
        if i < 5:
            ar = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x + bw + 0.04), Inches(3.14), Inches(gap - 0.08),
                                    Inches(0.26))
            ar.fill.solid()
            ar.fill.fore_color.rgb = rgb(CRIMSON)
            ar.line.fill.background()
            ar.shadow.inherit = False
            ar.name = "Arrow"
    box(s, 2.6, 4.75, 8.1, 1.25, fill=None, line=GREY, dashed=True, name="Optional branch")
    text(s, 2.8, 4.95, 7.7, 0.35, [dict(t="Optional homomorphic branch (Track A)", size=15, bold=True, align="c")])
    text(s, 2.8, 5.4, 7.7, 0.4, [dict(t="log transform before the DWT, exp and min-max rescaling after the inverse DWT",
                                      size=12.5, color=GREY, align="c")])
    text(s, 0.4, 6.3, 12.5, 0.35, [dict(t=f"It scored lower on real noise: {t5.loc[True, 'PSNR_mean']:.2f} dB against "
                                          f"{t5.loc[False, 'PSNR_mean']:.2f} dB (mean of 144 configurations), partly "
                                          "because of the rescaling.", size=13, align="c")])

    # ---------------------------------------------------------------- 8 experiment design
    s = deck.new("Experiment Design")
    table(s, 0.4, 1.2, 12.5, [
        ["Track", "Data", "Noise", "Compared against", "Metrics"],
        ["A  –  real noise", "Duke 2012, 17 pairs", "Native OCT noise", "Averaged reference", "MSE, PSNR, SSIM, CNR, ENL"],
        ["B  –  synthetic noise", "All 3 databases", "4 types × 4 levels, seed 42", "Clean / pseudo-reference",
         "MSE, PSNR, SSIM, CNR, ENL"],
        ["C  –  no reference", "Srinivasan 2014, OCTDL", "Native OCT noise", "Nothing (no clean image)", "CNR, ENL"],
    ], [2.3, 2.4, 2.6, 2.4, 2.8], row_h=0.6, font=14)
    note_card(s, 0.4, 4.0, 6.1, 2.75, "Baselines", [
        "Gaussian filter, σ = 1 and 2",
        "Median filter, 3×3 and 5×5",
        "MSBTD pre-computed outputs (Duke only)"], size=15)
    note_card(s, 6.8, 4.0, 6.1, 2.75, "Aggregation", [
        "Average within each unit first: Duke dataset, Srinivasan volume, OCTDL patient",
        "Then mean ± sample SD across units",
        "Single runs are never treated as independent samples"], size=15, fill=PINK2)

    # ---------------------------------------------------------------- 9 noise models
    s = deck.new("Synthetic Noise Models (Track B)")
    picture(s, FIG / "noise_models.png", 0.4, 1.2, 12.5, 2.5, name="Noise models")
    table(s, 1.6, 4.1, 10.1, [
        ["Noise type", "Nature", "Four levels tested"],
        ["Gaussian", "Additive", "σ = 0.01, 0.03, 0.05, 0.1"],
        ["Speckle", "Multiplicative", "variance = 0.01, 0.03, 0.05, 0.1"],
        ["Poisson", "Signal-dependent", "peak = 1, 10, 100, 1000"],
        ["Salt and pepper", "Impulsive", "density = 0.01, 0.03, 0.05, 0.1"],
    ], [2.4, 2.6, 4.2], row_h=0.44, font=14)
    text(s, 0.4, 6.5, 12.5, 0.3, [dict(t="Noise is added to an already-averaged image on Duke, so it imitates but is not "
                                         "real OCT speckle.", size=12, color=GREY, align="c")])

    # ---------------------------------------------------------------- 10 Track A table + cards
    s = deck.new("Results on Real OCT Noise (Track A)")
    names = ["Noisy input", "Gaussian σ=1", "Gaussian σ=2", "Median 3×3", "Median 5×5", "DWT, mean of 144 configs",
             "DWT db4 / L3 / soft / Bayes", "DWT best fixed (sym8 / L4 / soft / Sure)", "MSBTD (min-max scaled)",
             "MSBTD (native, /255)"]
    keys = [NOISY, G1, G2, M3, M5, MEAN144, DB4, BEST, MMM, MNAT]
    pm = lambda k, c, n: f"{t3.loc[k, c + '_mean']:.{n}f} ± {t3.loc[k, c + '_sd']:.{n}f}"
    rows = [["Method (mean ± SD, 17 datasets)", "MSE", "PSNR (dB)", "SSIM", "CNR", "ENL"]]
    rows += [[n, pm(k, "MSE", 4), pm(k, "PSNR", 2), pm(k, "SSIM", 3), pm(k, "CNR", 3), pm(k, "ENL", 2)] for n, k in zip(names, keys)]
    table(s, 0.4, 1.05, 12.5, rows, [3.9, 1.85, 1.7, 1.7, 1.7, 1.65], row_h=0.355, font=12, hl_rows=(8,))
    cards = [(f"{best:.2f} dB", "Best fixed DWT, PSNR"),
             (f"{m(BEST, 'SSIM_mean'):.3f}", "Best fixed DWT, SSIM"),
             (f"+{best - g2:.2f} dB", "Gain over best baseline (Gaussian σ=2)"),
             (f"+{best - m(NOISY):.2f} dB", "Gain over the noisy input")]
    for i, (v, c) in enumerate(cards):
        stat(s, 0.9 + i * 2.95, 5.3, 2.65, 1.42, v, c, 26, PINK if i % 2 == 0 else PINK2)

    # ---------------------------------------------------------------- case study (scripts/case_study.py)
    cs = pd.read_csv(TAB / "case_study_metrics.csv").set_index("method")
    cd_, cg = cs.loc["DWT: sym8, L4, soft, Sure"], cs.loc["Gaussian filter, σ = 2"]
    cm = cs.loc["MSBTD output (native, /255)"]
    s = deck.new("Case Study: One Duke OCT Scan")
    picture(s, ROOT / "results" / "paper" / "figures" / "case_study.png", 0.4, 1.0, 12.5, 4.65, name="Case study")
    box(s, 0.4, 5.75, 12.5, 1.05, name="Takeaway")
    text(s, 0.65, 5.8, 12.0, 0.95, [
        dict(t=f"Dataset {int(cd_.dataset_id)}, chosen by rule (median DWT PSNR of the 17). DWT: SSIM "
               f"{cd_.SSIM:.3f}, highest here, and {cd_.PSNR - cg.PSNR:+.2f} dB over Gaussian σ=2.", size=14, after=3),
        dict(t=f"MSBTD is {cm.PSNR - cd_.PSNR:.2f} dB higher in PSNR on this scan and keeps thin layers sharper; the "
               "DWT result is smoother.", size=14)], anchor="m")

    # ---------------------------------------------------------------- 12 factors
    s = deck.new("Which Parameters Matter?")
    wv = factor("wavelet", ["haar", "db2", "db4", "db8", "sym4", "sym8"])
    md = factor("threshold_mode", ["hard", "soft"])
    st = factor("threshold_strategy", ["visu", "sure", "bayes"])
    panels = [
        (f"Decomposition level: {lv.PSNR_mean.iloc[0]:.1f} → {lv.PSNR_mean.iloc[-1]:.1f} dB",
         [f"L{int(float(v))}" for v in lv.value], lv.PSNR_mean, "0.0"),
        (f"Wavelet family: spread only {wv.PSNR_mean.max() - wv.PSNR_mean.min():.2f} dB", list(wv.value), wv.PSNR_mean,
         "0.00"),
        (f"Threshold mode: soft +{md.PSNR_mean.iloc[1] - md.PSNR_mean.iloc[0]:.2f} dB", ["Hard", "Soft"], md.PSNR_mean,
         "0.0"),
        (f"Threshold rule: Bayes {st.PSNR_mean.iloc[1] - st.PSNR_mean.iloc[2]:.1f} dB lower",
         ["VisuShrink", "SureShrink", "BayesShrink"], st.PSNR_mean, "0.0"),
    ]
    for i, (t_, cats, vals, f) in enumerate(panels):
        x, y = 0.4 + (i % 2) * 6.35, 1.05 + (i // 2) * 2.9
        box(s, x, y, 6.15, 2.8, fill=None, name="Panel")
        text(s, x + 0.2, y + 0.12, 5.75, 0.35, [dict(t=t_, size=15, bold=True, color=CRIMSON)])
        bar_chart(s, x + 0.1, y + 0.52, 5.95, 2.22, cats, [("PSNR (dB)", vals, CRIMSON if i % 3 == 0 else ORANGE)],
                  0, 32, 10, fmt=f, gap=45)
    text(s, 0.4, 6.8, 12.5, 0.2, [dict(t="Mean PSNR (dB) on real noise over all 144 configurations, grouped by one factor",
                                       size=10, color=GREY, align="c")])

    # ---------------------------------------------------------------- 14 Track B Duke
    s = deck.new("Synthetic Noise Results on Duke (Track B)")
    legend_row(s, 0.5, 1.0, [("Noisy input", LIGHT), ("Best baseline filter", ORANGE), ("Best DWT", CRIMSON)])
    nt = [("gaussian", "Gaussian (σ)"), ("speckle", "Speckle (variance)"), ("poisson", "Poisson (peak)"),
          ("salt_and_pepper", "Salt and pepper (density)")]
    for i, (k, t_) in enumerate(nt):
        d = t6[t6.noise_type == k]
        x, y = 0.4 + (i % 2) * 6.35, 1.42 + (i // 2) * 2.72
        box(s, x, y, 6.15, 2.62, fill=None, name="Panel")
        text(s, x + 0.2, y + 0.1, 5.75, 0.35, [dict(t=t_, size=15, bold=True, color=CRIMSON)])
        bar_chart(s, x + 0.08, y + 0.45, 5.99, 2.13, [f"{v:g}" for v in d.noise_level],
                  [("Noisy", d.noisy_PSNR, LIGHT), ("Best baseline", d.filter_PSNR, ORANGE),
                   ("Best DWT", d.dwt_PSNR, CRIMSON)], 0, 45, 15, fmt="0.0", gap=30, size=11, label_size=9)

    # ---------------------------------------------------------------- 15 margins
    s = deck.new("DWT versus Best Baseline: Three Databases")
    order = ["gaussian", "poisson", "speckle", "salt_and_pepper"]
    series = [(DSN[d], [margin(n, d) for n in order], DSC[d]) for d in DS]
    text(s, 0.4, 1.05, 8.6, 0.3, [dict(t="PSNR margin (dB): best fixed sym8 / db8 setting minus best baseline",
                                       size=13, color=GREY)])
    bar_chart(s, 0.4, 1.4, 8.7, 5.45, ["Gaussian", "Poisson", "Speckle", "Salt and pepper"], series, -9, 4, 3,
              fmt="+0.00;-0.00", legend=True, gap=60, size=13, label_size=11, cat_low=True)
    note_card(s, 9.4, 1.45, 3.5, 2.5, "DWT wins (on average)", ["Gaussian: +0.68 to +2.82 dB", "Poisson: +0.26 to +1.41 dB",
                                                   "On all three databases"])
    note_card(s, 9.4, 4.15, 3.5, 2.6, "Baseline wins", ["Speckle: by 0.24 to 1.09 dB",
                                                        "Salt and pepper: median filter by 5.2 to 7.8 dB"], fill=PINK2)

    # ---------------------------------------------------------------- 16 families
    s = deck.new("Wavelet Families Across Databases")
    fams = ["haar", "db2", "db4", "db8", "sym4", "sym8"]
    series = [(DSN[d], fam[(fam.dataset == d) & (fam.metric == "bestfixed_PSNR")].set_index("wavelet").loc[fams]["mean"],
               DSC[d]) for d in DS]
    text(s, 0.4, 1.05, 8.6, 0.3, [dict(t="Best fixed configuration per family, synthetic noise, PSNR (dB)", size=13,
                                       color=GREY)])
    line_chart(s, 0.4, 1.4, 8.7, 5.45, fams, series, 24, 31)
    text(s, 9.4, 1.15, 3.5, 0.35, [dict(t="db8 minus sym8, paired PSNR", size=15, bold=True, color=CRIMSON)])
    for i, d in enumerate(DS):
        stat(s, 9.4, 1.6 + i * 1.18, 3.5, 1.06, f"+{pr.loc[d, 'diff']:.2f} dB", DSN[d], 24, PINK if i % 2 == 0 else PINK2)
    text(s, 9.4, 5.25, 3.5, 1.55, [dict(t="db8 and sym8 are within about 0.2 dB, so both were run on every image. db8 is "
                                          "slightly ahead, mainly on salt-and-pepper noise. Haar trails by 0.8 to 2.0 dB.",
                                        size=13)])

    # ---------------------------------------------------------------- limitations (template slide style)
    s = deck.reuse("limits")
    full = [p for p in list(body_of(s).text_frame.paragraphs)[1:] if len(p.runs) >= 2 and p.text.strip()]
    for p, (a, b) in zip(full, [
        ("Only 17 real-noise pairs – ", "the averaged reference is not truly noise-free, and synthetic noise is not "
                                        "real speckle."),
        ("Best setting chosen with the reference – ", "an optimistic choice, though leave-one-dataset-out picks the "
                                                      "same one. Level 4 is the edge of the tested range."),
        ("MSBTD is not a blind comparison – ", "its dictionary was trained on the same averaged image.")]):
        set_runs(p, [a, b])
    deck.heading(s, "Limitations")

    # ---------------------------------------------------------------- 23 conclusion
    s = deck.new("Conclusion & Future Scope", body=True)
    tf = body_of(s).text_frame
    for i, c in enumerate([
        f"On real OCT noise the best fixed DWT reaches {best:.2f} dB, only +{best - g2:.2f} dB over a Gaussian filter",
        "Decomposition level and soft thresholding matter; the wavelet family matters little",
        "On average DWT wins for Gaussian and Poisson noise on all three databases",
        "Simple filters win for speckle and salt-and-pepper noise",
        "db8 and sym8 are within about 0.2 dB, with db8 slightly ahead",
        "Future scope: deeper levels, blind threshold selection, real paired databases, undecimated or curvelet "
        "transforms"]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(12)
        r = p.add_run()
        r.text = c
        r.font.size = Pt(24)

    # ---------------------------------------------------------------- references, numbered as in the paper
    groups = [(0, 15), (15, len(refs))]
    for n, (lo, hi) in enumerate(groups, 1):
        s = deck.new(f"References ({n}/{len(groups)})", body=True)
        tf = body_of(s).text_frame
        for i in range(lo, hi):
            p = tf.paragraphs[0] if i == lo else tf.add_paragraph()
            p.space_before = Pt(0)
            p.space_after = Pt(2)
            pPr = p._p.get_or_add_pPr()
            pPr.set("marL", str(int(Inches(0.6))))
            pPr.set("indent", str(-int(Inches(0.6))))
            pPr.insert_element_before(pPr.makeelement(qn("a:buNone"), {}), "a:tabLst", "a:defRPr", "a:extLst")
            for t_, italic in [(f"[{i + 1}]	", False)] + refs[i][1]:
                r = p.add_run()
                r.text = t_
                r.font.size = Pt(11)
                r.font.italic = italic

    # ---------------------------------------------------------------- 25 thank you (template slide)
    s = deck.reuse("thanks")
    # as edited by hand by the student: no subtitle line, "Thank You" moved down
    tb = next(sh for sh in s.shapes if sh.name == "TextBox 4")
    tb._element.getparent().remove(tb._element)
    ty = next(sh for sh in s.shapes if sh.has_text_frame and "Thank" in sh.text_frame.text)
    ty.left, ty.top, ty.width, ty.height = ty.left, ty.top + Inches(0.467), ty.width, ty.height

    deck.finish()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--template", required=True)
    ap.add_argument("--out", default=str(ROOT / "report_workspace" / "presentation" / "OCT_Wavelet_Denoising_Presentation.pptx"))
    a = ap.parse_args()
    deck = Deck(Path(a.template))
    build(deck, load_data())
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():  # the deck may have been edited in PowerPoint since the last build: keep a copy
        bak = out.parent / "backups" / f"{out.stem}_{datetime.now():%Y%m%d_%H%M%S}.pptx"
        bak.parent.mkdir(exist_ok=True)
        shutil.copy2(out, bak)
        print("previous deck kept at", bak)
    deck.prs.save(str(out))
    print("saved", out, "slides:", len(deck.prs.slides._sldIdLst))


if __name__ == "__main__":
    main()
