"""One-page PDF engine. The same code measures and draws, so heights cannot drift."""
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.colors import HexColor, white
from reportlab.pdfbase.pdfmetrics import stringWidth as sw
W, H = letter; LM = 27; TOP = H - 30; BOT = 18; PW = W - 2 * LM
MIN_GAP, MAX_GAP = 6, 24   # under 6pt sections merge; over 24pt the page looks scattered
class LayoutError(Exception): pass
def wrap(t, f, z, mw):
    lines, cur = [], ''
    for w in t.split():
        if sw(w, f, z) > mw: raise LayoutError(f'Word too wide for column: "{w}" at {z}pt in {mw:.0f}pt')
        test = f'{cur} {w}'.strip()
        if sw(test, f, z) <= mw: cur = test
        else: lines.append(cur); cur = w
    return lines + [cur] if cur else ['']
class Page:
    def __init__(s, path, ink='#1f2937', accent='#1a3a5c', tint='#f2f5fb', gold='#c8860a'):
        s.c = canvas.Canvas(path, pagesize=letter); s.draw = False; s.rects = []; s.k = 1.0
        s.ink, s.accent, s.tint, s.gold = map(HexColor, (ink, accent, tint, gold))
    def text(s, t, x, y, w, f='Helvetica', z=9.5, lead=None, col=None, align='left'):
        lead = (lead or z * 1.4) * s.k; z *= s.k
        for ln in wrap(t, f, z, w):
            tw = sw(ln, f, z); lx = x + {'left': 0, 'center': (w - tw) / 2, 'right': w - tw}[align]
            if s.draw:
                s.c.setFillColor(col or s.ink); s.c.setFont(f, z); s.c.drawString(lx, y - z, ln)
                s.rects.append((lx, y - z * 1.2, lx + tw, y - z * 0.28, ln))  # descender to cap height
            y -= lead
        return y
    def fill(s, x, y, w, h, col, r=5):
        if s.draw:
            s.c.setFillColor(col); s.c.roundRect(x, y - h, w, h, r, fill=1, stroke=0)
    def measure(s, fn, y=0):
        was, s.draw = s.draw, False
        try: return y - fn(y)
        finally: s.draw = was
def hero(title, sub):
    def sec(p, y):
        # Fit the size that is actually drawn: p.text multiplies by the page scale p.k, so divide it back out.
        # 41 leaves 1pt spare for rounding. 18pt is the smallest headline the McKinsey gate allows.
        # One line if it fits, otherwise two balanced lines so no word is left alone.
        ws = title.split()
        two = min(([' '.join(ws[:i]), ' '.join(ws[i:])] for i in range(1, len(ws))),
                  key=lambda ls: max(sw(l, 'Helvetica-Bold', 18) for l in ls), default=[title])
        fit = lambda ls: next((n for n in range(int(24 * p.k), 17, -1)
                               if all(sw(l, 'Helvetica-Bold', n) <= PW - 41 for l in ls)), None)
        lines, n = next(((ls, fit(ls)) for ls in ([title], two) if fit(ls)), (None, None))
        if n is None: raise LayoutError(f'Headline too long for two lines at 18pt: "{title}"')
        z = n / p.k
        def body(t):
            t -= 16
            for l in lines: t = p.text(l, LM + 20, t, PW - 40, 'Helvetica-Bold', z, z * 1.25, white, 'center')
            return p.text(sub, LM + 20, t - 2, PW - 40, z=10, lead=14, col=HexColor('#d9e2f2'), align='center') - 14
        p.fill(LM, y, PW, p.measure(body), p.accent, 6)
        return body(y)
    return sec
def lead(text):
    return lambda p, y: p.text(text, LM + 6, y, PW - 12, z=10.5, lead=15)
def cards(items, per_row=2, heading=None):
    """items: (title, body). No numbers by default; numbered labels are a structure choice."""
    def sec(p, y):
        if heading: y = p.text(heading, LM, y, PW, 'Helvetica-Bold', 11.5, 15, p.accent) - 4
        gap = 10; cw = (PW - gap * (per_row - 1)) / per_row
        for r in range(0, len(items), per_row):
            row = items[r:r + per_row]
            def one(it, x):
                def b(t):
                    t = p.text(it[0], x + 10, t - 10, cw - 20, 'Helvetica-Bold', 10, 13.5, p.accent) - 3
                    return p.text(it[1], x + 10, t, cw - 20, z=9.25, lead=13) - 9
                return b
            h = max(p.measure(one(it, 0)) for it in row)
            for i, it in enumerate(row):
                x = LM + i * (cw + gap)
                p.fill(x, y, cw, h, p.tint); one(it, x)(y)
            y -= h + (gap if r + per_row < len(items) else 0)
        return y
    return sec
def checklist(heading, items):
    def sec(p, y):
        y = p.text(heading, LM, y, PW, 'Helvetica-Bold', 11.5, 15, p.accent) - 4
        for it in items:
            if p.draw:
                p.c.setFillColor(p.gold); p.c.rect(LM + 2, y - 10, 6.5, 6.5, fill=1, stroke=0)
            y = p.text(it, LM + 15, y, PW - 15, z=9.75, lead=13.5) - 3
        return y
    return sec
def quote(text, who):
    def sec(p, y):
        def body(t):
            t = p.text(text, LM + 20, t - 11, PW - 40, 'Helvetica-BoldOblique', 10.5, 14.5, white, 'center')
            return p.text(who, LM + 20, t - 2, PW - 40, z=8, lead=11, col=HexColor('#d9e2f2'), align='center') - 10
        p.fill(LM, y, PW, p.measure(body), p.accent)
        return body(y)
    return sec
def footer(text):
    return lambda p, y: p.text(text, LM, y, PW, z=7.5, lead=10, col=HexColor('#5a6a7a'), align='center')
def render(path, sections, **theme):
    p = Page(path, **theme); avail, n = TOP - BOT, len(sections)
    # Largest type scale that fits: fills the page without guessing. 0.95 floor keeps 9pt body readable.
    for pct in range(130, 94, -1):
        p.k = pct / 100
        hs = [p.measure(lambda y, s=s: s(p, y), 700) for s in sections]
        need = sum(hs) + MIN_GAP * (n - 1)
        if need <= avail: break
    else:
        raise LayoutError(f'Over by {need - avail:.0f}pt at smallest type. Section heights: {[round(h) for h in hs]}. Cut the weakest section.')
    gap = min(MAX_GAP, (avail - sum(hs)) / max(n - 1, 1))
    p.draw = True; y = TOP
    for sec, h in zip(sections, hs):
        end = sec(p, y)
        if abs((y - end) - h) > .5: raise LayoutError('Measure and draw disagree')
        y -= h + gap
    p.c.save()
    bad = [(a[4], b[4]) for i, a in enumerate(p.rects) for b in p.rects[i + 1:]
           if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]]
    if bad: raise LayoutError(f'{len(bad)} text overlaps, first: {bad[0]}')
    fill = (sum(hs) + gap * (n - 1)) / avail
    print(f'OK {path}: type x{p.k:.2f}, fill {fill:.0%}, gap {gap:.1f}pt, clearance {y + gap - BOT:.0f}pt, {len(p.rects)} lines')
