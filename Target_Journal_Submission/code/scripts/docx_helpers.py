"""python-docx helpers: A4 single-column manuscript with line numbering, page numbers, captions, native Word equations (OMML), tables from DataFrames."""
import copy, re
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls
from docx.shared import Pt, Cm, RGBColor

M = 'xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'

def new_document(font="Times New Roman", size=12, line_spacing=1.5, line_numbers=True):
    d = Document(); s = d.sections[0]; s.page_height, s.page_width = Cm(29.7), Cm(21.0)
    for a in ("left_margin", "right_margin", "top_margin", "bottom_margin"): setattr(s, a, Cm(2.5))
    st = d.styles["Normal"]; st.font.name = font; st.font.size = Pt(size); st.element.rPr.rFonts.set(qn("w:eastAsia"), font)
    st.paragraph_format.line_spacing = line_spacing; st.paragraph_format.space_after = Pt(6)
    for n, sz in (("Heading 1", 14), ("Heading 2", 12), ("Heading 3", 12)):
        h = d.styles[n]; h.font.name = font; h.font.size = Pt(sz); h.font.bold = True; h.font.color.rgb = RGBColor(0, 0, 0); h.element.rPr.rFonts.set(qn("w:eastAsia"), font)
        h.paragraph_format.space_before = Pt(12); h.paragraph_format.space_after = Pt(6); h.paragraph_format.keep_with_next = True
    d.styles["Heading 3"].font.italic = True
    if line_numbers:
        ln = OxmlElement("w:lnNumType"); ln.set(qn("w:countBy"), "1"); ln.set(qn("w:restart"), "continuous"); s._sectPr.append(ln)
    footer = s.footer.paragraphs[0]; footer.alignment = WD_ALIGN_PARAGRAPH.CENTER; _field(footer, "PAGE")
    return d

def _field(par, code):
    r = par.add_run(); f1 = OxmlElement("w:fldChar"); f1.set(qn("w:fldCharType"), "begin"); it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = code
    f2 = OxmlElement("w:fldChar"); f2.set(qn("w:fldCharType"), "end"); r._r.append(f1); r._r.append(it); r._r.append(f2)

def para(d, text, bold=False, italic=False, align=None, size=None, style=None, keep=False, spacing=None):
    p = d.add_paragraph(style=style)
    _rich(p, text, bold, italic, size)
    if align == "center": p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if align == "justify": p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if keep: p.paragraph_format.keep_with_next = True
    if spacing: p.paragraph_format.line_spacing = spacing
    return p

def _rich(p, text, bold=False, italic=False, size=None):
    """Inline markup: **bold**, *italic*, ^{sup}, _{sub}."""
    text = text.replace("`", ""); text = re.sub(r"(τ|Se|FPR|π|π̂)_(s|t)\b", r"\1_{\2}", text)
    for tok in re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*|\^\{[^}]*\}|_\{[^}]*\})", text):
        if not tok: continue
        r = None
        if tok.startswith("**"): r = p.add_run(tok[2:-2]); r.bold = True
        elif tok.startswith("*") and tok.endswith("*") and len(tok) > 2: r = p.add_run(tok[1:-1]); r.italic = True
        elif tok.startswith("^{"): r = p.add_run(tok[2:-1]); r.font.superscript = True
        elif tok.startswith("_{"): r = p.add_run(tok[2:-1]); r.font.subscript = True
        else: r = p.add_run(tok)
        if bold: r.bold = True
        if italic: r.italic = True
        if size: r.font.size = Pt(size)

def heading(d, text, level=1): return d.add_heading(text, level)

def caption(d, label, text, kind="Figure"):
    p = d.add_paragraph(); p.paragraph_format.keep_together = True; p.paragraph_format.line_spacing = 1.15
    r = p.add_run(f"{kind} {label}. "); r.bold = True; r.font.size = Pt(10); r2 = p.add_run(text); r2.font.size = Pt(10); return p

def figure(d, path, width_cm, label, text, alt):
    p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.keep_with_next = True; p.paragraph_format.line_spacing = 1.0
    run = p.add_run(); pic = run.add_picture(path, width=Cm(width_cm))
    docPr = run._r.find(".//" + qn("wp:docPr")); docPr.set("descr", alt); docPr.set("title", f"Figure {label}")
    cp = caption(d, label, text, "Figure")
    ap = d.add_paragraph(); ap.paragraph_format.line_spacing = 1.0; ar = ap.add_run("Alt text: " + alt); ar.italic = True; ar.font.size = Pt(9)

def table_from_df(d, df, label, text, font=8, col_widths=None, landscape_note=None):
    caption(d, label, text, "Table").paragraph_format.keep_with_next = True
    t = d.add_table(rows=1, cols=len(df.columns)); t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.style = "Table Grid"
    for i, c in enumerate(df.columns):
        cell = t.rows[0].cells[i]; cell.text = ""; r = cell.paragraphs[0].add_run(str(c)); r.bold = True; r.font.size = Pt(font)
        sh = parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="E7E6E6"/>'); cell._tc.get_or_add_tcPr().append(sh)
    for _, row in df.iterrows():
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""; r = cells[i].paragraphs[0].add_run("" if v is None else str(v)); r.font.size = Pt(font)
    for row in t.rows:
        trPr = row._tr.get_or_add_trPr(); cs = OxmlElement("w:cantSplit"); trPr.append(cs)
        for c in row.cells:
            for pp in c.paragraphs: pp.paragraph_format.line_spacing = 1.0; pp.paragraph_format.space_after = Pt(0)
    t.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
    if col_widths:
        for row in t.rows:
            for c, w in zip(row.cells, col_widths): c.width = Cm(w)
    d.add_paragraph().paragraph_format.space_after = Pt(2)
    return t

def _mr(text, italic=True):
    sty = "" if italic else '<m:rPr><m:sty m:val="p"/></m:rPr>'
    return f'<m:r>{sty}<w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/></w:rPr><m:t xml:space="preserve">{text}</m:t></m:r>'
def sub(base, s): return f"<m:sSub><m:e>{base}</m:e><m:sub>{s}</m:sub></m:sSub>"
def frac(n, dn): return f"<m:f><m:num>{n}</m:num><m:den>{dn}</m:den></m:f>"
def hat(x): return f'<m:acc><m:accPr><m:chr m:val="&#770;"/></m:accPr><m:e>{x}</m:e></m:acc>'
def delim(x): return f"<m:d><m:e>{x}</m:e></m:d>"

def equation(d, omml_inner, number):
    """Display equation with right-aligned number, in a borderless 2-column table (centre equation, right number)."""
    t = d.add_table(rows=1, cols=2); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    c0, c1 = t.rows[0].cells; c0.width = Cm(14); c1.width = Cm(2)
    p0 = c0.paragraphs[0]; p0.alignment = WD_ALIGN_PARAGRAPH.CENTER; p0.paragraph_format.line_spacing = 1.0
    p0._p.append(parse_xml(f"<m:oMath {M}>{omml_inner}</m:oMath>"))
    p1 = c1.paragraphs[0]; p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT; p1.add_run(f"({number})")
    d.add_paragraph().paragraph_format.space_after = Pt(0)

def page_break(d): d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
