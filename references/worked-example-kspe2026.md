# Worked example: the KSPE 2026 talk

The reference deck of this style: "초파리 커넥톰을 활용한 로켓 수직 착륙 제어 시도", an oral talk at the Korean Society
of Propulsion Engineers autumn meeting (12 minutes + 3 for questions), 27 November 2026. 43 slides: 21 main,
2 reference slides, 20 appendix slides. Pictures of it are in `examples/kspe2026/` (`s-01.png` … `s-23.png`,
contact sheets for the appendix). Use it as the model for proportions, density and tone; do not reuse its content.

## Why it is built the way it is

- The audience were propulsion and guidance-control engineers; the topic borrowed a neuroscience data set. So the
  background section is the longest (5 slides) and every background slide is a figure of the real thing.
- The story is chronological and honest: a first approach that failed, the second approach that worked, the gain
  it showed, and the control test showing the gain can be had more simply. The conclusion says what was not
  confirmed.
- Each main slide answers one question; whatever only an expert would ask sits in the appendix (A1–A20) with the
  answer in the notes.

## Slide by slide

| # | Band | Title | Carrier and composition | Builder recipe |
|---|---|---|---|---|
| 1 | (cover) | two-line title | card: title, English title, authors with † for the corresponding author, affiliation; tab: date, venue, event | `d.cover(...)` |
| 2 | 목차 | | five section names | `d.toc([...])` |
| 3 | 연구 배경 | 실제 신경계를 뉴런 단위로 측정한 배선도 (커넥톰) | 3-panel figure across the top (a real animal, b how it is measured, c the reconstructed data with its two headline counts); under it a definition item and prior-work sub-items on the left, a 4-row table of completed data sets on the right with the newest row tinted | `Figure` then `Row(Bullets, Table)` |
| 4 | 연구 배경 | … MaleCNS v1.0 [5]의 뉴런 구성과 신호 흐름 | left: the data drawn as points with labelled regions and the signal path; right: bar chart of counts by class, then four items with the headline numbers | `Row(Figure, Col(Figure, Bullets))` |
| 5 | 연구 배경 | 인공신경망과 다른 점 | figure with panels a (familiar network) and b (the new one) in the same notation, with a line legend; under it a 5-row native table (구조, 가중치, 부호, 시간 응답, 규모), the formal model name introduced in the header cell with "(이하 …)" | `Figure` then `Table(size=32)` |
| 6 | 연구 배경 | 커넥톰 모델의 구성 | figure with panels a (physical picture and what the data record), b (model as a block diagram with the update equation and a measured / predicted / assumed legend), c (response by category); under it a compact 6-row table of counts by category | `Figure` then `Table(compact=True)` |
| 7 | 연구 배경 | 문헌에 보고된 … 비행 · 착륙 능력 | four framed panels in a row, each a small figure, a "• head" and one or two cited items; title starts with "문헌에 보고된" because these are literature facts | `Row(Col(Figure(frame=True), Bullets([Head, ...])) x 4)` |
| 8 | 연구 목적 | 연구 동기와 목적 | three motivation items on the left, a scenario figure on the right, the down arrow, "**본 연구**: …" in two lines | `Row(Bullets(loose=True), Figure)` then `Statement` |
| 9 | 연구 방법 | (divider) | | `d.divider("연구 방법")` |
| 10 | 연구 방법 | 6자유도 감속 연소 착륙 시뮬레이션의 구성 | one figure: a the vehicle to scale with call-outs, b the simulation as a block diagram, c the scenario as an altitude–time sketch; under it a two-row table (시작 조건, 접지 조건) | `Figure` then `Table` |
| 11 | 연구 방법 | 접근 1 (커넥톰 모델을 직접 학습) | figure: a the control loop, b what was trained; two items (what was tried, the outcome and the switch to approach 2) and one caveat sub-item | `Figure` then `Bullets(size="m")` |
| 12 | 연구 방법 | 접근 2 (… 고정 인코더로 둔 제어 루프) | one full-width block diagram with signal dimensions on the arrows, 고정 / 학습 tints, a dashed training-only block, legend; caption; nothing else | `Figure(caption=...)` |
| 13 | 연구 방법 | 평가 방법 | left: five items and a 3-row noise-level table; right: 3-D scatter of the start conditions with a two-line caption | `Row(Col(Bullets, Table), Figure)` |
| 14 | 결과 | (divider) | | |
| 15 | 결과 | 공칭 조건의 착륙 성능 | left: flight replay video (trajectory, close-up, actuators) with a two-line caption carrying the condition labels; right: three items | `Row(Figure(video=...), Bullets)` |
| 16 | 결과 | 센서 잡음 시험 | left: line chart (grey baseline, orange method, names on the lines, values at the points); caption line 1 what is plotted, line 2 conditions; right: four reading items | `Row(Figure, Bullets)` |
| 17 | 결과 | 영상 잡음 시험 | same chart style for the second noise type; items with sub-items giving the numbers; the caption says the machine and seeds differ from slide 16 | `Row(Figure, Bullets)` |
| 18 | 결과 | 입력단 저역통과 필터 대조 시험 | left: chart with the control configurations added in green; right: two items and a 4-row ranking table with the method's row tinted and a denominator note | `Row(Figure, Col(Bullets, Table))` |
| 19 | 결론 | (divider) | | |
| 20 | 결론 | | one page: 연구 동기 (2 items), 연구 결과 (6 items, one per result slide plus 종합), 향후 계획 (2 items) | `d.conclusion([...])` |
| 21 | 질의응답 | | 감사합니다, funder and university logos, acknowledgement with the grant number | `d.closing(ack=...)` |
| 22–23 | 참고문헌 | | full entries [1]–[21] | `d.references([...])` |
| 24–43 | 부록 | A1 … A20 | specs and pass criteria, parameter sources, sensor mapping, departures from the plan, per-seed results, time histories, statistics tables, a longer conclusion, method details, extra tests | `d.appendix("A1. …")` |

## Numbers worth copying

- 15 content slides for a 12-minute slot; the script in the final file is about 4,500 syllables for the main
  slides (15 minutes at 5 syllables per second; the draft handed over was about 3,800).
- Items per slide: 3–5 on text-and-figure slides, 0 on the block-diagram slide, 2 on a figure-plus-table slide.
- Figure widths: 1688 px for full-width figures (heights 360–650), 900 x 600 for result charts, 640–860 for a
  picture beside items.
- Tables: 3–6 rows; 16 pt when the table carries the slide, 13.5 pt beside a figure, 11–12 pt in compact rows.
- Citations: 21 references; each slide's grey line lists only its own.

## What the presenter changed by hand at the end

These edits show the direction to lean in when in doubt:

- shortened the conclusion (removed two items, added blank lines between groups);
- renamed a block in a slide title to the term they would say aloud ("고정 인코더");
- removed lines from figures that they preferred to explain in speech;
- rewrote the script of the first ten slides in their own narrative voice and asked for the rest to match;
- added a divider before the conclusion.

In each case: fewer words on the slide, more in the voice.
