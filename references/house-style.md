# House style

Everything is given on the 1920 x 1080 px grid the builder uses (1 px = 0.5 pt of type). The numbers were read from
the final talk file; `labdeck` already applies them, so this page is for judgement calls and for hand edits.

## Contents
1. Frame
2. Type and colour
3. Text on a slide
4. Slide types
5. Tables
6. Captions and the reference line
7. Things this style does not use

## 1. Frame

| Part | Where (px) | Look |
|---|---|---|
| Header band | 0,0 1920 x 98 | blue patterned strip with a navy plate at the left; the section name sits on the plate |
| Section name | 36,12 | 30 pt bold white, one line, no wrap |
| Slide title | 96,118 | "• title", 21 pt bold navy `#002770`, one line |
| Body | x 96–1824, y 190–992 (to 944 with a reference line) | content is centred vertically in this region |
| Reference line | bottom at y 996 | 9 pt grey `#7A8594` |
| Footer bar | 0,1008 1920 x 72 | grey `#595758`, "Slide n" centred in 15 pt `#D9D9D9`, white university logo at the right |

The cover is a light-grey page (`#F2F2F2`) with the plain band, a white rounded card (title 36 pt bold navy, English
title 15 pt grey, authors 20 pt bold, affiliation 15 pt), a white tab at the bottom (date and venue 14 pt, event name
14 pt bold) and the colour logo at the bottom right. Dividers are the frame with the section name centred (36 pt bold
`#0B3D91`). All of this is in `assets/template.pptx` as the layouts 표지 / 본문 / 간지.

## 2. Type and colour

Typeface: every run declares Arial, exactly as the reference talk file does. Arial has no Korean glyphs, so
PowerPoint shows Hangul in the machine's Korean gothic: Nanum Gothic on a Mac, Malgun Gothic (about 5 % wider) on
Windows. Body text is tracked slightly (0.3 pt at 17 pt, 0.45 pt in the slide title, 1.5 pt in the band title);
the builder applies this. Figures are set in Noto Sans CJK KR, the face of the reference talk's figures. Bold is the
only emphasis: no italics, no underline, no coloured words in running text.

| Use | Size | Colour |
|---|---|---|
| Section name in the band | 30 pt bold | white |
| Slide title "• ..." | 21 pt bold | navy `#002770` |
| Block title inside the body "• ..." | 15–16 pt bold | navy |
| Item ❖ | 17 pt (15.5 or 14 pt on dense slides) | ink `#1C2430` |
| Sub-item ▪ | 14 pt (13 or 12 pt on dense slides) | ink |
| Table | 16 pt alone on a slide, 13.5 pt beside a figure, 12 pt dense | ink; header white on `#0B3D91` |
| Statement after the arrow | 19 pt | dark blue `#12357A` |
| Figure caption, table note | 12 pt | grey `#46505A` |
| Reference line | 9 pt | grey `#7A8594` |

Nothing on a slide is smaller than 12 pt except the reference line; inside a figure, labels are 12 pt (24 px) and
small notes may go down to 10 pt (20 px), never lower. Data colours are fixed across the whole deck:
grey `#6B6F76` for the baseline, orange `#EB6834` for the configuration the talk is about, blue `#2A78D6` and green
`#1BAF7A` for further configurations. In diagrams, an orange tint means given or fixed, a blue tint means designed
or trained.

## 3. Text on a slide

- **개조식.** Items end in a noun or a nominal ending (…함, …음, …필요, …확인). No "…습니다" sentences on slides; full
  sentences belong to the script.
- **One idea per item, one or two lines.** Three to five items on a text-and-figure slide. If an item needs a third
  line, split it or move detail to the notes.
- **Bold the term the eye should land on**, once per item: the quantity, the name being defined, the verdict
  ("**768개**", "**학습에 없던 조건**", "**착륙 0회**"). A "**lead**: explanation" item is fine inside the body;
  it is only the slide title that must not use the colon form.
- **Slide title = a plain noun phrase.** "• 센서 잡음 시험", "• 평가 방법", "• 접근 2 (모델을 고정 인코더로 둔 제어 루프)".
  Not "센서 잡음 시험: 학습에 없던 잡음에서의 비교", not "센서 잡음에서도 착륙한다". A parenthesis may carry a short
  qualifier. The presenter dislikes the colon subtitle; a dash in its place is the same thing.
- **Numbers.** Range with an en dash (0.5–4 km), a thin gap before the unit, "%p" for differences of percentages,
  "768회 중 741회" rather than a bare percentage when the count matters, the same number of digits in one column.
- **Citations** as "[5]" after the statement they support; the short form goes in the reference line of that slide
  and the full entry on the reference slides.
- **Terms.** One Korean term per concept across the whole deck (decide it once: 선형 디코더, not also 추정기 and 출력층).
  Introduce a long formal name once with "(이하 …)". English for established acronyms and for parameter names that
  engineers write in English (Input gain, Time constant); everything else Korean.
- **Korean wraps between words** in this template. Still check the render: a line that ends in a one-syllable orphan
  or a lone "[1]" should be reworded.

## 4. Slide types

Open the matching picture in `examples/kspe2026/` while reading. Recipes for the builder are in `builder-api.md`.

| Type | Composition | Example |
|---|---|---|
| Cover | card with title (two lines read best), English title, authors, affiliation; tab with date, venue, event | s-01 |
| Contents | section names only, large navy lines; the same names are used for dividers and the band | s-02 |
| Background primer | a multi-panel figure across the top (the real thing → how it is measured → what the data look like), definition and prior work as items on the left, one small table on the right | s-03 |
| Data overview | a picture of the data on the left, a bar chart with counts on the right, four items with the headline numbers | s-04 |
| Comparison of two things | one figure with panels a and b side by side, under it a native table whose rows are single short lines | s-05 |
| Model or theory | one figure with panels (physical picture, block diagram with the equation, response plot), under it a compact table of the parameters by category | s-06 |
| Four-panel facts | a row of framed panels, each with a picture, a "• head" and one or two cited items | s-07 |
| Objective | three motivation items (beside a scenario figure when there is one), a big down arrow, then "**본 연구**: …" in dark blue, two lines | s-08 |
| Divider | the section name alone | s-09 |
| Set-up on one page | one figure with (a) the object to scale with call-outs, (b) a block diagram of the simulation or rig, (c) the scenario or procedure; under it a two-row table (conditions, pass criteria) | s-10 |
| Method as a diagram | one full-width block diagram, nothing beside it, a one-line caption, the reference line | s-12 |
| Method with a result line | a two-panel figure, then two items (what was done, what came out) and one small caveat sub-item | s-11 |
| Evaluation method | items and a small conditions table on the left, a picture of the test conditions on the right | s-13 |
| Result with video | the clip (or a multi-panel plot) on the left with a two-line caption, three items on the right | s-15 |
| Result chart | chart 900 x 600 on the left, caption line 1 what is plotted, line 2 the condition labels; three or four reading items on the right | s-16, s-17 |
| Control test | chart on the left; on the right two items and a ranking table with the row of interest tinted, a note with the denominator | s-18 |
| Conclusion | one page: "• 연구 동기 / • 연구 결과 / • 향후 계획", under each a few "❖ **lead**: one line" items; no box, no arrow, future work on this page | s-20 |
| Closing | "감사합니다", funder and university logos, the acknowledgement sentence in navy | s-21 |
| References | full entries, 12 pt, ten or so per slide | s-22 |
| Appendix | "부록" in the band, titles "A1. …"; denser type is fine; each answers one likely question | sheet-appendix-*.png |

## 5. Tables

- Native PowerPoint tables (`Table(...)`), never a table baked into a figure image: the presenter edits numbers.
- Header row `#0B3D91` with white bold text; even data rows tinted `#E9EDF3`; thin `#CBCBCB` rules; the row the talk
  is about tinted `#FDECE3`.
- First column left, number columns right with the same decimals, short text columns centred.
- One short line per cell. If a cell needs two lines the table is too wide for the slide: cut a column or shorten.
- Up to about six rows on a main slide. Anything bigger, and anything with intervals, p-values or per-seed numbers,
  goes to an appendix slide; the main slide keeps the two or three numbers that matter and points to "부록 A6".
- Units in the header ("자이로 (°/s)"), the denominator in a note under the table ("768회 중").

## 6. Captions and the reference line

- Caption under a figure: 12 pt grey, centred, one line saying what the figure is ("접근 2의 제어 루프 (블록선도)").
  For a result, a second line lists the conditions the numbers hold under, separated by " · "
  ("평가용 PC · 시뮬레이션 · 개발 단계 시험"). A drawing that is not data says "그림은 개념도".
- Reference line: only what is cited on this slide, in short form, separated by " · ":
  "[5] Berg et al., Cell, 189(18), 2026 · [7] Shiu et al., Nature, 634, 2024". Picture credits with their licence
  go here too ("초파리 그림: © DBCLS TogoTV, CC BY 4.0"). No takeaway sentence and no caveat in this line.
- Sentences removed from a slide to make room are not lost: they go into the script.

## 7. Things this style does not use

Sentence headlines; an "eyebrow" label over the title; dark or full-bleed picture slides; icon rows; oversized
"big number" call-outs; cards with shadows; timelines of circles; gradients; emoji; animation and builds;
analogy drawings from everyday life; a closing "take-home message" box; logos other than the frame's. Each of these
was tried on the reference talk and sent back (see `lessons.md`).
