#!/usr/bin/env python3
"""preview: draw the slides of a .pptx to images with no other application.

PowerPoint is never started, so nothing asks the presenter for permission and the check works on any machine.
It draws what a lab deck is made of: layout frame, pictures, text boxes with real bullets, native tables, plain
shapes, video posters, slide-number fields. Text is set in the same faces PowerPoint uses (Arial + 맑은 고딕) with
the same word-wrap rule, so line breaks and overflow show up as they will on screen, to within a few pixels.
It is a preview, not PowerPoint: effects, charts, SmartArt and unusual shapes are skipped (and counted).

    python3 scripts/preview.py DECK.pptx OUT_DIR [--width 960] [--cols 3] [--slides 3,7-9]

Writes OUT_DIR/s-01.png ... and contact sheets OUT_DIR/sheet-1.png ... (12 slides each).
"""
import argparse, glob, io, os, re, sys
from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation

PX = 6350.0                                   # EMU per px on the 1920 x 1080 grid
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import labfonts as LF                                                  # noqa: E402

_cache, _glyph = {}, {}
is_ea = LF.is_ea


def load(face, size, symbol=False):
    path, idx = face
    key = (path, idx, max(4, int(round(size))), symbol)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(path, key[2], index=idx, encoding="symb") if symbol else ImageFont.truetype(path, key[2], index=idx)
    return _cache[key]


def has_glyph(face, ch):
    """True when the face really has a glyph for ch (not its 'missing glyph' box)."""
    key = (face, ch)
    if key not in _glyph:
        if ch.isspace():
            _glyph[key] = True
        else:
            f = load(face, 40)
            try:
                m, n = f.getmask(ch), f.getmask("\uffff")
                _glyph[key] = not (m.size == n.size and bytes(m) == bytes(n))
            except Exception:
                _glyph[key] = False
    return _glyph[key]


def face_for(ch, st):
    """The font file PowerPoint would take this character from on this machine."""
    if is_ea(ch):
        return LF.named_korean(st.ea, st.bold) or LF.korean_faces(st.bold)[0] or LF.latin_face(st.bold)
    lat = LF.latin_face(st.bold, st.italic)
    if ord(ch) < 0x2000 or lat is None or has_glyph(lat, ch):
        return lat or LF.korean_faces(st.bold)[0]
    for alt in [LF.named_korean(st.ea, st.bold) or LF.korean_faces(st.bold)[0]] + LF.symbol_faces():
        if alt and has_glyph(alt, ch):
            return alt
    return lat


def hexcolor(el, theme):
    """Colour of an element holding a:solidFill (or the solidFill itself); None when absent or noFill."""
    if el is None:
        return None
    sf = el if el.tag == A + "solidFill" else el.find(A + "solidFill")
    if sf is None or not len(sf):
        return None
    c = sf[0]
    if c.tag == A + "srgbClr":
        return "#" + c.get("val")
    if c.tag == A + "schemeClr":
        return "#" + theme.get({"tx1": "dk1", "tx2": "dk2", "bg1": "lt1", "bg2": "lt2"}.get(c.get("val"), c.get("val")), "000000")
    if c.tag == A + "sysClr":
        return "#" + (c.get("lastClr") or "000000")
    return None


def theme_colors(prs):
    out = {}
    try:
        from pptx.opc.constants import RELATIONSHIP_TYPE as RT
        t = prs.slide_masters[0].part.part_related_by(RT.THEME).blob.decode("utf-8")
        for k in ("dk1", "lt1", "dk2", "lt2", "accent1", "accent2", "accent3", "accent4", "accent5", "accent6", "hlink", "folHlink"):
            m = re.search(r"<a:%s>.*?(?:val|lastClr)=\"([0-9A-Fa-f]{6})\"" % k, t, flags=re.S)
            if m:
                out[k] = m.group(1)
    except Exception:
        pass
    return out


# ---------------------------------------------------------------------------------------------------------------------
# text
# ---------------------------------------------------------------------------------------------------------------------
class Style:
    def __init__(self, size=36.0, bold=False, italic=False, color="#000000", spc=0.0, ea=None, latin=None):
        self.size, self.bold, self.italic, self.color, self.spc, self.ea, self.latin = size, bold, italic, color, spc, ea, latin

    def merged(self, rpr, theme):
        s = Style(self.size, self.bold, self.italic, self.color, self.spc, self.ea, self.latin)
        if rpr is None:
            return s
        if rpr.get("sz"):
            s.size = int(rpr.get("sz")) / 50.0
        if rpr.get("b") is not None:
            s.bold = rpr.get("b") in ("1", "true")
        if rpr.get("i") is not None:
            s.italic = rpr.get("i") in ("1", "true")
        if rpr.get("spc") is not None:
            s.spc = int(rpr.get("spc")) / 50.0
        for tag, attr in ((A + "ea", "ea"), (A + "latin", "latin")):
            e = rpr.find(tag)
            if e is not None and e.get("typeface"):
                setattr(s, attr, e.get("typeface"))
        c = hexcolor(rpr, theme)
        if c:
            s.color = c
        return s

    def scaled(self, k):
        return Style(self.size * k, self.bold, self.italic, self.color, self.spc * k, self.ea, self.latin)


def width_of(text, st):
    w = 0.0
    for ch in text:
        w += load(face_for(ch, st), st.size).getlength(ch) + st.spc
    return w


def layout_paragraph(pieces, width, break_anywhere):
    """pieces: [(text, Style, baseline)] with "\\n" as forced breaks -> lines: [[(text, Style, baseline, x)]], and each
    line's width. Breaks at spaces; between any two East Asian characters as well when break_anywhere."""
    atoms = []                                            # (text, style, baseline, is_space, breakable_before)
    for text, st, base in pieces:
        if text == "\n":
            atoms.append(("\n", st, base, False, False)); continue
        buf = ""
        for ch in text:
            if ch == " ":
                if buf:
                    atoms.append((buf, st, base, False, False)); buf = ""
                atoms.append((" ", st, base, True, False))
            elif break_anywhere and is_ea(ch):
                if buf:
                    atoms.append((buf, st, base, False, False)); buf = ""
                atoms.append((ch, st, base, False, True))
            elif ch in "–-/" and buf:                       # a line may also break after a dash or a slash
                atoms.append((buf + ch, st, base, False, False)); buf = ""
                atoms.append(("", st, base, False, True))
            else:
                buf += ch
        if buf:
            atoms.append((buf, st, base, False, False))
    lines, cur, cw = [], [], 0.0

    def flush():
        nonlocal cur, cw
        while cur and cur[-1][3]:                         # trailing spaces do not count
            cw -= cur[-1][5]; cur.pop()
        lines.append((cur, cw)); cur, cw = [], 0.0

    i = 0
    while i < len(atoms):
        text, st, base, space, soft = atoms[i]
        if text == "\n":
            flush(); i += 1; continue
        # a word = this atom plus the following atoms up to the next break opportunity
        j, word, ww = i, [], 0.0
        while j < len(atoms):
            t2, s2, b2, sp2, soft2 = atoms[j]
            if t2 == "\n" or (j > i and (sp2 or soft2 or atoms[j - 1][3])):
                break
            w2 = width_of(t2, s2)
            word.append((t2, s2, b2, sp2, soft2, w2)); ww += w2; j += 1
            if sp2:
                break
        if space:
            if cur:
                cur.append(word[0]); cw += ww
        else:
            if cur and cw + ww > width + 0.5:
                flush()
            cur.extend(word); cw += ww
        i = j
    flush()
    return lines


class TextBody:
    """Lays out and draws a txBody (a text box, a placeholder, a table cell)."""
    def __init__(self, txbody, theme, base_style, defaults=None, slide_no=None):
        self.theme, self.paras = theme, []
        bp = txbody.find(A + "bodyPr")
        self.bp = dict(bp.attrib) if bp is not None else {}
        lst = txbody.find(A + "lstStyle")
        for p in txbody.findall(A + "p"):
            ppr = p.find(A + "pPr")
            lvl = int(ppr.get("lvl", "0")) if ppr is not None else 0
            d = {}
            for src in (defaults, lst):                    # inherited paragraph properties: layout placeholder, then the shape's own list style
                if src is not None:
                    lp = src.find(A + "lvl%dpPr" % (lvl + 1))
                    if lp is not None:
                        d.update(self._ppr(lp))
                        dr = lp.find(A + "defRPr")
                        if dr is not None:
                            d["style"] = d.get("style", base_style).merged(dr, theme)
            if ppr is not None:
                d.update(self._ppr(ppr))
            st0 = d.get("style", base_style)
            pieces = []
            for ch in p:
                if ch.tag == A + "r":
                    rp = ch.find(A + "rPr"); t = ch.find(A + "t")
                    base = int(rp.get("baseline", "0")) if rp is not None else 0
                    pieces.append(((t.text or "") if t is not None else "", st0.merged(rp, theme), base))
                elif ch.tag == A + "br":
                    pieces.append(("\n", st0, 0))
                elif ch.tag == A + "fld":
                    rp = ch.find(A + "rPr"); t = ch.find(A + "t")
                    text = str(slide_no) if ch.get("type") == "slidenum" and slide_no else ((t.text or "") if t is not None else "")
                    pieces.append((text, st0.merged(rp, theme), 0))
            end = p.find(A + "endParaRPr")
            d["empty_style"] = st0.merged(end, theme)
            d["pieces"], d["style0"] = pieces, st0
            self.paras.append(d)

    def _ppr(self, ppr):
        d = {}
        for k in ("algn", "marL", "indent", "latinLnBrk"):
            if ppr.get(k) is not None:
                d[k] = ppr.get(k)
        for tag in ("lnSpc", "spcBef", "spcAft"):
            e = ppr.find(A + tag)
            if e is not None and len(e):
                d[tag] = ("pts", int(e[0].get("val")) / 50.0) if e[0].tag == A + "spcPts" else ("pct", int(e[0].get("val")) / 100000.0)
        if ppr.find(A + "buNone") is not None:
            d["bullet"] = None
        bc = ppr.find(A + "buChar")
        if bc is not None:
            bf, bs, bcl = ppr.find(A + "buFont"), ppr.find(A + "buSzPct"), ppr.find(A + "buClr")
            d["bullet"] = dict(char=bc.get("char"), font=bf.get("typeface") if bf is not None else None,
                               pct=int(bs.get("val")) / 100000.0 if bs is not None else 1.0, color=hexcolor(bcl, self.theme) if bcl is not None else None)
        return d

    def insets(self):
        g = lambda k, dflt: float(self.bp.get(k, dflt)) / PX
        return g("lIns", 91440), g("tIns", 45720), g("rIns", 91440), g("bIns", 45720)

    def layout(self, width):
        """-> list of (y offset, line height, [(text, style, baseline, x)], bullet or None), and the total height."""
        l, t, r, b = self.insets()
        wrap = self.bp.get("wrap", "square") != "none"
        out, y = [], 0.0
        for k, d in enumerate(self.paras):
            marL, ind = float(d.get("marL", 0)) / PX, float(d.get("indent", 0)) / PX
            avail = (width - l - r - marL) if wrap else 1e9
            size = max([st.size for tx, st, _ in d["pieces"] if tx != "\n"] or [d["empty_style"].size])
            natural = size * 1.2
            ls = d.get("lnSpc", ("pct", 1.0))
            lh = ls[1] if ls[0] == "pts" else natural * ls[1]
            sb = d.get("spcBef")
            if sb and k > 0:
                y += sb[1] if sb[0] == "pts" else natural * sb[1]
            lines = layout_paragraph(d["pieces"], avail, d.get("latinLnBrk") != "0") if d["pieces"] else [([], 0.0)]
            for n, (atoms, lw) in enumerate(lines):
                al = d.get("algn", "l")
                x0 = l + marL + (0 if al == "l" else ((avail - lw) / 2 if al == "ctr" else avail - lw)) if wrap else \
                    (l if al == "l" else ((width - lw) / 2 if al == "ctr" else width - r - lw))
                xs, row = x0, []
                for (tx, st, base, sp, soft, w) in atoms:
                    row.append((tx, st, base, xs)); xs += w
                bullet = (d.get("bullet"), l + marL + ind, size, d["style0"].color) if (n == 0 and d.get("bullet") and d["pieces"]) else None
                out.append((y, lh, row, bullet, size))
                y += lh
            sa = d.get("spcAft")
            if sa:
                y += sa[1] if sa[0] == "pts" else natural * sa[1]
        return out, y

    def height(self, width):
        l, t, r, b = self.insets()
        return self.layout(width)[1] + t + b

    def draw(self, draw, x, y, w, h, anchor=None):
        l, t, r, b = self.insets()
        rows, total = self.layout(w)
        anchor = anchor or self.bp.get("anchor", "t")
        top = y + t if anchor == "t" else (y + (h - total) / 2 if anchor == "ctr" else y + h - b - total)
        for (yo, lh, row, bullet, size) in rows:
            base_y = top + yo + lh * 0.5 + size * 0.36            # baseline: the line box centred on the letters
            if bullet:
                bd, bx, bsz, bcol = bullet
                self._bullet(draw, bd, x + bx, base_y, bsz, bcol)
            for (tx, st, base, xs) in row:
                self._text(draw, x + xs, base_y - (st.size * 0.33 if base > 0 else (-st.size * 0.12 if base < 0 else 0)), tx,
                           st if not base else st.scaled(0.66))

    def _text(self, draw, x, y, text, st):
        seg, cur = "", None
        for ch in text + "\0":
            fc = None if ch == "\0" else face_for(ch, st)
            if (fc != cur or st.spc) and seg:
                f = load(cur, st.size)
                draw.text((x, y), seg, font=f, fill=st.color, anchor="ls")
                x += f.getlength(seg) + st.spc * len(seg); seg = ""
            cur = fc
            if ch != "\0":
                seg += ch

    def _bullet(self, draw, bd, x, y, size, color):
        sz = size * bd["pct"]
        col = bd["color"] or color
        st = Style(sz, False, False, col)
        if (bd["font"] or "").lower().startswith("wingdings"):
            wd = LF.wingdings()
            if wd:
                try:
                    draw.text((x, y), chr(0xF000 + ord(bd["char"])), font=load(wd, sz, symbol=True), fill=col, anchor="ls"); return
                except Exception:
                    pass
            ch = {"v": "❖", "§": "▪", "l": "●", "n": "■", "Ø": "➢", "ü": "✓"}.get(bd["char"], "•")
            draw.text((x, y), ch, font=load(face_for(ch, st), sz), fill=col, anchor="ls"); return
        draw.text((x, y), bd["char"], font=load(face_for(bd["char"], st), sz), fill=col, anchor="ls")


# ---------------------------------------------------------------------------------------------------------------------
# shapes
# ---------------------------------------------------------------------------------------------------------------------
class Renderer:
    def __init__(self, prs):
        self.prs, self.theme = prs, theme_colors(prs)
        self.skipped = {}
        self.ink = "#" + self.theme.get("dk1", "000000")

    def skip(self, what):
        self.skipped[what] = self.skipped.get(what, 0) + 1

    def background(self, slide):
        for part in (slide, slide.slide_layout, slide.slide_layout.slide_master):
            bg = part._element.find(P + "cSld").find(P + "bg")
            if bg is not None:
                c = hexcolor(bg.find(P + "bgPr"), self.theme)
                if c:
                    return c
        return "#FFFFFF"

    def xfrm(self, el, slide, tf):
        """Position and size of a shape in px: its own a:xfrm, else the layout placeholder's."""
        sp = el.find(P + "spPr")
        x = sp.find(A + "xfrm") if sp is not None else None
        if x is None:
            x = el.find(P + "xfrm")
        if x is None:
            ph = el.find(".//" + P + "ph")
            if ph is not None and slide is not None:
                lp = self.layout_ph(slide, ph)
                if lp is not None:
                    return self.xfrm(lp, None, tf)
            return None
        off, ext = x.find(A + "off"), x.find(A + "ext")
        if off is None or ext is None:
            return None
        ax, ay, sx, sy = tf
        return (ax + int(off.get("x")) / PX * sx, ay + int(off.get("y")) / PX * sy, int(ext.get("cx")) / PX * sx, int(ext.get("cy")) / PX * sy)

    def layout_ph(self, slide, ph):
        kind, idx = ph.get("type", "body"), ph.get("idx", "0")
        for sp in slide.slide_layout._element.iter(P + "sp"):
            lp = sp.find(".//" + P + "ph")
            if lp is None:
                continue
            lk = lp.get("type", "body")
            if (lk == kind or {lk, kind} <= {"title", "ctrTitle"}) and (lp.get("idx", "0") == idx or kind in ("title", "ctrTitle")):
                return sp
        return None

    def draw_tree(self, img, draw, tree, part, slide, slide_no, tf=(0.0, 0.0, 1.0, 1.0), layout_pass=False):
        for el in tree:
            tag = el.tag
            try:
                if tag == P + "sp":
                    if layout_pass and el.find(".//" + P + "ph") is not None:
                        continue                                   # layout placeholders are prompts, not content
                    self.shape(img, draw, el, slide, slide_no, tf)
                elif tag == P + "pic":
                    self.picture(img, el, part, tf)
                elif tag == P + "graphicFrame":
                    if el.find(".//" + A + "tbl") is not None:
                        self.table(draw, el, slide_no, tf)
                    else:
                        self.skip("chart or embedded object")
                elif tag == P + "grpSp":
                    g = el.find(P + "grpSpPr").find(A + "xfrm")
                    if g is None:
                        self.draw_tree(img, draw, el, part, slide, slide_no, tf, layout_pass); continue
                    off, ext, co, ce = g.find(A + "off"), g.find(A + "ext"), g.find(A + "chOff"), g.find(A + "chExt")
                    sx = int(ext.get("cx")) / max(1, int(ce.get("cx"))); sy = int(ext.get("cy")) / max(1, int(ce.get("cy")))
                    ax, ay, px, py = tf
                    ntf = (ax + (int(off.get("x")) - int(co.get("x")) * sx) / PX * px, ay + (int(off.get("y")) - int(co.get("y")) * sy) / PX * py, px * sx, py * sy)
                    self.draw_tree(img, draw, el, part, slide, slide_no, ntf, layout_pass)
                elif tag == P + "cxnSp":
                    self.connector(draw, el, tf)
            except Exception as e:                                 # one odd shape must not lose the page
                self.skip("%s (%s)" % (tag.split("}")[1], type(e).__name__))

    def shape(self, img, draw, el, slide, slide_no, tf):
        box = self.xfrm(el, slide, tf)
        if box is None:
            return
        x, y, w, h = box
        sp = el.find(P + "spPr")
        geom = sp.find(A + "prstGeom") if sp is not None else None
        prst = geom.get("prst") if geom is not None else "rect"
        fill = hexcolor(sp, self.theme) if sp is not None else None
        ln = sp.find(A + "ln") if sp is not None else None
        lcol = hexcolor(ln, self.theme) if ln is not None else None
        lw = max(1, round(int(ln.get("w", "9525")) / PX)) if ln is not None else 1
        if fill or lcol:
            if prst == "roundRect":
                adj = 16667
                gd = geom.find(".//" + A + "gd")
                if gd is not None and gd.get("fmla", "").startswith("val "):
                    adj = int(gd.get("fmla")[4:])
                draw.rounded_rectangle([x, y, x + w, y + h], radius=min(w, h) * adj / 100000.0, fill=fill, outline=lcol, width=lw if lcol else 0)
            elif prst == "ellipse":
                draw.ellipse([x, y, x + w, y + h], fill=fill, outline=lcol, width=lw if lcol else 0)
            elif prst == "line":
                draw.line([x, y, x + w, y + h], fill=lcol or fill, width=lw)
            else:
                if prst not in ("rect",):
                    self.skip("shape outline '%s' drawn as a rectangle" % prst)
                draw.rectangle([x, y, x + w, y + h], fill=fill, outline=lcol, width=lw if lcol else 0)
        tx = el.find(P + "txBody")
        if tx is None:
            return
        base, defaults = Style(36.0, False, False, self.ink), None
        ph = el.find(".//" + P + "ph")
        if ph is not None and slide is not None:
            lp = self.layout_ph(slide, ph)
            if lp is not None and lp.find(P + "txBody") is not None:
                defaults = lp.find(P + "txBody").find(A + "lstStyle")
                lbp = lp.find(P + "txBody").find(A + "bodyPr")
                bp = tx.find(A + "bodyPr")
                if bp is not None and lbp is not None:
                    for k, v in lbp.attrib.items():                # the slide's own bodyPr wins, the layout fills the rest
                        if k not in bp.attrib:
                            bp.set(k, v)
        tb = TextBody(tx, self.theme, base, defaults, slide_no)
        tb.draw(draw, x, y, w, h)

    def picture(self, img, el, part, tf):
        box = self.xfrm(el, None, tf)
        blip = el.find(".//" + A + "blip")
        if box is None or blip is None or blip.get(R + "embed") is None:
            return
        x, y, w, h = box
        im = Image.open(io.BytesIO(part.related_part(blip.get(R + "embed")).blob))
        im = im.convert("RGBA")
        sr = el.find(".//" + A + "srcRect")
        if sr is not None:
            g = lambda k: int(sr.get(k, "0")) / 100000.0
            im = im.crop((im.width * g("l"), im.height * g("t"), im.width * (1 - g("r")), im.height * (1 - g("b"))))
        if w < 1 or h < 1:
            return
        im = im.resize((max(1, round(w)), max(1, round(h))), Image.LANCZOS)
        img.paste(im, (round(x), round(y)), im)
        ln = el.find(P + "spPr").find(A + "ln") if el.find(P + "spPr") is not None else None
        c = hexcolor(ln, self.theme) if ln is not None else None
        if c:
            ImageDraw.Draw(img).rectangle([x, y, x + w, y + h], outline=c, width=1)

    def connector(self, draw, el, tf):
        box = self.xfrm(el, None, tf)
        sp = el.find(P + "spPr")
        c = hexcolor(sp.find(A + "ln"), self.theme) if sp is not None and sp.find(A + "ln") is not None else None
        if box and c:
            x, y, w, h = box
            xf = sp.find(A + "xfrm")
            if xf is not None and xf.get("flipV") == "1":
                draw.line([x, y + h, x + w, y], fill=c, width=2)
            else:
                draw.line([x, y, x + w, y + h], fill=c, width=2)

    def table(self, draw, el, slide_no, tf):
        box = self.xfrm(el, None, tf)
        if box is None:
            return
        x0, y0, _, _ = box
        tbl = el.find(".//" + A + "tbl")
        cols = [int(g.get("w")) / PX for g in tbl.find(A + "tblGrid").findall(A + "gridCol")]
        ink = Style(36.0, False, False, self.ink)
        rows = []
        for tr in tbl.findall(A + "tr"):
            cells, hmin, c = [], int(tr.get("h")) / PX, 0
            for tc in tr.findall(A + "tc"):
                span = int(tc.get("gridSpan", "1"))
                cw = sum(cols[c:c + span]) if c < len(cols) else 0
                pr = tc.find(A + "tcPr")
                at = dict(pr.attrib) if pr is not None else {}
                tb = TextBody(tc.find(A + "txBody"), self.theme, ink, None, slide_no) if tc.find(A + "txBody") is not None else None
                if tb is not None:
                    tb.bp = dict(lIns=at.get("marL", "91440"), rIns=at.get("marR", "91440"), tIns=at.get("marT", "45720"), bIns=at.get("marB", "45720"), wrap="square")
                    if tc.get("hMerge") != "1" and tc.get("vMerge") != "1":
                        hmin = max(hmin, tb.height(cw))
                cells.append((tc, pr, at, tb, c, cw, span))
                c += span
            rows.append((cells, hmin))
        y = y0
        for cells, rh in rows:
            for tc, pr, at, tb, c, cw, span in cells:
                if tc.get("hMerge") == "1" or tc.get("vMerge") == "1":
                    continue
                cx = x0 + sum(cols[:c])
                fill = hexcolor(pr, self.theme) if pr is not None else None
                if fill:
                    draw.rectangle([cx, y, cx + cw, y + rh], fill=fill)
                if pr is not None:
                    for tag, seg in (("lnL", [cx, y, cx, y + rh]), ("lnR", [cx + cw, y, cx + cw, y + rh]), ("lnT", [cx, y, cx + cw, y]), ("lnB", [cx, y + rh, cx + cw, y + rh])):
                        ln = pr.find(A + tag)
                        col = hexcolor(ln, self.theme) if ln is not None else None
                        if col:
                            draw.line(seg, fill=col, width=max(1, round(int(ln.get("w", "12700")) / PX)))
                if tb is not None:
                    tb.draw(draw, cx, y, cw, rh, anchor={"ctr": "ctr", "b": "b"}.get(at.get("anchor", "t"), "t"))
            y += rh

    def slide_image(self, slide, slide_no):
        img = Image.new("RGB", (1920, 1080), self.background(slide))
        draw = ImageDraw.Draw(img)
        lay = slide.slide_layout
        self.draw_tree(img, draw, lay._element.find(P + "cSld").find(P + "spTree"), lay.part, slide, slide_no, layout_pass=True)
        self.draw_tree(img, draw, slide._element.find(P + "cSld").find(P + "spTree"), slide.part, slide, slide_no)
        return img


def contact_sheets(pages, out, cols=3, tw=640):
    made = []
    per = 4 * cols
    for k in range(0, len(pages), per):
        ims = [Image.open(p).convert("RGB") for p in pages[k:k + per]]
        th = round(tw * ims[0].height / ims[0].width)
        rows = (len(ims) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * tw + (cols + 1) * 8, rows * th + (rows + 1) * 8), "#888888")
        for i, im in enumerate(ims):
            sheet.paste(im.resize((tw, th), Image.LANCZOS), (8 + (i % cols) * (tw + 8), 8 + (i // cols) * (th + 8)))
        path = os.path.join(out, "sheet-%d.png" % (k // per + 1))
        sheet.save(path); made.append(path)
    return made


def render(pptx, out, width=960, cols=3, only=None):
    """Draw every slide (or the 1-based numbers in `only`) to OUT/s-NN.png and build the contact sheets."""
    os.makedirs(out, exist_ok=True)
    for f in glob.glob(os.path.join(out, "s-*.png")) + glob.glob(os.path.join(out, "sheet-*.png")):
        os.remove(f)
    prs = Presentation(pptx)
    if abs(prs.slide_width - 12192000) > 10 or abs(prs.slide_height - 6858000) > 10:
        print("note: the deck is not 13.333 x 7.5 in; the preview assumes that page size", file=sys.stderr)
    r = Renderer(prs)
    pages = []
    for i, slide in enumerate(prs.slides, 1):
        if only and i not in only:
            continue
        im = r.slide_image(slide, i)
        if width != 1920:
            im = im.resize((width, round(width * 1080 / 1920)), Image.LANCZOS)
        path = os.path.join(out, "s-%02d.png" % i)
        im.save(path); pages.append(path)
    sheets = contact_sheets(pages, out, cols)
    for what, n in r.skipped.items():
        print("not drawn: %s x%d" % (what, n), file=sys.stderr)
    return pages, sheets


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pptx"); ap.add_argument("out")
    ap.add_argument("--width", type=int, default=960); ap.add_argument("--cols", type=int, default=3)
    ap.add_argument("--slides", help="for example 3,7-9")
    a = ap.parse_args()
    only = None
    if a.slides:
        only = set()
        for part in a.slides.split(","):
            lo, _, hi = part.partition("-")
            only.update(range(int(lo), int(hi or lo) + 1))
    pages, sheets = render(a.pptx, a.out, a.width, a.cols, only)
    print("drew %d slides -> %s (s-NN.png, %d contact sheet%s)" % (len(pages), a.out, len(sheets), "" if len(sheets) == 1 else "s"))


if __name__ == "__main__":
    main()
