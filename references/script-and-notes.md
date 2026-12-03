# Script and speaker notes

The notes of each slide hold the script the presenter will say, and nothing else: no keyword lists, no "■ 대본"
headings, no stage directions. (Keywords were tried and the presenter had them removed.) Reference slides have
empty notes; appendix slides hold the answer to the question that slide is for.

## Voice

The register is a Korean conference talk given by a student researcher: polite, plain, spoken. Two wrong registers
were both sent back: short punchy lines with rhetorical questions ("스타트업 발표 같은 느낌"), and compact written
report prose. The model is the way the presenter rewrote their own slides.

What that voice does:

- **Each slide opens by linking to the one before**: "먼저 …입니다", "다음은 …입니다", "이에 본 연구에서는 …",
  "이러한 특징을 살려서 …", "그렇다면 … 확인해 보고자 하였습니다", "이번에는 …".
- **Why before what**: "…하고자 하였으나, 일단 초기 연구로서 …을 확인하기 위해서 …하였습니다".
- **Spoken endings and softeners**: "~해 보았습니다", "~하게 되는데요", "~하고자 하였습니다", "~같은 경우에는",
  "이때", "또한", "반면", "여기에서", "말씀드린 대로", "이렇게". Past formal "~하였습니다" throughout; do not switch
  between "했습니다" and "하였습니다".
- **Plain words over nominal chains**: 세포, 피드백 루프, 시뮬레이션. Fewer numbers than the slide shows: say the two
  that matter, let the slide show the rest.
- **Points at the slide**: "그림 (a)는 …이고", "회색의 … 구성 같은 경우에는", "파란색으로 표시한 …".
- **Caveats are short spoken sentences**, not footnotes: "이 시험은 앞의 시험과 평가한 컴퓨터가 달라서 수치를 직접
  비교할 수는 없습니다."
- **Commas only at breath points** where a long sentence joins two full clauses. Not after every connective.
- No rhetorical questions, no drama, no "저희"; "본 연구에서는". The talk ends with
  "이상으로 발표를 마치겠습니다. 감사합니다."

Example of the register (a result slide):

> 다음은 센서 잡음 시험의 결과입니다. 가로축은 잡음 수준, 세로축은 768회 중 착륙 횟수이고 학습 난수 10회의
> 중앙값입니다.
>
> 회색의 모델 없음 구성 같은 경우에는 잡음이 커질수록 740회에서 604회, 255회, 51회로 크게 줄어들었습니다. 반면
> 주황색의 제안 구성은 가장 강한 잡음에서도 약 410회 착륙하였습니다.
>
> 이렇게 학습에 없던 센서 잡음 조건에서는 제안 구성이 더 많이 착륙하였습니다.

If the presenter has already written or edited some notes, read those first (`notes.py dump`) and match them:
their connectives, their sentence length, their choice of words. Square brackets or other marks in their notes are
theirs; leave them and do not add your own.

## Machine-sounding Korean to take out

Checked on every script before delivery (these are the patterns a Korean "AI text" reviewer flags):

- a comma after every connective ending (…하고, …하며, …해서,) → keep only breath commas
- "A가 아니라 B" more than once or twice in a talk
- every caveat opening with "다만"; every summary opening with "즉" or "따라서"
- "~에서의", "~에 대한 ~의" stacks; "이는 …" as a sentence opener → name the thing ("이 계기판은 …")
- 첫째, 둘째, 셋째 enumerations → tell it as a sequence
- several paragraphs in a row ending on the same phrase
- a long modifier clause in front of a noun → two sentences

Revise wording only: numbers, terms and caveats stay as they were, and so does the length.

## Timing

About 5 syllables per second for this presenter's pace (5.5 is a fast delivery). The tools count Hangul syllables
plus digits (a digit is read as roughly one syllable). Write units the way they are said, as the presenter does
("62퍼센트포인트", "2.2킬로미터", "0.3메가파스칼"): the script reads naturally and the timing is not undercounted. A 12-minute
slot is about 3,600 syllables; a little over is acceptable, a lot over is not.

```bash
python3 scripts/notes.py time DECK.pptx --main-until 21     # per slide, per section, total; the rest is back-up
```

Report the total and the per-section split when handing over. Typical split of a 12–13 minute talk:
introduction 20 s, background 3–4 min, objective 30–50 s, method 3–4 min, results 3 min, conclusion 1–1.5 min.
When it runs long, cut secondary detail and repeated caveats; keep the links between slides.

## Changing notes in a deck the presenter is editing

```bash
python3 scripts/notes.py dump  "talk v1.2.pptx" notes.md      # read what is there, including their hand edits
#   edit notes.md: only the slides that were asked for
python3 scripts/notes.py apply "talk v1.2.pptx" notes.md "talk v1.2_대본수정.pptx"
```

`apply` writes a new file and changes only slides whose text differs. Tell the presenter exactly which slides
changed. If they ask whether a particular tool or rule set was used on a pass, answer precisely which slides and
which pass.

## Preparing for questions

Worth offering for a conference talk, once the deck is stable:

- **Expected questions and answers** as a hand-out (question, a two-or-three sentence answer in the same spoken
  voice, the appendix slide to show). Answers use only numbers that are in the sources; the hand-out is rebuilt
  when slide numbers change.
- **A concept primer** for the presenter: every term on the slides, defined in two lines, with the figure it
  appears in. Useful when the topic borrows from another field.
- **One-sentence answers** to the obvious hard questions (why this method, what is the baseline, is the gain
  specific to the method, what is not validated). An honest "아직 확인하지 못하였습니다" with what would settle it
  is a good answer.
