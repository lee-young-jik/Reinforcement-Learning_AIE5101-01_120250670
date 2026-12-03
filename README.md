# 고속도로 합류, 무엇을 보상해야 더 잘 끼어들까?

**합류 타이밍 · 주변 차량과의 속도 일치 · 합류 후 가속 여유를 비교하는 강화학습 실험**

| 제출 정보 | 내용 |
|---|---|
| 수업 | 강화학습개론 · AIE5101-01 |
| 팀 | 최강리자몽조 |
| 소속 · 학번 · 이름 | 인공지능학과 · 120250670 · 이영직 |
| GitHub | https://github.com/lee-young-jik/merge-reward-study |
| 실험 상태 | 2026-12-03 문서 스냅샷 · A/B 최종 평가 완료 · C/D 결과 미포함 |

> **연구 질문** — 같은 시뮬레이터와 학습 알고리즘에서, 어떤 합류 행동을 추가로 보상하면 주행 기록이 어떻게 달라지는가?
>
> **현재 관측** — B는 저밀도 교통에서 10초 내 합류하지 못한 사례를 A의 **27/400에서 16/400**으로 줄였다. 그러나 고밀도에서 두 정책 모두 도착한 장면의 도착 시간은 B가 평균 **0.263초 길었다**. 빠른 합류 기회를 보상하는 것이 곧 빠른 도착을 의미하지는 않는다.

[태스크](#1-어떤-작업을-하는가) · [학습 구조](#2-에이전트는-무엇을-보고-어떻게-학습하는가) · [보상 수식](#3-abcd는-무엇이-다른가) · [결과](#5-현재-결과) · [실행 방법](#6-실행-방법) · [모델](#7-학습된-모델과-기록) · [출처 및 제출](#8-출처와-제출-준비)

## 1. 어떤 작업을 하는가?

진입로를 주행하는 자차가 본선 차량 사이에 합류하고 목표 지점까지 도달하는 **고속도로 진입로 합류(on-ramp merging)** 태스크다. 에이전트는 주변 교통을 보며 가감속과 차로 변경을 결정한다. 합류 성공 여부뿐 아니라 합류까지 걸린 시간, 전체 도착 시간, 뒤차의 감속, 합류 후 자차의 속도 변화를 측정한다.

![실제 코드의 출발 위치, 합류 구간, 목표 위치를 설명한 도식](docs/figures/task.png)

*그림 1. 공개 코드의 도로 좌표를 바탕으로 만든 설명용 도식. 축척은 실제와 다르다. 본선 한 차로와 진입로를 사용하며, x=630–700 m가 평행 합류 구간이다.*

### 실제 고밀도 평가에서 나타난 어려운 장면

두 영상은 **A/B 최종 50만 스텝 모델**을 같은 초기 교통과 같은 안전 필터로 실행한 것이다. 위가 A, 아래가 B이며, 각각 첫 20초를 보여준다. 에피소드가 먼저 끝나면 종료 화면과 시간을 고정한다. 영상의 자차 추적 카메라 때문에 두 패널의 화면 위치가 동일한 도로 좌표를 뜻하지는 않는다.

![고밀도 시드 16에서 A의 합류 지연과 B의 도착을 비교](docs/figures/hard_case_16.gif)

*그림 2a. 고밀도 평가 시드 16. A는 영상의 20초 동안 합류하지 못하고, B는 출발 후 10초에 합류해 13초에 목표에 도착한다. 전체 평가 기록에서 A는 500초 제한까지 목표에 도달하지 못했다. 이 장면은 고밀도 A의 기록된 합류 지연이 가장 큰 사례로 선정했다.*

![고밀도 시드 100에서 A의 도착과 B의 충돌을 비교](docs/figures/hard_case_100.gif)

*그림 2b. 고밀도 평가 시드 100. A는 9.5초에 도착하지만 B는 8.5초에 충돌로 종료된다. 고밀도에서 A가 도착하고 B가 충돌한 사례 중 평가 시드가 가장 작은 장면이다. 추가 보상이 모든 장면을 개선하지는 않는다는 반례를 함께 보여준다.*

| 선택한 장면 | A | B |
|---|---|---|
| 고밀도 · 시드 16 | 첫 20초 미합류, 전체 평가에서 500초 시간 초과 | 합류 10초, 도착 13초 |
| 고밀도 · 시드 100 | 도착 9.5초 | 충돌 8.5초 |

이 사례들은 **동작을 설명하기 위해 결과를 보고 선정한 예시**이며 평균 성능의 근거는 아래 전체 800개 장면 평가다. 교통량이나 차량 속도를 영상용으로 임의 변경하지 않았다. “시드 16” 등의 값은 평가 장면 시드이며 학습 시드 2와 다르다.

[원래 설치 점검용 GIF](docs/figures/simulator_preview.gif) · [재생성 코드](comparison/render_cases.py) · [영상 재실행 기록](docs/results/rendered_cases.json)


| 항목 | 실제 사용한 설정 |
|---|---|
| 시뮬레이터 | 원저자가 수정한 `highway-env` |
| 학습 환경 | `merge_game_env-v0` |
| 평가 환경 | `merge_eval_high_density-v0`, `merge_eval_low_density-v0` |
| 출발 · 합류 구간 · 목표 | 자차 x=540 m · x=630–700 m · 목표 x>730 m |
| 물리 / 의사결정 주기 | 0.1초 / 0.5초 |
| 주변 차량 | 공개 환경의 IDM 기반 교통 및 협조 동작 |
| 평가 장면 | 밀도별 400개, 평가 시드 5–404를 모든 정책에 공통 사용 |

논문의 개념 그림에 표현된 다양한 트럭·차종을 별도로 구현한 실험은 아니다. 여기서는 **공개 코드의 도로 및 차량 동역학**을 사용한다.

## 2. 에이전트는 무엇을 보고 어떻게 학습하는가?

![관측, 행동, 시뮬레이션, 보상과 리플레이 학습의 흐름](docs/figures/training_loop.png)

*그림 3. A/B/C/D의 공통 학습 과정. 행동할 때마다 데이터를 쌓고 리플레이 버퍼에서 배치를 뽑아 신경망을 갱신한다. 한 에피소드가 끝나야만 학습하는 구조는 아니다.*

### State — 주변 차량의 상대 위치와 속도

환경의 관측은 자차를 포함한 11×5 행렬이다. 원저자 학습 코드는 자차 행을 제외하고 주변 차량 10행을 펼쳐 **50차원**으로 입력한다.

$$
o_t=\operatorname{vec}\left[\left(p_i,\frac{\Delta x_i}{100},\frac{\Delta y_i}{100},\frac{\Delta v_{x,i}}{30},\frac{\Delta v_{y,i}}{30}\right)\right]_{i=1}^{10}.
$$

| 값 | 의미 |
|---|---|
| $p_i$ | 해당 차량의 관측 여부 |
| $\Delta x_i,\Delta y_i$ | 자차 기준 상대 위치(m) |
| $\Delta v_{x,i},\Delta v_{y,i}$ | 자차 기준 상대 속도(m/s) |

빈 행 및 종방향 관측 범위 밖의 행은 0으로 처리한다. **네 정책의 입력은 동일하다.** 보상 계산에는 시뮬레이터 내부 상태도 사용하지만 이를 새 정책 입력으로 추가하지 않는다.

### Action — 5개 이산 행동

`좌측 차로 이동 / 유지 / 우측 차로 이동 / 가속 / 감속` 중 하나를 선택한다. 공통 안전 필터가 행동을 검사한 뒤 저수준 제어기가 실행한다. 필터가 허용한 행동도 충돌하지 않는다고 보장되지는 않는다.

### Algorithm — 비용 제약을 둔 Discrete SAC

행위자 $\pi_\theta(a\mid o)$, 두 보상 비평가 $Q_1,Q_2$, 비용 비평가 $Q_c$를 학습한다. 엔트로피 계수 $\alpha$는 탐색을, 라그랑주 승수 $\beta$는 안전 비용의 비중을 조절한다.

$$
L_\pi=\mathbb E_o\sum_a\pi_\theta(a\mid o)\left[\alpha\log\pi_\theta(a\mid o)-\min_{j=1,2}Q_j(o,a)+\beta Q_c(o,a)\right],\qquad \beta=\operatorname{softplus}(\lambda).
$$

보상 비평가는 리플레이에서 읽은 다중 스텝 누적 보상 $R_k$와 다음 관측 $o'$로 학습한다. **실행한 공개 코드**의 식은 다음과 같다.

$$
y_r=R_k+\gamma(1-d)\sum_a\pi_\theta(a\mid o')\left[\min_j\bar Q_j(o',a)-\alpha\log\pi_\theta(a\mid o')\right],\qquad L_{Q_j}=\frac12\mathbb E\left[(Q_j(o,a)-y_r)^2\right].
$$

여기서 $d$는 종료 여부, $k\leq3$, 막대는 목표 네트워크를 뜻한다. **B/C/D가 직접 바꾸는 값은 누적 보상 $R_k$**이며, 네트워크 구조나 손실함수는 공통이다.

<details>
<summary>공개 구현의 세부 사항과 재현 범위</summary>

- 공개 코드는 다중 스텝 부트스트랩에 $\gamma^k$ 대신 $\gamma$를 한 번 곱한다. 이번 비교에서는 그대로 유지했다.
- 학습용 누적 비용을 `uint8`로 변환하므로 작은 소수 비용이 절삭된다. 평가에서는 환경의 실수 비용을 그대로 합산한다.
- 엔트로피 목표는 코드의 `target_entropy = -5`를 유지했다. 온도 손실은 $L_\alpha=-\mathbb E[\log\alpha(H_*-H(o))]$이다.
- 비용 한도는 `cost_limit=0.01`이며 승수 갱신에 쓰는 기준은 $\eta_*=0.01(1-\gamma^{1000})/[1000(1-\gamma)]$이다.
- 행위자 식의 추가 damping 계수는 실행 코드에서 0이다. 우선순위 리플레이는 기본값 `False`다.
- 저널의 TTC 보상 및 적응형 비용 제한과 공개 코드 사이에 차이가 있다. A는 **공개 구현 기준선**이며 저널의 모든 실험을 정확히 재현했다고 주장하지 않는다.

코드 근거 → [학습 알고리즘](src/agent/sac_discrete_nstep.py), [원본 환경](highway_env/envs/merge_game_env.py).

</details>

## 3. A/B/C/D는 무엇이 다른가?

![합류 기회, 속도 일치, 합류 후 가속 여유의 차이를 보여주는 설명 그림](docs/figures/reward_concepts.png)

*그림 4. 각 변형의 의도. B는 진입 명령 시점, C와 D는 원본 환경이 처음 합류 완료를 인정한 시점에 보너스를 준다. 그림 속 수치는 설명용 예시다.*

| 정책 | 보상 | 확인하려는 질문 |
|---|---|---|
| **A · 기준선** | 공개 코드 원본 보상 | 기준 주행의 시간·안전성은 어떤가? |
| **B · 합류 타이밍** | A + 허용된 기회에서 일찍 진입하는 보너스 | 긴 합류 지연이 줄고 실제 도착도 빨라지는가? |
| **C · 속도 일치** | A + 합류 순간 앞뒤 차량과 속도를 맞추는 보너스 | 뒤차 감속과 합류 속도 차이가 줄어드는가? |
| **D · 가속 여유** | A + 합류 직후 가속 가능한 정도의 보너스 | 합류 이후 속도와 남은 구간 통과 시간이 개선되는가? |

**각각 A에 한 항만 추가한 독립 비교**다. C가 B를, D가 B+C를 누적하는 구조가 아니다. 정책마다 무작위 초기화에서 처음부터 학습한다.

### A. 원본 보상

$m_t$는 첫 합류 완료, $g_t$는 첫 목표 통과 사건의 지시변수다. 종방향 100 m 이내 다른 차량의 평균 속도를 $\bar v_t$라 하면

$$
r_t^A=5m_t+10g_t+r_t^{\mathrm{flow}},
$$

$$
r_t^{\mathrm{flow}}=\begin{cases}
0 & \text{주변 차량 없음},\\
0.1 & |v_{x,e}-\bar v_t|<0.2\bar v_t,\\
-0.5 & \text{그 외}.
\end{cases}
$$

충돌 및 위험 비용은 별도의 $c_t$로 계산하고 비용 비평가와 승수에 반영한다. A는 이미 **주변 교통 평균과의 속도 일치**를 고려한다.

### B. 기회를 오래 기다리지 않고 진입하기

평행 합류 구간에서 안전 필터가 좌측 진입을 허용했는데 다른 행동을 한 시간을 $W_t$초로 누적한다. 처음으로 허용된 좌측 진입 명령을 실행할 때만 보너스를 지급한다.

$$
r_t^B=r_t^A+\mathbf1_{\mathrm{first\ allowed\ left}}\exp(-W_t/2).
$$

즉시 진입하면 +1, 허용된 상태에서 2초 기다리면 약 +0.37이다. 단순히 아무 때나 빨리 끼어드는 행동을 보상하는 설계는 아니다.

### C. 들어가는 틈의 앞뒤 차량과 속도 맞추기

합류 순간 가장 가까운 본선 앞차와 뒤차 중 존재하는 차량의 집합을 $N_t$로 둔다.

$$
\delta v_t=\frac{1}{|N_t|}\sum_{i\in N_t}|v_{x,i}-v_{x,e}|,\qquad r_t^C=r_t^A+m_t\exp\left(-\frac{\delta v_t}{5\,\mathrm{m/s}}\right).
$$

앞뒤 차량이 모두 없으면 보너스는 0이다. A가 넓은 주변 교통의 평균을 보는 데 비해 C는 **실제로 들어간 틈의 인접 차량 각각**을 본다. 속도 차이 감소가 뒤차 급감속 감소까지 이어지는지는 별도로 평가한다.

### D. 합류 후 가속할 여유가 있는 자리 선택하기

합류 완료 시 환경을 복사하고 복사본에서 가속 명령을 0.5초 간격으로 네 번 실행한다. 각 검사에서 모든 차량의 충돌이 없고, 앞차가 있으면 범퍼 간격이 $\max(5\,\mathrm m,v_e\cdot1\,\mathrm s)$ 이상인 경우 $S_t=1$로 둔다.

$$
r_t^D=r_t^A+m_tS_t\operatorname{clip}\left(\frac{v^{\mathrm{probe}}_{2s}-v^{\mathrm{probe}}_0}{5\,\mathrm{m/s}},0,1\right).
$$

복사본은 보상 계산에만 사용한다. 평가의 속도 증가는 실제 정책이 선택한 행동으로 측정한다. D는 추가 시뮬레이션 연산이 필요하므로 환경 스텝 수가 같아도 학습 실행 시간이 같지는 않다.

모든 추가 보너스는 최대 +1이며, 해당 스텝에 어느 차량이든 충돌하면 0으로 만든다. 실제 구현 → [comparison/train_variant.py](comparison/train_variant.py).

## 4. 무엇을 어떻게 비교하는가?

![에피소드 시작, 합류선 통과, 합류 완료와 이후 2초의 측정 범위](docs/figures/evaluation_timeline.png)

*그림 5. 합류 시간과 전체 도착 시간을 분리한다. 합류 완료는 원본 환경의 `have_changed`가 처음 참이 되는 시점으로 정의한다.*

| 비교 조건 | 공통 설정 |
|---|---|
| 초기화 | 각 정책 처음부터 학습 · 기본 학습 시드 2 |
| 학습량 | 초기 무작위 수집 20,000 + 학습 상호작용 500,000 |
| 병렬화 | MPI 4 프로세스 |
| 모델 | 은닉층 256×256 · Discrete SAC + 비용 비평가 |
| 학습률 / 할인 / 목표 혼합률 | $10^{-4}$ / 0.99 / 0.01 |
| 배치 / 다중 스텝 | 전역 256 / 최대 3스텝 |
| 안전 필터 | 학습·평가 모두 공통 `simple` 필터 |
| 평가 | 고밀도 400 + 저밀도 400 · 동일 초기 장면 시드 |

| 지표 | 측정 기준 |
|---|---|
| 저비용 성공률 | 충돌 없이 목표에 도달하고 누적 비용 < 0.5인 비율 |
| 충돌률 · 시간 초과율 | 전체 평가 장면 기준 각각 집계 |
| 전체 도착 시간 | 시작부터 목표까지 · 정책 차이는 양쪽 모두 도달한 장면에서 비교 |
| 합류 지연 | x=630 m 통과부터 첫 합류 완료까지 · 시작선 통과 시간은 선형 보간 |
| 10초 내 미합류율 | 시작선을 통과한 장면 중 10초 내 합류하지 못한 비율 |
| 뒤차 최대 감속 | 합류 때 식별한 뒤차를 이후 최대 2초 관측 |
| 합류 후 속도 변화 | 실제 자차의 $v_x(t_{merge}+2)-v_x(t_{merge})$ |
| 추가 분석 | 앞뒤 범퍼 간격, 자차 최대 감속, jerk RMS, 속도 변화율, 15초 내 도착률 |

공통 장면별 차이를 부트스트랩하여 95% 구간을 구한다. 서로 다른 정책이 같은 장면에서 출발해도 이후 궤적과 주변 차량 반응은 달라질 수 있다.

## 5. 현재 결과

**A/B 모두 500,000스텝의 최종 체크포인트**다. C/D 수치는 평가 완료 전까지 채우지 않는다. 아래 표와 그림은 [동결한 평가 CSV](docs/results/)를 기준으로 한다.

![A와 B의 성공률, 합류 지연율, 도착 시간을 비교한 결과](docs/figures/ab_results.png)

*그림 6. 서로 다른 세 관점의 결과. 도착 시간 막대는 각 정책에서 도달한 장면의 평균이므로 두 막대의 차이를 대응 비교 효과와 혼동하지 않는다. 대응 차이와 95% 구간은 아래 표를 참조한다.*

| 밀도 | 정책 | 저비용 성공률 ↑ | 충돌률 ↓ | 시간 초과율 ↓ | 도달한 주행의 평균 시간 ↓ |
|---|---|---:|---:|---:|---:|
| 고밀도 | A | 97.50% | 0.75% | 1.25% | 11.77 s |
| 고밀도 | B | 98.25% | 1.00% | 0.00% | 12.04 s |
| 저밀도 | A | 93.00% | 1.50% | 4.00% | 10.81 s |
| 저밀도 | B | 96.00% | 1.00% | 2.75% | 10.82 s |

| 대응 비교 B−A | 밀도 | 평균 차이 [95% 부트스트랩 구간] | 해석 |
|---|---|---|---|
| 저비용 성공률 | 저밀도 | +3.00 %p [+0.50, +5.50] | 이 학습 시드에서 B가 높음 |
| 10초 내 미합류율 | 저밀도 | −2.75 %p [−5.25, −0.50] | 긴 합류 지연 사례 감소 |
| 도착 시간 | 고밀도 | +0.263 s [+0.207, +0.326] | B가 더 늦게 도착 |
| 도착 시간 | 저밀도 | +0.083 s [−0.204, +0.289] | 도착 시간 개선은 확인되지 않음 |
| 합류 후 2초 속도 변화 | 고밀도 | +0.522 m/s [+0.359, +0.683] | B의 합류 후 속도 변화가 더 큼 |
| 뒤차 최대 감속 크기 | 저밀도 | +0.085 m/s² [+0.033, +0.142] | B에서 뒤차 감속 크기가 증가하는 상충관계 |

![합류 시점을 기준으로 정렬한 속도 곡선](docs/figures/speed_profiles.png)

*그림 7. 실제 평가에서 기록한 합류 전후 속도. 합류 전후 2초 전체가 관측된 장면만 포함하며, 정책별 장면 집합은 다를 수 있다. 상세 조건은 [주행 분석 코드](comparison/driving_analysis.py)를 참조한다.*

**현재 해석** — B는 일부 긴 지연을 줄이는 이점을 보였지만, 모든 장면에서 더 빨리 도착하거나 더 부드럽게 합류하는 정책이라고 말할 수 없다. C/D에서는 속도 일치와 가속 여유가 이 상충관계를 어떻게 바꾸는지 확인한다.

**분석 한계** — 학습 시드는 현재 하나다. 구간은 평가 장면의 변동만 반영하며 학습 초기화 간 변동은 포함하지 않는다. 희귀 충돌의 작은 차이로 안전성 동등을 선언하지 않는다. 도착한 장면만의 시간 분석은 실패 장면을 제외하므로 성공률 및 전체 장면 기준 15초 내 도착률과 함께 본다. 여러 보조 지표의 분석은 탐색적이다.

전체 지표와 대응 장면 수 → [A/B 결과 스냅샷](docs/results/paired_analysis.md) · [대응 차이 CSV](docs/results/paired_differences.csv). 진행 중 평가를 반영하는 작업 파일 → [comparison/comparison_results.md](comparison/comparison_results.md).

## 6. 실행 방법

명령은 **이 프로젝트 저장소 루트**에서 실행한다. 현재 검증한 환경은 Apple Silicon, Python 3.10, PyTorch 1.13.1, MPICH다. GPU 없이 CPU로 학습했다. 원저자의 Python 3.8 / PyTorch 1.10.0과 버전 차이가 있다.

### 설치 및 시뮬레이터 확인

저장소를 내려받은 뒤 [환경 복구 명령](comparison/SETUP.md)에 따라 `.venv-rebuild`를 만든다. `uv`, 다운로드 도구 및 MPI가 필요하며 고정 패키지 목록은 현재 Mac 환경 기준이다. Linux/Colab에서 동일 명령을 검증한 것은 아니다.

```bash
source .venv-rebuild/bin/activate
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 WANDB_MODE=disabled
export OFFSCREEN_RENDERING=1 SDL_AUDIODRIVER=dummy
unset SDL_VIDEODRIVER
python comparison/check_simulator.py
```

이미 설치된 작업 환경에서는 `source .venv/bin/activate`를 사용한다. 점검 스크립트는 학습·고밀도·저밀도 환경을 한 번씩 실행하고 미리보기 GIF를 생성한다.

### 학습 없이 공개 모델 평가하기

```bash
python comparison/evaluate_checkpoint.py models/A_seed2_500k.pt comparison/A_recheck.csv
python comparison/evaluate_checkpoint.py models/B_seed2_500k.pt comparison/B_recheck.csv
```

기본값은 정책마다 두 밀도 각 400장면, 평가 프로세스 4개다. 설치 점검만 할 때는 `--episodes 2 --workers 1`을 추가할 수 있다. 이 작은 평가로 보고서 성능을 대체하지 않는다.

### 처음부터 재학습하기

아래 명령은 새 실행의 모델과 로그를 생성한다. **기존 실험을 실행 중인 디렉터리에서는 같은 이름으로 다시 실행하지 않는다.**

```bash
# A — 공개 원본 보상
FI_TCP_IFACE=lo0 IN_MPI=1 mpirun -np 4 python src/agent/sac_discrete_nstep.py \
  --safe_check --run_name A --seed 2 --num_steps 500000 --save_every 25000 \
  > comparison/A.log 2>&1

# B — C/D는 MERGE_VARIANT와 run_name을 함께 바꾼다.
FI_TCP_IFACE=lo0 MERGE_VARIANT=B IN_MPI=1 mpirun -np 4 python comparison/train_variant.py \
  --safe_check --run_name B --seed 2 --num_steps 500000 --save_every 25000 \
  > comparison/B.log 2>&1
```

`FI_TCP_IFACE=lo0`는 현재 Mac의 MPI 통신 설정이다. 다른 운영체제에서는 인터페이스 이름 및 MPI 구현에 맞춰야 한다. B→C→D 순차 실행은 [run_variants.sh](comparison/run_variants.sh)에 있으며, 이 스크립트는 `.venv`를 우선 사용한다. 모델·학습 완료 로그가 있으면 학습을 건너뛴 뒤 평가한다. 중간 체크포인트에서 학습을 재개하는 기능과는 다르다.

### 평가와 분석 재생성

```bash
python comparison/evaluate_checkpoint.py trained_models/Lagrangian_MPC_A_2.pt comparison/A_merge_zone.csv
python comparison/evaluate_checkpoint.py trained_models/Lagrangian_MPC_B_2.pt comparison/B_training_shield.csv
python comparison/compare_policies.py
python comparison/driving_analysis.py
python comparison/merge_zone_report.py
python docs/make_figures.py
python comparison/render_cases.py
```

C/D는 해당 체크포인트로 `comparison/C_training_shield.csv`, `comparison/D_training_shield.csv`를 생성한다. 비교 스크립트는 밀도별 400장면이 모두 기록된 정책만 포함한다. `docs/make_figures.py`는 **동결한 A/B 자료**에서 README 도식과 결과 그래프, 합류 전후 속도 곡선을 재생성한다.

## 7. 학습된 모델과 기록

| 모델 | 학습량 · 시드 | 다운로드 | 상태 |
|---|---|---|---|
| A | 500k · 2 | [A_seed2_500k.pt](models/A_seed2_500k.pt) | 최종 행위자 모델 |
| B | 500k · 2 | [B_seed2_500k.pt](models/B_seed2_500k.pt) | 최종 행위자 모델 |
| C / D | 동일 계획 | 평가 완료 후 추가 | 최종 결과 미포함 |

모델은 위 상대경로 링크에서 내려받을 수 있다. 모델은 이 실험에서 처음부터 학습한 행위자이며, 비평가·옵티마이저를 포함한 학습 재개용 체크포인트는 아니다. 원저자 클래스 정의를 포함한 저장소와 위 평가 명령으로 불러온다.

[파일 SHA-256 및 모델 정보](models/manifest.json) · [A 학습 통계](docs/results/A_training.tsv) · [B 학습 통계](docs/results/B_training.tsv) · [A 설정](docs/results/A_config.json) · [B 설정](docs/results/B_config.json).

```text
comparison/              # 보상 변형, 평가 및 분석 코드
  train_variant.py       # B/C/D 보상 정의, 원저자 학습기로 연결
  evaluate_checkpoint.py # 장면별 원시 지표 기록
  compare_policies.py    # 대응 비교와 부트스트랩 구간
src/agent/               # 원저자 알고리즘
highway_env/             # 원저자 시뮬레이터 수정본
models/                  # 제출용 완료 모델 A/B
  manifest.json          # 모델·평가 파일 해시
docs/                   # 설명 자료와 동결한 결과
  figures/               # 실제 렌더링, 설명 도식, 결과 그래프
  results/               # 평가 CSV, 학습 통계, 설정
  make_figures.py         # 도식·A/B 요약 그림 재생성
paper/                   # 이전 중간보고 LaTeX/PDF, PPT는 미작성
```

실행 중 학습 로그는 `comparison/{정책}.log`, 상세 학습 통계와 설정은 `data/Lagrangian_MPC/{정책}/{정책}_s2/`에 남는다. 제출용 자료에는 완료된 A/B의 통계와 설정을 별도 보존했다.

## 8. 출처와 제출 준비

**참조 문헌** — Teng et al. (2026), *Adaptive Constraint Regulation for Human Preference-Aware Safe Reinforcement Learning of On-Ramp Merging*, Machines 14(6), 605. [논문](https://doi.org/10.3390/machines14060605) · [원저자 코드와 고정 커밋](https://github.com/wenqing-2021/On_Ramp_Merge_Safe_RL/tree/00bdeac5c89865ceccd3922ebbf5ba9676a6328c).

원저자 환경과 SAC 구현을 사용했다. 이 프로젝트의 추가 작업은 B/C/D 보상 래퍼, 공통 필터 평가, 주행 세부 지표, 대응 비교 및 시각화다. 원본 [README](docs/UPSTREAM_README.md)와 [BSD 2-Clause 라이선스](LICENSE)를 보존했다. 기존 소스를 전부 직접 작성한 것으로 기재하지 않는다. 수업의 직접 구현 요구와 연결되는 제출 범위를 최종 확인해야 한다.

| 구성원 | 현재 기재 가능한 역할 |
|---|---|
| 이영직 · 120250670 | 연구 질문 및 보상 비교 방향 설정, 실험·분석 항목 결정. 구현 검토 및 최종 보고서 기여는 완료 후 실제 수행 기준으로 확정 |

AI 코딩 도구를 코드·문서 작성 보조에 활용했다. 최종 제출 전 작성자가 구현과 결과를 확인한다. 추가 팀원이 있으면 학번·이름·실제 기여를 별도 기재한다.

- [x] 태스크·상태·행동·보상·학습 구조 설명 및 피규어
- [x] A/B 동일 학습량 평가, 원시 데이터, 결과 해석
- [x] 완료 모델 및 상대 다운로드 링크
- [ ] C/D 최종 평가 및 모델 추가
- [ ] 복수 학습 시드 실험 또는 단일 시드 한계 최종 명시
- [x] 제출용 GitHub 저장소 — https://github.com/lee-young-jik/merge-reward-study
- [ ] PPT 작성 — 첫 슬라이드에 팀명·모든 팀원 학번/이름·GitHub 링크
- [ ] PPT에 목표·환경·설계·알고리즘·실험·결과·한계·기여도 포함
- [ ] 사이버캠퍼스 제출 및 제출 기한 확인

`paper/merge_reward_study.pdf`는 B 30만 스텝 예비 결과를 포함한 이전 중간 문서다. 현재 A/B 최종 수치는 **이 README와 docs/results**를 기준으로 하며, 해당 PDF를 최종 PPT 대신 제출하지 않는다.
