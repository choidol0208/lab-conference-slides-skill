---
name: lab-conference-slides
description: Builds research talk decks (PowerPoint) in the lab's house style, the look of the KSPE 2026 talk that the lab settled on after many rejected passes - blue patterned header band with the section name, navy "• slide title", ❖/▪ bullets with bold key terms, one dense paper-quality figure or small native table per slide, grey reference line, grey footer with "Slide n" and the university logo, one-page conclusion, script in the speaker notes. Use this skill whenever the user asks for 랩실 피피티, 연구실 발표자료, 학회 발표자료, 세미나 자료, 졸업논문·과제 발표, 진도 보고 슬라이드, "저번 학회 발표 스타일로", "KSPE 때처럼", a conference or lab-meeting deck on any research topic, or wants an existing deck restyled, extended, given a 발표 대본 (speaker script), figures "like a paper figure", or checked before a talk - even if they only say "발표자료 만들어줘" or "피피티 만들어줘" in a research context. Prefer it over a generic slides or pptx skill for any academic or lab presentation.
---

# Lab conference slides

This skill makes a research talk the way this lab presents: a conservative engineering-conference deck in a fixed
frame, where every slide is carried by one dense, carefully drawn figure or one small table, the words on the slide
are few and the presenter says the rest. The style was reached by iterating with the presenter through a dozen full
versions of one talk; `references/lessons.md` records what was thrown away and why.

The output is an editable `.pptx` built from the lab template (real PowerPoint layouts, real bullets, native tables,
a slide-number field), with the script in the speaker notes.

The presenter does not want to be asked to click things. Everything here runs without opening PowerPoint or any
other application, and without permission dialogs; keep it that way (see "Do not make the presenter babysit").

## Look first

The target is the reference talk. Get it into your eyes before planning, and keep it open while you work:

- `examples/kspe2026/sheet-main-1.png`, `sheet-main-2.png` – the 21 main slides plus references, as presented
- `examples/kspe2026/s-NN.png` – single slides (open the ones closest to what you are about to make)
- `examples/kspe2026/fig/*.png` with their sources `examples/kspe2026/tikz/*.tex` – the real figures of that talk.
  Read the source of the two or three closest to the figure you need before drawing anything: they show how much a
  figure holds and how it is built.
- `examples/sample/build_sample.py` – a complete small deck on a made-up topic built with the kit; copy it to start

## Workflow

Work in this order. Style and story mistakes are cheap to fix in an outline and expensive in forty finished slides.

1. **Read the material and settle the frame of the talk.** Read the paper, abstract or report in full. Find out
   (ask only for what the material does not say, and only once): kind of talk and time limit, who listens and what
   they will not know, presenter and co-authors with affiliation, date / venue / event name, acknowledgement line.
2. **Write the outline and get a yes.** Sections, then one line per slide: its title and the ONE figure or table
   that carries it, with what that figure will contain. Follow `references/storyline.md`. Show the outline with
   two built sample slides (one figure-led, one result) before making the rest.
3. **Make the figures.** This is most of the work and all of the perceived quality. Draw each one on the canvas of
   the place it goes (1688 px wide when it carries the slide), in TikZ for diagrams and schematics and with
   `labplot` for data. Start from the closest source in `examples/kspe2026/tikz/` or `assets/tikz/`.
   Rules and the kit: `references/figures.md`. Hold every figure to the quality bar below.
4. **Build the deck** with `scripts/labdeck.py` from a small build script kept beside the figures (so the deck can
   be rebuilt). API and layout recipes: `references/builder-api.md`. Text rules: `references/house-style.md`.
   The builder prints how full each slide is and warns about thin slides and undersized figures.
5. **Render and compare.** `python3 scripts/render.py DECK.pptx out/` draws every slide and contact sheets in a few
   seconds with the built-in preview (no PowerPoint). Read every sheet, then put yours next to
   `examples/kspe2026/sheet-main-1.png` and judge slide by slide: is the figure as large, as rich, as carefully
   labelled? Is the page as full? Fix and repeat until the answer is yes. A deck that passes the builder's checks
   but looks emptier than the reference is not finished.
6. **Write the script into the notes** in the presenter's spoken voice and time it
   (`python3 scripts/notes.py time DECK.pptx`). `references/script-and-notes.md`.
7. **Hand over** a versioned file (`<talk> v1.0.pptx`, then v1.1 ...), say what changed and what you could not
   verify, and list the questions only the presenter can answer. Never write over an existing file.
8. **After the presenter starts editing the .pptx by hand, that file is the source of truth.** Do not regenerate
   from the build script (it would discard their edits). Change only what they ask, in a new copy: notes with
   `scripts/notes.py dump` / `apply`, a figure by replacing the picture, a page with python-pptx. Read what they
   changed first and keep their wording.

## The quality bar

The first deck made with this skill was sent back as "퀄리티가 학회 피피티에 비교해서 떨어지는 것 같은데": its
figures were small, plain and floated in white space. The bar, taken from the reference talk:

- **Size.** A figure that carries a slide is drawn on a 1688 px canvas, 360–650 px high. A chart beside items is
  900 x 600. Nothing is drawn small and scaled up.
- **Content.** A full-width figure has two or three panels (a, b, c), each a different view: the object, the
  structure, the behaviour. A set-up or method figure carries 25–40 labels, most of them real quantities from
  the source (dimensions, rates, counts, conditions); with a thin source it carries every quantity the source has
  and no invented ones. The reference set-up figure holds a to-scale drawing with eight call-outs, a block
  diagram whose blocks list their parameters, and a scenario curve with named phases. Ten labels and three boxes is
  a draft, not a figure.
- **Drawing.** Objects are drawn as what they are (to scale, with dimension lines and call-outs), blocks hold a
  sketch or parameters, curves are drawn from their equations, small pictures of the real thing sit inside blocks.
- **Fullness.** The body of a content slide is 75–95 % full: figure plus the table or the three to five items that
  read it. The builder prints this per slide. White space around a figure means the figure is too small or the
  slide lacks its table.
- **Completeness.** A slide that is the only place a topic is covered tells all of it on one page, organised as a
  figure with panels plus a compact table, never stripped to three bullets.
- **Thin sources.** When the source is only an abstract, slides get thin unless you work at it. Build the
  background, set-up and method figures from what the source implies and from standard knowledge of the field
  (drawn as 개념도, with no invented numbers), and say in the hand-over which data would complete each result slide.

## The rules that define the style

Each rule is here because its opposite was tried and sent back (`references/house-style.md`, `references/lessons.md`).

- **Frame.** Section name in the band (연구 배경, 연구 목적, 연구 방법, 결과, 결론 ...), under it one "• slide title".
  The title is a plain noun phrase on one line. Never "주제: 설명" with a colon or a dash, never a sentence.
- **One carrier per slide.** A figure, or a small table, or a chart. Text is two to five ❖ items with the key term
  in bold, one or two lines each; ▪ sub-items sparingly.
- **Figures look like they came from a paper.** Thin uniform lines, plain rectangles, bold lower-case panel
  letters, signals as math with dimensions, two or three muted colours with a legend, Korean labels. Schematics of
  the thing itself; never an everyday analogy drawing, icons, rounded pill boxes or clip art. A method slide can be
  one full-width block diagram and nothing else.
- **Tables are native and small.** Dark-blue header, zebra rows, one short line per cell, the row the talk is about
  tinted. Long tables, intervals and p-values go to the appendix.
- **The bottom grey line holds only the references cited on that slide** (short form) and picture credits.
  Takeaways and caveats are spoken (they live in the notes), except condition labels of a result, which sit in the
  second line of the figure caption.
- **No orange takeaway boxes by default.** At most two or three in a whole deck, only if the presenter wants them.
- **No repeats.** If a later slide shows something, an earlier slide does not; the same drawing does not appear on
  three slides. Merge background slides rather than add them.
- **Out-of-field background gets a short primer** before the method, in the listeners' own terms.
- **Honest numbers.** Every result carries its denominator and its conditions; numbers from different machines or
  set-ups never share a table; no "first" or "최초"; say what was not confirmed. Use only numbers found in the
  source material; when one is missing, ask, never estimate.
- **Notes are the script and nothing else.** Polite spoken conference Korean in the presenter's own manner, about
  5 syllables per second.
- **Language.** Slides and figure labels in Korean; English only for terms engineers say in English (TVC, IMU, MLP,
  CFD) and for math.

## Do not make the presenter babysit

The presenter's words: "내가 일일이 그런거 신경 안 쓰게 작업해."

- Check decks with `scripts/render.py` (the built-in preview). Do not start PowerPoint, Keynote or any other
  application to render or to "have a look": PowerPoint is sandboxed and puts a file-access dialog on the
  presenter's screen every time. `render.py --powerpoint` exists for the day the presenter asks for it.
- Do not install software, change settings or trigger system permission prompts to get a task done; use what is
  there (the kit needs only Python packages, and XeLaTeX for TikZ) or say what is missing.
- Decide what can be decided from the material; collect the questions that only the presenter can answer and ask
  them together, at the outline or in the hand-over, not one at a time.

## Files

| Read this | When |
|---|---|
| `references/storyline.md` | planning sections, slide count and what goes on which slide; thin sources |
| `references/house-style.md` | writing slide text; sizes, colours, spacing; what each slide type looks like |
| `references/figures.md` | making any figure, chart or table; the exemplars, the TikZ kit and labplot |
| `references/builder-api.md` | writing the build script; every block and option of `labdeck`; editing an existing .pptx |
| `references/script-and-notes.md` | writing or revising the script; timing; Q&A preparation |
| `references/lessons.md` | when unsure whether a design idea fits: what was rejected, with the presenter's words |
| `references/worked-example-kspe2026.md` | slide-by-slide anatomy of the reference talk and the recipe for each slide |

| Run this | For |
|---|---|
| `scripts/labdeck.py` | the builder library (`from labdeck import *`) |
| `scripts/build_tikz.py FIG.tex OUT.png` | typeset a TikZ figure to the 2x PNG the builder expects |
| `scripts/labplot.py` | matplotlib set-up and the standard comparison chart |
| `scripts/render.py DECK.pptx OUT/` | page images and contact sheets, drawn by `scripts/preview.py` (no other application) |
| `scripts/notes.py time / dump / apply` | script timing; read and replace notes in a new copy |
| `scripts/make_template.py` | only when the frame itself changes (new logo or band); rebuilds `assets/template.pptx` |

Needs Python with `python-pptx`, `Pillow`, `matplotlib`; XeLaTeX and poppler (`pdftoppm`) for TikZ figures. If
XeLaTeX is missing, draw diagrams with matplotlib in the same grammar rather than skipping them.

## Before handing over

- Rendered, looked at every slide, and compared with the reference sheets; fill 75–95 % on content slides; no
  builder warnings left unexplained.
- Every carrying figure on its full canvas, with panels, real quantities and enough labels to be worth a slide.
- No slide title with ":" ; no sentence-style titles; every title fits on one line.
- Each main slide has one carrier; no slide repeats another; background a newcomer can follow.
- Every number traceable to the source, with denominator and conditions; nothing invented; placeholders marked.
- Bottom line: references only (none, and no reference slide, if the source cites nothing: never invent one).
- Figure text Korean, normally 12 pt on the slide and never under 10 pt.
- Notes: script only, timed against the slot (say the total and the per-section split).
- File saved under a new version name; what was not verified (for example "not opened in PowerPoint") is stated.
