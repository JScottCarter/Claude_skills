"""Multi-page PDF helpers. Stops the table failures found in real builds."""
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.styles import ParagraphStyle as PS
from reportlab.lib.colors import HexColor, white
from reportlab.pdfbase.pdfmetrics import stringWidth as sw
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table,
                                TableStyle, KeepTogether, Image)
W, H = letter; LM = RM = 0.75 * inch; PW = W - LM - RM - 12   # frames pad 6pt per side
PAD = 7; MARGIN = 5     # 5pt spare stops one-character wraps after font rounding
class Theme:
    def __init__(s, primary='#1a3a5c', accent='#c0392b', tint='#f2f5fb', ink='#1f2937'):
        s.p, s.a, s.t, s.i = map(HexColor, (primary, accent, tint, ink))
        s.body = PS('b', fontName='Helvetica', fontSize=10.5, leading=15, textColor=s.i, spaceAfter=7)
        s.h1 = PS('h1', fontName='Helvetica-Bold', fontSize=17, leading=21, textColor=s.p, spaceBefore=6, spaceAfter=7, keepWithNext=1)
        s.h2 = PS('h2', fontName='Helvetica-Bold', fontSize=12, leading=15, textColor=s.p, spaceBefore=6, spaceAfter=4, keepWithNext=1)
        s.title = PS('t', fontName='Helvetica-Bold', fontSize=27, leading=32, textColor=s.p, spaceAfter=10)
        s.sub = PS('s', parent=s.body, fontSize=13, leading=18)
        s.cell = PS('c', fontName='Helvetica', fontSize=9.5, leading=12.5, textColor=s.i)
        s.head = PS('hd', fontName='Helvetica-Bold', fontSize=9.5, leading=12.5, textColor=white)
def para(t, th): return Paragraph(str(t), th.body)
def validate_columns(name, rows, widths, font='Helvetica', size=9.5, bold='Helvetica-Bold'):
    """Measure the worst case in every column before building. Header must fit on one line;
    the longest single word in a body cell must fit, or it breaks mid-word."""
    if abs(sum(widths) - PW) > 1: raise ValueError(f'{name}: widths sum to {sum(widths):.0f}, page is {PW:.0f}')
    errs = []
    for c, w in enumerate(widths):
        budget = w - 2 * PAD - MARGIN
        hw = sw(str(rows[0][c]), bold, size)
        if hw > budget: errs.append(f'col {c} header "{rows[0][c]}" {hw:.0f}pt > {budget:.0f}pt')
        for r in rows[1:]:
            for word in str(r[c]).replace('<b>', '').replace('</b>', '').split():
                ww = sw(word, font, size)
                if ww > budget: errs.append(f'col {c} word "{word}" {ww:.0f}pt > {budget:.0f}pt')
    if errs: raise ValueError(f'{name}: ' + '; '.join(errs))
def grid(name, rows, widths, th):
    """rows[0] is the header. Validates, wraps every cell as a Paragraph, repeats header across pages."""
    if any(len(r) != len(widths) for r in rows): raise ValueError(f'{name}: row length differs from widths')
    validate_columns(name, rows, widths)
    data = [[Paragraph(str(c), th.head) for c in rows[0]]] + [[Paragraph(str(c), th.cell) for c in r] for r in rows[1:]]
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), th.p), ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), PAD), ('RIGHTPADDING', (0, 0), (-1, -1), PAD),
        ('TOPPADDING', (0, 0), (-1, -1), 5), ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [white, th.t]), ('LINEBELOW', (0, 0), (-1, -1), .3, HexColor('#c8d3e0'))]))
    return t
def card(flowables, th, width=PW, accent=None, pad=13):
    """One-column card. Inner content must be sized to width - 2*pad, or text escapes the box."""
    t = Table([[flowables]], colWidths=[width])   # data > row > cell > stacked list
    t.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), th.t), ('LINEABOVE', (0, 0), (-1, 0), 3, accent or th.a),
        ('LEFTPADDING', (0, 0), (-1, -1), pad), ('RIGHTPADDING', (0, 0), (-1, -1), pad),
        ('TOPPADDING', (0, 0), (-1, -1), pad - 2), ('BOTTOMPADDING', (0, 0), (-1, -1), pad - 4)]))
    return KeepTogether([t, Spacer(1, 10)])
def card_row(left, right, th, gap=10):
    half = (PW - gap) / 2
    t = Table([[left, '', right]], colWidths=[half, gap, half])
    t.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP'), ('BACKGROUND', (0, 0), (0, 0), th.t), ('BACKGROUND', (2, 0), (2, 0), th.t),
        ('LEFTPADDING', (0, 0), (-1, -1), 11), ('RIGHTPADDING', (0, 0), (-1, -1), 11),
        ('LEFTPADDING', (1, 0), (1, 0), 0), ('RIGHTPADDING', (1, 0), (1, 0), 0),
        ('TOPPADDING', (0, 0), (-1, -1), 9), ('BOTTOMPADDING', (0, 0), (-1, -1), 7)]))
    return KeepTogether([t, Spacer(1, 10)])
def build(path, story, th, footer):
    def deco(c, d):
        c.setFont('Helvetica', 8); c.setFillColor(HexColor('#5a6a7a'))
        c.drawString(LM, 28, footer[:90]); c.drawRightString(W - RM, 28, f'Page {d.page}')
    SimpleDocTemplate(path, pagesize=letter, leftMargin=LM, rightMargin=RM, topMargin=.7 * inch,
                      bottomMargin=.7 * inch, title=footer).build(story, onFirstPage=deco, onLaterPages=deco)
