#!/usr/bin/env python3
"""Builds assets/template.pptx: the lab frame as real PowerPoint layouts.

Run this only when the frame itself changes (new band image, new logo, another footer colour).
Decks are built from the finished template with labdeck.py; nobody needs to run this for a normal talk.

    python3 scripts/make_template.py [OUT.pptx] [FRAME_DIR]

FRAME_DIR (default assets/frame) holds band.png, band-cover.png, logo-footer-white.png and logo-color.png: give
another folder with the same file names to make a template for another institution without touching the skill, and
pass the result to Deck(template=...).

Layouts written (16:9, 13.333 x 7.5 in; all coordinates below are in slide px on a 1920 x 1080 grid):
  "표지"  cover: light grey page, patterned band, white rounded card for the title, white tab for date / venue / event, colour logo
  "본문"  content: band with the navy title plate (section name as the title placeholder), grey footer bar with
          "Slide n" (a real slide-number field, so numbers stay right when slides are added by hand) and the white logo
  "간지"  section divider: the same frame, the section name centred in the body
The theme carries the deck's fonts (Arial + 맑은 고딕) and colours, so text typed by hand in PowerPoint matches.
"""
import copy, os, re, sys
from lxml import etree
from pptx import Presentation
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.oxml import parse_xml
from pptx.oxml.ns import qn
from pptx.util import Emu

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FRAME = os.path.join(ROOT, "assets", "frame")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "assets", "template.pptx")
if len(sys.argv) > 2:
    FRAME = os.path.abspath(sys.argv[2])

PX = 6350                                    # EMU per slide px (1920 px = 13.333 in)
NS = ('xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
      'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"')
LATIN, EA = "Arial", "맑은 고딕"            # theme fonts (what "+mn-lt" / the Korean script entry resolve to)
# Runs declare Arial for everything, as the reference talk file does; PowerPoint substitutes the machine's Korean face.
FONT = '<a:latin typeface="Arial" pitchFamily="34" charset="0"/><a:ea typeface="Arial" pitchFamily="34" charset="-122"/><a:cs typeface="Arial" pitchFamily="34" charset="-120"/>'
COLORS = dict(dk1="1C2430", lt1="FFFFFF", dk2="555B64", lt2="E8E9EA", accent1="002770", accent2="0B3D91",
              accent3="12357A", accent4="EB6834", accent5="2A78D6", accent6="D9D9D9", hlink="0563C1", folHlink="954F72")


def xfrm(x, y, w, h):
    return '<a:xfrm><a:off x="%d" y="%d"/><a:ext cx="%d" cy="%d"/></a:xfrm>' % (x * PX, y * PX, w * PX, h * PX)


def rect(sid, name, x, y, w, h, fill, geom="rect", adj=None):
    av = '<a:avLst><a:gd name="adj" fmla="val %d"/></a:avLst>' % adj if adj is not None else "<a:avLst/>"
    return parse_xml('<p:sp %s><p:nvSpPr><p:cNvPr id="%d" name="%s"/><p:cNvSpPr/><p:nvPr userDrawn="1"/></p:nvSpPr><p:spPr>%s'
                     '<a:prstGeom prst="%s">%s</a:prstGeom><a:solidFill><a:srgbClr val="%s"/></a:solidFill><a:ln><a:noFill/></a:ln></p:spPr>'
                     '<p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:endParaRPr lang="ko-KR"/></a:p></p:txBody></p:sp>'
                     % (NS, sid, name, xfrm(x, y, w, h), geom, av, fill))


def picture(layout, sid, name, path, x, y, w, h):
    _, rid = layout.part.get_or_add_image_part(path)
    return parse_xml('<p:pic %s><p:nvPicPr><p:cNvPr id="%d" name="%s"/><p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr userDrawn="1"/></p:nvPicPr>'
                     '<p:blipFill><a:blip r:embed="%s"/><a:stretch><a:fillRect/></a:stretch></p:blipFill>'
                     '<p:spPr>%s<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr></p:pic>' % (NS, sid, name, rid, xfrm(x, y, w, h)))


def slide_number(sid, x, y, w, h):
    rpr = '<a:rPr lang="en-US" sz="1500" dirty="0"><a:solidFill><a:srgbClr val="D9D9D9"/></a:solidFill>%s</a:rPr>' % FONT
    return parse_xml('<p:sp %s><p:nvSpPr><p:cNvPr id="%d" name="Slide Number"/><p:cNvSpPr txBox="1"/><p:nvPr userDrawn="1"/></p:nvSpPr><p:spPr>%s'
                     '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr>'
                     '<p:txBody><a:bodyPr wrap="none" lIns="0" tIns="0" rIns="0" bIns="0" rtlCol="0" anchor="ctr"/><a:lstStyle/>'
                     '<a:p><a:pPr algn="ctr"/><a:r>%s<a:t>Slide </a:t></a:r>'
                     '<a:fld id="{7B3A1E70-5C1F-4B8E-9E55-0A6B6C1D2F31}" type="slidenum">%s<a:t>‹#›</a:t></a:fld></a:p></p:txBody></p:sp>'
                     % (NS, sid, xfrm(x, y, w, h), rpr, rpr))


def title_ph(sid, x, y, w, h, sz, color, algn, wrap, ph_type="title", spc=0):
    return parse_xml('<p:sp %s><p:nvSpPr><p:cNvPr id="%d" name="Title"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr><p:nvPr><p:ph type="%s"/></p:nvPr></p:nvSpPr>'
                     '<p:spPr>%s<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr>'
                     '<p:txBody><a:bodyPr wrap="%s" lIns="0" tIns="0" rIns="0" bIns="0" rtlCol="0" anchor="ctr"><a:noAutofit/></a:bodyPr>'
                     '<a:lstStyle><a:lvl1pPr marL="0" indent="0" algn="%s" latinLnBrk="0"><a:lnSpc><a:spcPct val="115000"/></a:lnSpc><a:spcBef><a:spcPts val="0"/></a:spcBef><a:buNone/>'
                     '<a:defRPr lang="ko-KR" sz="%d" b="1" kern="0" spc="%d"><a:solidFill><a:srgbClr val="%s"/></a:solidFill>%s</a:defRPr></a:lvl1pPr></a:lstStyle>'
                     '<a:p><a:r><a:rPr lang="ko-KR"/><a:t>제목</a:t></a:r></a:p></p:txBody></p:sp>'
                     % (NS, sid, ph_type, xfrm(x, y, w, h), wrap, algn, sz, spc, color, FONT))


def clear(layout, name, bg=None):
    """Empty a layout: no placeholders, its own name, optional background colour."""
    cs = layout._element.find(qn("p:cSld"))
    cs.set("name", name)
    tree = cs.find(qn("p:spTree"))
    for el in list(tree):
        if el.tag in (qn("p:sp"), qn("p:pic"), qn("p:graphicFrame"), qn("p:grpSp"), qn("p:cxnSp")):
            tree.remove(el)
    old = cs.find(qn("p:bg"))
    if old is not None:
        cs.remove(old)
    if bg:
        cs.insert(0, parse_xml('<p:bg %s><p:bgPr><a:solidFill><a:srgbClr val="%s"/></a:solidFill><a:effectLst/></p:bgPr></p:bg>' % (NS, bg)))
    return tree


def frame(layout, tree):
    """Band, footer bar, "Slide n" and the white logo: the part every content slide shares."""
    tree.append(picture(layout, 2, "Band", os.path.join(FRAME, "band.png"), 0, 0, 1920, 98))
    tree.append(rect(3, "Footer Bar", 0, 1008, 1920, 72, "595758"))
    tree.append(slide_number(4, 760, 1022, 400, 44))
    tree.append(picture(layout, 5, "Footer Logo", os.path.join(FRAME, "logo-footer-white.png"), 1642, 1014, 268, 61))


prs = Presentation()
prs.slide_width, prs.slide_height = Emu(1920 * PX), Emu(1080 * PX)
master = prs.slide_masters[0]

# ---- theme: fonts and colours of the deck
theme = master.part.part_related_by(RT.THEME)
t = theme.blob.decode("utf-8")
for tag in ("majorFont", "minorFont"):
    m = re.search(r"<a:%s>.*?</a:%s>" % (tag, tag), t, flags=re.S)
    body = m.group(0)
    body = re.sub(r'<a:latin typeface="[^"]*"', '<a:latin typeface="%s"' % LATIN, body, count=1)
    body = re.sub(r'<a:ea typeface="[^"]*"', '<a:ea typeface="%s"' % EA, body, count=1)
    body = re.sub(r'(<a:font script="Hang" typeface=")[^"]*"', r'\g<1>%s"' % EA, body)
    t = t.replace(m.group(0), body)
for k, v in COLORS.items():
    t = re.sub(r"<a:%s>.*?</a:%s>" % (k, k), '<a:%s><a:srgbClr val="%s"/></a:%s>' % (k, v, k), t, count=1, flags=re.S)
t = re.sub(r'<a:clrScheme name="[^"]*"', '<a:clrScheme name="Lab deck"', t, count=1)
t = re.sub(r'<a:fontScheme name="[^"]*"', '<a:fontScheme name="Lab deck"', t, count=1)
theme._blob = t.encode("utf-8")

# ---- master: plain white page; its own placeholders are resized to the 16:9 page and kept only for inheritance
mtree = master._element.find(qn("p:cSld")).find(qn("p:spTree"))
for sp in list(mtree.findall(qn("p:sp"))):
    ph = sp.find(".//" + qn("p:ph"))
    kind = ph.get("type") if ph is not None else None
    if kind in ("dt", "ftr", "sldNum"):
        mtree.remove(sp)
    elif kind == "title":
        sp.find(qn("p:spPr")).clear(); sp.find(qn("p:spPr")).append(parse_xml("<a:xfrm %s><a:off x=\"%d\" y=\"%d\"/><a:ext cx=\"%d\" cy=\"%d\"/></a:xfrm>" % (NS, 36 * PX, 12 * PX, 1360 * PX, 88 * PX)))
    else:
        sp.find(qn("p:spPr")).clear(); sp.find(qn("p:spPr")).append(parse_xml("<a:xfrm %s><a:off x=\"%d\" y=\"%d\"/><a:ext cx=\"%d\" cy=\"%d\"/></a:xfrm>" % (NS, 96 * PX, 190 * PX, 1728 * PX, 760 * PX)))
tx = master._element.find(qn("p:txStyles"))
if tx is not None:
    for lvl in tx.iter(qn("a:lvl1pPr"), qn("a:lvl2pPr"), qn("a:lvl3pPr"), qn("a:lvl4pPr"), qn("a:lvl5pPr")):
        lvl.set("latinLnBrk", "0")           # Korean text wraps between words, not inside them

# ---- layouts: keep three of the default ones and rebuild them
layouts = list(prs.slide_layouts)
keep = {0: "표지", 5: "본문", 2: "간지"}       # Title Slide, Title Only, Section Header
for i, lay in enumerate(layouts):
    if i not in keep:
        prs.slide_layouts.remove(lay)

cover, divider, content = None, None, None
for i, lay in enumerate(layouts):
    if i == 0:
        cover = lay
        tree = clear(lay, keep[i], bg="F2F2F2")
        tree.append(picture(lay, 2, "Band", os.path.join(FRAME, "band-cover.png"), 0, 0, 1920, 98))
        tree.append(rect(3, "Title Card", 240, 190, 1440, 558, "FFFFFF", geom="roundRect", adj=6452))
        tree.append(rect(4, "Event Tab", 520, 956, 880, 108, "FFFFFF", geom="roundRect", adj=25926))
        tree.append(picture(lay, 5, "Logo", os.path.join(FRAME, "logo-color.png"), 1500, 918, 420, 210))
        tree.append(title_ph(6, 300, 250, 1320, 200, 3600, "002770", "ctr", "square", ph_type="ctrTitle", spc=60))
    elif i == 5:
        content = lay
        tree = clear(lay, keep[i])
        frame(lay, tree)
        tree.append(title_ph(6, 36, 12, 1360, 88, 3000, "FFFFFF", "l", "none", spc=150))
    elif i == 2:
        divider = lay
        tree = clear(lay, keep[i])
        frame(lay, tree)
        tree.append(title_ph(6, 70, 448, 1780, 130, 3600, "0B3D91", "ctr", "square", spc=120))

# order in the layout gallery: cover, content, divider
lst = master._element.find(qn("p:sldLayoutIdLst"))
ids = {l.part: None for l in (cover, content, divider)}
by_rid = {el.get(qn("r:id")): el for el in lst}
order = []
for lay in (cover, content, divider):
    for rid, rel in master.part.rels.items():
        if rel.reltype == RT.SLIDE_LAYOUT and rel.target_part is lay.part:
            order.append(by_rid[rid])
for el in order:
    lst.remove(el)
for el in order:
    lst.append(el)

prs.core_properties.title = "Lab deck template"
prs.core_properties.author = ""
prs.save(OUT)
print("saved", OUT, os.path.getsize(OUT), "bytes; layouts:", [l.name for l in Presentation(OUT).slide_layouts])
