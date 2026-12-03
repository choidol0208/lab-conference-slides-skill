# Lessons: what was tried and sent back

The house style is the survivor of about a dozen full versions of one talk (KSPE 2026, November 2026). This page
keeps the rejections with the presenter's own words, because the reasons generalise and the same wrong turns are
easy to take again. Where a line is marked "(reading)", it is an interpretation of a short remark, not something
the presenter spelled out.

## Overall look

| Tried | Reaction | What replaced it |
|---|---|---|
| Editorial deck: big eyebrow labels, statement sentences, lots of white space, dark cover | "지금 스타일이 공대 학회 발표 스타일이 아니야" | fixed frame, section in the band, 개조식 items, references, logo, page numbers |
| Orange takeaway box on most slides | "내 기존 피피티에서도 이렇게 남발하지는 않았잖아" | two or three per deck at most; in the end none |
| Story deck with a timeline of circles, icon rows, big-number call-outs | "좀 더 공대생스럽게" | problem set-up, block diagrams, conditions table, plots |
| Equation-and-table pass | "전체적으로 사람 냄새가 나지 않아" | figures first; equations inside diagrams where they explain a block |
| Picture-led pass with sentence headlines and thumbnails in boxes | "내가 원하는 스타일이 아니야" | the plain seminar composition: title, large items, one figure or table |
| Blending a reference deck the presenter liked with own layout ideas | (four full passes lost) | when the presenter points at a reference, copy its composition closely, inside the lab frame |

Take-away: show a sample and the reference before building everything, and ask for a yes.

## Slide text

- **Colon subtitles.** "부제목에 : ~~ 스타일을 내가 싫어해. 그렇게 하지 마." The slide title is one plain noun
  phrase; a dash instead of the colon is the same style (reading).
- **Takeaway and caveat lines at the bottom** were removed from every slide; the grey line keeps only references.
  The removed sentences went into the notes "혹시 모르니까". What must stay visible (conditions of a result) sits
  in the second line of the figure caption.
- **Self-made analogies on fact slides** ("공학적 대응: 진동형 자이로") were questioned and removed: on a slide of
  literature facts they read as claims the sources do not make. An analogy may be spoken.
- **One term per concept.** A read-out was called 선형 출력층, 선형 결합 and 선형 상태 추정기 on different slides; the
  presenter chose 선형 디코더 and asked for it everywhere ("모두 통일").
- **Wording open to misreading** was removed even when correct: "연결은 고정" could be heard as "nothing is learned";
  a state symbol x in a diagram was expected to be misread. Prefer the phrase nobody can misread.
- **English for parameter names** engineers write in English (Input gain, Bias, Time constant), Korean for the rest.

## Background slides

- A statistics table plus three figures on one slide: "한 번에 이해하기 어려울 것 같아". → one idea per panel.
- A separate vocabulary slide and two slides for one data set were merged: "3페이지 내용은 7페이지 설명하면서 함께
  설명해도 괜찮을 것 같아", "5페이지하고 6페이지는 합치는 게 좋을 것 같아".
- A figure that a later slide repeats was removed: "어차피 뒤에서 다루잖아". The space went to facts from the real
  data (counts by class, how classes are labelled).
- The presenter wanted it visible that the data describe a real organism: "좀 더 '실제 생명체의 뇌 구조를 나타냈다'라는
  게 나타나면 좋겠는데". → real animal, the measurement, a rendering of the data themselves.
- Claimed "features" were tested against "기존의 MLP에서도 할 수 있지 않나" and the weak one was dropped.
- A stripped-down set-up slide was sent back: "지금 너무 많은 정보가 안 적혀있잖아? 한 페이지로 시뮬레이션을 어떻게
  구성했는지 잘 나타내봐". When a slide is the only place a topic is covered, it should be complete on one page,
  organised as a figure with panels and a compact table.

## Figures

See `figures.md` section 7 for the list. The two that cost the most time:

- Concept drawings made of rounded tinted boxes: "정신없어 보이고", "대학생 발표 같은 느낌" → "논문에서 그림 가져온
  것처럼": TikZ, thin lines, panel letters, math on the arrows.
- An everyday analogy drawing (a road map) at a conservative conference: "저런 스타일 말고", "스타일은 학회 스타일로",
  "조금 보수적인 학회라서.." Then, after over-correcting to a terms table: figures need not be reduced; a slide may be
  figures only, where "figure" means schematics, tables, block diagrams and graphs.

## Method slides

- Bullets beside a block diagram were removed and the diagram was asked for alone, at higher quality. The facts
  moved into the diagram (counts on arrows, 고정 / 학습 tints) and into the script.
- A two-step build of one diagram over two slides: "굳이..?" One page won.
- Things the presenter prefers to say aloud leave the figure (a comparison bypass, a line in the sensor block):
  "내가 그냥 말로 설명할게". The notes keep the explanation.
- A separate, twin "(… 버전)" slide for a side experiment was tried, then merged, then moved to the appendix. A side
  line of work that did not succeed belongs in the appendix with one line in the conclusion at most.

## Conclusion

- Three-column conclusion, a "bullets → arrow → statement" conclusion and a separate future-work slide were all
  replaced by the one-page form of the presenter's earlier deck: 연구 동기 / 연구 결과 / 향후 계획 with
  "❖ **lead**: one line" items. The presenter then trimmed items by hand; expect that and keep each item to one line.

## Script

- Punchy lines and rhetorical questions: "스타트업 발표 같은 느낌". → conference register.
- Notes with keyword blocks and headings: "지금 키워드 같은 거 적혀있을텐데, 지우고 대본만 적어줘".
- Tight written-style scripts, twice; then the presenter rewrote the first ten slides and said "내 스타일 참고해서
  … 수정해줘". → read their notes first, keep their manner and the length.
- A first draft in their voice ran two minutes long: cut detail, not the links between slides.

## Working with the presenter's file

- The presenter edits both the deck and the notes by hand, late and often. Before changing anything, read the
  current file; adopt what they changed; write a new copy; never overwrite a file that may be open in PowerPoint.
- Static page numbers went wrong when they inserted a slide; the template now uses a slide-number field.
- An exported deck does not embed video; the template build embeds it (`Figure(video=...)`).
- Open requests ("개선해봐", "엎어도 상관없으니까") mean a real redesign of that slide is welcome; specific requests
  ("이 줄만 빼줘") mean change exactly that and leave the rest, including the notes, alone.
- Asked whether a tool or rule set was used on a given pass, answer exactly which slides and which pass.

## Lessons from the skill's own first use

- **Permission dialogs.** Rendering through PowerPoint put a "파일 액세스 부여" dialog on the presenter's screen at
  every run: "powerpoint 접근 허용 내가 계속 해야 하잖아. 내가 일일이 그런거 신경 안 쓰게 작업해." → the skill
  draws its own previews; no step may start an application, install something or raise a system prompt.
- **Thin output.** The first deck a fresh assistant built from an abstract had the right frame but small, plain
  figures in white space: "퀄리티가 학회 피피티에 비교해서 떨어지는 것 같은데". The frame is the easy part; the
  reference talk's quality is in its figures (full canvas, panels, dozens of real labels) and its full pages. → the
  real figure sources are in `examples/kspe2026/tikz/`, the bar is written down in SKILL.md, and the builder
  reports how full each slide is.
- **Fonts.** The template first forced 맑은 고딕, while the presenter's PowerPoint shows the reference file's
  Hangul in Nanum Gothic (the file declares Arial and lets the machine substitute). The same declaration and
  letter spacing as the reference file are now used, so new decks look like it on the same machine.

## Honesty rules that shaped the wording

The project behind the reference talk had written rules; they are good practice for any lab talk.

- No "최초" or "처음으로" without proof; no sentence that credits a result to a cause the tests did not isolate.
- Results carry their denominator and their conditions ("768회 중", "개발 단계 시험", "시뮬레이션").
- Numbers from different machines, seed counts or set-ups are not combined in one table or sentence.
- A test that departed from the registered plan says so on the slide and explains it in the appendix.
- Literature facts are labelled as reported in the literature, with "본 연구에서 확인하지 않음" where true.
- Post-hoc or exploratory work is labelled as such.
- A control test that weakens the headline stays in the talk and in the conclusion
  ("…해야 하는 이유는 아직 확인되지 않음").
