# lab-conference-slides

연구실 발표자료(PowerPoint)를 KSPE 2026 추계학술대회 발표 때 정리한 스타일로 만들어 주는 Claude 스킬입니다.
주제가 무엇이든 같은 틀, 같은 글머리표, 같은 그림 문법으로 만들 수 있도록 템플릿과 빌드 도구, 작성 규칙을 묶었습니다.

![예시 슬라이드](examples/kspe2026/sheet-main-1.png)

## 무엇이 들어 있나

| 경로 | 내용 |
|---|---|
| `SKILL.md` | Claude가 읽는 본문: 작업 순서와 핵심 규칙 |
| `references/` | 스타일 수치, 구성법, 그림 규칙, 대본 규칙, 빌더 사용법, 반려됐던 시도 기록, KSPE 발표 해설 |
| `assets/template.pptx` | 연구실 템플릿 (표지 / 본문 / 간지 레이아웃, 쪽 번호 자동) |
| `assets/frame/` | 상단 띠, 로고 이미지 |
| `assets/tikz/` | 그림용 TikZ 머리말과 예시 (블록선도, 여러 칸 그림) |
| `scripts/labdeck.py` | 발표자료를 만드는 Python 라이브러리 |
| `scripts/labplot.py` | 결과 그래프용 matplotlib 설정 |
| `scripts/build_tikz.py` | TikZ 그림을 슬라이드용 PNG로 조판 |
| `scripts/render.py`, `preview.py` | 만든 파일을 이미지로 그려 눈으로 확인 (PowerPoint 불필요) |
| `scripts/notes.py` | 대본 시간 계산, 노트 내보내기와 새 사본에 적용 |
| `examples/sample/` | 가상의 주제로 만든 15장짜리 예시와 그 빌드 스크립트 |
| `examples/kspe2026/` | 기준이 되는 KSPE 2026 발표의 슬라이드 이미지와 그림 원본(TikZ) |

## 설치

Claude Code의 사용자 스킬 폴더에 그대로 내려받으면 됩니다.

```bash
git clone git@github.com:choidol0208/lab-conference-slides-skill.git ~/.claude/skills/lab-conference-slides
```

필요한 것: Python 3와 `python-pptx`, `Pillow`, `matplotlib`.

```bash
pip install python-pptx pillow matplotlib
```

그림 조판에는 MacTeX 또는 TeX Live(XeLaTeX)와 poppler(`pdftoppm`)가 필요합니다. PowerPoint는 없어도 됩니다.

## 쓰는 법

Claude에게 평소처럼 말하면 스킬이 알아서 불려 옵니다.

- "이번 춘계학회 발표자료 만들어줘. 초록은 이 PDF야. 12분 발표야."
- "랩 세미나용 피피티 만들어줘. 지난번 학회 발표 스타일로."
- "이 피피티 11쪽부터 대본 써줘. 내가 앞쪽에 쓴 말투대로."
- "5쪽 그림을 논문 그림처럼 다시 그려줘."

직접 돌려 보려면 예시부터 빌드해 보세요.

```bash
python3 examples/sample/build_sample.py my_sample.pptx
```

```bash
python3 scripts/render.py my_sample.pptx out/
```

## 스타일 요약

- 상단 띠에 장 이름(연구 배경, 연구 방법, 결과 …), 그 아래 "• 슬라이드 제목" 한 줄. 제목은 명사구이고 "주제: 설명" 꼴은 쓰지 않습니다.
- 슬라이드 한 장은 그림 하나 또는 작은 표 하나가 끌고 갑니다. 글은 ❖ 항목 2–5개, 핵심어만 굵게.
- 그림은 논문 그림처럼: 가는 선, 단순한 사각형, a·b·c 칸 표시, 화살표 위에 신호 기호와 차원, 한국어 라벨.
- 표는 PowerPoint 표로 작게. 큰 표와 통계는 부록으로.
- 맨 아래 회색 줄에는 그 슬라이드에서 인용한 참고문헌만.
- 결론은 한 장: 연구 동기 / 연구 결과 / 향후 계획.
- 슬라이드 노트에는 대본만. 발표자 말투로, 1초에 5음절 기준으로 시간을 잽니다.
- 수치에는 분모와 조건을 붙이고, 확인하지 못한 것은 확인하지 못했다고 씁니다.

## 틀 바꾸기

로고나 상단 띠를 바꾸려면 `assets/frame/`의 이미지를 같은 비율의 새 이미지로 바꾼 뒤 템플릿을 다시 만듭니다.

```bash
python3 scripts/make_template.py
```

## 알아 둘 점

- `assets/frame/`의 로고는 각 기관(한국항공대학교, 한국연구재단)의 것이고, `examples/kspe2026/`은 실제 발표 슬라이드입니다. 저장소를 공개로 바꾸기 전에 이 두 폴더를 그대로 둘지 먼저 확인하세요.
- `examples/sample/`의 수치는 모두 배치 확인용으로 지어낸 값입니다.
- 스킬은 이미 있는 파일을 덮어쓰지 않습니다. PowerPoint에서 손으로 고치던 파일이 지워지는 일을 막기 위해서입니다.
- `scripts/render.py`는 PowerPoint를 띄우지 않고 슬라이드 이미지를 직접 그립니다. 파일 접근 허용 창 같은 것이 뜨지 않습니다. PowerPoint로 직접 뽑고 싶을 때만 `--powerpoint`를 붙이세요.
- 그림의 글꼴은 학회 발표 때와 같은 Noto Sans CJK KR입니다. `assets/tikz/fonts/`에 `NotoSansCJK-Regular.ttc`, `NotoSansCJK-Bold.ttc`를 넣어 두거나 글꼴을 설치해 두면 그대로 쓰고, 없으면 Arial과 시스템 한글 고딕으로 대신합니다(용량이 커서 저장소에는 넣지 않았습니다).
