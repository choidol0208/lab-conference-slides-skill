#!/usr/bin/env python3
"""Typeset one TikZ figure with XeLaTeX and write the 2x PNG that labdeck's Figure() expects.

    python3 scripts/build_tikz.py FIGURE.tex [OUT.png]

The source starts with \\input{pre.tex} (the shared preamble in assets/tikz/, found automatically) and uses the
[lab] picture style, so its size in bp is its size on the slide in px. The PNG is rasterised at 144 dpi = 2x.
Files that the figure \\input{}s or \\includegraphics{}s are looked up next to the source file.
Needs xelatex (TeX Live / MacTeX) and pdftoppm (poppler).
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(os.path.dirname(HERE), "assets", "tikz")


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    src = os.path.abspath(sys.argv[1])
    out = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.splitext(src)[0] + ".png"
    xe = shutil.which("xelatex") or ("/Library/TeX/texbin/xelatex" if os.path.exists("/Library/TeX/texbin/xelatex") else None)
    if not xe:
        sys.exit("xelatex not found: install MacTeX / TeX Live, or draw this figure another way")
    if not shutil.which("pdftoppm"):
        sys.exit("pdftoppm not found: install poppler")
    build = tempfile.mkdtemp(prefix="labdeck-tikz-")
    env = dict(os.environ)
    env["TEXINPUTS"] = os.pathsep.join([os.path.dirname(src), KIT, ""])           # the trailing empty entry keeps the TeX defaults
    job = os.path.splitext(os.path.basename(src))[0]
    # the reference talk's figure typeface (Noto Sans CJK KR) is used when its two font files are at hand
    wrapper = os.path.join(build, job + ".tex")
    fonts = next((d for d in (os.path.join(os.path.dirname(src), "fonts"), os.path.join(KIT, "fonts"))
                  if os.path.exists(os.path.join(d, "NotoSansCJK-Regular.ttc")) and os.path.exists(os.path.join(d, "NotoSansCJK-Bold.ttc"))), None)
    with open(wrapper, "w", encoding="utf-8") as f:
        f.write(("\\def\\labfontdir{%s/}" % fonts if fonts else "") + "\\input{%s}\n" % src)
    r = subprocess.run([xe, "-interaction=nonstopmode", "-halt-on-error", "-output-directory", build, "-jobname", job, wrapper],
                       cwd=os.path.dirname(src), env=env, capture_output=True, text=True)
    pdf = os.path.join(build, job + ".pdf")
    if r.returncode != 0 or not os.path.exists(pdf):
        tail = [l for l in r.stdout.splitlines() if l.startswith("!") or l.startswith("l.")][:8]
        sys.exit("xelatex failed:\n" + "\n".join(tail or r.stdout.splitlines()[-15:]))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    subprocess.run(["pdftoppm", "-r", "144", "-png", "-singlefile", pdf, os.path.splitext(out)[0]], check=True)
    try:
        from PIL import Image
        with Image.open(out) as im:
            print("saved %s: %d x %d px image = %d x %d px on the slide" % (out, im.width, im.height, im.width // 2, im.height // 2))
    except ImportError:
        print("saved", out)
    shutil.rmtree(build, ignore_errors=True)


if __name__ == "__main__":
    main()
