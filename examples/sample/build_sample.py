#!/usr/bin/env python3
"""A complete small talk built with the kit, on a made-up topic. Copy this file to start a new deck.

    python3 examples/sample/build_sample.py [OUT.pptx]        # figures are written to fig/ next to OUT.pptx

Every number in this sample is invented for the layout (it says so on the slides); nothing here is a result.
It shows each slide pattern of the house style once: cover, contents, background with a multi-panel figure,
objective with the arrow and statement, section dividers, a method slide carried by one block diagram,
an evaluation slide (bullets + small table beside a figure), a result chart with its reading, a comparison
table with a highlighted row, the one-page conclusion, the closing slide, references and an appendix slide.
"""
import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(SKILL, "scripts"))
from labdeck import *                                   # noqa: E402
from labplot import compare_lines                       # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "sample_deck.pptx")
FIG = os.path.join(os.path.dirname(os.path.abspath(OUT)), "fig")      # next to the output, so a trial run leaves the skill folder alone
os.makedirs(FIG, exist_ok=True)

# ---- figures: two TikZ figures from the kit's starting points and one result chart
for name in ("block-diagram", "panels"):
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

d = Deck()

d.cover(title="학습 기반 상태 추정기를 이용한\n소형 발사체 자세 제어 (예시)",
        title_en="Attitude Control of a Small Launch Vehicle with a Learned State Estimator (Sample)",
        authors="홍길동 · 김교수†", affiliation="○○대학교 ○○공학과",
        date="2027. 5. 20.", venue="○○ 컨벤션센터", event="○○학회 2027년도 춘계학술대회",
        notes="안녕하십니까. ○○대학교 홍길동입니다. 이번 발표에서는 학습 기반 상태 추정기를 이용한 소형 발사체 자세 제어를 주제로 설명드리겠습니다.")

d.toc(["연구 배경", "연구 목적", "연구 방법", "결과", "결론"],
      notes="발표 순서는 연구 배경과 목적, 연구 방법, 결과, 결론 순입니다.")

s = d.content("연구 배경", "시험체와 시험 절차")
s.add(Figure(os.path.join(FIG, "panels.png"), width=1420, caption="그림은 레이아웃 예시 (수치는 가상)",
             alt="세 부분으로 된 그림. (a) 길이 1.2 m, 지름 0.3 m 시험체의 치수와 연소실, 노즐. (b) 점화, 정상 연소, 종료의 시험 절차. (c) 시정수 0.3 s와 1.0 s의 계단 응답."))
s.add(Row(Bullets(["**상태 추정**: 센서 측정값에서 기체 상태를 계산 [1]",
                   ("기존 방법의 한계", ["모델 오차가 크면 추정 오차가 누적", "센서 잡음 수준마다 이득을 다시 조정"])], size="m"),
          Table([["방법", "연도", "상태 수"], ["확장 칼만 필터 [1]", "1995", "12"], ["무향 칼만 필터 [2]", "2004", "12"], ["학습 기반 추정기 [3]", "2021", "12"]],
                col_widths=[420, 150, 170], size=24, highlight=[3]), valign="top"))
s.refs("[1] Hong et al., J. Guid. Control Dyn., 18(2), 1995 · [2] Kim and Lee, Automatica, 40(1), 2004 · [3] Park et al., AIAA J., 59(3), 2021 · 수치는 예시")
s.notes("""먼저 연구 배경입니다. 그림 (a)는 본 연구에서 다룬 시험체이고, 그림 (b)는 시험 절차입니다.

상태 추정은 센서 측정값에서 기체의 상태를 계산하는 과정인데요, 기존 방법 같은 경우에는 모델 오차가 크면 추정 오차가 누적되는 한계가 있습니다.""")

s = d.content("연구 목적", "연구 동기와 목적")
s.add(Bullets(["소형 발사체는 **센서 사양이 낮아** 잡음이 큰 조건에서 비행",
               "기존 추정기는 잡음 수준이 바뀌면 **이득을 다시 조정**해야 함",
               "학습 기반 추정기는 **학습에 없던 잡음**에서 검증된 예가 적음 [3]"], loose=True))
s.add(Statement("**본 연구**: 학습 기반 상태 추정기를 자세 제어 루프에 넣고,\n6자유도 시뮬레이션으로 **제어 성능**과 **센서 잡음 강건성**을 평가"))
s.refs("[3] Park et al., AIAA J., 59(3), 2021")
s.notes("""이에 본 연구에서는 학습 기반 상태 추정기를 자세 제어 루프에 넣고, 제어 성능과 센서 잡음에 대한 강건성을 평가해 보고자 하였습니다.""")

d.divider("연구 방법")

s = d.content("연구 방법", "제어 루프의 구성")
s.add(Figure(os.path.join(FIG, "block-diagram.png"), caption="제안 방법의 제어 루프 (블록선도)",
             alt="제어 루프의 블록선도. 센서의 측정값 y가 고정된 전처리 모델을 거쳐 특징 z가 되고, 학습한 상태 추정기와 제어기를 지나 명령 u가 구동기와 6자유도 시뮬레이터로 간다. 점선의 기준 제어기는 학습 때만 쓴다."))
s.refs("[3] Park et al., AIAA J., 59(3), 2021")
s.notes("""다음은 제어 루프의 구성입니다. 그림과 같이 센서 신호가 전처리 모델에 들어가면, 상태 추정기가 기체의 상태를 추정합니다. 그러면 제어기가 이 추정값으로 명령을 출력하게 됩니다.

여기에서 학습하는 부분은 파란색으로 표시한 상태 추정기와 제어기뿐입니다.""")

s = d.content("연구 방법", "평가 방법")
s.add(Row(Col(Bullets(["초기 조건 **500개**: 고도 1–3 km, 받음각 0–8°",
                       "실패와 시간 초과도 **분모에 포함**",
                       "학습 난수를 바꿔 **5회** 반복",
                       "**센서 잡음 시험**: 학습에 없던 백색 잡음을 평가 때만 추가"]),
              Table([["센서 잡음 (σ)", "약", "중", "강"], ["자이로 (°/s)", "0.5", "1.0", "2.0"], ["가속도계 (g)", "0.05", "0.1", "0.2"]],
                    col_widths=[352, 155, 155, 155], talign="left"), gap=30),
          Figure(os.path.join(FIG, "noise.png"), width=760, caption="자리 표시용 그림 (실제 발표에서는 초기 조건 분포 등)"), widths=[0.5, 0.5]))
s.notes("다음은 평가 방법입니다. 초기 조건 500개로 시뮬레이션을 수행하였고, 성공률을 계산할 때에는 실패와 시간 초과도 분모에 포함하였습니다.")

d.divider("결과")

s = d.content("결과", "센서 잡음 시험")
s.add(Row(Figure(os.path.join(FIG, "noise.png"), caption="학습 난수 5회의 중앙값\n시뮬레이션 · 개발 단계 시험 · 수치는 예시"),
          Bullets(["기존 방법: 잡음이 커지면 **96 → 18 %**",
                   "제안 방법: 강한 잡음에서도 **61 %**",
                   "성공률 차이 **+12, +32, +43 %p** (약, 중, 강)",
                   "학습 난수 5회 모두 같은 방향"])))
s.notes("""다음은 센서 잡음 시험의 결과입니다. 가로축은 잡음 수준, 세로축은 성공률입니다.

회색의 기존 방법 같은 경우에는 잡음이 커질수록 성공률이 크게 줄어들었습니다. 반면 주황색의 제안 방법은 가장 강한 잡음에서도 61퍼센트를 유지하였습니다.""")

s = d.content("결과", "입력 필터 대조 시험")
s.add(Row(Figure(os.path.join(FIG, "filter.png"), caption="센서 잡음 수준에 따른 성공률\n시뮬레이션 · 개발 단계 시험 · 수치는 예시"),
          Col(Bullets(["기존 방법의 센서 신호에 **1차 저역통과 필터**만 추가",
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

s = d.appendix("A1. 시험체 제원과 판정 기준")
s.add(Table([["항목", "값", "비고"], ["길이", "1.2 m", "노즐 포함"], ["지름", "0.3 m", ""], ["건조 질량", "24 kg", ""], ["제어 주기", "20 ms", "50 Hz"]],
            col_widths=[360, 300, 500], size=27, align="lcl", talign="left"))
s.add(Bullets(["성공 판정: 종료 시 자세 오차 **2° 이내**, 각속도 **5 °/s 이내**", "수치는 모두 예시"], size="s"))
s.notes("기체 제원에 관한 질문에 대한 답변입니다. 길이는 1.2미터, 지름은 0.3미터입니다.")

d.save(OUT, overwrite=True)
