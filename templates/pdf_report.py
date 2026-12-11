"""Reusable brand kit for the 5–6 page project PDF reports (datatrenddynamics.com).

Brand: background #0A0A0A, accent electric cyan #00FBFB, IBM Plex Sans (text) + JetBrains Mono (labels/code).
Fonts live in templates/fonts (SIL OFL 1.1, licence files alongside).

Usage (from a project build script):
    import sys; sys.path.insert(0, str(REPO / "templates"))
    import pdf_report as R
    doc = R.Doc(out_path, title="...", footer="Project 01 · ...")
    story = [R.h1("..."), R.p("..."), R.kpis([...]), R.table(rows), R.fig(png_path, width_mm=170), R.PageBreak()]
    doc.build(story)
    # matplotlib charts in the same style:  R.mpl_style(); fig, ax = plt.subplots(); ...; R.save_fig(fig, path)
"""
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, Image, KeepTogether, PageBreak, PageTemplate, Paragraph,
                                Spacer, Table, TableStyle)

FONTS = Path(__file__).resolve().parent / "fonts"
BG, PANEL, LINE = "#0A0A0A", "#15181D", "#2A2F36"
ACCENT, AMBER, RED, GREEN = "#00FBFB", "#FFB000", "#FF5C5C", "#3DDC97"
TEXT, MUTED, GREY = "#E8EAED", "#9AA0A6", "#5F6368"

for name, file in [("Plex", "IBMPlexSans-Regular"), ("Plex-Bold", "IBMPlexSans-Bold"), ("Plex-Semi", "IBMPlexSans-SemiBold"),
                   ("Plex-Italic", "IBMPlexSans-Italic"), ("Mono", "JetBrainsMono-Regular"), ("Mono-Bold", "JetBrainsMono-Bold")]:
    pdfmetrics.registerFont(TTFont(name, str(FONTS / f"{file}.ttf")))
pdfmetrics.registerFontFamily("Plex", normal="Plex", bold="Plex-Bold", italic="Plex-Italic", boldItalic="Plex-Bold")

W, H = A4
MARGIN = 16 * mm
CONTENT_W = W - 2 * MARGIN


def _s(name, **kw):
    base = dict(fontName="Plex", fontSize=9.5, leading=13.5, textColor=colors.HexColor(TEXT), alignment=TA_LEFT)
    base.update(kw)
    return ParagraphStyle(name, **base)


S = {
    "kicker": _s("kicker", fontName="Mono", fontSize=8, leading=10, textColor=colors.HexColor(ACCENT)),
    "h1": _s("h1", fontName="Plex-Bold", fontSize=19, leading=24, spaceAfter=4),
    "h2": _s("h2", fontName="Plex-Semi", fontSize=12.5, leading=16, spaceBefore=8, spaceAfter=3, textColor=colors.HexColor(ACCENT)),
    "p": _s("p", spaceAfter=4),
    "small": _s("small", fontSize=8, leading=11, textColor=colors.HexColor(MUTED)),
    "big": _s("big", fontName="Plex-Semi", fontSize=12.5, leading=17, spaceAfter=6),
    "cell": _s("cell", fontSize=8.3, leading=10.8),
    "cellh": _s("cellh", fontName="Mono-Bold", fontSize=7.4, leading=9.5, textColor=colors.HexColor(MUTED)),
    "kpi_v": _s("kpi_v", fontName="Plex-Bold", fontSize=18, leading=21, textColor=colors.HexColor(ACCENT)),
    "kpi_l": _s("kpi_l", fontSize=7.8, leading=10, textColor=colors.HexColor(MUTED)),
}


def _mono(t):
    """JetBrains Mono has no ₹ glyph: draw ₹ in Plex inside Mono text."""
    return str(t).replace("₹", "<font name='Plex-Semi'>₹</font>")


def kicker(t): return Paragraph(_mono(t.upper()), S["kicker"])
def h1(t): return Paragraph(t, S["h1"])
def h2(t): return Paragraph(t, S["h2"])
def p(t, style="p"): return Paragraph(t, S[style])
def small(t): return Paragraph(t, S["small"])
def gap(h_mm=3): return Spacer(1, h_mm * mm)


def bullets(items, style="p"):
    return [Paragraph(f"<font color='{ACCENT}'>•</font>&nbsp; {t}", _s(f"b_{style}", parent=S[style], leftIndent=10,
                                                                           firstLineIndent=-10, spaceAfter=2.5)) for t in items]


def kpis(items, cols=None):
    """items = [(value, label), ...] → row of tiles."""
    cols = cols or len(items)
    cells = [[Paragraph(v, S["kpi_v"]), Paragraph(l, S["kpi_l"])] for v, l in items]
    w = CONTENT_W / cols
    t = Table([[Table([[c[0]], [c[1]]], colWidths=[w - 8]) for c in cells]], colWidths=[w] * cols)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(PANEL)),
                           ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor(LINE)),
                           ("INNERGRID", (0, 0), (-1, -1), 0.6, colors.HexColor(LINE)),
                           ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 6),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 6), ("LEFTPADDING", (0, 0), (-1, -1), 6)]))
    return t


def table(rows, col_widths_mm=None, highlight_rows=(), align_right_from=1):
    """rows[0] = header. Strings become Paragraphs. highlight_rows get the accent colour."""
    data = [[Paragraph(_mono(c), S["cellh"]) for c in rows[0]]]
    for i, r in enumerate(rows[1:], start=1):
        st = _s(f"c{i}", parent=S["cell"], textColor=colors.HexColor(ACCENT if i in highlight_rows else TEXT),
                fontName="Plex-Semi" if i in highlight_rows else "Plex")
        data.append([Paragraph(str(c), st) for c in r])
    cw = [w * mm for w in col_widths_mm] if col_widths_mm else None
    t = Table(data, colWidths=cw, repeatRows=1)
    t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, 0), 0.8, colors.HexColor(ACCENT)),
                           ("LINEBELOW", (0, 1), (-1, -1), 0.4, colors.HexColor(LINE)),
                           ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 3),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 3), ("LEFTPADDING", (0, 0), (-1, -1), 4),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 4)]))
    return t


def callout(html, color=ACCENT):
    t = Table([[Paragraph(html, S["p"])]], colWidths=[CONTENT_W])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(PANEL)),
                           ("LINEBEFORE", (0, 0), (0, -1), 2.5, colors.HexColor(color)),
                           ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                           ("LEFTPADDING", (0, 0), (-1, -1), 9)]))
    return t


def fig(path, width_mm=None, caption=None):
    from PIL import Image as PILImage
    with PILImage.open(path) as im:
        w_px, h_px = im.size
    w = (width_mm * mm) if width_mm else CONTENT_W
    img = Image(str(path), width=w, height=w * h_px / w_px)
    return KeepTogether([img, small(caption)]) if caption else img


def side_by_side(left, right, left_frac=0.5):
    t = Table([[left, right]], colWidths=[CONTENT_W * left_frac, CONTENT_W * (1 - left_frac)])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("RIGHTPADDING", (0, 0), (0, -1), 6)]))
    return t


class Doc:
    def __init__(self, out, title, footer):
        self.out, self.title, self.footer = Path(out), title, footer

    def _page(self, c, d):
        c.saveState()
        c.setFillColor(colors.HexColor(BG)); c.rect(0, 0, W, H, stroke=0, fill=1)
        c.setFillColor(colors.HexColor(ACCENT)); c.rect(0, H - 3, W, 3, stroke=0, fill=1)
        c.setFont("Mono", 7); c.setFillColor(colors.HexColor(MUTED))
        c.drawString(MARGIN, 9 * mm, self.footer)
        c.drawRightString(W - MARGIN, 9 * mm, f"{d.page}")
        c.restoreState()

    def build(self, story):
        self.out.parent.mkdir(parents=True, exist_ok=True)
        d = BaseDocTemplate(str(self.out), pagesize=A4, title=self.title, author="Raj Sharma · datatrenddynamics.com",
                            leftMargin=MARGIN, rightMargin=MARGIN, topMargin=14 * mm, bottomMargin=16 * mm)
        d.addPageTemplates([PageTemplate("p", [Frame(MARGIN, 16 * mm, CONTENT_W, H - 30 * mm, id="f",
                                                     leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)],
                                         onPage=self._page)])
        d.build(story)
        return d


# ---------------- matplotlib in the same brand ----------------
def mpl_style():
    import matplotlib as mpl
    from matplotlib import font_manager
    for f in FONTS.glob("*.ttf"):
        font_manager.fontManager.addfont(str(f))
    mpl.rcParams.update({
        "font.family": "IBM Plex Sans", "font.size": 9, "axes.facecolor": BG, "figure.facecolor": BG,
        "savefig.facecolor": BG, "axes.edgecolor": LINE, "axes.labelcolor": MUTED, "xtick.color": MUTED,
        "ytick.color": MUTED, "text.color": TEXT, "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "grid.color": "#1E2228", "grid.linewidth": 0.6, "axes.titleweight": "bold",
        "axes.titlesize": 10.5, "axes.titlecolor": TEXT, "axes.titlelocation": "left", "legend.frameon": False,
        "legend.fontsize": 8, "axes.axisbelow": True})


def save_fig(fig_obj, path, dpi=220):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    fig_obj.savefig(path, dpi=dpi, bbox_inches="tight")
    import matplotlib.pyplot as plt
    plt.close(fig_obj)
    return path


__all__ = ["Doc", "PageBreak", "KeepTogether", "Spacer", "kicker", "h1", "h2", "p", "small", "gap", "bullets", "kpis",
           "table", "callout", "fig", "side_by_side", "mpl_style", "save_fig", "ACCENT", "AMBER", "RED", "GREEN",
           "GREY", "MUTED", "TEXT", "LINE", "PANEL", "CONTENT_W", "mm"]
