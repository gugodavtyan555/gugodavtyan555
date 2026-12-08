"""Renders a simple, well-typeset ebook PDF from a list of blocks.

Blocks: ("h1", text) chapter title (new page), ("h2", text), ("p", text), ("bullets", [..]), ("steps", [..]),
("tip", text), ("table", header, rows, col_widths_fraction), ("lines", label, n), ("check", [..]), ("pagebreak",).
"""
from reportlab.lib.colors import HexColor, white
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, KeepTogether, ListFlowable, ListItem, PageBreak, PageTemplate,
                                Paragraph, Spacer, Table, TableStyle)

F = "/usr/share/fonts/truetype/dejavu/"
for name, file in (("Body", "DejaVuSans.ttf"), ("Bold", "DejaVuSans-Bold.ttf"), ("Serif", "DejaVuSerif.ttf"),
                   ("SerifBold", "DejaVuSerif-Bold.ttf")):
    pdfmetrics.registerFont(TTFont(name, F + file))
pdfmetrics.registerFontFamily("Body", normal="Body", bold="Bold", italic="Body", boldItalic="Bold")

INK = HexColor("#26323A")
MUTED = HexColor("#7A858C")
LINE = HexColor("#D3DAD6")


def build(path, size, title, subtitle, blocks, accent="#2F7D5B", soft="#E8F3EE", footer=None, art=None, kicker="WORKBOOK"):
    A, S = HexColor(accent), HexColor(soft)
    W, H = size
    st = {
        "p": ParagraphStyle("p", fontName="Serif", fontSize=11, leading=16.5, textColor=INK, spaceAfter=8),
        "h1": ParagraphStyle("h1", fontName="SerifBold", fontSize=24, leading=29, textColor=INK, spaceAfter=14),
        "kick": ParagraphStyle("k", fontName="Bold", fontSize=10, leading=12, textColor=A, spaceAfter=6),
        "h2": ParagraphStyle("h2", fontName="Bold", fontSize=13.5, leading=18, textColor=A, spaceBefore=10, spaceAfter=6),
        "li": ParagraphStyle("li", fontName="Serif", fontSize=11, leading=16, textColor=INK),
        "tip": ParagraphStyle("tip", fontName="Body", fontSize=10.5, leading=15, textColor=INK),
        "cell": ParagraphStyle("c", fontName="Body", fontSize=9.5, leading=12, textColor=INK),
        "head": ParagraphStyle("hd", fontName="Bold", fontSize=9.5, leading=12, textColor=white),
    }
    margin = 62
    fw = W - 2 * margin

    def on_page(c, doc):
        c.saveState()
        c.setFillColor(A)
        c.rect(0, H - 8, W, 8, stroke=0, fill=1)
        c.setFont("Body", 8)
        c.setFillColor(MUTED)
        c.drawString(margin, 30, footer or title)
        c.drawRightString(W - margin, 30, str(doc.page))
        c.restoreState()

    def on_cover(c, doc):
        c.saveState()
        c.setFillColor(A)
        c.rect(0, 0, W, H, stroke=0, fill=1)
        c.setFillColor(HexColor("#FFFFFF"))
        c.setFillAlpha(0.07)
        c.circle(W * 0.92, H * 0.9, W * 0.38, stroke=0, fill=1)
        c.circle(W * 0.05, H * 0.08, W * 0.3, stroke=0, fill=1)
        c.setFillAlpha(1)
        # kicker badge
        c.setFillColor(S)
        c.roundRect(60, H - 110, 150, 28, 14, stroke=0, fill=1)
        c.setFillColor(A)
        c.setFont("Bold", 11)
        c.drawCentredString(135, H - 100, kicker)
        c.setFillColor(white)
        size_ = 44
        words = title.split()
        lines, cur = [], ""
        for w in words:
            if pdfmetrics.stringWidth((cur + " " + w).strip(), "SerifBold", size_) > W - 120:
                lines.append(cur)
                cur = w
            else:
                cur = (cur + " " + w).strip()
        lines.append(cur)
        y = H - 170
        for ln in lines:
            c.setFont("SerifBold", size_)
            c.drawString(60, y, ln)
            y -= 52
        c.setFillColor(S)
        c.setFont("Body", 14)
        y -= 6
        for ln in subtitle.split("\n"):
            c.drawString(60, y, ln)
            y -= 20
        if art:
            art(c, W, H, A, S)
        c.setFillColor(white)
        c.setFont("Bold", 13)
        c.drawString(60, 54, "Penny & Plan")
        c.setFont("Body", 9)
        c.setFillColor(S)
        c.drawString(60, 40, "penny-and-plan.pages.dev")
        c.restoreState()

    doc = BaseDocTemplate(str(path), pagesize=size, title=title, author="Penny & Plan",
                          leftMargin=margin, rightMargin=margin, topMargin=64, bottomMargin=58)
    frame = Frame(margin, 58, fw, H - 122, id="f")
    doc.addPageTemplates([PageTemplate(id="cover", frames=[frame], onPage=on_cover),
                          PageTemplate(id="body", frames=[frame], onPage=on_page)])
    from reportlab.platypus import NextPageTemplate
    story = [NextPageTemplate("body"), PageBreak()]
    chapter = 0
    for b in blocks:
        kind = b[0]
        if kind == "h1":
            if story and not isinstance(story[-1], PageBreak):
                story.append(PageBreak())
            label = b[2] if len(b) > 2 else None
            if label is None:
                chapter += 1
            if label != "":
                story.append(Paragraph((label or f"CHAPTER {chapter}").upper(), st["kick"]))
            story.append(Paragraph(b[1], st["h1"]))
        elif kind == "h2":
            story.append(Paragraph(b[1], st["h2"]))
        elif kind == "p":
            story.append(Paragraph(b[1], st["p"]))
        elif kind in ("bullets", "steps"):
            items = [ListItem(Paragraph(x, st["li"]), leftIndent=16) for x in b[1]]
            story.append(ListFlowable(items, bulletType="1" if kind == "steps" else "bullet", start="1" if kind == "steps" else "•",
                                      bulletFontName="Bold", bulletColor=A, leftIndent=16, spaceAfter=8))
            story.append(Spacer(1, 6))
        elif kind == "tip":
            t = Table([[Paragraph(b[1], st["tip"])]], colWidths=[fw])
            t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), S), ("LEFTPADDING", (0, 0), (-1, -1), 12),
                                   ("RIGHTPADDING", (0, 0), (-1, -1), 12), ("TOPPADDING", (0, 0), (-1, -1), 10),
                                   ("BOTTOMPADDING", (0, 0), (-1, -1), 10), ("LINEBEFORE", (0, 0), (0, -1), 4, A)]))
            story += [Spacer(1, 4), t, Spacer(1, 10)]
        elif kind == "table":
            _k, header, rows, fr = b
            data = [[Paragraph(h, st["head"]) for h in header]] + [[Paragraph(str(x), st["cell"]) for x in r] for r in rows]
            heights = [None] + [24 if all(str(x) == "" for x in r[1:]) else None for r in rows]
            t = Table(data, colWidths=[fw * f for f in fr], repeatRows=1, rowHeights=heights)
            t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), A), ("GRID", (0, 0), (-1, -1), 0.6, LINE),
                                   ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 6),
                                   ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                                   ("ROWBACKGROUNDS", (0, 1), (-1, -1), [white, HexColor("#F7F9F8")])]))
            story += [t, Spacer(1, 12)]
        elif kind == "lines":
            _k, label, n = b
            rows = [[Paragraph(f"<b>{label}</b>", st["cell"])]] + [[""] for _ in range(n)]
            t = Table(rows, colWidths=[fw], rowHeights=[18] + [24] * n)
            t.setStyle(TableStyle([("LINEBELOW", (0, 1), (-1, -1), 0.6, LINE)]))
            story += [KeepTogether(t), Spacer(1, 10)]
        elif kind == "check":
            rows = [[Paragraph("☐", ParagraphStyle("cb", fontName="Body", fontSize=13, textColor=A)), Paragraph(x, st["li"])] for x in b[1]]
            t = Table(rows, colWidths=[22, fw - 22])
            t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
            story += [t, Spacer(1, 8)]
        elif kind == "pagebreak":
            story.append(PageBreak())
    doc.build(story)
    return doc.page
