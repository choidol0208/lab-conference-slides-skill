# Builder API (`scripts/labdeck.py`)

A deck is a short Python script kept in the talk's folder next to its figures. Start from
`examples/sample/build_sample.py`.

```python
import sys; sys.path.insert(0, "<skill dir>/scripts")
from labdeck import *

d = Deck()
...
d.save("○○학회 2027 발표 v1.0.pptx")
```

All positions and sizes are slide px on a 1920 x 1080 grid; a font size of N px is N/2 pt.
Text anywhere accepts `**bold**`, `_{subscript}`, `^{superscript}` and `\n` for a line break.

## Contents
1. Deck methods (slide kinds)
2. Slide methods
3. Blocks
4. Layout recipes
5. Warnings and how to answer them
6. Editing an existing .pptx
7. Changing the frame

## 1. Deck methods

| Call | Makes |
|---|---|
| `d.cover(title, title_en=, authors=, affiliation=, date=, venue=, event=, notes=)` | title slide; `title` may contain `\n`. The tab takes any of date / venue / event; for a lab seminar give only `event="연구실 세미나"` (and a date) |
| `d.toc(sections, notes=)` | contents: the section names |
| `d.divider(section, notes=)` | section divider |
| `d.content(section, title)` → slide | a normal slide: `section` in the band, "• title" under it |
| `d.appendix(title)` → slide | same, with 부록 in the band; title like "A1. 기체 제원" |
| `d.conclusion(groups, section="결론", notes=)` | the one-page conclusion; `groups = [("연구 동기", [("lead", "text"), ...]), ...]` |
| `d.closing(thanks="감사합니다", ack=, logos=, notes=)` | closing slide. Default logos: the university, preceded by the frame's funder logo when `ack` is given; pass `logos=[paths]` for another funder |
| `d.references(items)` | full reference list, paginated automatically |
| `d.save(path, overwrite=False)` | writes the file, prints slide count, the talk's script time (reference and appendix slides counted apart) and warnings; refuses to replace a file unless `overwrite=True` |

`overwrite=True` is for your own build output while iterating. A file the presenter has been given is never
replaced: save the next build under the next version name.

## 2. Slide methods (on what `content()` / `appendix()` return)

| Call | Effect |
|---|---|
| `s.add(block, ...)` | stack blocks top to bottom in the body; the stack is centred vertically |
| `s.valign = "top"` | start the stack right under the title instead |
| `s.gap = 30` | vertical gap between stacked blocks (default 22) |
| `s.place(block, x, y, w=None)` | put a block at an exact position, outside the stack |
| `s.refs("[1] ... · [2] ...")` | the grey reference line (references and picture credits only) |
| `s.notes("""...""")` | the script; blank lines separate paragraphs |

## 3. Blocks

| Block | Use |
|---|---|
| `Bullets(items, size="n", loose=False)` | the ❖ / ▪ list as one editable text box. `items`: `"text"`, `("text", ["sub", ...])`, or `Head("block title")`. `size`: `"n"` 17 pt, `"m"` 15.5 pt, `"s"` 14 pt. `loose=True` for three or four short items |
| `Head(text)` | a "• block title" in navy (15.5 pt) above a figure, table or list |
| `Figure(path, width=, height=, caption=, alt=, video=, frame=False)` | a picture; without `width`/`height` it is placed at half its pixel size (the size a kit figure was drawn for). `caption` may have two lines. `video="clip.mp4"` makes the picture the poster frame of a playable clip. `frame=True` draws a thin grey outline (for photographs and panels) |
| `Table(rows, col_widths=, align=, size=27, highlight=, note=, compact=False, header=True, talign="center")` | native table; first row is the header. `col_widths` px or fractions; `align="lrr"` per column; `size` 32 / 27 / 24 px; `highlight=[2]` tints data row 2; `note` is a grey line under it; `header=False` for a label-and-value table with no header row (conditions, criteria) |
| `Statement(text, arrow=True)` | the down arrow and the centred dark-blue "**본 연구**: …" lines |
| `Text(text, size=28, color=INK, align="left", bold=False)` | a plain paragraph |
| `KeyBox(text)` | orange takeaway box; two or three per deck at most, normally none |
| `Row(a, b, ..., widths=, gap=44, valign="center")` | blocks side by side. Without `widths`, figures and tables keep their size and text takes the rest; `widths=[0.5, 0.5]` or px to force |
| `Col(a, b, ..., gap=22)` | blocks stacked, for use inside a `Row` |
| `Spacer(h)` | empty space in a stack |

`text_width(text, size_px, bold)`, `n_lines(text, size_px, width_px)`, `plain(text)` (markup removed) and
`spoken(text)` (script length in syllables) are exported for checking a line before building, for example
`text_width(plain(cell), 27) < column_px - 19` to see whether a table cell stays on one line.

## 4. Layout recipes

The slide types of `house-style.md` section 4, as code.

```python
# method as one diagram
s = d.content("연구 방법", "제어 루프의 구성")
s.add(Figure("fig/loop.png", caption="제안 방법의 제어 루프 (블록선도)", alt="..."))
s.refs("[10] Ross et al., AISTATS, 2011")

# result chart with its reading
s = d.content("결과", "센서 잡음 시험")
s.add(Row(Figure("fig/noise.png", caption="학습 난수 10회의 중앙값\n평가용 PC · 시뮬레이션 · 개발 단계 시험"),
          Bullets(["모델 없음: 잡음이 커지면 **740 → 51회**",
                   "제안 방법: 강한 잡음에서도 **409.5회**",
                   "착륙률 차이 **+25.5, +62.1, +46.4 %p** (약, 중, 강)",
                   "학습 난수 10회 모두 같은 방향"])))

# evaluation method: items + small table on the left, picture on the right
s = d.content("연구 방법", "평가 방법")
s.add(Row(Col(Bullets([...]), Table([...], col_widths=[352, 155, 155, 155], talign="left"), gap=30),
          Figure("fig/conditions.png", width=860, caption="..."), widths=[0.5, 0.5]))

# background: figure on top, items beside a small table under it
s = d.content("연구 배경", "실제 신경계를 뉴런 단위로 측정한 배선도 (커넥톰)")
s.add(Figure("fig/real.png", width=1500))
s.add(Row(Bullets([...], size="m"), Table([...], col_widths=[420, 150, 170], size=24, highlight=[4]), valign="top"))
s.refs("[4] ... · [5] ...")

# comparison: two-panel figure, then a table that carries the slide
s = d.content("연구 배경", "인공신경망과 다른 점")
s.add(Figure("fig/annvs.png"))
s.add(Table([["구분", "인공신경망", "제안 모델"], ["구조", "설계한 층 구조", "측정한 배선"], ...],
            col_widths=[0.1, 0.41, 0.49], size=32, align="ccc"))

# objective
s = d.content("연구 목적", "연구 동기와 목적")
s.add(Row(Bullets([...], loose=True), Figure("fig/scenario.png", width=640)))
s.add(Statement("**본 연구**: …을 … 루프에 넣고,\n… 시뮬레이션으로 **성능**과 **강건성**을 평가"))

# control test: chart, then items and a ranking table
s.add(Row(Figure("fig/filter.png", caption="..."),
          Col(Bullets([...]), Table([...], highlight=[2], note="1,536회 중 (학습 난수 2회 합)"))))

# four framed panels with a head and items under each
s.add(Row(*[Col(Figure(p, width=400, frame=True), Bullets([Head(h), *items], size="s")) for p, h, items in panels], valign="top"))

# appendix: a full table and the answer in the notes
s = d.appendix("A6. 학습 난수 10회의 전체 결과")
s.add(Table(rows, size=24, compact=True, note="768회 중 착륙 횟수"))
s.notes("난수별 결과에 관한 질문에 대한 답변입니다. …")
```

## 5. Warnings and how to answer them

`save()` prints one line per problem. None of them should be left in a delivered deck.

| Warning | Fix |
|---|---|
| the body is N px too tall | cut an item, shrink the figure a little (`width=`), use `size="m"`, or move content to the appendix. Do not shrink type below the sizes in `house-style.md` |
| figure … shrunk … to fit | the figure was drawn wider than its cell: redraw it at the cell's width so its text keeps its size, or give it the full width |
| the slide title uses a "topic: explanation" form | rewrite as one noun phrase |
| the slide title is wider than the page | shorten it |
| the reference line takes 3 lines | cite fewer sources on the slide, or shorten the forms |
| the conclusion page is too tall | drop an item or shorten lines; it stays one page |
| an item ends in a one-word line | reword the item so its last line is not a lone word, or widen the text column |
| the body fills only N % of the height | the slide is thinner than the reference talk: redraw the carrying figure on its full canvas with more in it, or add the table or items the slide lacks |
| the figure stands alone but is only W px wide | a lone figure is drawn on a 1688 px canvas; redraw it there (do not scale it up) |

Text measuring uses the real fonts (Arial, and the widest Korean face found: Malgun Gothic when it is there, so a
line that fits on a Mac also fits on a Windows presentation PC) and approximate widths when no font is found.

`render.py` draws the slides itself (`scripts/preview.py`): no PowerPoint, no dialogs, a few seconds. It uses the
fonts PowerPoint uses on this machine and was checked against PowerPoint's own rendering of the reference talk; a
line can break one word earlier or later than in PowerPoint, so leave a little room rather than filling a line to the
last pixel. `render.py --powerpoint` uses the real application and is only for when the presenter asks: it puts a
file-access dialog on their screen.

`save()` also prints `body filled, by slide: 3: 94%  4: 87% ...`. Content slides of the reference talk are 75–95 %
full; a slide under about 60 % gets a warning.

To try the kit without touching the skill folder: `python3 examples/sample/build_sample.py /some/dir/sample.pptx`
(figures go to `/some/dir/fig/`).

## 6. Editing an existing .pptx

Once the presenter edits the file by hand, work on that file with python-pptx and save a copy.

```python
from pptx import Presentation
prs = Presentation("talk v1.3.pptx")            # their latest save
s = prs.slides[11]                               # slide 12
# replace a picture, keeping position and size
pic = [sh for sh in s.shapes if sh.shape_type == 13 and sh.name == "Figure"][0]
part = s.part.related_part(pic._element.blipFill.blip.rEmbed)
part._blob = open("fig/loop_v2.png", "rb").read()          # same aspect ratio as before
prs.save("talk v1.3_그림수정.pptx")
```

- Find shapes by name (`Figure`, `Bullets`, `Table`, `Slide Title`, `Caption`, `References Line`,
  `Conclusion Text`) or by text; assert that exactly one matches before changing it.
- Change text run by run (`run.text = ...`) so formatting survives; do not assign `text_frame.text`.
- Notes: `scripts/notes.py dump / apply`.
- Before replacing an image part, check it is not shared with another slide.
- Never save over the file you opened. Say which slides and which shapes changed.
- A deck that came from elsewhere (an export without these shape names, static page numbers) is edited the same
  way; look at its shapes first with a small dump script.

## 7. Changing the frame

Logos and the band are in `assets/frame/` (`band.png`, `band-cover.png`, `logo-footer-white.png`,
`logo-color.png`, `logo-funder.png`, `arrow-down.png`). To use the kit for another lab or event, replace those
files with images of the same proportions and run `python3 scripts/make_template.py`. For a one-off talk under
another institution, leave the skill alone: put the four images in a folder of your own and run
`python3 scripts/make_template.py my_template.pptx my_frame_dir`, then `Deck(template="my_template.pptx")`; the
closing slide takes its logos from `closing(logos=[...])` (`FRAME` is the path of the kit's own images). The colours and fonts are
constants at the top of `make_template.py` and `labdeck.py`. `Deck(template="other.pptx")` uses a different
template that has layouts named 표지, 본문 and 간지.
