#!/usr/bin/env python3
"""Work with the script (speaker notes) of an existing .pptx without touching its slides.

    python3 scripts/notes.py time  DECK.pptx [--rate 5] [--main-until N]
        Spoken length (Hangul syllables + digits) and time per slide and per section (the section is the title in the band).
        Slides from the first 참고문헌 / 부록 slide on are back-up; --main-until N sets the last slide of the talk by hand.

    python3 scripts/notes.py dump  DECK.pptx NOTES.md
        Write every slide's notes to a text file:  "## 12 | 연구 방법 | 평가 방법"  then the notes.

    python3 scripts/notes.py apply DECK.pptx NOTES.md NEW.pptx
        Write a NEW copy of the deck whose notes come from NOTES.md (only the slides listed there change).
        The source file is never written to: the presenter may have it open in PowerPoint with hand edits.

The presenter usually rewrites some notes by hand. Dump first, read what they wrote, keep their wording and voice,
edit only what was asked, then apply to a new copy.
"""
import argparse, os, re, sys
from pptx import Presentation
from pptx.oxml import parse_xml
from pptx.oxml.ns import qn

NS = 'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"'
esc = lambda t: t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
syl = lambda t: len(re.findall(r"[가-힣0-9]", t))      # Hangul syllables + digits (a digit is read as about one syllable)


def info(slide):
    """(section name in the band, slide title line) as far as they can be read from the slide."""
    one = lambda v: " ".join(v.replace("\x0b", " ").split())
    sec = one(slide.shapes.title.text_frame.text) if slide.shapes.title is not None else ""
    sub = ""
    for sh in slide.shapes:
        if sh.has_text_frame and sh.text_frame.text.strip().startswith("•") and sh.top < 1500000:
            sub = one(sh.text_frame.text.strip().lstrip("• ").split("\n")[0])
            break
    return sec, sub


def notes_of(slide):
    return slide.notes_slide.notes_text_frame.text if slide.has_notes_slide else ""


BACKUP = ("참고문헌", "부록", "References", "Appendix", "Backup")


def cmd_time(a):
    prs = Presentation(a.deck)
    per, total_main, total_all = {}, 0, 0
    if a.main_until is None:                              # without the flag: the talk ends before the first reference or appendix slide
        firsts = [i for i, s in enumerate(prs.slides, 1) if info(s)[0] in BACKUP]
        a.main_until = firsts[0] - 1 if firsts else None
    print("slide  syll   time  section | title")
    for i, s in enumerate(prs.slides, 1):
        n = syl(notes_of(s)); sec, sub = info(s)
        if s.slide_layout.name == "표지" or i == 1:
            sec, sub = "(표지)", ""
        elif sec in ("목차", "Contents"):
            sub = ""
        main = a.main_until is None or i <= a.main_until
        total_all += n
        if main:
            total_main += n; per[sec] = per.get(sec, 0) + n
        if n:
            print("%5d  %4d  %2d:%02d  %s | %s%s" % (i, n, n / a.rate // 60, round(n / a.rate) % 60, sec, sub, "" if main else "   (back-up)"))
    print("\nper section (talk):")
    for sec, n in per.items():
        if n:
            print("  %-12s %5d syllables  %2d:%02d" % (sec, n, n / a.rate // 60, round(n / a.rate) % 60))
    print("talk total: %d syllables = %d min %02d s at %g syllables/s" % (total_main, total_main / a.rate // 60, round(total_main / a.rate) % 60, a.rate))
    if a.main_until:
        print("back-up slides: %d syllables" % (total_all - total_main))


def cmd_dump(a):
    prs = Presentation(a.deck)
    out = []
    for i, s in enumerate(prs.slides, 1):
        sec, sub = info(s)
        out.append("## %d | %s | %s\n\n%s\n" % (i, sec, sub, notes_of(s).strip("\n")))
    open(a.notes, "w", encoding="utf-8").write("\n".join(out))
    print("wrote", a.notes, "(%d slides)" % len(prs.slides))


def cmd_apply(a):
    if os.path.abspath(a.deck) == os.path.abspath(a.new) or os.path.exists(a.new):
        sys.exit("refusing to overwrite %s: give a new file name" % a.new)
    text = open(a.notes, encoding="utf-8").read()
    parts = re.split(r"(?m)^## (\d+)[^\n]*\n", text)
    new = {int(parts[k]): parts[k + 1].strip("\n") for k in range(1, len(parts), 2)}
    prs = Presentation(a.deck)
    changed = []
    for n, body in sorted(new.items()):
        if not 1 <= n <= len(prs.slides):
            sys.exit("NOTES.md names slide %d but the deck has %d slides" % (n, len(prs.slides)))
        s = prs.slides[n - 1]
        if notes_of(s).strip("\n") == body:
            continue
        tb = s.notes_slide.notes_text_frame._txBody
        for p in tb.findall(qn("a:p")):
            tb.remove(p)
        for ln in body.split("\n"):                         # one paragraph per line, as PowerPoint writes notes
            if ln.strip():
                tb.append(parse_xml('<a:p %s><a:r><a:rPr lang="ko-KR" altLang="en-US" dirty="0"/><a:t>%s</a:t></a:r></a:p>' % (NS, esc(ln))))
            else:
                tb.append(parse_xml('<a:p %s><a:endParaRPr lang="ko-KR" altLang="en-US" dirty="0"/></a:p>' % NS))
        changed.append(n)
    prs.save(a.new)
    print("saved %s; notes changed on slides %s" % (a.new, changed or "none"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("time"); p.add_argument("deck"); p.add_argument("--rate", type=float, default=5); p.add_argument("--main-until", type=int); p.set_defaults(f=cmd_time)
    p = sub.add_parser("dump"); p.add_argument("deck"); p.add_argument("notes"); p.set_defaults(f=cmd_dump)
    p = sub.add_parser("apply"); p.add_argument("deck"); p.add_argument("notes"); p.add_argument("new"); p.set_defaults(f=cmd_apply)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
