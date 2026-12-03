# Figures

The figures decide whether the deck reads as a conference talk or as a class presentation. The presenter's test:
"논문에서 그림 가져온 것처럼". Budget most of the time here.

## Contents
0. Exemplars: the real figures of the reference talk
1. Which kind of figure
2. The grammar of a diagram
3. The TikZ kit
4. Result charts with labplot
5. Photographs and borrowed pictures
6. Sizes that fit the slide
7. Mistakes that were sent back

## 0. Exemplars: the real figures of the reference talk

`examples/kspe2026/tikz/` holds the sources of the figures the presenter accepted, and `examples/kspe2026/fig/`
their images. They build with the kit (`python3 scripts/build_tikz.py examples/kspe2026/tikz/sim.tex out.png`).
Before drawing, read the source of the closest two; when in doubt how much a figure should hold, count what these
hold.

| Source | Slide | What it is | Take from it |
|---|---|---|---|
| `sim.tex` (1688 x 626) | 10 | set-up on one page: (a) vehicle to scale with eight call-outs and two dimension lines, (b) simulation block diagram with parameters in every block, (c) scenario curve with pictograms along it and phase brackets | how to pack a whole set-up into one figure; call-out and dimension-line technique; about 35 labels |
| `loop-ko.tex` (1688 x 652) | 12 | the method as one closed-loop block diagram: thumbnails of real camera images in the sensor block, a network sketch over a picture of the data in the model block, an MLP glyph in the controller, signals with dimensions, dashed training-only block, legend | block-diagram grammar; sketches and pictures inside blocks |
| `attempt.tex` (1688 x 566) | 11 | (a) a second control loop in the same notation, (b) what was trained: a neuron as a block diagram with the trained quantities in blue and how they are shared | two panels that explain a method variant and its internals |
| `real.tex` (1688 x 392) | 3 | (a) drawing of the real animal, (b) measurement process as a strip, (c) rendering made from the data itself | the "real thing → how measured → what the data look like" primer |
| `annvs.tex` (1688 x 362) | 5 | (a) the familiar network, (b) the unfamiliar one, same notation, line legend; the comparison table is a native table under it | side-by-side contrast |
| `nt.tex` (1688 x 356) | 6 | (a) physical picture, (b) model as a block diagram with its update equation and a provenance legend, (c) response curves computed from the equation | a model slide with equation and response |
| `census.tex` (904 x 352) | 4 | horizontal bar chart of counts by class, typeset in TikZ with the numbers at the bars | a small data chart that matches the figures around it |

`assets/tikz/` has starting points on a neutral topic in the same manner: `panels.tex` (set-up, after `sim.tex`),
`block-diagram.tex` (after `loop-ko.tex`), `background.tex` (after `real.tex` / `annvs.tex`), `scenario.tex` (the
picture beside the motivation items). `examples/sample/build_sample.py` shows them in a deck.

## 1. Which kind of figure

| The slide has to show | Draw | Tool |
|---|---|---|
| how signals or material flow through a system | block diagram | TikZ (`assets/tikz/block-diagram.tex`) |
| what an object is and how big | to-scale line drawing with dimension lines and call-outs | TikZ (`panels.tex`, panel a) |
| a procedure or pipeline | strip of plain boxes with arrows | TikZ (`panels.tex`, panel b) |
| what an equation does | response curve drawn from the equation | TikZ (`panels.tex`, panel c) |
| how two things differ | panels a and b side by side in the same notation, then a native table | TikZ + `Table` |
| a result over conditions | line chart, names written on the lines, values at the points | `labplot.compare_lines` |
| a distribution, a 3-D scatter, a time history | matplotlib with `labplot.setup()` | matplotlib |
| what the real thing looks like | photograph or published illustration, open licence, credited | file + credit line |
| a result that is all zeros | a sentence, not a chart | bullet |

Use real data wherever a real quantity exists (positions, counts, the measured matrix). A rendering made from the
actual data set says "this is measured" better than any sketch, and the presenter asked for exactly that
("실제 생명체의 뇌 구조를 나타냈다는 게 나타나면").

## 2. The grammar of a diagram

Taken from journal figures (Nature-style multi-panel figures) and from what the presenter kept:

- **Panels** carry a bold lower-case letter and a short title: **a** 제어 루프, **b** 학습한 값. One figure per slide,
  panels inside it; not two separate images side by side.
- **Lines** are thin and uniform (1.4 bp for blocks and signals, 0.8 bp for dimension and call-out lines). Plain
  rectangles. No shadows, no rounded pill shapes, no gradients, no 3-D.
- **Signals** are arrows with the symbol and its dimension above (𝐮 ∈ ℝ⁹⁶⁴⁷) and the plain name below (뉴런 입력).
  Counts and rates go on the arrows and in the blocks, so no bullet list beside the diagram is needed.
- **Blocks** have a title and at most three short lines. A small sketch inside a block (a network glyph, a thumbnail
  of the real camera image) is welcome when it shows what the block is.
- **Colour means something** and is explained in a small legend: orange tint = given / fixed / measured, blue tint =
  designed / trained, dashed grey = used only offline (training, calibration). Categories get distinct hues, the
  same hue for the same category on every slide; never light and dark steps of one hue.
- **Emphasis boxes are outlines**, not fills, unless the fill carries meaning.
- **Words inside a figure are few.** Explanations go to the caption, the items or the script.
- **Labels are Korean**, in a plain gothic that matches the slides (Noto Sans CJK KR, as in the reference talk);
  math symbols are serif. English only for terms said in English (TVC, RCS, IMU, MLP, GABA). Write digits as text,
  not math, so they take the same face.
- **Point the training arrow at the block the slide is about.** Do not put an equation in a block if it looks like
  the standard notation of something else on a neighbouring slide (a "W r + c" read-out was mistaken for the
  network being trained).
- **A drawing that is not data says so**: "그림은 개념도" in the caption or the reference line.
- "Messier" or "simpler" from the presenter means one notch, not the extreme.

## 3. The TikZ kit

`assets/tikz/pre.tex` is the shared preamble: fonts (Noto Sans CJK KR when its two font files are in
`assets/tikz/fonts/` or the family is installed, otherwise Arial with the machine's Korean gothic), colours, and the styles
`blk`, `fixed`, `trained`, `sig`, `dsh`, `dbox`, `dim`, `call`, `t`, `s`, `n`, plus `\panel{x}{y}{a}{제목}` and `\md`
(a middle dot between words). Read its header comment once.

```latex
\input{pre.tex}
\begin{document}
\begin{tikzpicture}[lab]                       % x right, y DOWN, 1 bp = 1 slide px
\path[use as bounding box] (0,0) rectangle (1688,600);
\draw[trained] (970,180) rectangle (1250,340);
\node[t] at (1110,269) {상태 추정기};
\draw[sig] (800,260) -- (970,260);
\node at (885,245) {$\mathbf{z}\in\mathbb{R}^{1024}$};
\node[s] at (885,291) {특징};
\end{tikzpicture}
\end{document}
```

```bash
python3 scripts/build_tikz.py fig/loop.tex fig/loop.png     # -> 3376 x 1200 px image = 1688 x 600 px on the slide
```

Working method that keeps diagrams tidy:

- Fix the canvas first (1688 wide for a full-width figure; the height from the table in section 6), then place
  blocks on a coarse grid (multiples of 10 px), then arrows, then labels.
- Nodes are anchored at the text baseline with zero padding, so a label at (x, y) sits exactly there; block titles
  about 50 px under the top edge, following lines 34–42 px apart.
- After every build, open the PNG and look: overlaps and off-centre labels are only visible in the picture.
- Draw curves from their equations with `plot[domain=…]` inside a shifted scope (see `panels.tex`); pgfplots axis
  labels fight with the picture-wide node style, so set axes by hand.
- Include raster pictures with `\includegraphics[width=…bp]{img/name.png}`; put them next to the source file.
- Keep the `.tex` beside the PNG. A presenter's request such as "센서 블록에서 한 줄 빼줘" is then a one-line edit;
  keep the previous source as `name.tex.bak-<what>` before changing a figure that was already shown.

If XeLaTeX is not installed, draw the same diagram with matplotlib patches and `labplot.setup()` in this grammar.

## 4. Result charts with labplot

```python
from labplot import compare_lines
compare_lines("fig/noise.png", ["공칭", "약", "중", "강"],
              [("모델 없음", "base", [740, 604, 255, 51]), ("제안 방법", "ours", [741.5, 717.5, 653, 409.5])],
              ylabel="착륙 성공 (768회 중)", ylim=(-18, 800), yticks=[0, 200, 400, 600, 768],
              labels={"제안 방법": (1.05, 672), "모델 없음": (0.35, 330)})
```

With three or more series `compare_lines` writes the names at the right end of the lines and leaves the numbers
to the table beside the chart, because values at every point collide (pass `values="points"` to force them).
`compare_lines` covers configurations over shared conditions on one y axis. For anything else (two panels, bars,
scatter, time histories) use `setup()`, `fig(w_px, h_px)`, `save()`, `label_line()`, `label_value()` and plain
matplotlib; `setup()` selects the figure typeface (Noto Sans CJK KR when available, otherwise Arial with the
machine's Korean gothic).

- Draw at slide size: `fig(900, 600)` is 900 x 600 px on the slide; text sizes are `24 * PX` and up.
- Baseline in grey, the method in orange, further configurations blue and green; the same assignment in every chart.
- No legend box: the name sits next to its line in the line's colour. Values at the points, with a white halo.
- No title inside the image; the slide title is the title. Light grid, no top or right spine, no tick marks.
- The y axis says what is counted, with the denominator ("착륙 성공 (768회 중)"), and the top tick is the denominator.
- Read numbers from the stored result files in the script that draws the chart, and print them; never type results
  from memory. A chart never mixes numbers from different machines, seeds or set-ups; if two such charts are needed
  they go on two slides, each labelled.
- Error bars or individual runs when they exist and fit (small thin marks); the full spread in the appendix.

## 5. Photographs and borrowed pictures

- Only open-licence images (Wikimedia Commons, agency media libraries, CC BY figures of papers), with author and
  licence in the reference line of the slide: "초파리 그림: © DBCLS TogoTV, CC BY 4.0 (변형)".
- Prefer a clean illustration to a close-up photograph of anything unpleasant (a macro photo of an insect was
  rejected as "너무 징그러워").
- A figure reproduced from a paper is cited with its number: "[6]의 Fig. 1을 다시 그림".
- Do not invent a picture of equipment or data; if none exists, draw a schematic and label it 개념도.

## 6. Sizes that fit the slide

Body region: 1728 px wide; about 750 px high with a reference line, 800 without.

| Layout | Figure size on the slide (px) |
|---|---|
| figure alone, with caption | 1688 x up to 650 |
| figure on top, items or a table under it | 1688 x 350–520 |
| figure on top, a compact 6-row table under it | 1688 x 360 |
| chart beside reading items | 900 x 600 |
| picture beside items (objective, evaluation) | 640–860 wide x 520–560 |
| four framed panels in a row | 4 x 400 wide, or one 1688 x 300 figure |

Text inside a figure is normally 24 px (12 pt on the slide); small notes may be 20 px (10 pt); nothing smaller. If
the content does not fit at that size, the figure holds too much: split it into panels or move part to the appendix.

Draw a figure at the size of the place it goes. A figure that carries a slide alone is 1688 px wide; white space
above and below a figure on the rendered slide means it was drawn too small (the builder warns when the body fills
less than about half of the page). Do not scale a small drawing up with `width=`: its text would grow past the
slide's own type; redraw it on the larger canvas.

When the source gives only a few values (a first and a last value, a single comparison), do not draw a curve
through points that were not measured. Show the given values as they are (two bars, a two-row table, the values
written on a schematic), and note for the presenter which raw data would turn the slide into a proper plot.

## 7. Mistakes that were sent back

- matplotlib concept drawings with rounded tinted boxes, pill tags and icon-like glyphs: "정신없어 보이고",
  "대학생 발표 같은 느낌". → TikZ, plain rectangles, thin lines.
- All-English labels "to look like a paper": the audience is Korean. → Korean labels.
- A serif Korean face in figures while the slides are sans: "사진하고 피피티하고 글씨체가 다르잖아". → same typeface.
- A table rendered inside the figure image. → native table under the figure.
- Categories shown as light/dark steps of one colour: "명암으로만 나타내니까 잘 모르겠어". → distinct hues.
- A small comparison figure squeezed beside a result chart: "이렇게 보면 잘 모르겠잖아". → give the explanation the
  full width; state an all-zero result in words.
- An everyday analogy drawing for an unfamiliar concept. → a schematic of the thing itself.
- A generated tangle when asked for "messier": too much. → hand-placed, moderate.
- Self-made "engineering counterpart" labels under literature facts: looked like claims the sources do not make.
