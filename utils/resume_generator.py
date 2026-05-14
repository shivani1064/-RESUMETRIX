import re


# Shared regexes used by both the PDF and DOCX renderers.
_LINK_RE = re.compile(
    r"(?P<email>[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})"
    r"|(?P<url>(?:https?://)?(?:[A-Za-z0-9\-]+\.)+(?:com|in|io|org|net|dev|co|ai|me)"
    r"(?:/[A-Za-z0-9\-_./?#=&%]*)?)",
    re.IGNORECASE,
)
_DATE_HINT_RE = re.compile(
    r"\b(20\d{2}|19\d{2}|Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec|Present)\b",
    re.IGNORECASE,
)


def create_pdf_resume(content, filename="optimized_resume.pdf"):
    """
    Render a single-page LaTeX-classic resume:
      - Times serif font
      - Centered name + ⋄-separated contact line
      - Section headers (ALL CAPS) with a thin rule extending to the right margin
      - Two-column rows: "left || right" (right italic, right-aligned)
                         "left :: right" (left bold, right plain)
      - Bullets indented with • marker
    Remains ATS-safe (single column flow, standard fonts, real text).
    """
    return _render_pdf_latex_style(content, filename)


def _render_pdf_latex_style(content, filename):
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib.units import inch
    from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT, TA_JUSTIFY
    from reportlab.lib.colors import black
    from reportlab.pdfbase.pdfmetrics import stringWidth
    from xml.sax.saxutils import escape as _xml_escape

    def _esc(s):
        return _xml_escape(s, {'"': "&quot;", "'": "&#39;"})

    LINK_RE = _LINK_RE

    def _linkify(text):
        """Escape `text` for ReportLab and wrap emails/URLs in <a href='…'> tags."""
        out = []
        last = 0
        for m in LINK_RE.finditer(text):
            out.append(_esc(text[last:m.start()]))
            token = m.group(0)
            if m.group("email"):
                href = f"mailto:{token}"
            else:
                href = token if token.lower().startswith("http") else f"https://{token}"
            out.append(
                f'<a href="{_esc(href)}" color="#0563C1"><u>{_esc(token)}</u></a>'
            )
            last = m.end()
        out.append(_esc(text[last:]))
        return "".join(out)

    PAGE_W, _PAGE_H = letter
    L_MARGIN = R_MARGIN = 0.5 * inch
    CONTENT_W = PAGE_W - L_MARGIN - R_MARGIN  # 7.5"

    doc = SimpleDocTemplate(
        filename, pagesize=letter,
        topMargin=0.4 * inch, bottomMargin=0.4 * inch,
        leftMargin=L_MARGIN, rightMargin=R_MARGIN,
    )

    name_style = ParagraphStyle(
        "Name", fontName="Times-Bold", fontSize=16,
        alignment=TA_CENTER, textColor=black, leading=19, spaceAfter=1,
    )
    contact_style = ParagraphStyle(
        "Contact", fontName="Times-Roman", fontSize=10,
        alignment=TA_CENTER, textColor=black, leading=12, spaceAfter=2,
    )
    body_style = ParagraphStyle(
        "Body", fontName="Times-Roman", fontSize=10,
        alignment=TA_JUSTIFY, textColor=black, leading=12, spaceAfter=2,
    )
    bullet_style = ParagraphStyle(
        "Bullet", fontName="Times-Roman", fontSize=10,
        alignment=TA_JUSTIFY, textColor=black, leftIndent=14,
        bulletIndent=2, leading=12, spaceAfter=1,
    )
    right_italic = ParagraphStyle(
        "RightItalic", fontName="Times-Italic", fontSize=10,
        alignment=TA_RIGHT, textColor=black, leading=12.5,
    )
    right_plain = ParagraphStyle(
        "Right", fontName="Times-Roman", fontSize=10,
        alignment=TA_RIGHT, textColor=black, leading=12.5,
    )
    left_bold = ParagraphStyle(
        "LeftBold", fontName="Times-Bold", fontSize=10,
        alignment=TA_LEFT, textColor=black, leading=12.5,
    )

    def section_header(text):
        # Single full-width rule beneath the title — every section header
        # gets an identical line spanning the entire content width so the
        # underlines align perfectly across the page.
        t = Table([[text]], colWidths=[CONTENT_W], rowHeights=[14])
        t.setStyle(TableStyle([
            ("FONT", (0, 0), (0, 0), "Times-Bold", 11),
            ("TEXTCOLOR", (0, 0), (0, 0), black),
            ("LINEBELOW", (0, 0), (-1, 0), 0.5, black),
            ("VALIGN", (0, 0), (-1, -1), "BOTTOM"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
        ]))
        return t

    DATE_HINT_RE = _DATE_HINT_RE

    def two_col(left_text, right_text, *, kind):
        """kind ∈ {'doublepipe', 'doublecolon'}.

        For 'doublepipe' rows we auto-pick the column split:
          - if the right side looks like a date  → narrow right, wide left
          - otherwise (tech stack, etc.)         → balanced
        """
        if kind == "doublecolon":
            left_frac = 0.28
            left_p = Paragraph(_esc(left_text), left_bold)
            right_p = Paragraph(_esc(right_text), body_style)
        else:
            looks_like_date = bool(DATE_HINT_RE.search(right_text)) and len(right_text) <= 30
            if looks_like_date:
                left_frac = 0.78          # narrow right for dates
            elif len(right_text) > 40:
                left_frac = 0.45          # long tech stack → give right column more room
            else:
                left_frac = 0.55
            left_p = Paragraph(f"<b>{_esc(left_text)}</b>", body_style)
            right_p = Paragraph(_esc(right_text), right_italic)
        lw = CONTENT_W * left_frac
        rw = CONTENT_W - lw
        t = Table([[left_p, right_p]], colWidths=[lw, rw])
        t.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("TOPPADDING", (0, 0), (-1, -1), 1),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
        ]))
        return t

    lines = [ln.rstrip() for ln in content.split("\n")]
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()

    story = []
    consumed = 0

    # Name + centered contact line(s)
    if lines:
        story.append(Paragraph(_esc(lines[0].strip()), name_style))
        consumed = 1
        while consumed < len(lines):
            cl = lines[consumed].strip()
            if not cl:
                break
            is_section = cl.isupper() and 2 < len(cl) < 60 and not cl.startswith(("•", "-", "*"))
            if is_section:
                break
            if any(t in cl for t in ("@", "⋄", "|", ".com")) or sum(c.isdigit() for c in cl) >= 5:
                story.append(Paragraph(_linkify(cl), contact_style))
                consumed += 1
            else:
                break
        story.append(Spacer(1, 2))

    for raw in lines[consumed:]:
        line = raw.strip()
        if not line:
            story.append(Spacer(1, 3))
            continue
        if set(line) <= {"=", "-", "—", "–", "_", " "}:
            continue

        is_section = line.isupper() and 2 < len(line) < 60 and not line.startswith(("•", "-", "*"))
        if is_section:
            story.append(section_header(line))
            continue

        if line.startswith(("•", "-", "*")):
            clean = line.lstrip("•-* ").strip()
            story.append(Paragraph(f"• {_esc(clean)}", bullet_style))
            continue

        if "||" in line:
            left, right = (p.strip() for p in line.split("||", 1))
            story.append(two_col(left, right, kind="doublepipe"))
            continue

        if "::" in line:
            left, right = (p.strip() for p in line.split("::", 1))
            story.append(two_col(left, right, kind="doublecolon"))
            continue

        story.append(Paragraph(_esc(line), body_style))

    doc.build(story)
    return filename


def create_docx_resume(content, filename="optimized_resume.docx"):
    """
    Render a single-page LaTeX-classic Word resume:
      - Times New Roman, centered name + ⋄-separated contact line
      - Section headers (ALL CAPS) with a bottom border (approximation of
        the right-extending rule used in LaTeX templates)
      - Two-column rows for "left || right" and "left :: right" via 1-row tables
      - Indented bullets
    Stays single-column and ATS-friendly.
    """
    from docx import Document
    from docx.shared import Pt, RGBColor, Inches
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement

    BLACK = RGBColor(0, 0, 0)
    LINK_BLUE = "0563C1"

    LINK_RE = _LINK_RE

    def _add_hyperlink(paragraph, text, url, *, size=10):
        """Insert a clickable hyperlink run into `paragraph`."""
        rels = paragraph.part
        r_id = rels.relate_to(
            url,
            "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
            is_external=True,
        )
        hyperlink = OxmlElement("w:hyperlink")
        hyperlink.set(qn("r:id"), r_id)

        new_run = OxmlElement("w:r")
        rPr = OxmlElement("w:rPr")

        rFonts = OxmlElement("w:rFonts")
        rFonts.set(qn("w:ascii"), "Times New Roman")
        rFonts.set(qn("w:hAnsi"), "Times New Roman")
        rPr.append(rFonts)

        sz = OxmlElement("w:sz")
        sz.set(qn("w:val"), str(size * 2))
        rPr.append(sz)

        c = OxmlElement("w:color")
        c.set(qn("w:val"), LINK_BLUE)
        rPr.append(c)

        u = OxmlElement("w:u")
        u.set(qn("w:val"), "single")
        rPr.append(u)

        new_run.append(rPr)

        t = OxmlElement("w:t")
        t.text = text
        t.set(qn("xml:space"), "preserve")
        new_run.append(t)

        hyperlink.append(new_run)
        paragraph._p.append(hyperlink)

    def _add_linkified(paragraph, text, *, size=10):
        """Add `text` to paragraph, converting emails/URLs into clickable links."""
        last = 0
        for m in LINK_RE.finditer(text):
            if m.start() > last:
                _styled_run(paragraph, text[last:m.start()], size=size)
            token = m.group(0)
            if m.group("email"):
                href = f"mailto:{token}"
            else:
                href = token if token.lower().startswith("http") else f"https://{token}"
            _add_hyperlink(paragraph, token, href, size=size)
            last = m.end()
        if last < len(text):
            _styled_run(paragraph, text[last:], size=size)

    def _set_bottom_border(paragraph, sz="6", color="000000"):
        pPr = paragraph._p.get_or_add_pPr()
        pBdr = OxmlElement("w:pBdr")
        bottom = OxmlElement("w:bottom")
        bottom.set(qn("w:val"), "single")
        bottom.set(qn("w:sz"), sz)
        bottom.set(qn("w:space"), "1")
        bottom.set(qn("w:color"), color)
        pBdr.append(bottom)
        pPr.append(pBdr)

    def _styled_run(paragraph, text, *, size=10, bold=False, italic=False, color=BLACK):
        r = paragraph.add_run(text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = color
        return r

    DATE_HINT_RE = _DATE_HINT_RE

    def _two_col_row(left, right, *, kind):
        if kind == "doublecolon":
            left_w, right_w = Inches(2.1), Inches(5.4)
            left_bold, right_align, right_italic = True, WD_ALIGN_PARAGRAPH.LEFT, False
        else:
            looks_like_date = bool(DATE_HINT_RE.search(right)) and len(right) <= 30
            if looks_like_date:
                left_w, right_w = Inches(5.85), Inches(1.65)
            elif len(right) > 40:
                left_w, right_w = Inches(3.4), Inches(4.1)   # long tech stack
            else:
                left_w, right_w = Inches(4.1), Inches(3.4)
            left_bold, right_align, right_italic = True, WD_ALIGN_PARAGRAPH.RIGHT, True

        table = doc.add_table(rows=1, cols=2)
        table.autofit = False
        table.columns[0].width = left_w
        table.columns[1].width = right_w
        cell_l, cell_r = table.cell(0, 0), table.cell(0, 1)
        cell_l.width = left_w
        cell_r.width = right_w

        pl = cell_l.paragraphs[0]
        pl.paragraph_format.space_after = Pt(1)
        _styled_run(pl, left, size=10, bold=left_bold)

        pr = cell_r.paragraphs[0]
        pr.paragraph_format.space_after = Pt(1)
        pr.alignment = right_align
        _styled_run(pr, right, size=10, italic=right_italic)

    doc = Document()

    for section in doc.sections:
        section.top_margin = Inches(0.4)
        section.bottom_margin = Inches(0.4)
        section.left_margin = Inches(0.5)
        section.right_margin = Inches(0.5)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(10)

    lines = [ln.rstrip() for ln in content.split("\n")]
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()

    consumed = 0

    if lines:
        # Name
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0)
        _styled_run(p, lines[0].strip(), size=16, bold=True)
        consumed = 1

        # One or two contact lines (centered)
        while consumed < len(lines):
            cl = lines[consumed].strip()
            if not cl:
                break
            is_section = cl.isupper() and 2 < len(cl) < 60 and not cl.startswith(("•", "-", "*"))
            if is_section:
                break
            if any(t in cl for t in ("@", "⋄", "|", ".com")) or sum(c.isdigit() for c in cl) >= 5:
                pc = doc.add_paragraph()
                pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
                pc.paragraph_format.space_after = Pt(2)
                _add_linkified(pc, cl, size=10)
                consumed += 1
            else:
                break

    for raw in lines[consumed:]:
        line = raw.strip()

        if not line:
            empty = doc.add_paragraph()
            empty.paragraph_format.space_after = Pt(0)
            continue
        if set(line) <= {"=", "-", "—", "–", "_", " "}:
            continue

        is_section = line.isupper() and 2 < len(line) < 60 and not line.startswith(("•", "-", "*"))
        if is_section:
            ps = doc.add_paragraph()
            ps.paragraph_format.space_before = Pt(6)
            ps.paragraph_format.space_after = Pt(1)
            _styled_run(ps, line, size=11, bold=True)
            _set_bottom_border(ps)
            continue

        if line.startswith(("•", "-", "*")):
            clean = line.lstrip("•-* ").strip()
            pb = doc.add_paragraph()
            pb.paragraph_format.left_indent = Inches(0.2)
            pb.paragraph_format.space_after = Pt(1)
            pb.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            _styled_run(pb, f"• {clean}", size=10)
            continue

        if "||" in line:
            left, right = (s.strip() for s in line.split("||", 1))
            _two_col_row(left, right, kind="doublepipe")
            continue

        if "::" in line:
            left, right = (s.strip() for s in line.split("::", 1))
            _two_col_row(left, right, kind="doublecolon")
            continue

        pn = doc.add_paragraph()
        pn.paragraph_format.space_after = Pt(1)
        pn.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        _styled_run(pn, line, size=10)

    doc.save(filename)
    return filename
