"""Generate CineRec_Presentation_Final.pptx - 15 slide academic presentation."""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

# ---------------------------------------------------------------------------
# Palette & geometry
# ---------------------------------------------------------------------------
RED = RGBColor(0xFA, 0x32, 0x0A)
TEAL = RGBColor(0x49, 0xAE, 0xA9)
GOLD = RGBColor(0xF5, 0xC5, 0x18)
PURPLE = RGBColor(0x73, 0x5D, 0xD0)
BLUE = RGBColor(0x73, 0xAC, 0xEB)
DARK = RGBColor(0x0F, 0x17, 0x2A)
MID = RGBColor(0x47, 0x55, 0x69)
SOFT = RGBColor(0x64, 0x74, 0x8B)
CARD = RGBColor(0xF1, 0xF5, 0xF9)
CARD2 = RGBColor(0xF8, 0xFA, 0xFC)
BORDER = RGBColor(0xE2, 0xE8, 0xF0)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
DBG = RGBColor(0x0B, 0x11, 0x22)
DCARD = RGBColor(0x15, 0x22, 0x38)
DTEXT = RGBColor(0xE2, 0xE8, 0xF0)

FONT = 'Calibri'
MONO = 'Consolas'

SW = 13.333
SH = 7.5
MG = 0.55
CW = SW - 2 * MG          # content width
CTOP = 1.18
CBOT = 6.95
CH = CBOT - CTOP

ACCENTS = [RED, TEAL, GOLD, PURPLE, BLUE, RED]

prs = Presentation()
prs.slide_width = Inches(SW)
prs.slide_height = Inches(SH)
BLANK = prs.slide_layouts[6]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def new_slide():
    return prs.slides.add_slide(BLANK)


def shape(slide, kind, x, y, w, h, fill=None, line=None, line_w=1.0,
          radius=None):
    s = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    if kind == MSO_SHAPE.ROUNDED_RECTANGLE and radius is not None:
        try:
            s.adjustments[0] = radius
        except Exception:
            pass
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(line_w)
    try:
        s.shadow.inherit = False
    except Exception:
        pass
    return s


def txt(slide, x, y, w, h, items, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
        wrap=True):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = wrap
    tf.vertical_anchor = anchor
    for m in ('margin_left', 'margin_right', 'margin_top', 'margin_bottom'):
        setattr(tf, m, 0)
    first = True
    for item in items:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment = item.get('align', align)
        if item.get('space_before'):
            p.space_before = Pt(item['space_before'])
        if item.get('space_after'):
            p.space_after = Pt(item['space_after'])
        if item.get('line_spacing'):
            p.line_spacing = item['line_spacing']
        runs = item.get('runs') or [item]
        for r in runs:
            run = p.add_run()
            run.text = r.get('text', '')
            f = run.font
            f.name = r.get('font', FONT)
            f.size = Pt(r.get('size', item.get('size', 14)))
            f.bold = r.get('bold', item.get('bold', False))
            f.italic = r.get('italic', item.get('italic', False))
            f.color.rgb = r.get('color', item.get('color', DARK))
    return tb


def card(slide, x, y, w, h, accent=None, fill=CARD, line=BORDER, radius=0.07):
    c = shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h,
              fill=fill, line=line, line_w=1.0, radius=radius)
    if accent:
        shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, y + 0.1, 0.06, h - 0.2,
              fill=accent, radius=0.5)
    return c


def card_title(slide, x, y, w, text, color=DARK, size=13.5):
    txt(slide, x, y, w, 0.32, [{'text': text, 'size': size, 'bold': True,
                                'color': color}])


def bullets(slide, x, y, w, items, size=11.5, gap=5, marker_color=None,
            text_color=DARK, line_spacing=1.0, h=3.5):
    tf_items = []
    for it in items:
        if isinstance(it, tuple):
            body, col = it
        else:
            body, col = it, marker_color
        mcol = col or TEAL
        tf_items.append({
            'runs': [
                {'text': '\u25AA  ', 'color': mcol, 'bold': True,
                 'size': size},
                {'text': body, 'color': text_color, 'size': size},
            ],
            'space_after': gap, 'line_spacing': line_spacing,
        })
    return txt(slide, x, y, w, h, tf_items)


def header(slide, title, accent, subtitle=None, kicker=None):
    shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, MG, 0.40, 0.16, 0.60,
          fill=accent, radius=0.5)
    if kicker:
        txt(slide, MG + 0.30, 0.26, 10.5, 0.26,
            [{'text': kicker.upper(), 'size': 10, 'bold': True,
              'color': accent}])
        ty = 0.52
    else:
        ty = 0.34
    txt(slide, MG + 0.30, ty, 11.5, 0.62,
        [{'text': title, 'size': 26, 'bold': True, 'color': DARK}],
        anchor=MSO_ANCHOR.MIDDLE)
    if subtitle:
        txt(slide, MG + 0.30, 1.02, 11.5, 0.26,
            [{'text': subtitle, 'size': 12, 'color': SOFT}])


def footer(slide, n, accent=TEAL):
    shape(slide, MSO_SHAPE.RECTANGLE, MG, 7.10, CW, 0.016, fill=BORDER)
    txt(slide, MG, 7.16, 7.5, 0.26,
        [{'text': 'Live Movie Recommendation System  |  CineRec', 'size': 9.5,
          'color': SOFT}])
    txt(slide, SW - MG - 1.1, 7.16, 1.1, 0.26,
        [{'text': '%02d' % n, 'size': 10, 'bold': True, 'color': accent,
          'align': PP_ALIGN.RIGHT}])


def badge(slide, x, y, d, label, color, tcol=WHITE, size=13):
    shape(slide, MSO_SHAPE.OVAL, x, y, d, d, fill=color)
    txt(slide, x, y, d, d, [{'text': label, 'size': size, 'bold': True,
                             'color': tcol, 'align': PP_ALIGN.CENTER}],
        anchor=MSO_ANCHOR.MIDDLE)


def play_logo(slide, x, y, d, bg=TEAL, ring=WHITE, tri=WHITE, ring_w=2.0):
    shape(slide, MSO_SHAPE.OVAL, x, y, d, d, fill=bg, line=ring,
          line_w=ring_w)
    tw, th = d * 0.30, d * 0.34
    cx = x + d / 2 + d * 0.03
    cy = y + d / 2
    s = slide.shapes.add_shape(MSO_SHAPE.ISOSCELES_TRIANGLE,
                               Inches(cx - tw / 2), Inches(cy - th / 2),
                               Inches(tw), Inches(th))
    s.rotation = 90
    s.fill.solid()
    s.fill.fore_color.rgb = tri
    s.line.fill.background()
    try:
        s.shadow.inherit = False
    except Exception:
        pass


def flow(slide, x, y, w, h, steps, accents=None, size=10.5):
    n = len(steps)
    gap = 0.42
    bw = (w - (n - 1) * gap) / n
    bx = x
    for i, step in enumerate(steps):
        ac = (accents or [TEAL] * n)[i % len(accents or [TEAL])]
        card(slide, bx, y, bw, h, accent=ac, fill=CARD2, radius=0.14)
        txt(slide, bx + 0.12, y + 0.06, bw - 0.24, h - 0.12,
            [{'text': step, 'size': size, 'bold': True, 'color': DARK,
              'align': PP_ALIGN.CENTER}], anchor=MSO_ANCHOR.MIDDLE,
            wrap=True)
        if i < n - 1:
            txt(slide, bx + bw - 0.02, y, gap, h,
                [{'text': '\u25B6', 'size': 10, 'color': RED,
                  'align': PP_ALIGN.CENTER}], anchor=MSO_ANCHOR.MIDDLE)
        bx += bw + gap


def bar_h(slide, x, y, w, h, frac, color, label, pct):
    shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, fill=CARD,
          line=BORDER, line_w=1.0, radius=0.5)
    shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w * frac, h, fill=color,
          radius=0.5)
    txt(slide, x + 0.12, y, w - 0.24, h,
        [{'runs': [{'text': label, 'size': 10, 'bold': True,
                    'color': DARK if frac < 0.4 else WHITE},
                   {'text': '   ' + pct, 'size': 9, 'color': MID}]}],
        anchor=MSO_ANCHOR.MIDDLE)


def mockup(slide, x, y, w, h, label, accent, kind):
    card(slide, x, y, w, h, accent=accent, fill=DCARD, line=DCARD, radius=0.08)
    # title tab
    shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x + 0.10, y + 0.10, 1.55, 0.30,
          fill=accent, radius=0.5)
    txt(slide, x + 0.10, y + 0.10, 1.55, 0.30,
        [{'text': label, 'size': 9.5, 'bold': True, 'color': WHITE,
          'align': PP_ALIGN.CENTER}], anchor=MSO_ANCHOR.MIDDLE)
    cy = y + 0.52
    cw = w - 0.24
    if kind == 'home':
        # search bar
        shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x + 0.12, cy, cw, 0.24,
              fill=RGBColor(0x22, 0x31, 0x4D), radius=0.5)
        txt(slide, x + 0.26, cy, cw - 0.3, 0.24,
            [{'text': 'Search any movie...', 'size': 8, 'color': SOFT}],
            anchor=MSO_ANCHOR.MIDDLE)
        # hero banner
        shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x + 0.12, cy + 0.34, cw,
              0.5, fill=RGBColor(0x22, 0x31, 0x4D), radius=0.1)
        shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x + 0.12, cy + 0.38, cw * 0.4,
              0.08, fill=GOLD, radius=0.5)
        # poster row
        pw = (cw - 0.4) / 4
        for i in range(4):
            px = x + 0.12 + i * (pw + 0.13)
            shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, px, cy + 1.0, pw, 0.72,
                  fill=RGBColor(0x22, 0x31, 0x4D), radius=0.06)
            shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, px + 0.03, cy + 1.5, pw - 0.06,
                  0.07, fill=RGBColor(0x3A, 0x4D, 0x6E), radius=0.5)
    elif kind == 'detail':
        # poster left
        shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x + 0.12, cy, 1.1, 1.5,
              fill=RGBColor(0x22, 0x31, 0x4D), radius=0.05)
        tx = x + 1.4
        tw = w - 1.4 - 0.14
        shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, tx, cy + 0.04, tw * 0.7, 0.18,
              fill=GOLD, radius=0.5)
        for i in range(3):
            shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, tx, cy + 0.32 + i * 0.16,
                  tw * (0.95 - i * 0.2), 0.06, fill=RGBColor(0x3A, 0x4D, 0x6E),
                  radius=0.5)
        # rating chips
        for i in range(3):
            shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, tx + i * 0.62, cy + 0.9,
                  0.55, 0.22, fill=RGBColor(0x22, 0x31, 0x4D), radius=0.5)
        # buttons
        for i in range(3):
            shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, tx + i * 0.72, cy + 1.3,
                  0.65, 0.26, fill=RGBColor(0x22, 0x31, 0x4D), radius=0.3)
    elif kind == 'dashboard':
        # sidebar
        shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x + 0.12, cy, 0.85, 1.55,
              fill=RGBColor(0x22, 0x31, 0x4D), radius=0.06)
        for i in range(4):
            shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x + 0.2, cy + 0.12 + i * 0.2,
                  0.6, 0.1, fill=RGBColor(0x3A, 0x4D, 0x6E), radius=0.5)
        # stat chips
        cx = x + 1.15
        cwi = (w - 1.15 - 0.3) / 2
        for i in range(2):
            shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, cx, cy + 0.1, cwi, 0.45,
                  fill=RGBColor(0x22, 0x31, 0x4D), radius=0.1)
            shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, cx + 0.1, cy + 0.42,
                  cwi * 0.5, 0.06, fill=accent, radius=0.5)
        for i in range(3):
            shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, cx, cy + 0.7 + i * 0.26,
                  cwi * 1.95, 0.18, fill=RGBColor(0x22, 0x31, 0x4D), radius=0.08)
    else:  # recommendations
        rx = x + 0.12
        rw = w - 0.24
        for i in range(4):
            ry = cy + i * 0.4
            shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, rx, ry, rw, 0.32,
                  fill=RGBColor(0x22, 0x31, 0x4D), radius=0.1)
            shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, rx + 0.1, ry + 0.06, 0.5,
                  0.2, fill=RGBColor(0x3A, 0x4D, 0x6E), radius=0.5)
            shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, rx + 0.7, ry + 0.12,
                  rw * 0.45, 0.07, fill=RGBColor(0x3A, 0x4D, 0x6E), radius=0.5)
            shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, rx + rw - 0.62, ry + 0.06,
                  0.5, 0.2, fill=accent, radius=0.3)
    # bottom label strip
    shape(slide, MSO_SHAPE.RECTANGLE, x + 0.08, y + h - 0.32, w - 0.16, 0.26,
          fill=RGBColor(0x0E, 0x16, 0x28))
    txt(slide, x + 0.08, y + h - 0.32, w - 0.16, 0.26,
        [{'text': label.upper(), 'size': 8, 'bold': True, 'color': DTEXT,
          'align': PP_ALIGN.CENTER}], anchor=MSO_ANCHOR.MIDDLE)


def chip_row(slide, x, y, w, items, accent=TEAL, size=10, gap=0.12, h=0.30):
    n = len(items)
    bw = (w - (n - 1) * gap) / n
    bx = x
    for it in items:
        shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, bx, y, bw, h, fill=CARD,
              line=accent, line_w=1.0, radius=0.5)
        txt(slide, bx + 0.06, y, bw - 0.12, h,
            [{'text': it, 'size': size, 'bold': True, 'color': MID,
              'align': PP_ALIGN.CENTER}], anchor=MSO_ANCHOR.MIDDLE)
        bx += bw + gap


# ---------------------------------------------------------------------------
# SLIDE 1 - Title (dark cinematic)
# ---------------------------------------------------------------------------
s = new_slide()
shape(s, MSO_SHAPE.RECTANGLE, 0, 0, SW, SH, fill=DBG)
shape(s, MSO_SHAPE.OVAL, 10.3, -1.2, 4.2, 4.2, fill=None, line=TEAL, line_w=1.2)
shape(s, MSO_SHAPE.OVAL, 10.9, -0.6, 3.0, 3.0, fill=None, line=BLUE, line_w=1.0)
shape(s, MSO_SHAPE.OVAL, -1.6, 4.8, 3.6, 3.6, fill=None, line=PURPLE, line_w=1.2)
shape(s, MSO_SHAPE.OVAL, -1.0, 5.4, 2.4, 2.4, fill=None, line=GOLD, line_w=1.0)
# film strip top
for i in range(12):
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 0.5 + i * 1.06, 0.35, 0.7, 0.3,
          fill=DCARD, radius=0.2)
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 0.5 + i * 1.06, 0.44, 0.7, 0.08,
          fill=GOLD, radius=0.5)
# film strip bottom
for i in range(12):
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 0.5 + i * 1.06, 7.05, 0.7, 0.3,
          fill=DCARD, radius=0.2)
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 0.5 + i * 1.06, 7.14, 0.7, 0.08,
          fill=TEAL, radius=0.5)

# logo + wordmark
play_logo(s, MG + 0.1, 0.72, 0.62, bg=TEAL, ring=GOLD, tri=WHITE, ring_w=1.6)
txt(s, MG + 0.85, 0.78, 3.0, 0.5,
    [{'runs': [{'text': 'Cine', 'size': 20, 'bold': True, 'color': DTEXT},
               {'text': 'Rec', 'size': 20, 'bold': True, 'color': TEAL}]}])

# kicker
txt(s, MG, 2.15, 12.2, 0.35,
    [{'text': 'FINAL YEAR INTERNSHIP PROJECT  \u2022  WEB APPLICATION + MACHINE LEARNING',
      'size': 12, 'bold': True, 'color': GOLD, 'align': PP_ALIGN.CENTER}])

# main title
txt(s, MG, 2.6, 12.2, 1.9,
    [{'text': 'LIVE MOVIE', 'size': 54, 'bold': True, 'color': DTEXT,
      'align': PP_ALIGN.CENTER, 'line_spacing': 1.02},
     {'text': 'RECOMMENDATION SYSTEM', 'size': 54, 'bold': True,
      'color': RED, 'align': PP_ALIGN.CENTER, 'line_spacing': 1.02}])

shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 5.42, 4.55, 2.5, 0.06, fill=TEAL,
      radius=0.5)

# institution
txt(s, MG, 4.78, 12.2, 0.4,
    [{'text': 'SAL INSTITUTE OF TECHNOLOGY & ENGINEERING RESEARCH', 'size': 17,
      'bold': True, 'color': BLUE, 'align': PP_ALIGN.CENTER}])

# detail panel
panel = shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 3.15, 5.35, 7.03, 1.42,
              fill=DCARD, line=RGBColor(0x2A, 0x3B, 0x5C), line_w=1.2,
              radius=0.12)
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 3.15, 5.35, 0.08, 1.42, fill=RED,
      radius=0.5)
txt(s, 3.55, 5.5, 6.4, 0.34,
    [{'runs': [{'text': 'Prepared by:  ', 'size': 13, 'color': DTEXT},
               {'text': 'Patel Om Hareshkumar', 'size': 13.5, 'bold': True,
                'color': WHITE}]}])
txt(s, 3.55, 5.88, 6.4, 0.34,
    [{'runs': [{'text': 'Enrollment No.:  ', 'size': 13, 'color': DTEXT},
               {'text': '230670142019', 'size': 13.5, 'bold': True,
                'color': WHITE}]}])
txt(s, 3.55, 6.26, 6.4, 0.34,
    [{'runs': [{'text': 'Guided by:  ', 'size': 13, 'color': DTEXT},
               {'text': 'Mr. Raxit Jani', 'size': 13.5, 'bold': True,
                'color': WHITE}]}])

# ---------------------------------------------------------------------------
# SLIDE 2 - Abstract
# ---------------------------------------------------------------------------
s = new_slide()
header(s, 'Abstract', RED, kicker='Overview')
footer(s, 2)

card(s, MG, CTOP, 6.35, 3.05, accent=BLUE)
card_title(s, MG + 0.22, CTOP + 0.14, 5.9, 'Key Features', color=BLUE)
feats = ['Dynamic movie catalog', 'Movie search', 'Movie details',
         'User registration / login', '1\u20135 star movie ratings',
         'Favorites', 'Watchlist', 'Search history', 'Recently viewed',
         'Movie recommendations', 'REST APIs', 'Live movie metadata',
         'Trailer lookup', 'Streaming availability']
f_items = []
for i, f in enumerate(feats):
    f_items.append({'runs': [{'text': '\u25AA  ', 'size': 10.5, 'bold': True,
                              'color': BLUE},
                             {'text': f, 'size': 10.5, 'color': DARK}],
                    'space_after': 3})
txt(s, MG + 0.22, CTOP + 0.5, 3.05, 2.5, f_items[0:7])
txt(s, MG + 3.35, CTOP + 0.5, 2.9, 2.5, f_items[7:14])

card(s, 7.05, CTOP, 5.72, 1.42, accent=PURPLE)
card_title(s, 7.27, CTOP + 0.13, 5.4, 'Hybrid Recommendation Formula',
           color=PURPLE)
bar_h(s, 7.27, CTOP + 0.52, 5.2, 0.26, 0.45, RED, 'Content-Based', '45%')
bar_h(s, 7.27, CTOP + 0.86, 5.2, 0.26, 0.25, PURPLE, 'Collaborative', '25%')
bar_h(s, 7.27, CTOP + 1.20, 5.2, 0.26, 0.30, TEAL, 'Popularity', '30%')

card(s, 7.05, CTOP + 1.58, 5.72, 1.47, accent=TEAL)
card_title(s, 7.27, CTOP + 1.72, 5.4, 'Three Approaches', color=TEAL)
bullets(s, 7.27, CTOP + 2.06, 5.3,
        ['Content-based: TF-IDF + cosine similarity',
         'Collaborative: user-rating matrix + cosine similarity',
         'Popularity: normalized IMDb + Rotten Tomatoes signals'],
        size=10, gap=3, marker_color=TEAL, text_color=MID)

card(s, MG, CTOP + 3.22, 12.23, 0.78, accent=GOLD, fill=CARD2)
txt(s, MG + 0.24, CTOP + 3.36, 11.8, 0.55,
    [{'runs': [{'text': 'Project limitation:  ', 'size': 11, 'bold': True,
                'color': RED},
               {'text': ('bundled database has 1,856 movies but only 1 real '
                         'rating, so the evaluation pipeline uses simulated '
                         'data when real interactions are insufficient.'),
                'size': 11, 'color': MID}], 'line_spacing': 1.05}])

shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, MG, CTOP + 4.18, 12.23, 0.4,
      fill=CARD2, line=BORDER, line_w=1.0, radius=0.12)
txt(s, MG + 0.2, CTOP + 4.18, 11.8, 0.4,
    [{'text': 'PIPELINE', 'size': 10, 'bold': True, 'color': SOFT,
      'align': PP_ALIGN.CENTER}], anchor=MSO_ANCHOR.MIDDLE)
flow(s, MG, CTOP + 4.72, 12.23, 0.62,
     ['Live Data', 'Database', 'Recommendation Engine', 'Hybrid Ranking',
      'User'],
     accents=[BLUE, GOLD, PURPLE, RED, TEAL], size=10.5)

# ---------------------------------------------------------------------------
# SLIDE 3 - List of Figures
# ---------------------------------------------------------------------------
s = new_slide()
header(s, 'List of Figures', TEAL, kicker='Documentation')
footer(s, 3)

figs = [
    ('1', 'System Architecture & Data Flow',
     'Flow from live external data to the recommendation engine and the Flask frontend.', RED),
    ('2', 'Home Page User Interface',
     'Movie search bar, featured movie banner and movie collections.', TEAL),
    ('3', 'Movie Detail Interface',
     'Movie information, rating, favorite, watchlist and streaming actions.', GOLD),
    ('4', 'User Dashboard Interface',
     'Personalized user info, favorites, watchlist and history.', PURPLE),
    ('5', 'Hybrid Recommendation Output',
     'Recommended titles ranked by hybrid recommendation scores.', BLUE),
    ('6', 'Offline Model Evaluation',
     'RMSE, MAE, Accuracy, Precision@10, Recall@10 and F1@10.', RED),
]
cw = (CW - 0.26) / 2
ch2 = (CH - 0.28) / 3
for i, (num, title, desc, ac) in enumerate(figs):
    col = i % 2
    row = i // 2
    x = MG + col * (cw + 0.26)
    y = CTOP + row * (ch2 + 0.14)
    card(s, x, y, cw, ch2, accent=ac)
    badge(s, x + 0.18, y + (ch2 - 0.46) / 2, 0.46, num, ac, size=14)
    txt(s, x + 0.78, y + 0.16, cw - 1.0, 0.36,
        [{'text': title, 'size': 13.5, 'bold': True, 'color': DARK}])
    txt(s, x + 0.78, y + 0.55, cw - 1.0, ch2 - 0.7,
        [{'text': desc, 'size': 10.5, 'color': MID, 'line_spacing': 1.1}])

# ---------------------------------------------------------------------------
# SLIDE 4 - List of Tables
# ---------------------------------------------------------------------------
s = new_slide()
header(s, 'List of Tables', GOLD, kicker='Documentation')
footer(s, 4)

tables = [
    ('1', 'Technology Stack',
     'Python \u00B7 Flask \u00B7 SQLite \u00B7 Pandas \u00B7 NumPy \u00B7 '
     'scikit-learn \u00B7 Requests \u00B7 BeautifulSoup4 \u00B7 HTML \u00B7 '
     'CSS \u00B7 JavaScript \u00B7 Jinja2', RED),
    ('2', 'Recommendation Methods',
     'Content-Based Filtering \u00B7 Collaborative Filtering \u00B7 '
     'Popularity-Based \u00B7 Hybrid Recommendation', TEAL),
    ('3', 'Database Entities',
     'Users \u00B7 Movies \u00B7 Ratings \u00B7 Favorites \u00B7 Watchlist \u00B7 '
     'Search History \u00B7 Recommendation History \u00B7 Recently Viewed \u00B7 '
     'Streaming', PURPLE),
    ('4', 'Evaluation Metrics',
     'RMSE \u00B7 MAE \u00B7 Accuracy \u00B7 Precision@10 \u00B7 Recall@10 \u00B7 '
     'F1@10', BLUE),
    ('5', 'Database Snapshot',
     '1,856 movies \u00B7 3 users \u00B7 1 rating \u00B7 5 favorites \u00B7 '
     '0 watchlist records \u00B7 20 search records', GOLD),
]
cw2 = (CW - 0.26) / 2
ch3 = (CH - 0.28) / 3
for i, (num, title, desc, ac) in enumerate(tables):
    col = i % 2
    row = i // 2
    x = MG + col * (cw2 + 0.26)
    y = CTOP + row * (ch3 + 0.14)
    card(s, x, y, cw2, ch3, accent=ac)
    # table icon: mini grid
    gx, gy = x + 0.16, y + (ch3 - 0.52) / 2
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, gx, gy, 0.52, 0.52, fill=ac,
          radius=0.14)
    shape(s, MSO_SHAPE.RECTANGLE, gx + 0.1, gy + 0.14, 0.32, 0.012, fill=WHITE)
    shape(s, MSO_SHAPE.RECTANGLE, gx + 0.1, gy + 0.3, 0.32, 0.012, fill=WHITE)
    txt(s, gx, gy, 0.52, 0.52,
        [{'text': num, 'size': 12, 'bold': True, 'color': WHITE,
          'align': PP_ALIGN.CENTER}], anchor=MSO_ANCHOR.BOTTOM)
    txt(s, x + 0.8, y + 0.13, cw2 - 1.0, 0.34,
        [{'text': title, 'size': 13.5, 'bold': True, 'color': DARK}])
    txt(s, x + 0.8, y + 0.5, cw2 - 1.0, ch3 - 0.6,
        [{'text': desc, 'size': 10.5, 'color': MID, 'line_spacing': 1.15}])

# ---------------------------------------------------------------------------
# SLIDE 5 - Introduction
# ---------------------------------------------------------------------------
s = new_slide()
header(s, 'Introduction', PURPLE, kicker='Problem & Solution')
footer(s, 5)

card(s, MG, CTOP, 6.0, 3.4, accent=RED)
card_title(s, MG + 0.22, CTOP + 0.14, 5.6, 'The Problem: Choice Overload',
           color=RED)
bullets(s, MG + 0.22, CTOP + 0.52, 5.6,
        ['Online catalogs contain a very large number of titles.',
         'Users often do not know what to watch.',
         'Keyword search does not understand personal preference.',
         'Popularity-only lists fail to reflect individual taste.',
         'Movie info and streaming availability change over time.'],
        size=10.5, gap=6, marker_color=RED, text_color=MID)

card(s, 6.55, CTOP, 6.22, 1.62, accent=TEAL)
card_title(s, 6.77, CTOP + 0.14, 5.8, 'Proposed Solution - CineRec',
           color=TEAL)
txt(s, 6.77, CTOP + 0.52, 5.8, 1.0,
    [{'text': ('A web-based recommendation platform that combines live movie '
               'information, user behaviour and multiple recommendation '
               'algorithms into a single hybrid engine.'),
      'size': 11, 'color': MID, 'line_spacing': 1.15}])

card(s, 6.55, CTOP + 1.78, 6.22, 1.62, accent=GOLD)
card_title(s, 6.77, CTOP + 1.92, 5.8, 'What the System Provides', color=GOLD)
chip_row(s, 6.77, CTOP + 2.28, 5.8, ['Search', 'Details', 'Ratings',
                                     'Favorites', 'Watchlist'],
         accent=GOLD, size=9.5)
chip_row(s, 6.77, CTOP + 2.66, 5.8, ['Recently viewed', 'History', 'Trailers',
                                     'Streaming', 'Personalized recs'],
         accent=GOLD, size=9.5)

card(s, MG, CTOP + 3.56, 12.22, 0.9, accent=PURPLE, fill=CARD2)
txt(s, MG + 0.24, CTOP + 3.66, 11.8, 0.3,
    [{'text': 'MAIN WORKFLOW', 'size': 10, 'bold': True, 'color': PURPLE}])
flow(s, MG + 0.2, CTOP + 4.0, 11.8, 0.4,
     ['Search / User Interaction', 'Movie Data', 'Feature Extraction',
      'Recommendation Models', 'Hybrid Ranking', 'Recommended Movies'],
     accents=[RED, GOLD, PURPLE, BLUE, TEAL, RED], size=9)

# ---------------------------------------------------------------------------
# SLIDE 6 - Aim & Objectives
# ---------------------------------------------------------------------------
s = new_slide()
header(s, 'Aim & Objectives', RED, kicker='Project Goals')
footer(s, 6)

card(s, MG, CTOP, 12.22, 0.78, accent=RED, fill=CARD2)
txt(s, MG + 0.22, CTOP + 0.12, 11.8, 0.55,
    [{'runs': [{'text': 'Aim:  ', 'size': 12.5, 'bold': True, 'color': RED},
               {'text': ('Design and implement a live movie recommendation '
                         'platform that combines current movie data with '
                         'multiple recommendation strategies for relevant, '
                         'searchable and personalized movie discovery.'),
                'size': 11.5, 'color': MID}], 'line_spacing': 1.1}],
    anchor=MSO_ANCHOR.MIDDLE)

objs = [
    ('1', 'Live Movie Catalog',
     'Fetch metadata, ratings, posters, trailers and related information from external sources.', RED),
    ('2', 'Hybrid Recommendation',
     'Combine content-based, collaborative and popularity-based recommendation methods.', TEAL),
    ('3', 'User Personalization',
     'Store ratings, favorites, watchlists, searches and recently viewed movies.', PURPLE),
    ('4', 'Rich Movie Discovery',
     'Movie and people search, detailed movie pages and streaming availability.', BLUE),
    ('5', 'REST API',
     'API endpoints for search, ratings, favorites, watchlist and recommendations.', GOLD),
    ('6', 'Model Evaluation',
     'Evaluate quality with rating-prediction and top-N ranking metrics.', RED),
]
cw3 = (CW - 2 * 0.26) / 3
ch6 = (CH - 0.78 - 2 * 0.22) / 3
for i, (num, title, desc, ac) in enumerate(objs):
    col = i % 3
    row = i // 3
    x = MG + col * (cw3 + 0.26)
    y = CTOP + 0.98 + row * (ch6 + 0.22)
    card(s, x, y, cw3, ch6, accent=ac)
    badge(s, x + 0.16, y + 0.16, 0.4, num, ac, size=12)
    txt(s, x + 0.68, y + 0.2, cw3 - 0.84, 0.4,
        [{'text': title, 'size': 12.5, 'bold': True, 'color': DARK}])
    txt(s, x + 0.2, y + 0.66, cw3 - 0.4, ch6 - 0.8,
        [{'text': desc, 'size': 10, 'color': MID, 'line_spacing': 1.12}])

# ---------------------------------------------------------------------------
# SLIDE 7 - Tools & Technologies
# ---------------------------------------------------------------------------
s = new_slide()
header(s, 'Tools & Technologies Used', BLUE, kicker='Tech Stack')
footer(s, 7)

sects = [
    ('Programming & Framework',
     'Python  \u00B7  Flask  \u00B7  Jinja2  \u00B7  Requests  \u00B7  '
     'BeautifulSoup4', RED, 'pyth', 'py'),
    ('Database & Data Processing',
     'SQLite  \u00B7  Pandas  \u00B7  NumPy', TEAL, 'dbt', 'db'),
    ('Machine Learning',
     'scikit-learn  \u00B7  TF-IDF Vectorizer  \u00B7  Cosine Similarity',
     PURPLE, 'mlt', 'ml'),
    ('External Services',
     'OMDb API  \u00B7  YouTube  \u00B7  Rotten Tomatoes  \u00B7  TMDB  \u00B7  '
     'JustWatch', GOLD, 'ext', 'ext'),
]
cw4 = (CW - 3 * 0.24) / 4
for i, (t, d, ac, _, _) in enumerate(sects):
    x = MG + i * (cw4 + 0.24)
    card(s, x, CTOP, cw4, 1.62, accent=ac)
    txt(s, x + 0.16, CTOP + 0.14, cw4 - 0.32, 0.5,
        [{'text': t, 'size': 12, 'bold': True, 'color': DARK}])
    txt(s, x + 0.16, CTOP + 0.62, cw4 - 0.32, 0.95,
        [{'text': d, 'size': 10.5, 'color': MID, 'line_spacing': 1.15}])

card(s, MG, CTOP + 1.82, 6.1, 2.5, accent=TEAL)
card_title(s, MG + 0.22, CTOP + 1.96, 5.7, 'Application Flow', color=TEAL)
flow(s, MG + 0.18, CTOP + 2.34, 5.72, 0.42,
     ['Flask', 'Routes / Blueprints', 'Services', 'Database'],
     accents=[RED, GOLD, PURPLE, TEAL], size=9.5)
flow(s, MG + 0.18, CTOP + 2.88, 5.72, 0.42,
     ['Recommendation Modules', 'ML Engine', 'Jinja2 Templates',
      'HTML / CSS / JS Frontend'],
     accents=[BLUE, RED, GOLD, TEAL], size=9)
txt(s, MG + 0.18, CTOP + 3.5, 5.7, 0.7,
    [{'text': ('Browser requests travel through Flask blueprints to service '
               'and model layers, which query the SQLite database and feed '
               'the recommendation modules before rendering templates.'),
      'size': 9.5, 'color': SOFT, 'line_spacing': 1.15}])

card(s, 6.85, CTOP + 1.82, 5.92, 2.5, accent=PURPLE)
card_title(s, 7.07, CTOP + 1.96, 5.5, 'Recommendation Methods', color=PURPLE)
bullets(s, 7.07, CTOP + 2.3, 5.5,
        [('Content-based: TF-IDF + cosine similarity', RED),
         ('Collaborative: user-item matrix + user-user cosine similarity', TEAL),
         ('Popularity: normalized IMDb + Rotten Tomatoes scores', GOLD),
         ('Hybrid: 45% content + 25% collaborative + 30% popularity', PURPLE)],
        size=10, gap=5, marker_color=None, text_color=MID)

shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, MG, CTOP + 4.52, 12.22, 1.42,
      fill=DBG, line=DCARD, radius=0.08)
txt(s, MG + 0.25, CTOP + 4.62, 11.8, 0.28,
    [{'text': 'HYBRID SCORE', 'size': 9.5, 'bold': True, 'color': GOLD}])
code = [('content_score', 'content-based similarity', GOLD),
        ('collaborative_score', 'collaborative filtering', BLUE),
        ('popularity_score', 'normalized ratings', RED),
        ('hybrid_score = 0.45*C + 0.25*CF + 0.30*P', 'final ranking', TEAL)]
for i, (v, label, ac) in enumerate(code):
    ty = CTOP + 4.95 + i * 0.24
    txt(s, MG + 0.25, ty, 4.4, 0.24,
        [{'text': v, 'size': 10.5, 'bold': True, 'color': ac,
          'font': MONO}])
    txt(s, MG + 4.85, ty, 6.8, 0.24,
        [{'text': '\u2502  ' + label, 'size': 10, 'color': SOFT}])

# ---------------------------------------------------------------------------
# SLIDE 8 - Literature Review
# ---------------------------------------------------------------------------
s = new_slide()
header(s, 'Literature Review', GOLD, kicker='Research Background')
footer(s, 8)

refs = [
    ('Aggarwal (2016)', 'Recommender Systems: The Textbook',
     'Foundational concepts for collaborative, content-based and hybrid recommender systems.', RED),
    ('Sarwar et al. (2001)', 'Item-Based Collaborative Filtering',
     'Collaborative filtering based on user / item rating relationships.', TEAL),
    ('Lops, de Gemmis & Semeraro (2011)', 'Content-Based Recommender Systems',
     'Using item descriptions and features to find similar items.', PURPLE),
    ('Ricci, Rokach & Shapira', 'Recommender Systems Handbook',
     'Recommendation architectures, personalization and evaluation.', BLUE),
    ('Bennett & Lanning (2007)', 'The Netflix Prize',
     'Practical importance of collaborative filtering and offline evaluation.', GOLD),
    ('Covington, Adams & Sargin (2016)', 'DNNs for YouTube Recommendations',
     'Candidate generation and ranking in large-scale recommendation systems.', RED),
]
cw5 = (CW - 0.26) / 2
ch5 = (CH - 0.24 - 0.28) / 3
for i, (auth, title, desc, ac) in enumerate(refs):
    col = i % 2
    row = i // 2
    x = MG + col * (cw5 + 0.26)
    y = CTOP + row * (ch5 + 0.12)
    card(s, x, y, cw5, ch5, accent=ac)
    txt(s, x + 0.2, y + 0.12, cw5 - 0.4, 0.3,
        [{'text': auth, 'size': 11.5, 'bold': True, 'color': ac}])
    txt(s, x + 0.2, y + 0.42, cw5 - 0.4, 0.3,
        [{'text': title, 'size': 12, 'bold': True, 'color': DARK}])
    txt(s, x + 0.2, y + 0.74, cw5 - 0.4, ch5 - 0.9,
        [{'text': desc, 'size': 9.5, 'color': MID, 'line_spacing': 1.1}])

card(s, MG, CTOP + 3 * (ch5 + 0.12) - 0.12 + 0.02, CW, 0.62, accent=TEAL,
     fill=CARD2)
txt(s, MG + 0.22, CTOP + 3 * (ch5 + 0.12) - 0.12 + 0.1, CW - 0.44, 0.46,
    [{'runs': [{'text': 'Project Connection:  ', 'size': 11.5, 'bold': True,
                'color': TEAL},
               {'text': ('CineRec combines content-based, collaborative and '
                         'popularity-based methods into a lightweight hybrid '
                         'web application.'),
                'size': 11.5, 'color': MID}], 'line_spacing': 1.1}],
    anchor=MSO_ANCHOR.MIDDLE)

# ---------------------------------------------------------------------------
# SLIDE 9 - Research Gap Identification
# ---------------------------------------------------------------------------
s = new_slide()
header(s, 'Research Gap Identification', RED, kicker='Motivation')
footer(s, 9)

gaps = [
    ('Gap 1', 'Static Data vs Live Data',
     'Many prototypes use fixed datasets. This project supplements its catalog with live external movie metadata, trailers and streaming information.', RED),
    ('Gap 2', 'Single Method vs Hybrid',
     'One algorithm may not work everywhere. This project combines content similarity, collaborative behaviour and popularity / rating signals.', TEAL),
    ('Gap 3', 'Sparse User Data',
     'Collaborative filtering needs interactions. The bundled DB has only one real rating, so the system needs fallback strategies and simulated evaluation.', GOLD),
]
gy = CTOP
gh = (CH - 0.1) / 3
for i, (g, t, d, ac) in enumerate(gaps):
    card(s, MG, gy, 7.6, gh - 0.1, accent=ac)
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, MG + 0.2, gy + 0.16, 1.0, 0.34,
          fill=ac, radius=0.5)
    txt(s, MG + 0.2, gy + 0.16, 1.0, 0.34,
        [{'text': g, 'size': 11, 'bold': True, 'color': WHITE,
          'align': PP_ALIGN.CENTER}], anchor=MSO_ANCHOR.MIDDLE)
    txt(s, MG + 1.4, gy + 0.12, 6.1, 0.34,
        [{'text': t, 'size': 12.5, 'bold': True, 'color': DARK}])
    txt(s, MG + 0.2, gy + 0.56, 7.2, gh - 0.7,
        [{'text': d, 'size': 10, 'color': MID, 'line_spacing': 1.12}])
    gy += gh

card(s, 8.4, CTOP, 4.37, CH, fill=DCARD, line=DCARD, radius=0.08)
txt(s, 8.6, CTOP + 0.14, 4.0, 0.3,
    [{'text': 'COMPARISON', 'size': 10, 'bold': True, 'color': GOLD}])
# traditional box
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 8.6, CTOP + 0.55, 3.97, 1.0, fill=RED,
      radius=0.1)
txt(s, 8.6, CTOP + 0.68, 3.97, 0.3,
    [{'text': 'Traditional System', 'size': 11.5, 'bold': True, 'color': WHITE,
      'align': PP_ALIGN.CENTER}])
txt(s, 8.6, CTOP + 0.98, 3.97, 0.5,
    [{'text': 'Fixed Dataset  \u2192  Single Algorithm', 'size': 9.5,
      'color': DTEXT, 'align': PP_ALIGN.CENTER}])
txt(s, 8.6, CTOP + 1.6, 3.97, 0.3,
    [{'text': 'VS', 'size': 14, 'bold': True, 'color': GOLD,
      'align': PP_ALIGN.CENTER}])
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 8.6, CTOP + 2.0, 3.97, 1.0, fill=TEAL,
      radius=0.1)
txt(s, 8.6, CTOP + 2.13, 3.97, 0.3,
    [{'text': 'Proposed System (CineRec)', 'size': 11.5, 'bold': True,
      'color': WHITE, 'align': PP_ALIGN.CENTER}])
txt(s, 8.6, CTOP + 2.43, 3.97, 0.5,
    [{'text': 'Live Data + Multiple Algorithms + Fallback', 'size': 9.5,
      'color': DTEXT, 'align': PP_ALIGN.CENTER}])
txt(s, 8.6, CTOP + 3.35, 3.97, 1.6,
    [{'text': ('The popularity model and hybrid approach keep the system '
               'useful when collaborative information is weak.'),
      'size': 10.5, 'color': DTEXT, 'align': PP_ALIGN.CENTER,
      'line_spacing': 1.2}])

# ---------------------------------------------------------------------------
# SLIDE 10 - Problem Statement
# ---------------------------------------------------------------------------
s = new_slide()
header(s, 'Problem Statement', TEAL, kicker='Core Challenge')
footer(s, 10)

card(s, MG, CTOP, 12.22, 1.05, accent=TEAL, fill=CARD2)
txt(s, MG + 0.22, CTOP + 0.13, 11.8, 0.85,
    [{'text': ('Users face difficulty discovering movies that match their '
               'interests inside a large and continuously changing movie '
               'catalog. A useful system must search efficiently, understand '
               'content, personalize from user interactions, remain useful '
               'when data is sparse, and provide reasonably current movie and '
               'streaming information.'),
      'size': 11.5, 'color': MID, 'line_spacing': 1.15}])

challs = [
    ('Data Freshness', 'Movie info and streaming availability change.', RED),
    ('Sparse Feedback', 'Few user ratings hurt recommendation quality.', TEAL),
    ('Algorithm Selection', 'Different methods have different strengths.', PURPLE),
    ('Hybrid Ranking', 'Multiple signals must be combined fairly.', BLUE),
    ('User Experience', 'Search, details and library must be easy to use.', GOLD),
    ('Service Reliability', 'External APIs and scraping can fail.', RED),
]
cw3b = (CW - 2 * 0.26) / 3
ch3b = (CH - 1.05 - 2 * 0.2 - 1.7) / 3
for i, (t, d, ac) in enumerate(challs):
    col = i % 3
    row = i // 3
    x = MG + col * (cw3b + 0.26)
    y = CTOP + 1.25 + row * (ch3b + 0.2)
    card(s, x, y, cw3b, ch3b, accent=ac)
    txt(s, x + 0.18, y + 0.14, cw3b - 0.36, 0.32,
        [{'text': t, 'size': 12.5, 'bold': True, 'color': DARK}])
    txt(s, x + 0.18, y + 0.5, cw3b - 0.36, ch3b - 0.6,
        [{'text': d, 'size': 10, 'color': MID, 'line_spacing': 1.1}])

# central diagram
flow(s, MG, CTOP + 1.25 + 3 * (ch3b + 0.2) - 0.2 + 0.15, 12.22, 0.5,
     ['Large Movie Catalog', 'User Choice Problem',
      'Data + Personalization + Ranking Challenges',
      'Live Hybrid Movie Recommendation System'],
     accents=[RED, GOLD, PURPLE, TEAL], size=9.5)

# ---------------------------------------------------------------------------
# SLIDE 11 - Proposed Methodology
# ---------------------------------------------------------------------------
s = new_slide()
header(s, 'Proposed Methodology', PURPLE, kicker='System Pipeline')
footer(s, 11)

steps = [
    ('1', 'Data Collection',
     'SQLite catalog + live OMDb, YouTube, Rotten Tomatoes, TMDB / JustWatch.', RED),
    ('2', 'Data Processing',
     'Clean and combine genres, plot, director, cast and keywords.', TEAL),
    ('3', 'Content-Based Model',
     'TF-IDF vectorization of movie text features + cosine similarity.', GOLD),
    ('4', 'Collaborative Model',
     'User-item rating matrix, user-user cosine similarity, preference prediction.', PURPLE),
    ('5', 'Popularity Model',
     'Normalize IMDb and Rotten Tomatoes scores into one popularity signal.', BLUE),
    ('6', 'Hybrid Model',
     'Hybrid = 0.45\u00D7Content + 0.25\u00D7Collaborative + 0.30\u00D7Popularity.', RED),
    ('7', 'Ranking',
     'Sort candidate movies by the final hybrid score.', TEAL),
    ('8', 'Presentation',
     'Return via Flask routes / REST API, render with Jinja2 HTML / CSS.', PURPLE),
]
cw8 = (CW - 0.26) / 2
ch8 = (CH - 0.3) / 4
for i, (num, t, d, ac) in enumerate(steps):
    col = i % 2
    row = i // 2
    x = MG + col * (cw8 + 0.26)
    y = CTOP + row * (ch8 + 0.1)
    card(s, x, y, cw8, ch8, accent=ac)
    badge(s, x + 0.14, y + (ch8 - 0.4) / 2, 0.4, num, ac, size=12)
    txt(s, x + 0.66, y + 0.1, cw8 - 0.84, 0.3,
        [{'text': t, 'size': 11.5, 'bold': True, 'color': DARK}])
    txt(s, x + 0.66, y + 0.4, cw8 - 0.84, ch8 - 0.5,
        [{'text': d, 'size': 9.3, 'color': MID, 'line_spacing': 1.08}])

card(s, MG + cw8 + 0.26, CTOP, 5.6, 3.35, accent=GOLD)
card_title(s, MG + cw8 + 0.48, CTOP + 0.14, 5.2, 'Offline Evaluation',
           color=GOLD)
eval_items = [('80 / 20 train-test split', RED),
              ('RMSE - Root Mean Squared Error', TEAL),
              ('MAE - Mean Absolute Error', PURPLE),
              ('Accuracy (like / dislike)', BLUE),
              ('Precision@10', GOLD), ('Recall@10', RED),
              ('F1@10', TEAL)]
bullets(s, MG + cw8 + 0.48, CTOP + 0.52, 5.0, eval_items, size=10, gap=4,
        marker_color=None, text_color=MID)

card(s, MG + cw8 + 0.26, CTOP + 3.5, 5.6, 1.5, accent=RED, fill=CARD2)
txt(s, MG + cw8 + 0.48, CTOP + 3.62, 5.2, 1.3,
    [{'runs': [{'text': 'Note:  ', 'size': 10.5, 'bold': True, 'color': RED},
               {'text': ('the current evaluation uses a simulated dataset of '
                         '400 users and 45,809 ratings because the bundled '
                         'real rating data is insufficient.'),
                'size': 10.5, 'color': MID}], 'line_spacing': 1.2}])

# ---------------------------------------------------------------------------
# SLIDE 12 - Project Screens
# ---------------------------------------------------------------------------
s = new_slide()
header(s, 'Project Screens / User Interface', BLUE, kicker='Project Pictures')
footer(s, 12)

shots = [
    ('Home Page', RED, 'home', 'CineRec branding, search bar, featured movie, '
                               'top-rated and recently released movies'),
    ('Movie Detail Page', TEAL, 'detail',
     'Poster, IMDb / RT info, description, rate / favorite / watchlist, '
     'streaming availability and AI recommendations'),
    ('User Dashboard', PURPLE, 'dashboard',
     'Welcome section, favorites, watchlist, ratings and search history'),
    ('Recommendation / API', GOLD, 'recommend',
     'Recommended movies with hybrid, content, collaborative and popularity '
     'scores'),
]
cw4b = (CW - 0.26) / 2
ch4 = (CH - 0.22 - 0.35) / 2
for i, (label, ac, kind, desc) in enumerate(shots):
    col = i % 2
    row = i // 2
    x = MG + col * (cw4b + 0.26)
    y = CTOP + row * (ch4 + 0.22)
    mw = cw4b * 0.58
    mh = ch4 - 0.42
    mockup(s, x, y, mw, mh, label, ac, kind)
    txt(s, x + mw + 0.2, y + 0.15, cw4b - mw - 0.34, ch4 - 0.3,
        [{'text': label.upper(), 'size': 12, 'bold': True, 'color': ac},
         {'text': desc, 'size': 10, 'color': MID, 'line_spacing': 1.15,
          'space_before': 6}])

# ---------------------------------------------------------------------------
# SLIDE 13 - Conclusion
# ---------------------------------------------------------------------------
s = new_slide()
header(s, 'Conclusion', TEAL, kicker='Summary')
footer(s, 13)

card(s, MG, CTOP, 6.3, 3.9, accent=TEAL)
card_title(s, MG + 0.22, CTOP + 0.14, 5.9, 'What the Project Implements',
           color=TEAL)
done = ['Modular Flask web application', 'SQLite movie database',
        '1,856 movies in bundled DB', 'Search + detailed movie pages',
        'Registration / login', 'Ratings, favorites, watchlist',
        'Search history + recently viewed', 'Live movie metadata + trailers',
        'Streaming availability', 'REST APIs',
        'Content-based recommendation', 'Collaborative filtering',
        'Popularity-based recommendation', 'Hybrid recommendation']
d_items = []
for i, f in enumerate(done):
    d_items.append({'runs': [{'text': '\u25AA  ', 'size': 10, 'bold': True,
                              'color': TEAL},
                             {'text': f, 'size': 10, 'color': DARK}],
                    'space_after': 3})
txt(s, MG + 0.22, CTOP + 0.5, 3.0, 3.3, d_items[0:7])
txt(s, MG + 3.32, CTOP + 0.5, 2.95, 3.3, d_items[7:14])

card(s, 7.0, CTOP, 5.77, 1.72, accent=PURPLE)
card_title(s, 7.22, CTOP + 0.14, 5.3, 'Hybrid Recommendation Formula',
           color=PURPLE)
txt(s, 7.22, CTOP + 0.5, 5.3, 0.3,
    [{'text': 'Hybrid = 0.45\u00D7Content + 0.25\u00D7Collaborative + '
              '0.30\u00D7Popularity',
      'size': 12, 'bold': True, 'color': DARK, 'font': MONO}])
bar_h(s, 7.22, CTOP + 0.9, 5.2, 0.24, 0.45, RED, 'Content', '45%')
bar_h(s, 7.22, CTOP + 1.2, 5.2, 0.24, 0.25, PURPLE, 'Collaborative', '25%')
bar_h(s, 7.22, CTOP + 1.5, 5.2, 0.24, 0.30, TEAL, 'Popularity', '30%')

card(s, 7.0, CTOP + 1.88, 5.77, 1.34, accent=GOLD)
card_title(s, 7.22, CTOP + 2.02, 5.3, 'Evaluation Metrics', color=GOLD)
metrics = [('RMSE', '0.7714'), ('MAE', '0.6254'), ('Accuracy', '0.6446'),
           ('P@10', '0.0662'), ('R@10', '0.0457'), ('F1@10', '0.0514')]
for i, (k, v) in enumerate(metrics):
    col = i % 3
    row = i // 3
    mx = 7.22 + col * 1.8
    my = CTOP + 2.4 + row * 0.36
    txt(s, mx, my, 1.5, 0.28,
        [{'text': k, 'size': 9.5, 'color': SOFT}])
    txt(s, mx + 0.85, my, 1.2, 0.28,
        [{'text': v, 'size': 10.5, 'bold': True, 'color': DARK}])

card(s, MG, CTOP + 4.06, 12.22, 0.72, accent=GOLD, fill=CARD2)
txt(s, MG + 0.22, CTOP + 4.14, 11.8, 0.58,
    [{'runs': [{'text': 'Footnote:  ', 'size': 10, 'bold': True, 'color': RED},
               {'text': ('evaluation results are from the project\u2019s '
                         'simulated evaluation dataset because the bundled '
                         'database contains only one real rating.'),
                'size': 10, 'color': MID}], 'line_spacing': 1.1}],
    anchor=MSO_ANCHOR.MIDDLE)

card(s, MG, CTOP + 4.94, 12.22, 1.0, accent=TEAL, fill=CARD2)
txt(s, MG + 0.22, CTOP + 5.04, 11.8, 0.82,
    [{'text': ('\u201CThe project demonstrates a complete end-to-end '
               'architecture for live movie discovery and hybrid '
               'recommendation, while providing a strong foundation for '
               'future real-user personalization.\u201D'),
      'size': 13.5, 'bold': True, 'color': DARK, 'align': PP_ALIGN.CENTER,
      'line_spacing': 1.25}], anchor=MSO_ANCHOR.MIDDLE)

# ---------------------------------------------------------------------------
# SLIDE 14 - Future Enhancement
# ---------------------------------------------------------------------------
s = new_slide()
header(s, 'Future Enhancement / Future Work', BLUE, kicker='Next Steps')
footer(s, 14)

futs = [
    ('1', 'Real User Evaluation',
     'Collect thousands of real ratings, clicks and watch behaviour; evaluate on real interaction data.', RED),
    ('2', 'Advanced Models',
     'Item-item CF, matrix factorization, SVD, learning-to-rank and neural recommendation models.', TEAL),
    ('3', 'Explainable Recommendations',
     'Explain every pick - similar genre, actors, director, plot or the user\u2019s previous ratings.', PURPLE),
    ('4', 'Production Deployment',
     'SQLite to PostgreSQL, Redis caching, Docker, monitoring and a production WSGI server.', GOLD),
    ('5', 'Real-Time Trends',
     'Trending movies, new releases and time-aware ranking.', BLUE),
    ('6', 'Security Improvements',
     'Environment variables for keys, CSRF protection, rate limiting and secure authentication.', RED),
]
cw3c = (CW - 2 * 0.26) / 3
ch6b = (CH - 0.66 - 0.24) / 2
for i, (num, t, d, ac) in enumerate(futs):
    col = i % 3
    row = i // 3
    x = MG + col * (cw3c + 0.26)
    y = CTOP + row * (ch6b + 0.24)
    card(s, x, y, cw3c, ch6b, accent=ac)
    badge(s, x + 0.16, y + 0.16, 0.4, num, ac, size=12)
    txt(s, x + 0.68, y + 0.2, cw3c - 0.84, 0.4,
        [{'text': t, 'size': 12.5, 'bold': True, 'color': DARK}])
    txt(s, x + 0.2, y + 0.66, cw3c - 0.4, ch6b - 0.8,
        [{'text': d, 'size': 9.8, 'color': MID, 'line_spacing': 1.12}])

card(s, MG, CTOP + 2 * (ch6b + 0.24) - 0.24 + 0.06, CW, 0.62, accent=GOLD,
     fill=CARD2)
txt(s, MG + 0.22, CTOP + 2 * (ch6b + 0.24) - 0.24 + 0.14, CW - 0.44, 0.46,
    [{'runs': [{'text': 'First priority:  ', 'size': 11.5, 'bold': True,
                'color': RED},
               {'text': ('collect real user interaction data - it improves '
                         'both personalization and evaluation credibility.'),
                'size': 11.5, 'color': MID}], 'line_spacing': 1.1}],
    anchor=MSO_ANCHOR.MIDDLE)

# ---------------------------------------------------------------------------
# SLIDE 15 - References
# ---------------------------------------------------------------------------
s = new_slide()
header(s, 'Reference Websites & Project Sources', GOLD, kicker='References')
footer(s, 15)

sites = [
    ('Python', 'https://www.python.org/', RED),
    ('Flask', 'https://flask.palletsprojects.com/', TEAL),
    ('scikit-learn', 'https://scikit-learn.org/', PURPLE),
    ('Pandas', 'https://pandas.pydata.org/', BLUE),
    ('NumPy', 'https://numpy.org/', GOLD),
    ('Beautiful Soup', 'https://www.crummy.com/software/BeautifulSoup/', RED),
    ('OMDb API', 'https://www.omdbapi.com/', TEAL),
    ('YouTube', 'https://www.youtube.com/', PURPLE),
    ('Rotten Tomatoes', 'https://www.rottentomatoes.com/', BLUE),
    ('TMDB', 'https://www.themoviedb.org/', GOLD),
    ('JustWatch', 'https://www.justwatch.com/', RED),
]
cw6 = (CW - 0.26) / 2
ch_site = (CH - 0.26 - 2.1) / 6
for i, (name, url, ac) in enumerate(sites):
    col = i % 2
    row = i // 2
    x = MG + col * (cw6 + 0.26)
    y = CTOP + row * (ch_site + 0.07)
    if row > 4:
        continue
    card(s, x, y, cw6, ch_site, accent=ac, fill=CARD2)
    txt(s, x + 0.18, y + 0.06, cw6 - 0.36, 0.28,
        [{'runs': [{'text': '\u25B8 ', 'size': 10, 'color': ac},
                   {'text': name, 'size': 10.5, 'bold': True, 'color': DARK}]}])
    txt(s, x + 0.36, y + 0.32, cw6 - 0.5, 0.24,
        [{'text': url, 'size': 8.5, 'color': BLUE}])

acad = [
    'Aggarwal, C. C. - Recommender Systems: The Textbook',
    'Sarwar et al. - Item-Based Collaborative Filtering Recommendation Algorithms',
    'Lops, de Gemmis & Semeraro - Content-Based Recommender Systems',
    'Ricci, Rokach & Shapira - Recommender Systems Handbook',
    'Bennett & Lanning - The Netflix Prize',
    'Covington, Adams & Sargin - YouTube Recommendation System research',
]
card(s, MG, CTOP + 6 * (ch_site + 0.07) - 0.02, CW, 0.82, accent=PURPLE,
     fill=CARD)
txt(s, MG + 0.2, CTOP + 6 * (ch_site + 0.07) + 0.06, CW - 0.4, 0.26,
    [{'text': 'ACADEMIC REFERENCES', 'size': 9.5, 'bold': True,
      'color': PURPLE}])
a_items = []
for a in acad:
    a_items.append({'runs': [{'text': '\u2022  ', 'size': 8.5, 'color': RED},
                             {'text': a, 'size': 8.5, 'color': MID}],
                    'space_after': 1})
txt(s, MG + 0.2, CTOP + 6 * (ch_site + 0.07) + 0.32, 6.0, 0.5, a_items[0:3])
txt(s, MG + 6.4, CTOP + 6 * (ch_site + 0.07) + 0.32, 5.9, 0.5, a_items[3:6])

# thank you band
shape(s, MSO_SHAPE.RECTANGLE, 0, SH - 1.55, SW, 1.55, fill=DBG)
play_logo(s, 5.62, SH - 1.4, 0.55, bg=TEAL, ring=GOLD, tri=WHITE, ring_w=1.5)
txt(s, MG, SH - 0.85, CW, 0.5,
    [{'text': 'THANK YOU', 'size': 24, 'bold': True, 'color': WHITE,
      'align': PP_ALIGN.CENTER}])
txt(s, MG, SH - 0.42, CW, 0.3,
    [{'text': 'Patel Om Hareshkumar  |  230670142019  |  Guided by Mr. Raxit Jani',
      'size': 11, 'color': DTEXT, 'align': PP_ALIGN.CENTER}])

# ---------------------------------------------------------------------------
prs.save('CineRec_Presentation_Final.pptx')
print('Saved CineRec_Presentation_Final.pptx with', len(prs.slides._sldIdLst), 'slides')

