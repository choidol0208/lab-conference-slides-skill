#!/usr/bin/env python3
"""labdeck: build a talk deck in the lab's house style as an editable PowerPoint file.

Everything is placed on a 1920 x 1080 px grid (1 px = 6350 EMU, a font of N px is N/2 pt), the same grid the
figures are drawn on (a figure typeset at W x H bp, or drawn with labplot at W x H px, lands on the slide at W x H px).

    from labdeck import *
    d = Deck()
    d.cover(title="제목 첫 줄\\n제목 둘째 줄", title_en="English title", authors="홍길동 · 김교수†",
            affiliation="○○대학교 ○○학과", date="2027. 5. 20.", venue="제주 ○○호텔", event="○○학회 2027년도 춘계학술대회")
    d.toc(["연구 배경", "연구 목적", "연구 방법", "결과", "결론"])
    s = d.content("연구 배경", "슬라이드 제목은 명사구 한 줄")
    s.add(Figure("fig/model.png", caption="그림 설명 한 줄"))
    s.add(Bullets(["핵심어는 **굵게**, 한 항목은 한두 줄", ("상위 항목", ["하위 항목 1", "하위 항목 2"])]))
    s.refs("[1] Kim et al., J. Propuls. Power, 40(2), 2024")
    s.notes("발표 대본만 적는다.")
    d.save("talk_v1.0.pptx")

Text markup inside any string: **bold**, _{subscript}, ^{superscript}. A plain "\\n" starts a new line.
See references/builder-api.md for every block and option.
"""
import math, os, re, sys, warnings
from pptx import Presentation
from pptx.oxml import parse_xml
from pptx.oxml.ns import qn
from pptx.util import Emu

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TEMPLATE = os.path.join(ROOT, "assets", "template.pptx")
FRAME = os.path.join(ROOT, "assets", "frame")

PX = 6350
NS = ('xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
      'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"')
# Arial for everything, as in the reference talk file: PowerPoint substitutes the machine's Korean face for Hangul
# (Nanum Gothic on a Mac, Malgun Gothic on Windows). See labfonts.py.
FONT = '<a:latin typeface="Arial" pitchFamily="34" charset="0"/><a:ea typeface="Arial" pitchFamily="34" charset="-122"/><a:cs typeface="Arial" pitchFamily="34" charset="-120"/>'


def spc_for(size_px):
    """Letter spacing (px) the reference file uses at each type size: tight body text, airy titles."""
    return 2.4 if size_px >= 60 else (0.9 if size_px >= 40 else (0.6 if size_px >= 26 else (0.5 if size_px >= 22 else 0.0)))

# ---- colours of the house style
NAVY, BLUE, SAY = "002770", "0B3D91", "12357A"         # titles and heads / table header and divider title / statement line
INK, GREY, REF, BLACK = "1C2430", "46505A", "7A8594", "111111"   # body text / captions / reference line / cover names
ZEBRA, HILITE, RULE, HEADRULE = "E9EDF3", "FDECE3", "CBCBCB", "0D3475"
ORANGE, ORANGE_EDGE = "ED7D31", "1C2430"

# ---- page geometry (px)
X0, X1 = 96, 1824             # left and right edge of the content area
Y_TITLE = 118                 # top of the "• slide title" line
Y_BODY = 190                  # top of the body region
Y_END = 992                   # bottom of the body region when the slide has no reference line
Y_END_REFS = 944              # ... and when it has one
GAP = 22                      # default vertical gap between stacked blocks

# level-1 item size / exact line height / gap before the item / sub-item size / sub line height / sub gap  (all px)
DENSITY = {"n": (34, 49, 14, 28, 41, 6), "m": (31, 45, 12, 26, 38, 5), "s": (28, 41, 9, 24, 35, 4)}


# =====================================================================================================================
# text: markup, measuring, XML
# =====================================================================================================================
def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


_TOK = re.compile(r"\*\*(.+?)\*\*|_\{(.+?)\}|\^\{(.+?)\}", re.S)


def parse_markup(text):
    """'a **b** c_{2}' -> [(text, bold, baseline)], baseline in {0, -1, +1}."""
    out, pos = [], 0
    for m in _TOK.finditer(text):
        if m.start() > pos:
            out.append((text[pos:m.start()], False, 0))
        if m.group(1) is not None:
            out.append((m.group(1), True, 0))
        elif m.group(2) is not None:
            out.append((m.group(2), False, -1))
        else:
            out.append((m.group(3), False, 1))
        pos = m.end()
    if pos < len(text):
        out.append((text[pos:], False, 0))
    return out


def plain(text):
    """The text without its markup."""
    return "".join(t for t, _, _ in parse_markup(text))


def spoken(text):
    """Length of a script in spoken syllables: Hangul syllables plus digits (a digit is read as about one syllable)."""
    return len(re.findall(r"[가-힣0-9]", text))


sys.path.insert(0, HERE)
import labfonts as LF                                                  # noqa: E402

_FACES = {}


def _faces(bold):
    """(Latin face, [Korean faces]) as loaded fonts at 200 px, or (None, []) without Pillow or fonts."""
    if bold not in _FACES:
        lat, kor = None, []
        try:
            from PIL import ImageFont
            lf = LF.latin_face(bold)
            lat = ImageFont.truetype(lf[0], 200, index=lf[1]) if lf else None
            kor = [ImageFont.truetype(p, 200, index=i) for p, i in LF.korean_faces(bold)[1]]
        except Exception:
            pass
        _FACES[bold] = (lat, kor)
    return _FACES[bold]


def text_width(text, size_px, bold=False, spc=None):
    """Width in px of one line of text as PowerPoint sets it: Arial for Latin, the machine's Korean face for Hangul,
    plus the letter spacing of that type size. Hangul is measured in the WIDEST Korean face found (Malgun Gothic
    when it is there), so a line that fits here also fits on a Windows presentation PC."""
    spc = spc_for(size_px) if spc is None else spc
    lat, kor = _faces(bool(bold))
    w = 0.0
    for ch in text:
        if LF.is_ea(ch):
            w += max(f.getlength(ch) for f in kor) / 200.0 if kor else (1.0 if not 0xAC00 <= ord(ch) <= 0xD7A3 else 0.94)
        elif lat is not None:
            w += lat.getlength(ch) / 200.0
        elif ch == " ":
            w += 0.28
        else:
            w += 0.60 if ch.isupper() else (0.556 if ch.isdigit() else 0.50)
    return w * size_px + spc * len(text)


def wrap(text, size_px, width_px, spc=None):
    """Break marked-up text into lines as PowerPoint does with Korean word wrap (breaks at spaces only).
    Returns the list of plain-text lines."""
    lines = []
    for raw in text.split("\n"):
        segs = parse_markup(raw)
        words, cur = [], []                               # words keep their bold flag per character run
        for t, b, _ in segs:
            parts = re.split(r"( )", t)
            for p in parts:
                if p == " ":
                    if cur:
                        words.append(cur); cur = []
                elif p:
                    cur.append((p, b))
        if cur:
            words.append(cur)
        line, lw = "", 0.0
        space = text_width(" ", size_px, False, spc)
        for wd in words:
            ww = sum(text_width(p, size_px, b, spc) for p, b in wd)
            wt = "".join(p for p, _ in wd)
            if line and lw + space + ww > width_px:
                lines.append(line); line, lw = wt, ww
            else:
                line, lw = (line + " " + wt if line else wt), (lw + space + ww if line else ww)
        lines.append(line)
    return lines


def n_lines(text, size_px, width_px, spc=None):
    return len(wrap(text, size_px, width_px, spc))


def runs_xml(text, size_px, color, bold=False, italic=False, spc=None):
    out = []
    spc = spc_for(size_px) if spc is None else spc
    for t, b, base in parse_markup(text):
        attr = ' b="1"' if (bold or b) else ""
        if spc:
            attr += ' kern="0" spc="%d"' % round(spc * 50)
        if italic:
            attr += ' i="1"'
        if base:
            attr += ' baseline="%d"' % (30000 if base > 0 else -25000)
        out.append('<a:r><a:rPr lang="ko-KR" altLang="en-US" sz="%d"%s dirty="0"><a:solidFill><a:srgbClr val="%s"/></a:solidFill>%s</a:rPr><a:t>%s</a:t></a:r>'
                   % (round(size_px * 50), attr, color, FONT, esc(t)))
    return "".join(out)


def para_xml(text, size_px, color, algn="l", bold=False, line_px=None, before_px=0, bullet=None, marL_px=0, indent_px=0, italic=False, spc=None):
    """One paragraph. bullet: None, "dia" (the diamond of level-1 items) or "sq" (the small square of sub-items)."""
    ln = '<a:lnSpc><a:spcPts val="%d"/></a:lnSpc>' % round(line_px * 50) if line_px else '<a:lnSpc><a:spcPct val="115000"/></a:lnSpc>'
    bf = '<a:spcBef><a:spcPts val="%d"/></a:spcBef>' % round(before_px * 50)
    if bullet == "dia":
        bu = '<a:buClr><a:srgbClr val="%s"/></a:buClr><a:buSzPct val="75000"/><a:buFont typeface="Wingdings" pitchFamily="2" charset="2"/><a:buChar char="v"/>' % INK
    elif bullet == "sq":
        bu = '<a:buClr><a:srgbClr val="%s"/></a:buClr><a:buSzPct val="80000"/><a:buFont typeface="Wingdings" pitchFamily="2" charset="2"/><a:buChar char="§"/>' % GREY
    else:
        bu = "<a:buNone/>"
    body = "".join(runs_xml(part, size_px, color, bold, italic, spc) + ("<a:br/>" if i < text.count("\n") else "") for i, part in enumerate(text.split("\n")))
    if not text:
        body = '<a:endParaRPr lang="ko-KR" altLang="en-US" sz="%d" dirty="0"/>' % round(size_px * 50)
    return ('<a:p><a:pPr marL="%d" indent="%d" algn="%s" latinLnBrk="0">%s%s%s</a:pPr>%s</a:p>'
            % (round(marL_px * PX), round(indent_px * PX), algn, ln, bf, bu, body))


def textbox_xml(sid, name, x, y, w, h, paras, anchor="t", wrap_text=True):
    return ('<p:sp %s><p:nvSpPr><p:cNvPr id="%d" name="%s"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>'
            '<p:spPr><a:xfrm><a:off x="%d" y="%d"/><a:ext cx="%d" cy="%d"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr>'
            '<p:txBody><a:bodyPr wrap="%s" lIns="0" tIns="0" rIns="0" bIns="0" rtlCol="0" anchor="%s"><a:noAutofit/></a:bodyPr><a:lstStyle/>%s</p:txBody></p:sp>'
            % (NS, sid, esc(name), round(x * PX), round(y * PX), round(w * PX), round(h * PX), "square" if wrap_text else "none", anchor, "".join(paras)))


# =====================================================================================================================
# blocks
# =====================================================================================================================
class Block:
    """Something that can be stacked in the body of a slide. height(w) in px; draw(slide, x, y, w)."""
    width = None                 # a fixed width in px, or None to take what the container offers
    align = "center"             # where a block narrower than its container sits: "left", "center", "right"

    def height(self, w):
        raise NotImplementedError

    def draw(self, s, x, y, w):
        raise NotImplementedError

    def natural_width(self, w):
        return min(self.width, w) if self.width else w


class Head(Block):
    """A block title inside the body: "• 제목" in bold navy (15-16 pt)."""
    def __init__(self, text, size=31):
        self.text, self.size = text, size

    def height(self, w):
        return round(self.size * 1.35) * n_lines("• " + self.text, self.size, w)

    def draw(self, s, x, y, w):
        s._tb("Head", x, y, w, self.height(w), [para_xml("• " + self.text, self.size, NAVY, bold=True, line_px=round(self.size * 1.35))])


class Bullets(Block):
    """Items in the house hierarchy, as ONE editable text box with real bullets.

    items: "text"                          a level-1 item (diamond mark, hanging indent)
           ("text", ["sub", "sub"])        a level-1 item with sub-items (small square)
           Head("text")                    a "• ..." block title between groups of items
    size:  "n" 17 pt (main slides), "m" 15.5 pt, "s" 14 pt (appendix, dense slides)
    loose: more air between items (use when a slide has only three or four short items)
    """
    def __init__(self, items, size="n", loose=False, width=None, align="left"):
        self.items, self.size, self.loose, self.width, self.align = items, size, loose, width, align

    def _rows(self, w):
        fs, lh, gap, fs2, lh2, gap2 = DENSITY[self.size]
        if self.loose:
            gap = 30
        rows, first = [], True                          # (kind, text, font px, line px, before px, text width px)
        for it in self.items:
            if isinstance(it, Head):
                rows.append(("head", it.text, it.size, round(it.size * 1.35), 0 if first else gap + 10, w))
            else:
                text, subs = (it, []) if isinstance(it, str) else (it[0], it[1])
                rows.append(("item", text, fs, lh, 0 if first else gap, w - 40))
                for sb in subs:
                    rows.append(("sub", sb, fs2, lh2, gap2, w - 72))
            first = False
        return rows

    INDENT = 20                  # the diamond sits 20 px right of the slide title's dot

    def height(self, w):
        w = self.natural_width(w) - self.INDENT
        return sum(before + lh * n_lines(text if kind != "head" else "• " + text, fs, tw) for kind, text, fs, lh, before, tw in self._rows(w))

    def draw(self, s, x, y, w):
        full = self.natural_width(w)
        h = self.height(w)
        x, w = x + self.INDENT, full - self.INDENT
        paras = []
        for kind, text, fs, lh, before, tw in self._rows(w):
            lines = wrap(text, fs, tw) if kind != "head" else []
            if len(lines) > 1 and len(lines[-1].replace(" ", "")) <= 3:
                s._warn('an item ends in a one-word line ("%s"): reword it so the last line carries more, or give the text more width' % lines[-1])
            if kind == "head":
                paras.append(para_xml("• " + text, fs, NAVY, bold=True, line_px=lh, before_px=before))
            elif kind == "item":
                paras.append(para_xml(text, fs, INK, line_px=lh, before_px=before, bullet="dia", marL_px=40, indent_px=-40))
            else:
                paras.append(para_xml(text, fs, INK, line_px=lh, before_px=before, bullet="sq", marL_px=72, indent_px=-32))
        s._tb("Bullets", x, y, w, h, paras)


class Text(Block):
    """A plain paragraph (no bullet). Default: body ink, 14 pt, left."""
    def __init__(self, text, size=28, color=INK, align="left", bold=False, width=None, line=1.45):
        self.text, self.size, self.color, self.talign, self.bold, self.width, self.line = text, size, color, align, bold, width, line

    def height(self, w):
        return round(self.size * self.line) * n_lines(self.text, self.size, self.natural_width(w))

    def draw(self, s, x, y, w):
        w = self.natural_width(w)
        s._tb("Text", x, y, w, self.height(w), [para_xml(self.text, self.size, self.color, algn={"left": "l", "center": "ctr", "right": "r"}[self.talign],
                                                          bold=self.bold, line_px=round(self.size * self.line))])


class Statement(Block):
    """The "so, in this work ..." line: a big down arrow, then one or two centred lines in dark blue (19 pt).
    Used once on the objective slide (motivation bullets -> arrow -> what this study does)."""
    def __init__(self, text, arrow=True, size=38):
        self.text, self.arrow, self.size = text, arrow, size

    def height(self, w):
        return (70 + 14 if self.arrow else 0) + round(self.size * 1.5) * n_lines(self.text, self.size, w)

    def draw(self, s, x, y, w):
        if self.arrow:
            s.slide.shapes.add_picture(os.path.join(FRAME, "arrow-down.png"), Emu(round((x + w / 2 - 55) * PX)), Emu(round(y * PX)), Emu(110 * PX), Emu(70 * PX))
            y += 84
        lh = round(self.size * 1.5)
        s._tb("Statement", x, y, w, lh * n_lines(self.text, self.size, w), [para_xml(self.text, self.size, SAY, algn="ctr", line_px=lh)])


class KeyBox(Block):
    """Orange box with a dark border for THE takeaway sentence. Use it on two or three slides of a deck at most
    (the reference deck of this skill uses none); a plain sentence said aloud is the default."""
    def __init__(self, text, size=34, width=None):
        self.text, self.size, self.width = text, size, width

    def _w(self, w):
        return min(w, self.width or max(1100, text_width(plain(self.text), self.size, True) + 100))

    def height(self, w):
        return round(self.size * 1.35) * n_lines(self.text, self.size, self._w(w) - 88) + 30

    def draw(self, s, x, y, w):
        bw, h = self._w(w), self.height(w)
        bx = x + (w - bw) / 2
        s._append('<p:sp %s><p:nvSpPr><p:cNvPr id="%d" name="Key Box"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
                  '<p:spPr><a:xfrm><a:off x="%d" y="%d"/><a:ext cx="%d" cy="%d"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
                  '<a:solidFill><a:srgbClr val="%s"/></a:solidFill><a:ln w="38100"><a:solidFill><a:srgbClr val="%s"/></a:solidFill></a:ln></p:spPr>'
                  '<p:txBody><a:bodyPr wrap="square" lIns="%d" tIns="0" rIns="%d" bIns="0" rtlCol="0" anchor="ctr"><a:noAutofit/></a:bodyPr><a:lstStyle/>%s</p:txBody></p:sp>'
                  % (NS, s._id(), round(bx * PX), round(y * PX), round(bw * PX), round(h * PX), ORANGE, ORANGE_EDGE, 44 * PX, 44 * PX,
                     para_xml(self.text, self.size, BLACK, algn="ctr", bold=True, line_px=round(self.size * 1.35))))


class Figure(Block):
    """A picture with an optional caption (12 pt grey, centred under it).

    Figures made with the kit are 2x images, so without width/height the picture is placed at half its pixel size,
    which is exactly the size it was drawn for. width or height (px on the slide) rescales it, keeping the aspect.
    caption: one or two short lines; the second line is the place for condition labels of a result.
    video:   path of an mp4; the picture then is the poster frame and the clip plays in its place.
    alt:     description for screen readers (recommended for every figure).
    """
    def __init__(self, path, width=None, height=None, caption=None, alt=None, video=None, align="center", frame=False):
        from PIL import Image
        self.path, self.caption, self.alt, self.video, self.align, self.frame = path, caption, alt, video, align, frame
        with Image.open(path) as im:
            iw, ih = im.size
        if width and height:
            sc = min(width / iw, height / ih)
        elif width:
            sc = width / iw
        elif height:
            sc = height / ih
        else:
            sc = 0.5
        self.w0, self.h0 = iw * sc, ih * sc
        self.width = self.w0

    def _size(self, w):
        sc = min(1.0, w / self.w0)
        return self.w0 * sc, self.h0 * sc

    def _cap_h(self, w):
        return 0 if not self.caption else 8 + 32 * n_lines(self.caption, 24, max(w, 300))

    def height(self, w):
        fw, fh = self._size(w)
        return fh + self._cap_h(max(fw, min(w, 900)))

    def draw(self, s, x, y, w):
        fw, fh = self._size(w)
        if fw < self.w0 - 0.5:
            s._warn("figure %s shrunk from %d to %d px wide to fit" % (os.path.basename(self.path), self.w0, fw))
        fx = x + {"left": 0, "center": (w - fw) / 2, "right": w - fw}[self.align]
        box = (Emu(round(fx * PX)), Emu(round(y * PX)), Emu(round(fw * PX)), Emu(round(fh * PX)))
        if self.video:
            pic = s.slide.shapes.add_movie(self.video, *box, poster_frame_image=self.path, mime_type="video/mp4")
        else:
            pic = s.slide.shapes.add_picture(self.path, *box)
        c = pic._element.find(".//" + qn("p:cNvPr"))
        c.set("name", "Figure")
        if self.alt:
            c.set("descr", self.alt)
        if self.frame:
            sp = pic._element.find(qn("p:spPr"))
            sp.append(parse_xml('<a:ln %s w="9525"><a:solidFill><a:srgbClr val="AEB4BD"/></a:solidFill></a:ln>' % NS))
        if self.caption:
            cw = max(fw, min(w, 900))
            cx = fx + (fw - cw) / 2
            cx = min(max(cx, x), x + w - cw)
            s._tb("Caption", cx, y + fh + 8, cw, self._cap_h(cw) - 8, [para_xml(self.caption, 24, GREY, algn="ctr", line_px=32)])


class Table(Block):
    """A native, editable table in the house look: dark-blue header row with white bold text, light zebra rows,
    thin grey rules. Keep it small (a few rows, one short line per cell); big tables belong in the appendix.

    rows:       list of rows, the first is the header. Cells are strings (markup allowed).
    col_widths: px per column, or fractions that sum to 1, or None for equal columns
    align:      one letter per column, "l", "c" or "r" (default: first column left, number columns right, others centre)
    size:       font px (32 = 16 pt for a table that carries the slide, 27 = 13.5 pt beside a figure, 24 = 12 pt dense)
    highlight:  list of data-row numbers (1 = first row under the header) to tint, e.g. "our method"
    note:       a small grey line under the table (units, n, source of the numbers)
    compact:    tighter rows for a table of six or more rows under a figure
    """
    def __init__(self, rows, col_widths=None, align=None, size=27, width=None, highlight=(), note=None, compact=False, header=True, talign="center"):
        self.rows, self.col_widths, self.calign, self.size, self.width = rows, col_widths, align, size, width
        self.highlight, self.note, self.compact, self.header, self.align = set(highlight), note, compact, header, talign
        self.ncol = max(len(r) for r in rows)

    def _cols(self, w):
        n = self.ncol
        cw = self.col_widths
        if not cw:
            return [w / n] * n
        if sum(cw) <= 1.0001:
            return [w * c for c in cw]
        sc = min(1.0, w / sum(cw))
        return [c * sc for c in cw]

    def _align(self):
        if self.calign:
            return list(self.calign)
        out = []
        for c in range(self.ncol):
            cells = [plain(r[c]) for r in self.rows[1 if self.header else 0:] if c < len(r)]
            num = cells and all(re.fullmatch(r"[\s\d.,+\-−–%±<>≤≥~×/°a-zA-Zμσ·()]*", v) and re.search(r"\d", v) for v in cells)
            out.append("l" if c == 0 else ("r" if num else "c"))
        return out

    def _row_h(self, cols):
        m = 4 if self.compact else 9.45
        lh = round(self.size * 1.45)
        hs = []
        for r in self.rows:
            lines = max(n_lines(v, self.size, cols[c] - 2 * 9.45, 0) for c, v in enumerate(r))
            hs.append(lines * lh + 2 * m)
        return hs

    def _tw(self, w):
        w = self.natural_width(w)
        cols = self._cols(w)
        return sum(cols), cols

    def height(self, w):
        tw, cols = self._tw(w)
        return sum(self._row_h(cols)) + (8 + 32 * n_lines(self.note, 24, tw) if self.note else 0)

    def draw(self, s, x, y, w):
        tw, cols = self._tw(w)
        hs = self._row_h(cols)
        al = self._align()
        m = round((4 if self.compact else 9.45) * PX)
        lh = round(self.size * 1.45)

        def line(tag, color):
            return ('<a:%s w="12700" cap="flat" cmpd="sng" algn="ctr"><a:solidFill><a:srgbClr val="%s"/></a:solidFill><a:prstDash val="solid"/></a:%s>' % (tag, color, tag))

        trs = []
        for ri, r in enumerate(self.rows):
            head = self.header and ri == 0
            di = ri if self.header else ri + 1                 # data-row number, 1-based
            fill = BLUE if head else (HILITE if di in self.highlight else (ZEBRA if di % 2 == 0 else None))
            tcs = []
            for c in range(self.ncol):
                v = r[c] if c < len(r) else ""
                p = para_xml(v, self.size, "FFFFFF" if head else INK, algn={"l": "l", "c": "ctr", "r": "r"}[al[c]], bold=head, line_px=lh, spc=0)
                edge = HEADRULE if head else RULE
                tcs.append('<a:tc><a:txBody><a:bodyPr/><a:lstStyle/>%s</a:txBody><a:tcPr marL="60007" marR="60007" marT="%d" marB="%d" anchor="ctr">%s%s%s%s%s</a:tcPr></a:tc>'
                           % (p, m, m, line("lnL", edge), line("lnR", edge), line("lnT", edge), line("lnB", edge),
                              '<a:solidFill><a:srgbClr val="%s"/></a:solidFill>' % fill if fill else "<a:noFill/>"))
            trs.append('<a:tr h="%d">%s</a:tr>' % (round(hs[ri] * PX), "".join(tcs)))
        grid = "".join('<a:gridCol w="%d"/>' % round(c * PX) for c in cols)
        tx = x + {"left": 0, "center": (w - tw) / 2, "right": w - tw}[self.align]
        s._append('<p:graphicFrame %s><p:nvGraphicFramePr><p:cNvPr id="%d" name="Table"/><p:cNvGraphicFramePr><a:graphicFrameLocks noGrp="1"/></p:cNvGraphicFramePr><p:nvPr/></p:nvGraphicFramePr>'
                  '<p:xfrm><a:off x="%d" y="%d"/><a:ext cx="%d" cy="%d"/></p:xfrm><a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/table">'
                  '<a:tbl><a:tblPr/><a:tblGrid>%s</a:tblGrid>%s</a:tbl></a:graphicData></a:graphic></p:graphicFrame>'
                  % (NS, s._id(), round(tx * PX), round(y * PX), round(tw * PX), round(sum(hs) * PX), grid, "".join(trs)))
        if self.note:
            s._tb("Table Note", tx, y + sum(hs) + 8, tw, 32 * n_lines(self.note, 24, tw), [para_xml(self.note, 24, GREY, line_px=32)])


class Spacer(Block):
    def __init__(self, h):
        self.h = h

    def height(self, w):
        return self.h

    def draw(self, s, x, y, w):
        pass


class Col(Block):
    """Blocks stacked top to bottom (use inside a Row)."""
    def __init__(self, *blocks, gap=GAP, width=None):
        self.blocks, self.gap, self.width = blocks, gap, width

    def height(self, w):
        w = self.natural_width(w)
        return sum(b.height(w) for b in self.blocks) + self.gap * (len(self.blocks) - 1)

    def draw(self, s, x, y, w):
        w = self.natural_width(w)
        for b in self.blocks:
            bw = b.natural_width(w)
            bx = x + {"left": 0, "center": (w - bw) / 2, "right": w - bw}[b.align if b.width else "left"]
            b.draw(s, bx, y, bw)
            y += b.height(w) + self.gap


class Row(Block):
    """Blocks side by side: text beside a figure, a chart beside its reading, two panels.

    widths: px or fractions per cell (default: a figure or table keeps its own width, text takes the rest)
    gap:    px between cells (default 44)
    valign: "center" (default), "top"
    """
    def __init__(self, *blocks, widths=None, gap=44, valign="center"):
        self.blocks, self.widths, self.gap, self.valign = blocks, widths, gap, valign

    def _cells(self, w):
        n = len(self.blocks)
        free = w - self.gap * (n - 1)
        if self.widths:
            if sum(self.widths) <= 1.0001:
                return [free * f for f in self.widths]
            sc = min(1.0, free / sum(self.widths))
            return [v * sc for v in self.widths]
        fixed = [b.width for b in self.blocks]
        used = sum(v for v in fixed if v)
        flex = [i for i, v in enumerate(fixed) if not v]
        if used > free * (0.72 if flex else 1.0):                    # fixed blocks may not squeeze the text below 28 %
            sc = free * (0.72 if flex else 1.0) / used
            fixed = [v * sc if v else None for v in fixed]
            used = sum(v for v in fixed if v)
        share = (free - used) / len(flex) if flex else 0
        return [v if v else share for v in fixed]

    def height(self, w):
        return max(b.height(cw) for b, cw in zip(self.blocks, self._cells(w)))

    def draw(self, s, x, y, w):
        cells = self._cells(w)
        if not any(b.width is None for b in self.blocks) and not self.widths:          # all fixed: centre the group
            x += (w - sum(cells) - self.gap * (len(cells) - 1)) / 2
        h = self.height(w)
        for b, cw in zip(self.blocks, cells):
            bh = b.height(cw)
            by = y + ((h - bh) / 2 if self.valign == "center" else 0)
            b.draw(s, x, by, cw)
            x += cw + self.gap


# =====================================================================================================================
# slides
# =====================================================================================================================
class Slide:
    def __init__(self, deck, slide, kind):
        self.deck, self.slide, self.kind = deck, slide, kind
        self.blocks, self.placed = [], []
        self._refs, self._notes, self.valign, self.gap = None, None, "center", GAP
        self.section, self.title = None, None
        self.backup = False          # True for reference and appendix slides: not counted in the talk time
        self.fill = None             # share of the body height the content takes (set when the slide is drawn)

    # ---- low level
    def _id(self):
        ids = [int(e.get("id")) for e in self.slide.shapes._spTree.iter() if e.tag == qn("p:cNvPr")]
        return max(ids + [1]) + 1

    def _append(self, xml):
        self.slide.shapes._spTree.append(parse_xml(xml))

    def _tb(self, name, x, y, w, h, paras, anchor="t", wrap_text=True):
        self._append(textbox_xml(self._id(), name, x, y, w, h, paras, anchor, wrap_text))

    def _warn(self, msg):
        self.deck.warnings.append("slide %d: %s" % (self.deck.slides.index(self) + 1, msg))

    # ---- content
    def add(self, *blocks):
        """Stack blocks in the body, top to bottom. The stack is centred vertically between the slide title and the
        reference line (set .valign = "top" to start right under the title)."""
        self.blocks.extend(blocks)
        return self

    def place(self, block, x, y, w=None):
        """Put a block at an exact position (px), outside the automatic stack."""
        self.placed.append((block, x, y, w))
        return self

    def refs(self, text):
        """The small grey line at the bottom: only the sources cited on this slide, in short form
        ("[5] Berg et al., Cell, 189(18), 2026 · [7] ...") and picture credits. No takeaways or caveats here."""
        self._refs = text
        return self

    def notes(self, text):
        """Speaker notes = the script, and nothing else."""
        self._notes = text.strip("\n")
        return self

    # ---- drawing
    def _finish(self):
        if self.kind == "content":
            if self.title:
                self._tb("Slide Title", X0, Y_TITLE, 1780, 58, [para_xml("• " + self.title, 42, NAVY, bold=True, line_px=54)], wrap_text=False)
                if ":" in self.title or " - " in self.title or "—" in self.title:
                    self._warn('the slide title "%s" uses a "topic: explanation" form; write one plain noun phrase' % self.title)
                if text_width("• " + plain(self.title), 42, True) > 1728:
                    self._warn("the slide title is wider than the page (%d px); shorten it" % text_width("• " + plain(self.title), 42, True))
            y0 = Y_BODY if self.title else 140
            y1 = Y_END_REFS if self._refs else Y_END
            if self._refs:
                n = n_lines(self._refs, 18, 1780, 0)
                if n > 2:
                    self._warn("the reference line takes %d lines; keep it to two" % n)
                self._tb("References Line", X0, 996 - 26 * n, 1780, 26 * n, [para_xml(self._refs, 18, REF, line_px=26, spc=0)])
                y1 = min(y1, 996 - 26 * n - 14)
            w = X1 - X0
            if self.blocks:
                hs = [b.height(w) for b in self.blocks]
                total = sum(hs) + self.gap * (len(hs) - 1)
                if total > y1 - y0 + 1:
                    self._warn("the body is %d px too tall (%d of %d px); cut content or move it to the appendix" % (total - (y1 - y0), total, y1 - y0))
                self.fill = total / (y1 - y0)
                if not self.backup:
                    lone = [b for b in self.blocks if isinstance(b, Figure)] if len(self.blocks) == 1 else []
                    if lone and lone[0].w0 < 1500 and self.fill < 0.85:
                        self._warn("the figure stands alone but is only %d px wide; a figure that carries a slide is drawn on a 1688 px canvas "
                                   "(see the sizes in figures.md), with enough in it to fill that canvas" % lone[0].w0)
                    elif self.fill < 0.62:
                        self._warn("the body fills only %d %% of the height (the reference talk fills 75-95 %%): draw the figure larger and richer, "
                                   "or add the table or items the slide still lacks" % round(100 * self.fill))
                y = y0 + (max(0, (y1 - y0 - total)) / 2 if self.valign == "center" else 0)
                for b, h in zip(self.blocks, hs):
                    bw = b.natural_width(w)
                    bx = X0 + {"left": 0, "center": (w - bw) / 2, "right": w - bw}[b.align if b.width else "left"]
                    b.draw(self, bx, y, bw)
                    y += h + self.gap
        for b, x, y, w in self.placed:
            b.draw(self, x, y, w or b.natural_width(X1 - x))
        if self._notes is not None:
            body = self.slide.notes_slide.notes_text_frame._txBody
            for p in body.findall(qn("a:p")):
                body.remove(p)
            for ln in self._notes.split("\n"):
                if ln.strip():
                    body.append(parse_xml('<a:p %s><a:r><a:rPr lang="ko-KR" altLang="en-US" dirty="0"/><a:t>%s</a:t></a:r></a:p>' % (NS, esc(ln))))
                else:
                    body.append(parse_xml('<a:p %s><a:endParaRPr lang="ko-KR" altLang="en-US" dirty="0"/></a:p>' % NS))


class Deck:
    """A talk. Add slides in order, then save()."""
    def __init__(self, template=None):
        self.prs = Presentation(template or TEMPLATE)
        self.layouts = {l.name: l for l in self.prs.slide_layouts}
        self.slides, self.warnings = [], []

    def _new(self, layout, kind, title=None):
        sl = self.prs.slides.add_slide(self.layouts[layout])
        if title is not None:
            sl.shapes.title.text = title
        keep = sl.shapes.title._element if sl.shapes.title is not None else None
        for ph in list(sl.placeholders):                      # no stray empty placeholders
            if ph._element is not keep:
                ph._element.getparent().remove(ph._element)
        s = Slide(self, sl, kind)
        self.slides.append(s)
        return s

    # ---- slide kinds
    def cover(self, title, title_en=None, authors=None, affiliation=None, date=None, venue=None, event=None, notes=None):
        """Title slide. title and title_en may hold "\\n" (two lines read best; break a long English title yourself so it
        does not wrap at a hyphen). authors: "발표자 · 공저자 · 교신저자†"."""
        s = self._new("표지", "cover")
        tl = title.split("\n")
        blocks = [("title", 89 * len(tl))]
        if title_en:
            blocks += [("gap", 22), ("en", 42 * n_lines(title_en, 30, 1320))]
        if authors:
            blocks += [("gap", 54), ("authors", 52)]
        if affiliation:
            blocks += [("gap", 14), ("aff", 44 * (affiliation.count("\n") + 1))]
        total = sum(h for _, h in blocks)
        y = 190 + (558 - total) / 2
        ph = s.slide.shapes.title
        for kind, h in blocks:
            if kind == "title":
                ph.left, ph.top, ph.width, ph.height = Emu(300 * PX), Emu(round(y * PX)), Emu(1320 * PX), Emu(h * PX)
                tb = ph.text_frame._txBody
                for p in tb.findall(qn("a:p")):
                    tb.remove(p)
                for ln in tl:
                    tb.append(parse_xml('<a:p %s><a:pPr algn="ctr"><a:lnSpc><a:spcPts val="%d"/></a:lnSpc></a:pPr><a:r><a:rPr lang="ko-KR" altLang="en-US" dirty="0"/><a:t>%s</a:t></a:r></a:p>' % (NS, round(89 * 50), esc(ln))))
            elif kind == "en":
                s._tb("English Title", 300, y, 1320, h, [para_xml(title_en, 30, "5B6572", algn="ctr", line_px=42)])
            elif kind == "authors":
                s._tb("Authors", 300, y, 1320, h, [para_xml(authors, 40, BLACK, algn="ctr", bold=True, line_px=52)])
            elif kind == "aff":
                s._tb("Affiliation", 300, y, 1320, h, [para_xml(affiliation, 30, INK, algn="ctr", line_px=44)])
            y += h
        top = 968 if (event and (date or venue)) else 989           # one line sits in the middle of the tab
        if date and venue:
            s._tb("Date", 540, top, 420, 42, [para_xml(date, 28, INK, algn="ctr", line_px=42)])
            s._tb("Venue", 960, top, 420, 42, [para_xml(venue, 28, INK, algn="ctr", line_px=42)])
        elif date or venue:
            s._tb("Date", 540, top, 840, 42, [para_xml(date or venue, 28, INK, algn="ctr", line_px=42)])
        if event:
            s._tb("Event", 540, 1010 if (date or venue) else 989, 840, 42, [para_xml(event, 28, BLACK, algn="ctr", bold=True, line_px=42)])
        if notes:
            s.notes(notes)
        return s

    def toc(self, sections, title="목차", notes=None):
        """Contents: the section names only, as large navy lines. The same names go on the dividers and in the band."""
        s = self._new("본문", "plain", title)
        step = min(150, 750 / max(1, len(sections)))
        y = 174
        for i, name in enumerate(sections):
            s._tb("Section %d" % (i + 1), X0, y + i * step, 1600, 62, [para_xml("• " + name, 44, NAVY, bold=True, line_px=58)], wrap_text=False)
        if notes:
            s.notes(notes)
        return s

    def divider(self, section, notes=None):
        """Section divider: the frame and the section name centred. One per section of the contents slide."""
        s = self._new("간지", "plain", section)
        if notes:
            s.notes(notes)
        return s

    def content(self, section, title=None):
        """A normal slide: section name in the band, "• title" under it, then the blocks you add."""
        s = self._new("본문", "content", section)
        s.section, s.title = section, title
        return s

    def appendix(self, title, section="부록"):
        """An appendix slide; title like "A1. 기체 제원과 판정 기준"."""
        s = self.content(section, title)
        s.backup = True
        return s

    def conclusion(self, groups, section="결론", notes=None):
        """The one-page conclusion: "• 연구 동기 / • 연구 결과 / • 향후 계획", each with a few "bold lead: one line" items.

        groups: [("연구 동기", [("강건성의 필요", "조건을 미리 알기 어려운 착륙일수록 …"), ...]), ...]
                an item may also be a plain string.
        """
        s = self._new("본문", "plain", section)
        paras, first, h = [], True, 0
        for head, items in groups:
            if not first:
                paras.append(para_xml("", 24, INK, line_px=30)); h += 30
            paras.append(para_xml("• " + head, 42, NAVY, bold=True, line_px=54)); h += 54
            for it in items:
                text = it if isinstance(it, str) else "**%s**: %s" % (it[0], it[1])
                paras.append(para_xml(text, 34, INK, line_px=46, before_px=5, bullet="dia", marL_px=60, indent_px=-40))
                h += 5 + 46 * n_lines(text, 34, 1728 - 60)
            first = False
        if h > 850:
            s._warn("the conclusion page is %d px too tall; drop an item or shorten the lines" % (h - 850))
        y = 140 + max(0, (850 - h) / 2)
        s._tb("Conclusion Text", X0, y, 1728, h, paras)
        if notes:
            s.notes(notes)
        return s

    def closing(self, section="질의응답", thanks="감사합니다", ack=None, logos=None, notes=None):
        """Thank-you slide: big "감사합니다", the logos, and the acknowledgement line (funding statement) in navy.

        logos: image paths, left to right. Default: the university logo, preceded by the funder logo of the frame
               (assets/frame/logo-funder.png) when an acknowledgement is given. Pass your own list for another
               funder, or [] for none."""
        from PIL import Image
        s = self._new("본문", "plain", section)
        s._tb("Thanks", 70, 356, 1780, 129, [para_xml(thanks, 104, BLACK, algn="ctr", bold=True, line_px=125)])
        if logos is None:
            logos = ([os.path.join(FRAME, "logo-funder.png")] if ack else []) + [os.path.join(FRAME, "logo-color.png")]
        sizes = []
        for p in logos:
            with Image.open(p) as im:
                sizes.append((im.width * 210 / im.height, 210) if im.width / im.height < 2.2 else (560, im.height * 560 / im.width))
        total = sum(w for w, _ in sizes) + 60 * (len(sizes) - 1)
        x = (1920 - total) / 2
        for p, (w, h) in zip(logos, sizes):
            s.slide.shapes.add_picture(p, Emu(round(x * PX)), Emu(round((612 - h / 2) * PX)), Emu(round(w * PX)), Emu(round(h * PX)))
            x += w + 60
        if ack:
            s._tb("Acknowledgement", 70, 748, 1780, 44 * n_lines(ack, 30, 1780), [para_xml(ack, 30, NAVY, algn="ctr", line_px=44)])
        if notes:
            s.notes(notes)
        return s

    def references(self, items, section="참고문헌"):
        """Full reference list (12 pt), split over as many slides as it needs. items: ["[1] Author, “Title,” ...", ...]"""
        out, page, h = [], [], 0
        for it in items:
            ih = 9 + 35 * n_lines(it, 24, 1780)
            if page and h + ih > 820:
                out.append(page); page, h = [], 0
            page.append(it); h += ih
        if page:
            out.append(page)
        made = []
        for page in out:
            s = self._new("본문", "plain", section)
            s.backup = True
            s._tb("References", X0, 144, 1780, 820, [para_xml(it, 24, INK, line_px=35, before_px=0 if i == 0 else 9) for i, it in enumerate(page)])
            made.append(s)
        return made

    # ---- output
    def script_report(self):
        """(syllables of the talk, syllables of the back-up slides). A syllable here is a Hangul syllable or a
        digit (a digit is read as about one syllable); reference and appendix slides are back-up."""
        talk = sum(spoken(s._notes or "") for s in self.slides if not s.backup)
        back = sum(spoken(s._notes or "") for s in self.slides if s.backup)
        return talk, back

    def save(self, path, overwrite=False):
        """Write the deck. Refuses to replace an existing file unless overwrite=True: the presenter may have that
        file open in PowerPoint with hand edits, so new builds get a new name (v1.0, v1.1, ...)."""
        if os.path.exists(path) and not overwrite:
            raise FileExistsError("%s exists; save under a new version name, or pass overwrite=True if it is your own build output" % path)
        for s in self.slides:
            s._finish()
        self.prs.save(path)
        talk, back = self.script_report()
        print("saved %s: %d slides" % (path, len(self.slides)))
        if talk:
            print("script of the talk: %d syllables = %d min %02d s at 5 syllables/s%s"
                  % (talk, talk // 300, round(talk / 5) % 60, " (+ %d syllables on back-up slides)" % back if back else ""))
        fills = [(i, s.fill) for i, s in enumerate(self.slides, 1) if s.fill is not None and not s.backup]
        if fills:
            print("body filled, by slide: " + "  ".join("%d: %d%%" % (i, round(100 * f)) for i, f in fills) + "   (reference talk: 75-95 %)")
        for w in self.warnings:
            print("WARNING", w)
        return self.warnings


__all__ = ["Deck", "Slide", "Block", "Head", "Bullets", "Text", "Statement", "KeyBox", "Figure", "Table", "Spacer", "Col", "Row", "FRAME",
           "text_width", "n_lines", "plain", "spoken", "NAVY", "BLUE", "SAY", "INK", "GREY", "REF", "BLACK", "X0", "X1", "Y_BODY", "Y_END", "PX"]
