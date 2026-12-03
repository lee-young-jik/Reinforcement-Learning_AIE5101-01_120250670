# 고속도로 합류 시뮬레이터

저자 저장소의 main 커밋 `00bdeac5c89865ceccd3922ebbf5ba9676a6328c`을 사용한다. 아래 명령은 저장소 루트에서 실행한다.

## 설치된 환경 확인

```sh
source .venv/bin/activate
PYTHONWARNINGS=ignore python comparison/check_simulator.py
```

학습용, 저밀도 평가용, 고밀도 평가용 환경에서 고정 규칙으로 한 번씩 주행한다. 학습 환경의 주행은 comparison/simulator_preview.gif에 저장한다. 제어 주기는 0.5초이고 물리 업데이트는 0.1초다. GIF의 프레임 간격은 미리보기용이다.

## 같은 Mac에서 가상환경을 새 디렉터리에 복구

```sh
uv venv -p 3.10 .venv-rebuild
uv pip install --python .venv-rebuild/bin/python -r comparison/macos-packages.txt
curl -fL https://files.pythonhosted.org/packages/source/g/gym/gym-0.20.0.tar.gz -o /tmp/merge-gym-020.tgz
echo 'ca963d003cf8b7db8205865de6f3fed605e17e8e488f55ed9118b7768ea21100  /tmp/merge-gym-020.tgz' | shasum -a 256 -c -
tar -xzf /tmp/merge-gym-020.tgz -C .venv-rebuild/lib/python3.10/site-packages --strip-components=1 gym-0.20.0/gym
.venv-rebuild/bin/python comparison/check_simulator.py
```

Gym은 저자 지정 0.20.0 소스를 사용한다. 로컬은 Apple Silicon, Python 3.10, PyTorch 1.13.1, MPICH다. 저자 지정 Python 3.8 및 PyTorch 1.10.0과 버전 차이가 있다.

## 원본 학습과 평가

현재 A는 저자 SAC 학습 진입점에서 seed 2, 네 MPI 프로세스, 500,000 학습 스텝 설정으로 실행했다. 무작위 데이터 수집은 별도다. 저장 주기는 프로세스당 25,000 스텝으로 변경했다. 진행 기록은 comparison/A.log에 있다.

공개 코드의 원본 보상과 고정 cost_limit은 저널의 TTC 보상 및 적응형 제한과 다르다. 저자 평가 스크립트는 --safe_protect 값을 모델 이름으로 덮어쓴다. A/B/C/D 최종 비교에서는 필터가 동일한지 확인해야 한다. 저장소에는 바로 평가할 저자 학습 체크포인트가 없다.
