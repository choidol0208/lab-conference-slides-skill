#!/usr/bin/env python3
"""Render a .pptx to page images and contact sheets, so the deck can be LOOKED AT before it is handed over.

    python3 scripts/render.py DECK.pptx OUT_DIR [--width 960] [--cols 3] [--slides 3,7-9]
    python3 scripts/render.py DECK.pptx OUT_DIR --powerpoint          # only when the presenter asks for it

Writes OUT_DIR/s-01.png ... (960 x 540) and OUT_DIR/sheet-1.png ... (12 slides per sheet).

By default the slides are drawn by scripts/preview.py: no other application is started, so nothing asks the
presenter for anything, and it takes a few seconds. The preview uses the fonts and the wrap rule PowerPoint uses and
was checked against PowerPoint's rendering of the reference talk; line breaks can differ by a word in rare cases.

--powerpoint drives Microsoft PowerPoint (macOS) or LibreOffice instead. PowerPoint is sandboxed and shows a
"파일 액세스 부여" dialog that only the presenter can answer, which is why this is not the default: do not use it
unless the presenter asks for a pixel-exact check and is at the machine.
"""
import argparse, glob, os, shutil, subprocess, sys

WORK = os.path.join(os.path.expanduser("~"), ".cache", "labdeck-render")      # a fixed folder, so access is granted once
AS = '''on run argv
  set src to item 1 of argv
  set dst to item 2 of argv
  with timeout of 900 seconds
    tell application "Microsoft PowerPoint"
      open (POSIX file src)
      delay 2
      set pres to active presentation
      save pres in (POSIX file dst) as save as PDF
      close pres saving no
    end tell
  end timeout
end run
'''


def with_powerpoint(copy, out, timeout):
    script = os.path.join(WORK, "pp2pdf.applescript")
    open(script, "w").write(AS)
    try:
        r = subprocess.run(["osascript", script, copy, out], capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        print("PowerPoint did not finish within %d s. It is probably showing a file-access dialog "
              "(파일 액세스 부여 / Grant File Access) for %s.\n"
              "  -> The presenter can allow that folder once in the dialog and run this again; later runs will not ask.\n"
              "  -> Do not answer the dialog on their behalf." % (timeout, WORK), file=sys.stderr)
        return False
    if r.returncode != 0 or not os.path.exists(out) or os.path.getsize(out) == 0:
        print("PowerPoint render failed: %s" % ((r.stderr or r.stdout).strip() or "no PDF was written"), file=sys.stderr)
        return False
    return True


def with_libreoffice(copy, out):
    for exe in ("soffice", "libreoffice", "/Applications/LibreOffice.app/Contents/MacOS/soffice"):
        path = shutil.which(exe) or (exe if os.path.exists(exe) else None)
        if not path:
            continue
        r = subprocess.run([path, "--headless", "--convert-to", "pdf", "--outdir", WORK, copy], capture_output=True, text=True)
        made = os.path.splitext(copy)[0] + ".pdf"
        if r.returncode == 0 and os.path.exists(made) and os.path.getsize(made) > 0:
            if made != out:
                shutil.move(made, out)
            return True
        print("LibreOffice (%s) failed: %s" % (path, (r.stderr or r.stdout).strip()[:300] or "no PDF was written"), file=sys.stderr)
    return False


def to_pdf(pptx, pdf, timeout):
    os.makedirs(WORK, exist_ok=True)
    copy, out = os.path.join(WORK, "render_copy.pptx"), os.path.join(WORK, "render_copy_out.pdf")
    for f in (copy, out, os.path.join(WORK, "render_copy.pdf")):
        if os.path.exists(f):
            os.remove(f)
    shutil.copyfile(pptx, copy)
    how = None
    try:
        if sys.platform == "darwin" and os.path.isdir("/Applications/Microsoft PowerPoint.app") and with_powerpoint(copy, out, timeout):
            how = "PowerPoint"
        elif with_libreoffice(copy, out):
            how = "LibreOffice"
        if how:
            shutil.move(out, pdf)
    finally:
        for f in (copy, out, os.path.join(WORK, "pp2pdf.applescript")):
            if os.path.exists(f):
                os.remove(f)
    return how


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pptx"); ap.add_argument("out")
    ap.add_argument("--width", type=int, default=960); ap.add_argument("--slides")
    ap.add_argument("--powerpoint", action="store_true", help="render with PowerPoint / LibreOffice instead of the built-in preview")
    ap.add_argument("--dpi", type=int, default=72); ap.add_argument("--cols", type=int, default=3)
    ap.add_argument("--keep-pdf", action="store_true"); ap.add_argument("--timeout", type=int, default=0)
    a = ap.parse_args()
    if not a.powerpoint:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import preview
        only = None
        if a.slides:
            only = set()
            for part in a.slides.split(","):
                lo, _, hi = part.partition("-")
                only.update(range(int(lo), int(hi or lo) + 1))
        pages, sheets = preview.render(a.pptx, a.out, a.width, a.cols, only)
        print("drew %d slides with the built-in preview -> %s (s-NN.png, sheet-N.png)" % (len(pages), a.out))
        return
    os.makedirs(a.out, exist_ok=True)
    for f in glob.glob(os.path.join(a.out, "s-*.png")) + glob.glob(os.path.join(a.out, "sheet-*.png")):
        os.remove(f)
    timeout = a.timeout or max(90, 30 + os.path.getsize(a.pptx) // 400000)       # bigger decks take longer to open and print
    pdf = os.path.join(a.out, "deck.pdf")
    how = to_pdf(os.path.abspath(a.pptx), pdf, timeout)
    if not how:
        print("nothing rendered. Open the file by hand to check it, and say in the hand-over that it was not rendered.", file=sys.stderr)
        sys.exit(2)
    if not shutil.which("pdftoppm"):
        print("rendered %s with %s; install poppler (pdftoppm) to get page images" % (pdf, how))
        return
    subprocess.run(["pdftoppm", "-r", str(a.dpi), "-png", pdf, os.path.join(a.out, "s")], check=True)
    pages = sorted(glob.glob(os.path.join(a.out, "s-*.png")))
    try:
        from PIL import Image
        per, tw = 4 * a.cols, 640
        for k in range(0, len(pages), per):
            ims = [Image.open(p).convert("RGB") for p in pages[k:k + per]]
            th = round(tw * ims[0].height / ims[0].width)
            rows = (len(ims) + a.cols - 1) // a.cols
            sheet = Image.new("RGB", (a.cols * tw + (a.cols + 1) * 8, rows * th + (rows + 1) * 8), "#888888")
            for i, im in enumerate(ims):
                sheet.paste(im.resize((tw, th), Image.LANCZOS), (8 + (i % a.cols) * (tw + 8), 8 + (i // a.cols) * (th + 8)))
            sheet.save(os.path.join(a.out, "sheet-%d.png" % (k // per + 1)))
    except ImportError:
        pass
    if not a.keep_pdf:
        os.remove(pdf)
    print("rendered %d slides with %s -> %s (s-NN.png, sheet-N.png)" % (len(pages), how, a.out))


if __name__ == "__main__":
    main()
