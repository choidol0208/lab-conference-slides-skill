#!/usr/bin/env python3
"""Which font files stand behind the deck's text, for measuring and for the preview.

The deck declares Arial for everything, as the reference talk file does. Arial has no Korean glyphs, so PowerPoint
substitutes a Korean face that depends on the machine:
    macOS    Nanum Gothic (ships with macOS; measured against PowerPoint's own rendering of the reference talk)
    Windows  Malgun Gothic (about 5 % wider than Nanum Gothic)
The preview draws with the face of the machine it runs on. Overflow checks in the builder use the WIDER of the faces
that can be found, so a line that fits here also fits on the presentation PC.
"""
import glob, os, sys

HOME = os.path.expanduser("~")


def _first(patterns):
    for pat in patterns:
        hits = sorted(glob.glob(pat))
        if hits:
            return hits[0]
    return None


def _nanum():
    return _first(["/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/NanumGothic.ttc", "/Library/Fonts/NanumGothic.ttc",
                   HOME + "/Library/Fonts/NanumGothic.ttc", "/usr/share/fonts/truetype/nanum/NanumGothic.ttf", "C:/Windows/Fonts/NanumGothic.ttf"])


def _nanum_bold():
    p = _nanum()
    if p and p.endswith(".ttc"):
        return (p, 1)
    q = _first(["/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf", "C:/Windows/Fonts/NanumGothicBold.ttf"])
    return (q, 0) if q else None


def _malgun(bold):
    name = "malgunbd.ttf" if bold else "malgun.ttf"
    p = _first(["C:/Windows/Fonts/" + name, "/Applications/Microsoft PowerPoint.app/Contents/Resources/DFonts/" + name,
                "/Applications/Microsoft Word.app/Contents/Resources/DFonts/" + name])
    return (p, 0) if p else None


def _applesd(bold):
    p = "/System/Library/Fonts/AppleSDGothicNeo.ttc"
    return (p, 6 if bold else 0) if os.path.exists(p) else None


def _noto(bold):
    p = _first(["/usr/share/fonts/opentype/noto/NotoSansCJK-%s.ttc" % ("Bold" if bold else "Regular"),
                "/usr/share/fonts/truetype/noto/NotoSansCJK-%s.ttc" % ("Bold" if bold else "Regular")])
    return (p, 1) if p else None


def korean_faces(bold):
    """(face PowerPoint shows on this machine, [every Korean face found]) as (path, index) pairs."""
    nan = (_nanum(), 0) if (not bold and _nanum()) else (_nanum_bold() if bold else None)
    cands = {"nanum": nan, "malgun": _malgun(bold), "applesd": _applesd(bold), "noto": _noto(bold)}
    order = ["malgun", "nanum", "noto", "applesd"] if sys.platform.startswith("win") else ["nanum", "applesd", "malgun", "noto"]
    here = next((cands[k] for k in order if cands.get(k)), None)
    return here, [v for v in cands.values() if v]


def named_korean(typeface, bold):
    """A Korean face asked for by name in the file (맑은 고딕, 나눔고딕, Apple SD ...), or None for 'whatever Arial falls back to'."""
    t = (typeface or "").lower().replace(" ", "")
    if "맑은" in t or "malgun" in t:
        return _malgun(bold)
    if "나눔고딕" in t or "nanumgothic" in t:
        return ((_nanum(), 0) if not bold else _nanum_bold()) if _nanum() else None
    if "applesd" in t or "산돌고딕" in t:
        return _applesd(bold)
    if "notosans" in t:
        return _noto(bold)
    return None


def latin_face(bold, italic=False):
    names = {(False, False): ["Arial.ttf", "arial.ttf", "LiberationSans-Regular.ttf", "DejaVuSans.ttf"],
             (True, False): ["Arial Bold.ttf", "arialbd.ttf", "LiberationSans-Bold.ttf", "DejaVuSans-Bold.ttf"],
             (False, True): ["Arial Italic.ttf", "ariali.ttf", "LiberationSans-Italic.ttf", "DejaVuSans-Oblique.ttf"],
             (True, True): ["Arial Bold Italic.ttf", "arialbi.ttf", "LiberationSans-BoldItalic.ttf", "DejaVuSans-BoldOblique.ttf"]}[(bool(bold), bool(italic))]
    dirs = ["/System/Library/Fonts/Supplemental/", "/Library/Fonts/", "C:/Windows/Fonts/", "/usr/share/fonts/truetype/liberation/",
            "/usr/share/fonts/truetype/dejavu/"]
    for n in names:
        for d in dirs:
            if os.path.exists(d + n):
                return (d + n, 0)
    return None


def symbol_faces():
    """Faces to try for a glyph the text faces lack (dingbats, arrows, math): (path, index) pairs."""
    out = []
    for p in ["/System/Library/Fonts/Apple Symbols.ttf", "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
              "/System/Library/Fonts/ZapfDingbats.ttf", "C:/Windows/Fonts/seguisym.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        if os.path.exists(p):
            out.append((p, 0))
    return out


def wingdings():
    p = _first(["/System/Library/Fonts/Supplemental/Wingdings.ttf", "/Applications/Microsoft PowerPoint.app/Contents/Resources/DFonts/Wingdings.ttf",
                "C:/Windows/Fonts/wingding.ttf"])
    return (p, 0) if p else None


def is_ea(ch):
    """Characters PowerPoint takes from the East Asian face rather than from Arial."""
    o = ord(ch)
    return 0x1100 <= o <= 0x11FF or 0x2E80 <= o <= 0xD7FF or 0xF900 <= o <= 0xFAFF or 0xFF00 <= o <= 0xFFEF
