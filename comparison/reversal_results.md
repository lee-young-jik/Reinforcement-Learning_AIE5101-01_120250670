# 합류 번복 평가

완료된 전체 평가: A, B, C, D, E

위험 면제는 간격/TTC 규칙의 대리지표이며 필요한 철회의 정답 라벨이 아니다.
번복은 2 Hz 위치 관측 기준으로 집계한다. 학습 시드 2 한 개의 결과다.

|정책|밀도|장면 수|시도|번복|패널티 대상 번복|위험 면제 번복|목표 도달률|충돌률|
|---|---|---:|---:|---:|---:|---:|---:|---:|
|A|high|400|422|25|4|21|0.978|0.007|
|A|low|400|441|44|11|33|0.940|0.015|
|B|high|400|435|37|10|27|0.985|0.010|
|B|low|400|434|38|11|27|0.960|0.010|
|C|high|400|430|31|6|25|0.993|0.005|
|C|low|400|430|38|9|29|0.960|0.015|
|D|high|400|428|30|12|18|0.990|0.007|
|D|low|400|420|38|14|24|0.955|0.045|
|E|high|400|428|32|9|23|0.983|0.007|
|E|low|400|419|42|10|32|0.938|0.028|

## B−A 대응 차이

|밀도|지표|장면 수|차이|95% 구간|
|---|---|---:|---:|---|
|high|reversal_attempts|400|0.0325|[0.0050, 0.0625]|
|high|reversal_reversals|400|0.0300|[0.0025, 0.0600]|
|high|reversal_penalizable_reversals|400|0.0150|[0.0000, 0.0300]|
|high|reversal_risk_exempt_reversals|400|0.0150|[-0.0100, 0.0400]|
|high|goal|400|0.0075|[-0.0050, 0.0200]|
|high|crash|400|0.0025|[-0.0050, 0.0125]|
|high|duration_s|389|0.2635|[0.2044, 0.3265]|
|low|reversal_attempts|400|-0.0175|[-0.0450, 0.0100]|
|low|reversal_reversals|400|-0.0150|[-0.0425, 0.0150]|
|low|reversal_penalizable_reversals|400|0.0000|[-0.0175, 0.0150]|
|low|reversal_risk_exempt_reversals|400|-0.0150|[-0.0400, 0.0075]|
|low|goal|400|0.0200|[-0.0025, 0.0450]|
|low|crash|400|-0.0050|[-0.0175, 0.0075]|
|low|duration_s|368|0.0829|[-0.1957, 0.2867]|

## C−A 대응 차이

|밀도|지표|장면 수|차이|95% 구간|
|---|---|---:|---:|---|
|high|reversal_attempts|400|0.0200|[-0.0050, 0.0475]|
|high|reversal_reversals|400|0.0150|[-0.0100, 0.0400]|
|high|reversal_penalizable_reversals|400|0.0050|[-0.0050, 0.0150]|
|high|reversal_risk_exempt_reversals|400|0.0100|[-0.0150, 0.0350]|
|high|goal|400|0.0150|[0.0025, 0.0300]|
|high|crash|400|-0.0025|[-0.0125, 0.0050]|
|high|duration_s|390|0.1615|[0.0833, 0.2667]|
|low|reversal_attempts|400|-0.0275|[-0.0550, 0.0000]|
|low|reversal_reversals|400|-0.0150|[-0.0425, 0.0125]|
|low|reversal_penalizable_reversals|400|-0.0050|[-0.0200, 0.0100]|
|low|reversal_risk_exempt_reversals|400|-0.0100|[-0.0350, 0.0125]|
|low|goal|400|0.0200|[0.0000, 0.0425]|
|low|crash|400|0.0000|[-0.0150, 0.0150]|
|low|duration_s|370|0.0459|[-0.2608, 0.2527]|

## D−A 대응 차이

|밀도|지표|장면 수|차이|95% 구간|
|---|---|---:|---:|---|
|high|reversal_attempts|400|0.0150|[-0.0150, 0.0450]|
|high|reversal_reversals|400|0.0125|[-0.0200, 0.0425]|
|high|reversal_penalizable_reversals|400|0.0200|[0.0050, 0.0375]|
|high|reversal_risk_exempt_reversals|400|-0.0075|[-0.0375, 0.0200]|
|high|goal|400|0.0125|[0.0000, 0.0275]|
|high|crash|400|0.0000|[-0.0100, 0.0100]|
|high|duration_s|389|0.2674|[0.2121, 0.3265]|
|low|reversal_attempts|400|-0.0525|[-0.0850, -0.0224]|
|low|reversal_reversals|400|-0.0150|[-0.0475, 0.0175]|
|low|reversal_penalizable_reversals|400|0.0075|[-0.0125, 0.0275]|
|low|reversal_risk_exempt_reversals|400|-0.0225|[-0.0500, 0.0025]|
|low|goal|400|0.0150|[-0.0125, 0.0425]|
|low|crash|400|0.0300|[0.0100, 0.0500]|
|low|duration_s|365|0.0452|[-0.2986, 0.3205]|

## E−A 대응 차이

|밀도|지표|장면 수|차이|95% 구간|
|---|---|---:|---:|---|
|high|reversal_attempts|400|0.0150|[-0.0101, 0.0425]|
|high|reversal_reversals|400|0.0175|[-0.0100, 0.0450]|
|high|reversal_penalizable_reversals|400|0.0125|[-0.0025, 0.0275]|
|high|reversal_risk_exempt_reversals|400|0.0050|[-0.0200, 0.0275]|
|high|goal|400|0.0050|[-0.0075, 0.0175]|
|high|crash|400|0.0000|[-0.0100, 0.0100]|
|high|duration_s|388|0.3106|[0.2539, 0.3686]|
|low|reversal_attempts|400|-0.0550|[-0.0850, -0.0250]|
|low|reversal_reversals|400|-0.0050|[-0.0375, 0.0275]|
|low|reversal_penalizable_reversals|400|-0.0025|[-0.0175, 0.0126]|
|low|reversal_risk_exempt_reversals|400|-0.0025|[-0.0300, 0.0250]|
|low|goal|400|-0.0025|[-0.0300, 0.0250]|
|low|crash|400|0.0125|[-0.0025, 0.0300]|
|low|duration_s|361|0.2382|[-0.0513, 0.4446]|

## C−B 대응 차이

|밀도|지표|장면 수|차이|95% 구간|
|---|---|---:|---:|---|
|high|reversal_attempts|400|-0.0125|[-0.0375, 0.0125]|
|high|reversal_reversals|400|-0.0150|[-0.0425, 0.0100]|
|high|reversal_penalizable_reversals|400|-0.0100|[-0.0250, 0.0050]|
|high|reversal_risk_exempt_reversals|400|-0.0050|[-0.0250, 0.0150]|
|high|goal|400|0.0075|[-0.0025, 0.0200]|
|high|crash|400|-0.0050|[-0.0150, 0.0050]|
|high|duration_s|393|-0.1438|[-0.2048, -0.0827]|
|low|reversal_attempts|400|-0.0100|[-0.0375, 0.0175]|
|low|reversal_reversals|400|0.0000|[-0.0300, 0.0275]|
|low|reversal_penalizable_reversals|400|-0.0050|[-0.0200, 0.0075]|
|low|reversal_risk_exempt_reversals|400|0.0050|[-0.0200, 0.0300]|
|low|goal|400|0.0000|[-0.0200, 0.0200]|
|low|crash|400|0.0050|[-0.0075, 0.0175]|
|low|duration_s|375|0.0400|[-0.0787, 0.2173]|

## D−B 대응 차이

|밀도|지표|장면 수|차이|95% 구간|
|---|---|---:|---:|---|
|high|reversal_attempts|400|-0.0175|[-0.0425, 0.0100]|
|high|reversal_reversals|400|-0.0175|[-0.0450, 0.0075]|
|high|reversal_penalizable_reversals|400|0.0050|[-0.0075, 0.0200]|
|high|reversal_risk_exempt_reversals|400|-0.0225|[-0.0450, 0.0000]|
|high|goal|400|0.0050|[-0.0075, 0.0175]|
|high|crash|400|-0.0025|[-0.0126, 0.0075]|
|high|duration_s|392|-0.0115|[-0.0817, 0.0574]|
|low|reversal_attempts|400|-0.0350|[-0.0600, -0.0100]|
|low|reversal_reversals|400|0.0000|[-0.0225, 0.0225]|
|low|reversal_penalizable_reversals|400|0.0075|[-0.0075, 0.0225]|
|low|reversal_risk_exempt_reversals|400|-0.0075|[-0.0250, 0.0100]|
|low|goal|400|-0.0050|[-0.0250, 0.0150]|
|low|crash|400|0.0350|[0.0150, 0.0575]|
|low|duration_s|374|0.0187|[-0.0294, 0.0695]|

## E−B 대응 차이

|밀도|지표|장면 수|차이|95% 구간|
|---|---|---:|---:|---|
|high|reversal_attempts|400|-0.0175|[-0.0400, 0.0050]|
|high|reversal_reversals|400|-0.0125|[-0.0375, 0.0100]|
|high|reversal_penalizable_reversals|400|-0.0025|[-0.0126, 0.0075]|
|high|reversal_risk_exempt_reversals|400|-0.0100|[-0.0300, 0.0100]|
|high|goal|400|-0.0025|[-0.0150, 0.0100]|
|high|crash|400|-0.0025|[-0.0100, 0.0050]|
|high|duration_s|390|0.0487|[-0.0141, 0.1128]|
|low|reversal_attempts|400|-0.0375|[-0.0625, -0.0125]|
|low|reversal_reversals|400|0.0100|[-0.0125, 0.0325]|
|low|reversal_penalizable_reversals|400|-0.0025|[-0.0150, 0.0075]|
|low|reversal_risk_exempt_reversals|400|0.0125|[-0.0050, 0.0325]|
|low|goal|400|-0.0225|[-0.0400, -0.0075]|
|low|crash|400|0.0175|[0.0025, 0.0325]|
|low|duration_s|374|0.1564|[0.0963, 0.2139]|

## D−C 대응 차이

|밀도|지표|장면 수|차이|95% 구간|
|---|---|---:|---:|---|
|high|reversal_attempts|400|-0.0050|[-0.0350, 0.0225]|
|high|reversal_reversals|400|-0.0025|[-0.0325, 0.0275]|
|high|reversal_penalizable_reversals|400|0.0150|[-0.0025, 0.0325]|
|high|reversal_risk_exempt_reversals|400|-0.0175|[-0.0425, 0.0051]|
|high|goal|400|-0.0025|[-0.0150, 0.0075]|
|high|crash|400|0.0025|[-0.0075, 0.0125]|
|high|duration_s|394|0.0901|[-0.0000, 0.1650]|
|low|reversal_attempts|400|-0.0250|[-0.0525, 0.0025]|
|low|reversal_reversals|400|0.0000|[-0.0325, 0.0325]|
|low|reversal_penalizable_reversals|400|0.0125|[-0.0050, 0.0300]|
|low|reversal_risk_exempt_reversals|400|-0.0125|[-0.0400, 0.0150]|
|low|goal|400|-0.0050|[-0.0275, 0.0175]|
|low|crash|400|0.0300|[0.0100, 0.0525]|
|low|duration_s|372|-0.0188|[-0.2057, 0.0927]|

## E−C 대응 차이

|밀도|지표|장면 수|차이|95% 구간|
|---|---|---:|---:|---|
|high|reversal_attempts|400|-0.0050|[-0.0326, 0.0225]|
|high|reversal_reversals|400|0.0025|[-0.0275, 0.0300]|
|high|reversal_penalizable_reversals|400|0.0075|[-0.0075, 0.0225]|
|high|reversal_risk_exempt_reversals|400|-0.0050|[-0.0300, 0.0200]|
|high|goal|400|-0.0100|[-0.0250, 0.0025]|
|high|crash|400|0.0025|[-0.0075, 0.0125]|
|high|duration_s|391|0.1880|[0.1253, 0.2532]|
|low|reversal_attempts|400|-0.0275|[-0.0550, 0.0000]|
|low|reversal_reversals|400|0.0100|[-0.0200, 0.0400]|
|low|reversal_penalizable_reversals|400|0.0025|[-0.0125, 0.0175]|
|low|reversal_risk_exempt_reversals|400|0.0075|[-0.0175, 0.0325]|
|low|goal|400|-0.0225|[-0.0450, 0.0000]|
|low|crash|400|0.0125|[-0.0025, 0.0300]|
|low|duration_s|369|0.1206|[-0.0597, 0.2344]|

## E−D 대응 차이

|밀도|지표|장면 수|차이|95% 구간|
|---|---|---:|---:|---|
|high|reversal_attempts|400|0.0000|[-0.0275, 0.0300]|
|high|reversal_reversals|400|0.0050|[-0.0275, 0.0375]|
|high|reversal_penalizable_reversals|400|-0.0075|[-0.0250, 0.0075]|
|high|reversal_risk_exempt_reversals|400|0.0125|[-0.0125, 0.0400]|
|high|goal|400|-0.0075|[-0.0200, 0.0050]|
|high|crash|400|0.0000|[-0.0100, 0.0100]|
|high|duration_s|391|0.0575|[-0.0013, 0.1151]|
|low|reversal_attempts|400|-0.0025|[-0.0225, 0.0175]|
|low|reversal_reversals|400|0.0100|[-0.0150, 0.0375]|
|low|reversal_penalizable_reversals|400|-0.0100|[-0.0250, 0.0050]|
|low|reversal_risk_exempt_reversals|400|0.0200|[0.0000, 0.0425]|
|low|goal|400|-0.0175|[-0.0400, 0.0050]|
|low|crash|400|-0.0175|[-0.0400, 0.0050]|
|low|duration_s|367|0.1390|[0.0790, 0.1975]|

구간은 평가 장면 변동만 포함한다. 번복 감소와 동시에 충돌·도착 시간을 해석한다. 번복이 거의 없으면 이 환경에서 E의 유효성을 판단할 수 없다.
