#!/usr/bin/env python3
"""A complete small talk built with the kit, on a made-up topic. Copy this file to start a new deck.

    python3 examples/sample/build_sample.py [OUT.pptx]        # figures are written to fig/ next to OUT.pptx

Every number in this sample is invented for the layout (it says so on the slides); nothing here is a result.
It shows each slide pattern of the house style once, at the density of the reference talk (examples/kspe2026):
cover, contents, a background slide (three-panel figure, items, small table), the objective (items beside a scenario
picture, arrow, statement), a set-up slide (three-panel figure and a conditions table), the method as one block
diagram, the evaluation method (items and a table beside a plot of the test conditions), a result chart with its
reading, a control test (chart, items, ranking table), the one-page conclusion, closing, references, an appendix slide.
"""
import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(SKILL, "scripts"))
from labdeck import *                                   # noqa: E402
import labplot                                          # noqa: E402
from labplot import compare_lines, C, PX                # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "sample_deck.pptx")
FIG = os.path.join(os.path.dirname(os.path.abspath(OUT)), "fig")      # next to the output, so a trial run leaves the skill folder alone
os.makedirs(FIG, exist_ok=True)

# ---- figures: four TikZ figures from the kit's starting points, and three plots
for name in ("background", "scenario", "panels", "block-diagram"):
    subprocess.run([sys.executable, os.path.join(SKILL, "scripts", "build_tikz.py"),
                    os.path.join(SKILL, "assets", "tikz", name + ".tex"), os.path.join(FIG, name + ".png")], check=True)

compare_lines(os.path.join(FIG, "noise.png"), ["공칭", "약", "중", "강"],
              [("기존 방법", "base", [96, 81, 52, 18]), ("제안 방법", "ours", [97, 93, 84, 61])],
              ylabel="성공률 (%)", ylim=(-3, 105), yticks=[0, 25, 50, 75, 100],
              labels={"제안 방법": (1.55, 97), "기존 방법": (0.3, 62)})
compare_lines(os.path.join(FIG, "filter.png"), ["공칭", "약", "중", "강"],
              [("기존 방법", "base", [96, 81, 52, 18]), ("입력 필터 0.1 s", "ctrl2", [96, 88, 66, 40]),
               ("제안 방법", "ours", [97, 93, 84, 61]), ("입력 필터 0.3 s", "ctrl", [96, 94, 88, 70])],
              ylabel="성공률 (%)", ylim=(-3, 105), yticks=[0, 25, 50, 75, 100], size=(860, 580))     # names at the line ends, numbers in the table


def conditions_plot(path):
    """The test conditions as a picture (here drawn from a seeded generator, as a stand-in for real conditions)."""
    import numpy as np
    rng = np.random.default_rng(7)
    aoa = rng.uniform(0, 8, 500); wind = rng.uniform(0, 12, 500); q = rng.uniform(20, 60, 500)
    labplot.setup()
    f = labplot.fig(820, 560)
    ax = f.add_axes([0.13, 0.19, 0.70, 0.74])
    sc = ax.scatter(wind, aoa, c=q, s=34 * PX, cmap="Blues", vmin=10, vmax=60, edgecolors="none")
    ax.set_xlabel("돌풍 세기 (m/s)"); ax.set_ylabel("초기 받음각 (°)")
    ax.set_xlim(-0.5, 12.5); ax.set_ylim(-0.4, 8.4)
    cax = f.add_axes([0.86, 0.19, 0.025, 0.74]); cb = f.colorbar(sc, cax=cax); cb.outline.set_visible(False)
    cb.set_label("최대 동압 (kPa)"); cb.ax.tick_params(length=0)
    labplot.save(f, path)


conditions_plot(os.path.join(FIG, "conditions.png"))

d = Deck()

d.cover(title="학습 기반 상태 추정기를 이용한\n소형 발사체 자세 제어 (예시)",
        title_en="Attitude Control of a Small Launch Vehicle with a Learned State Estimator (Sample)",
        authors="홍길동 · 김교수†", affiliation="○○대학교 ○○공학과",
        date="2027. 5. 20.", venue="○○ 컨벤션센터", event="○○학회 2027년도 춘계학술대회",
        notes="안녕하십니까. ○○대학교 홍길동입니다. 이번 발표에서는 학습 기반 상태 추정기를 이용한 소형 발사체 자세 제어를 주제로 설명드리겠습니다.")

d.toc(["연구 배경", "연구 목적", "연구 방법", "결과", "결론"],
      notes="발표 순서는 연구 배경과 목적, 연구 방법, 결과, 결론 순입니다.")

# ---- background: a three-panel figure across the top, items beside a small table under it
s = d.content("연구 배경", "자세 제어에서의 상태 추정과 기존 방법의 한계")
s.add(Figure(os.path.join(FIG, "background.png"),
             alt="세 부분으로 된 그림. (a) 센서, 상태 추정, 제어기, 기체로 이어지는 자세 제어 루프. (b) 예측과 갱신으로 이루어진 확장 칼만 필터, 운동 모델과 공분산을 사람이 정함. (c) 모델 오차가 크면 추정 오차가 시간에 따라 커지는 개념도."))
s.add(Row(Bullets(["**상태 추정**: 잡음이 섞인 측정값에서 자세와 각속도를 계산 [1]",
                   ("기존 방법의 한계", ["운동 모델의 오차가 추정 오차로 누적", "센서 잡음 수준이 바뀌면 이득을 다시 조정"]),
                   "**학습 기반 추정기**: 비행 자료에서 추정 규칙을 학습 [3]"], size="m"),
          Table([["상태 추정 방법", "연도", "조정할 값"], ["확장 칼만 필터 [1]", "1995", "Q, R"], ["무향 칼만 필터 [2]", "2004", "Q, R, 시그마 점"],
                 ["학습 기반 추정기 [3]", "2021", "학습 자료"]], col_widths=[400, 130, 280], size=24, highlight=[3], align="lcl"), valign="top"))
s.refs("[1] Hong et al., J. Guid. Control Dyn., 18(2), 1995 · [2] Kim and Lee, Automatica, 40(1), 2004 · [3] Park et al., AIAA J., 59(3), 2021 · 그림은 개념도 · 수치는 예시")
s.notes("""먼저 연구 배경입니다. 그림 (a)와 같이 자세 제어 루프에서 제어기는 센서의 측정값을 직접 쓰지 않고 상태 추정을 거친 값을 사용합니다.

기존에는 그림 (b)의 확장 칼만 필터를 주로 사용해 왔는데요, 이 방법 같은 경우에는 운동 모델과 공분산을 사람이 정해야 합니다. 그래서 그림 (c)와 같이 모델 오차가 크면 추정 오차가 누적되는 한계가 있습니다.""")

# ---- objective: items beside the scenario picture, arrow, statement
s = d.content("연구 목적", "연구 동기와 목적")
s.add(Row(Bullets(["소형 발사체는 **센서 사양이 낮아** 잡음이 큰 조건에서 비행",
                   "기존 추정기는 잡음 수준이 바뀌면 **이득을 다시 조정**해야 함",
                   "학습 기반 추정기는 **학습에 없던 잡음**에서 검증된 예가 적음 [3]"], loose=True),
          Figure(os.path.join(FIG, "scenario.png"), alt="기울어진 발사체의 개념도. 목표 방향과 기체 축 사이의 자세 오차, 바람과 돌풍, 짐벌각이 있는 추력, 잡음이 큰 IMU 측정.")))
s.add(Statement("**본 연구**: 학습 기반 상태 추정기를 자세 제어 루프에 넣고,\n6자유도 시뮬레이션으로 **제어 성능**과 **센서 잡음 강건성**을 평가"))
s.refs("[3] Park et al., AIAA J., 59(3), 2021 · 그림은 개념도")
s.notes("""이에 본 연구에서는 학습 기반 상태 추정기를 자세 제어 루프에 넣고, 제어 성능과 센서 잡음에 대한 강건성을 평가해 보고자 하였습니다.""")

d.divider("연구 방법")

# ---- set-up on one page: three-panel figure and a compact conditions table
s = d.content("연구 방법", "6자유도 비행 시뮬레이션의 구성")
s.add(Figure(os.path.join(FIG, "panels.png"),
             alt="세 부분으로 된 그림. (a) 길이 9.0 m, 지름 0.6 m 기체와 IMU, 엔진의 제원. (b) 구동기 모델, 힘과 모멘트, 6자유도 강체 운동으로 이어지는 시뮬레이션 블록선도. (c) 이륙, 최대 동압, 연소 종료로 이어지는 비행 시나리오."))
s.add(Table([["시작 조건 (500개)", "초기 받음각 0–8° · 돌풍 0–12 m/s · 추력 오차 ±2 % · 추력 편심 0–2 mm"],
             ["성공 판정", "연소 종료까지 자세 오차 2° 이내 · 각속도 5 °/s 이내 · 짐벌 포화 1 s 미만"]],
            col_widths=[300, 1388], size=24, header=False, align="ll"))
s.notes("""다음은 시뮬레이션의 구성입니다. 그림 (a)는 본 연구에서 가정한 가상 기체이고, 그림 (b)와 같이 구동기 모델과 공력, 6자유도 운동으로 시뮬레이션을 구성하였습니다.

평가 구간은 그림 (c)의 추력 비행 구간이고, 시작 조건과 성공 판정 기준은 아래 표와 같습니다.""")

# ---- the method as one full-width block diagram
s = d.content("연구 방법", "제안 방법 (학습 기반 상태 추정기를 둔 제어 루프)")
s.add(Figure(os.path.join(FIG, "block-diagram.png"), caption="제안 방법의 제어 루프 (블록선도)",
             alt="제어 루프의 블록선도. 센서의 측정값 y가 고정된 전처리 모델을 거쳐 특징 z가 되고, 학습한 상태 추정기와 제어기를 지나 명령 u가 구동기와 6자유도 시뮬레이터로 간다. 점선의 기준 제어기는 학습 때만 쓴다."))
s.refs("[3] Park et al., AIAA J., 59(3), 2021")
s.notes("""다음은 제안 방법의 제어 루프입니다. 그림과 같이 센서 신호가 전처리 모델에 들어가면, 상태 추정기가 기체의 상태를 추정합니다. 그러면 제어기가 이 추정값으로 명령을 출력하게 됩니다.

여기에서 학습하는 부분은 파란색으로 표시한 상태 추정기와 제어기뿐입니다.""")

# ---- evaluation: items and a small table on the left, the test conditions as a plot on the right
s = d.content("연구 방법", "평가 방법")
s.add(Row(Col(Bullets(["시작 조건 **500개**: 받음각 0–8°, 돌풍 0–12 m/s",
                       "실패와 시간 초과도 **분모에 포함**",
                       "학습 난수를 바꿔 **5회** 반복, 같은 조건끼리 짝 비교",
                       "**센서 잡음 시험**: 학습에 없던 백색 잡음을 평가 때만 추가",
                       "**개발 단계 시험** (최종 검증 시험 아님)"]),
              Table([["센서 잡음 (σ)", "약", "중", "강"], ["자이로 (°/s)", "0.5", "1.0", "2.0"], ["가속도계 (g)", "0.05", "0.1", "0.2"], ["동압 (kPa)", "0.2", "0.5", "1.0"]],
                    col_widths=[352, 155, 155, 155], talign="left"), gap=30),
          Figure(os.path.join(FIG, "conditions.png"), caption="점 하나 = 비행 1회의 시작 조건 (색은 최대 동압)\n수치는 예시"), widths=[0.5, 0.5]))
s.notes("다음은 평가 방법입니다. 시작 조건 500개로 시뮬레이션을 수행하였고, 성공률을 계산할 때에는 실패와 시간 초과도 분모에 포함하였습니다.")

d.divider("결과")

# ---- a result chart with its reading
s = d.content("결과", "센서 잡음 시험")
s.add(Row(Figure(os.path.join(FIG, "noise.png"), caption="학습 난수 5회의 중앙값 (난수별 값은 부록)\n시뮬레이션 · 개발 단계 시험 · 수치는 예시"),
          Bullets(["기존 방법: 잡음이 커지면 **96 → 18 %**",
                   "제안 방법: 강한 잡음에서도 **61 %**",
                   "성공률 차이 **+12, +32, +43 %p** (약, 중, 강)",
                   "학습 난수 5회 모두 같은 방향"])))
s.notes("""다음은 센서 잡음 시험의 결과입니다. 가로축은 잡음 수준, 세로축은 성공률입니다.

회색의 기존 방법 같은 경우에는 잡음이 커질수록 성공률이 크게 줄어들었습니다. 반면 주황색의 제안 방법은 가장 강한 잡음에서도 61퍼센트를 유지하였습니다.""")

# ---- a control test: chart, items and a ranking table
s = d.content("결과", "입력 필터 대조 시험")
s.add(Row(Figure(os.path.join(FIG, "filter.png"), caption="센서 잡음 수준에 따른 성공률\n시뮬레이션 · 개발 단계 시험 · 수치는 예시"),
          Col(Bullets(["기존 방법의 입력에 **1차 저역통과 필터**만 추가",
                       "필터 0.3 s는 제안 방법보다 **+9 %p**",
                       "제안 방법만의 이점은 아직 확인되지 않음"]),
              Table([["구성 (강한 잡음)", "성공률"], ["입력 필터 0.3 s", "70 %"], ["제안 방법", "61 %"], ["입력 필터 0.1 s", "40 %"], ["기존 방법", "18 %"]],
                    col_widths=[420, 220], size=27, highlight=[2], note="500회 중 (학습 난수 2회 합) · 수치는 예시", talign="left"), gap=30)))
s.notes("그렇다면 앞에서 본 차이가 꼭 제안 방법이어야만 얻을 수 있는 것인지 확인해 보고자 하였습니다.")

d.divider("결론")

d.conclusion([
    ("연구 동기", [("잡음 강건성의 필요", "센서 사양이 낮은 소형 발사체일수록 추정기의 강건성이 중요"),
                 ("학습 기반 추정기", "학습에 없던 잡음에서 검증된 예가 적음")]),
    ("연구 결과", [("공칭 조건", "500회 중 485회 성공, 기존 방법과 구별되지 않음"),
                 ("센서 잡음 시험", "학습에 없던 잡음에서 기존 방법보다 +12–43 %p"),
                 ("입력 필터 대조 시험", "입력 필터(0.3 s)만으로도 더 높은 성공률"),
                 ("종합", "제안 방법은 동작하였으나, 고유한 이점은 아직 확인되지 않음")]),
    ("향후 계획", [("대조 시험 보강", "반복 횟수를 늘리고 유색 잡음으로 확장"),
                 ("환경 확장", "실제 센서 기록을 이용한 검증")]),
], notes="""본 연구에서는 학습 기반 상태 추정기를 자세 제어 루프에 넣어서 제어 성능과 센서 잡음에 대한 강건성을 평가해 보았습니다.

향후에는 대조 시험을 보강하고, 실제 센서 기록으로 확장해 나갈 계획입니다. 이상으로 발표를 마치겠습니다. 감사합니다.""")

d.closing(ack="이 성과는 ○○의 지원을 받아 수행된 연구임 (No. 0000-00000000)")

d.references(["[1] Hong, G. et al., “An Example Reference for the Sample Deck,” Journal of Guidance, Control, and Dynamics, Vol. 18, No. 2, pp. 100–110, 1995.",
              "[2] Kim, C. and Lee, Y., “Another Example Reference,” Automatica, Vol. 40, No. 1, pp. 1–12, 2004.",
              "[3] Park, J. et al., “A Third Example Reference,” AIAA Journal, Vol. 59, No. 3, pp. 200–215, 2021."])

s = d.appendix("A1. 학습 난수 5회의 전체 결과")
s.add(Table([["구성", "잡음", "난수 1", "난수 2", "난수 3", "난수 4", "난수 5", "중앙값"],
             ["기존 방법", "강", "15", "18", "21", "17", "19", "18"], ["제안 방법", "강", "58", "61", "64", "60", "63", "61"],
             ["기존 방법", "중", "49", "52", "55", "51", "53", "52"], ["제안 방법", "중", "82", "84", "86", "83", "85", "84"]],
            size=24, compact=True, note="성공률 (%), 500회 중 · 수치는 모두 예시", align="lcrrrrrr"))
s.add(Bullets(["다섯 번 모두 제안 방법의 성공률이 더 높음", "난수에 따른 폭은 6 %p 이내"], size="s"))
s.notes("난수별 결과에 관한 질문에 대한 답변입니다. 다섯 번의 학습 모두에서 제안 방법의 성공률이 더 높았습니다.")

d.save(OUT, overwrite=True)
