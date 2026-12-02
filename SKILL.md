---
name: lab-conference-slides
description: Builds research talk decks (PowerPoint) in the lab's house style, the look of the KSPE 2026 talk that the lab settled on after many rejected passes - blue patterned header band with the section name, navy "• slide title", ❖/▪ bullets with bold key terms, one paper-quality figure or small native table per slide, grey reference line, grey footer with "Slide n" and the university logo, one-page conclusion, script in the speaker notes. Use this skill whenever the user asks for 랩실 피피티, 연구실 발표자료, 학회 발표자료, 세미나 자료, 졸업논문·과제 발표, 진도 보고 슬라이드, "저번 학회 발표 스타일로", "KSPE 때처럼", a conference or lab-meeting deck on any research topic, or wants an existing deck restyled, extended, given a 발표 대본 (speaker script), figures "like a paper figure", or checked before a talk - even if they only say "발표자료 만들어줘" or "피피티 만들어줘" in a research context. Prefer it over a generic slides or pptx skill for any academic or lab presentation.
---

# Lab conference slides

This skill makes a research talk the way this lab presents: a conservative engineering-conference deck in a fixed
frame, where every slide is carried by one figure or one small table, the words on the slide are few and the
presenter says the rest. The style was reached by iterating with the presenter through a dozen full versions of one
talk; `references/lessons.md` records what was thrown away and why, so the same mistakes are not repeated.

The output is an editable `.pptx` built from the lab template (real PowerPoint layouts, real bullets, native tables,
a slide-number field), with the script in the speaker notes.

## Look first

Before planning anything, look at the reference talk so the target is in your eyes, not only in these words:

- `examples/kspe2026/sheet-main-1.png`, `sheet-main-2.png` – the 21 main slides plus references, as presented
- `examples/kspe2026/s-NN.png` – single slides at 960 x 540 (open the ones closest to what you are about to make)
- `examples/sample/build_sample.py` – a complete small deck on a made-up topic built with the kit; copy it to start

## Workflow

Work in this order. The order matters because style and story mistakes are cheap to fix in an outline and
expensive to fix in forty finished slides.

1. **Read the material and settle the frame of the talk.** Read the paper, abstract or report in full. Find out
   (ask only for what the material does not say): kind of talk and time limit, who listens and what they will not
   know, presenter and co-authors with affiliation, date / venue / event name, acknowledgement line, any video.
2. **Write the outline and get a yes.** Sections, then one line per slide: its title and the ONE figure or table
   that carries it. Follow `references/storyline.md`. Show the outline together with two built sample slides (one
   figure-led, one result) before making the rest. Presenters judge style by looking; a rejected full deck costs
   hours, a rejected sample costs minutes.
3. **Make the figures.** This is most of the work and most of the quality. Block diagrams and schematics in TikZ,
   result charts with `labplot`, photographs only from open licences with a credit. Rules and the kit:
   `references/figures.md`.
4. **Build the deck** with `scripts/labdeck.py` from a small build script kept beside the figures (so the deck can
   be rebuilt). API and layout recipes: `references/builder-api.md`. Text rules: `references/house-style.md`.
5. **Render and look.** `python3 scripts/render.py DECK.pptx out/` gives page images and contact sheets (through
   PowerPoint on a Mac, LibreOffice elsewhere). Read every sheet. Fix what the builder warned about and what your
   eyes catch: overflow, a title that wraps, a table cell on two lines, a figure too small to read from the back
   of a room, white space around a figure that was drawn too small, two consecutive slides that say the same thing.
   If `render.py` says PowerPoint is waiting on a file-access dialog, that dialog is the presenter's to answer:
   tell them (allowing the folder once makes later renders silent), do not click it yourself, and say in the
   hand-over that the deck was not rendered.
6. **Write the script into the notes** in the presenter's spoken voice and time it
   (`python3 scripts/notes.py time DECK.pptx`). `references/script-and-notes.md`.
7. **Hand over** a versioned file (`<talk> v1.0.pptx`, then v1.1 ...), say what changed and what you could not
   verify. Never write over an existing file: the presenter may have it open with hand edits.
8. **After the presenter starts editing the .pptx by hand, that file is the source of truth.** From then on do not
   regenerate from the build script (it would discard their edits). Change only what they ask, in a new copy:
   notes with `scripts/notes.py dump` / `apply`, a figure by replacing the picture, a page with python-pptx.
   Read what they changed first and keep their wording.

## The rules that define the style

Each rule is here because its opposite was tried and sent back. Details and the reasons are in
`references/house-style.md` and `references/lessons.md`.

- **Frame.** Section name in the band (연구 배경, 연구 목적, 연구 방법, 결과, 결론 ...), under it one "• slide title".
  The title is a plain noun phrase on one line. Never "주제: 설명" with a colon or a dash, never a sentence.
- **One carrier per slide.** A figure, or a small table, or a chart. Text is two to five ❖ items with the key term
  in bold, one or two lines each; ▪ sub-items sparingly. If a slide is the only place a topic is covered, it may be
  dense, but organised as a figure plus a compact table, not as a wall of bullets.
- **Figures look like they came from a paper.** Thin uniform lines, plain rectangles, bold lower-case panel
  letters, signals as math with dimensions, two or three muted colours with a legend, Korean labels in the deck's
  typeface. Schematics of the thing itself; never an everyday analogy drawing, icons, rounded pill boxes or
  clip art. A method slide can be one full-width block diagram and nothing else.
- **Tables are native and small.** Dark-blue header, zebra rows, one short line per cell, the row the talk is about
  tinted. Long tables, intervals and p-values go to the appendix.
- **The bottom grey line holds only the references cited on that slide** (short form) and picture credits.
  Takeaways and caveats are spoken (they live in the notes), except condition labels of a result, which sit in the
  second line of the figure caption.
- **No orange takeaway boxes by default.** At most two or three in a whole deck, only if the presenter wants them.
- **No repeats.** If a later slide shows something, an earlier slide does not. Merge background slides rather than
  add them.
- **Out-of-field background gets a short primer** before the method: what the thing is, with a real picture or a
  schematic and one small table, in the listeners' own terms.
- **Honest numbers.** Every result carries its denominator and its conditions; numbers from different machines or
  set-ups never share a table; no "first" or "최초"; say what was not confirmed. Use only numbers found in the
  source material; when one is missing, ask, never estimate.
- **Notes are the script and nothing else.** Polite spoken conference Korean in the presenter's own manner, about
  5 syllables per second.
- **Language.** Slides and figure labels in Korean; English only for terms engineers say in English (TVC, IMU, MLP,
  CFD) and for math.

## Files

| Read this | When |
|---|---|
| `references/storyline.md` | planning sections, slide count and what goes on which slide; the slide-pattern catalogue |
| `references/house-style.md` | writing slide text; sizes, colours, spacing; what each slide type looks like |
| `references/figures.md` | making any figure, chart or table; the TikZ and matplotlib kit |
| `references/builder-api.md` | writing the build script; every block and option of `labdeck`; editing an existing .pptx |
| `references/script-and-notes.md` | writing or revising the script; timing; Q&A preparation |
| `references/lessons.md` | when unsure whether a design idea fits: the list of what was rejected, with the presenter's words |
| `references/worked-example-kspe2026.md` | slide-by-slide anatomy of the reference talk and the recipe for each slide |

| Run this | For |
|---|---|
| `scripts/labdeck.py` | the builder library (`from labdeck import *`) |
| `scripts/build_tikz.py FIG.tex OUT.png` | typeset a TikZ figure to the 2x PNG the builder expects |
| `scripts/labplot.py` | matplotlib set-up and the standard comparison chart |
| `scripts/render.py DECK.pptx OUT/` | page images and contact sheets for checking |
| `scripts/notes.py time / dump / apply` | script timing; read and replace notes in a new copy |
| `scripts/make_template.py` | only when the frame itself changes (new logo or band); rebuilds `assets/template.pptx` |

Needs Python with `python-pptx`, `Pillow`, `matplotlib`. Optional: XeLaTeX + poppler (`pdftoppm`) for TikZ figures
and rendering, PowerPoint or LibreOffice for rendering. If XeLaTeX is missing, draw diagrams with matplotlib in the
same grammar (thin lines, plain boxes, same colours) rather than skipping them.

## Before handing over

- Rendered and looked at every slide; no builder warnings left unexplained.
- No slide title with ":" ; no sentence-style titles; every title fits on one line.
- Each main slide has one carrier; no slide repeats another; background a newcomer can follow.
- Every number traceable to the source, with denominator and conditions; nothing invented; placeholders marked.
- Bottom line: references only (none, and no reference slide, if the source cites nothing: never invent one).
- Figure text Korean, same typeface, normally 12 pt on the slide and never under 10 pt.
- Notes: script only, timed against the slot (say the total and the per-section split).
- File saved under a new version name; what was not verified (for example "not opened on Windows") is stated.
