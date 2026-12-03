# Storyline

How to turn a paper, an abstract or a pile of results into the order of slides. Do this before any figure.

## The fixed skeleton

The audience at an engineering conference expects this order, and the band of every slide shows where they are:

```
표지 → 목차 → 연구 배경 → 연구 목적 → [간지] 연구 방법 → [간지] 결과 → [간지] 결론 → 질의응답 → 참고문헌 → 부록
```

- **연구 배경**: what the listeners need in order to follow the method, and nothing they already know. If the topic
  comes from another field, this is the longest section (in the reference talk: 5 of 15 content slides).
- **연구 목적**: one slide. Two or three motivation items → arrow → "**본 연구**: …" in two lines. It names what was
  built and what was evaluated, in the words the results slides will use.
- **연구 방법**: the set-up on one page, then the method as a block diagram, then how it was evaluated. If a first
  approach failed and a second replaced it, tell it in that order (접근 1, 접근 2): the failure is a result.
- **결과**: one question per slide, in the order the questions arise: does it work at all → what differs from the
  baseline → is that difference specific to the method (control test).
- **결론**: a divider, then one page with 연구 동기 / 연구 결과 / 향후 계획.
- **부록**: everything that answers a likely question but is not needed to follow the talk.

A lab seminar or progress report uses the same skeleton with other section names where they fit
(지난 진행 상황, 이번 결과, 문제점, 다음 계획). With fewer than about eight content slides, leave the dividers out:
the band already says which section a slide belongs to.

## How many slides

Count content slides at roughly one minute each; cover, contents, dividers and the closing slide take seconds.
The reference talk: 12 minutes + 3 minutes of questions = 21 main slides, of which 15 carry content.

| Slot | Content slides | Main deck in total |
|---|---|---|
| 7–8 min | 7–9 | 10–14 |
| 12–15 min | 13–16 | 19–22 |
| 20 min | 18–22 | 25–30 |
| 40–50 min seminar | 30–40 | 40–50 |

When the script runs long, cut detail, not narrative: drop secondary numbers and sub-items first, then merge two
background slides; do not speed the delivery up.

## One line per slide

Write the outline as a table before building anything:

| # | Section | Slide title (noun phrase) | Carrier | Says aloud |
|---|---|---|---|---|
| 3 | 연구 배경 | 실제 신경계를 뉴런 단위로 측정한 배선도 (커넥톰) | 3-panel figure: real animal → measurement → reconstructed data; small table of prior data sets | what a connectome is, that it is measured, who used it |
| 12 | 연구 방법 | 접근 2 (모델을 고정 인코더로 둔 제어 루프) | full-width block diagram | signal path, what is trained, the comparison configuration |
| 16 | 결과 | 센서 잡음 시험 | line chart, two configurations, four noise levels | the gap, its size, that all seeds agree |

Check the table against these questions before showing it to the presenter:

- **Can each slide be named by its carrier?** If the answer is "bullets", find the figure or table, or merge the
  slide into a neighbour.
- **Does any slide repeat another?** A background slide must not show what a later slide covers. The presenter's
  words: "어차피 뒤에서 다루잖아". Use the freed space for facts taken from the real data (counts, categories).
- **Could two background slides be one?** Prefer one dense, well-organised slide to two thin ones. Terms can be
  introduced on the slide that first uses them rather than on a vocabulary slide.
- **Would a listener from the neighbouring field follow slide N having seen only slides 1 to N−1?** If not, the
  primer is missing something; add it as a panel of an existing figure before adding a slide.
- **Is each claimed feature really distinctive?** Test it with "could the ordinary alternative do that too?"
  Drop features that fail; two strong ones beat four padded ones.
- **Is the control test there?** A result of the form "ours beats the baseline" is followed by the slide that asks
  whether something simpler gets the same gain. If that test went against the method, it stays in the talk.

## Background for an out-of-field topic

The reference talk put a neuroscience data set in front of propulsion and control engineers. What worked:

1. **The real thing first.** A picture or drawing of the object, how it is measured, what the data look like, as
   panels (a)(b)(c) of one figure. The slide title says what it is in plain words, with the technical name in
   parentheses.
2. **What is in the data**, with real counts in a simple bar chart, plus three or four headline numbers.
3. **How it differs from what the audience uses**: two schematics side by side and a five-row table, rows of one
   short line each.
4. **What the model keeps, assumes and leaves out**, as a block diagram with the governing equation and a legend
   (measured / predicted / assumed). Engineers read a block diagram faster than prose.
5. **Why it could matter here**: reported abilities, each with a citation, stated as literature facts and with a
   line that the present study did not verify them.

Explain with schematics of the thing itself. An everyday analogy drawing (a road map standing for a wiring diagram)
was rejected at once at a conservative conference. Borrow the flow and the wording of a good explainer; not its
visual style.

## Main deck or appendix

| Main deck | Appendix |
|---|---|
| the two or three numbers that carry a result | full tables, intervals, p-values, per-seed values |
| the block diagram | equations behind each block, parameter sources |
| the control test that bears on the conclusion | further tests, tests added after the abstract, exploratory runs |
| conditions of a result as a caption line | how and why the plan was departed from |
| the conclusion in one page | a longer "confirmed / not confirmed / scope" page |

Number appendix slides A1, A2 … in the order questions are likely, refer to them from the main slide ("부록 A6"),
and put the answer in the notes of the appendix slide. A piece of work the presenter is not yet sure of belongs in
the appendix with its limits stated, not in the main line of the talk.

## When the source is thin

- **No citations in the source** (an abstract, a progress note): no reference slide and no grey reference line.
  Never invent a citation; ask the presenter for the list and add it when it comes.
- **Background from textbook knowledge**: when the source does not explain the basics the audience needs, draw
  them from what any textbook of the field says, as qualitative schematics labelled 개념도, with no numbers of your
  own. Say in the hand-over which panels rest on general knowledge so the presenter can add a citation.
- **Only a few numbers**: build the result slides from exactly those numbers (see `figures.md` on end-point
  values) and list, in the hand-over, the raw data that would improve each slide.
- **Details the source does not state** (how a quantity was computed, where a threshold came from, sensor
  positions): draw the schematic as 개념도, keep the unstated part out of the slide text, and put the open points
  in the hand-over as questions for the presenter.
- **Another affiliation or funder**: the frame and the closing slide carry this lab's university and funder logos.
  When the funder is someone else or unknown, pass `logos=[FRAME + "/logo-color.png"]` (university only) or your
  own list to `closing()`; for another institution make a template from your own frame folder
  (`builder-api.md`, section 7).
- **Nobody to ask** (a batch run, the presenter away): write the outline and your assumptions at the top of the
  build script, build the whole deck, and put the open questions in the hand-over.

## Showing the outline

Give the presenter the table above, the slide count against the time slot, and two built sample slides (one
figure-led background or method slide, one result slide). Ask for a yes on story and look together. After a yes,
build everything; after a no, change the samples, not forty slides.
