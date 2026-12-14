# 문제 3 원인 분석 — 받으면 안 되는 픽업 예약

근거: `docs/request-3.md` · `docs/rules-3.md` · `notes/problems.md` 「요청 3」 · `harness/CONTRACT-3.md` 「문제 기록」 · `harness/results/3/measure-repro.json` · 직접 연 코드. 코드는 고치지 않았다. (분석: 문제 3 담당 서브에이전트, `analyze-cause` 절차. 메인 대화가 확인한 줄: `reservations/views.py:51` · `:66`)

## 원인
두 원인이 모두 `reservations/views.py`의 `reservation_new` 2) 규칙 판단에 있다. 둘은 서로 독립이다.

| 구분 | 줄 | 코드가 하는 일 | 잘못된 점 |
|---|---|---|---|
| (a) 휴무 요일 RP1 | views.py:51 | `int(pickup_date.strftime("%w")) == setting.closed_weekday` | `%w`는 0=일요일 … 6=토요일이고 `closed_weekday`는 0=월요일 … 6=일요일이다(models.py:14 `help_text="0=월 ... 6=일"`, 문구 만들기 views.py:52 `WEEKDAYS="월화수목금토일"`). 비교하는 두 요일 체계가 하루 어긋난다. |
| (b) 하루 한도 RP6 | views.py:65~68 | `Reservation.objects.filter(store=store, product=product, pickup_at=pickup_at)` 합계 | `pickup_at`은 날짜와 시각을 합친 값(42줄 `make_aware(combine(date, time))`)이라 시각이 다르면 같은 날이어도 합산되지 않는다. RP6은 「그날 하루」 합계다. |

## 코드 따라가기
- 요청 `/reservations/new/` → bakery/urls.py의 `reservations/` include → reservations/urls.py:8 `views.reservation_new`.
- 입력 해석(views.py:30~39) → 시각 계산(41~44) → 규칙 판단(47~70): 수량 RP5(47), 날짜 범위 RP4(49), 휴무 RP1(51), 영업시간 RP2(58), 2시간 RP3(60), 한도 RP6(63~70) 순서의 elif 사슬 → 저장과 알림(77~84) → 템플릿 `reservations/new.html` · `done.html`(+`_status.html`의 예약 현황 표, `status.py:daily_status`).
- 한도 값: DailyCapacity 조회(63~64) 없으면 `settings.RESERVATION_DEFAULT_DAILY_LIMIT`(settings.py:76). 본점 호두 깜빠뉴는 12.
- 서울 시각: settings.py:59 `TIME_ZONE="Asia/Seoul"`, `USE_TZ=True`.
- 「예약 현황」 표(status.py:21~40)는 DB 합이 아니라 `timezone.localtime(...).date()`로 서울 날짜별로 더해 표시만 한다. 판단에는 안 쓰이고, 이 코드는 맞다(화면에 「한도 초과」가 보이는 것은 (b)로 잘못 받아진 예약의 결과일 뿐이다).
- 다른 곳에서 `reservation_new` · `closed_weekday` · 합계 조회를 쓰는 곳: 없음(grep 확인. closed_weekday는 models.py · seeding.py · status.py의 표시용 label · 52줄뿐).

## 후보와 계산 (코드를 읽은 그대로 계산, 재현 측정과 대조)
공통: 본점 `closed_weekday=0`, 호두 깜빠뉴 한도 12, 지금 2026-12-01(화) 14:00.

| 재현 경우 | 계산 | 결과 | 측정(measure-repro.json) |
|---|---|---|---|
| 12-07(월) 11:00, 2개 | 앞 규칙 통과(2개 ≤ 10, 6일 뒤 ≤ 7일). 12-07은 월요일이라 `strftime("%w")`="1" → 1 == 0 거짓 → 휴무 판단 건너뜀. 영업시간 11:00은 08:00~19:30 안, 2시간 뒤 통과, 한도 0+2 ≤ 12 → 저장 | 「예약 완료: 확인 번호 P00001」 | 같음 |
| 12-06(일) 11:00, 2개 | 12-06은 일요일이라 `%w`="0" → 0 == 0 참 → message = `WEEKDAYS[0]`="월" 로 「선택한 날(월요일)은 본점 휴무일입니다.」 | 일요일이 거절됨 | 같음 |
| 12-02(수) 11:00에 10개 후, 12:00에 3개 | 12-02는 수요일(`%w`=3 ≠ 0). 한도: `filter(pickup_at=12-02 12:00)`는 11:00 예약과 시각이 달라 아무 행도 못 찾음 → already=0 → 0+3=3 ≤ 12 → 저장 | 「예약 완료: 확인 번호 P00002」(실제 합계 13개) | 같음 |

참고(맞게 나오는 두 경우도 같은 계산): 10+2는 already=0이라 0+2 ≤ 12로 받아지고(규칙상으로도 받음), 12-03 11:00에 10개가 있어도 12-02 12:00에 10개는 already=0 → 0+10 ≤ 12로 받아진다(규칙상으로도 받음). 둘 다 우연히 맞는다 — 고친 뒤에도 같은 결과여야 한다(합산하면 10+2=12 ≤ 12 받음, 다른 날은 합산 안 함 → 10 ≤ 12 받음). 측정값 「규칙과 같은 경우 2 / 5」와 일치한다.

## 한 원인인가 두 원인인가 — 두 원인
- 다른 줄(51 / 66), 다른 입력 가공: (a)는 날짜에서 요일 번호를 뽑는 `strftime("%w")`, (b)는 날짜+시각을 합친 `pickup_at`의 정확한 일치.
- 한쪽만 고쳐서 다른 쪽이 사라지는지: 51줄을 `pickup_date.weekday()`로 고쳐도 66줄은 그대로라 12:00에 3개가 계속 받아진다(위 계산에서 already=0). 66줄만 고쳐 같은 날로 합산해도 12-07(월) 접수와 12-06(일) 거절은 그대로다(51줄은 합산을 안 본다). 서로의 값을 쓰지 않는다(51줄은 `pickup_date`와 `closed_weekday`, 66줄은 `store` · `product` · `pickup_at`).
- 같은 함수 · 같은 파일 안이라 한 번의 수정으로 둘 다 고칠 수 있지만, 원인은 둘이다(요청서도 「휴무 요일」과 「하루 한도」 둘).

## 방법 두 가지 비교
| | 방법 A(추천): views.py 한 파일에서 판단 줄만 고침 | 방법 B: 판단 기준을 바깥으로 옮김 |
|---|---|---|
| 내용 | (a) 51줄을 `pickup_date.weekday()`(0=월요일)와 비교. (b) 66줄 조건을 서울 시각 기준 같은 날(픽업 날짜 00:00 이상 다음 날 00:00 미만, 또는 서울 날짜 일치)로 바꿈 | (a) 설정의 `closed_weekday` 값을 `%w` 체계로 바꾸거나 요일 변환 함수를 모델에 추가. (b) 합산을 `status.py`와 공용 함수로 빼서 views.py와 status.py가 함께 씀 |
| 바꿀 파일 수 | 1(views.py) | 2~4(views.py · models.py 또는 status.py · seed · 설정 데이터) |
| 값이 갈라질 위험 | 없음. closed_weekday 의미(0=월)와 52줄 안내의 요일 이름이 그대로 | 요일 값을 바꾸면 52줄 안내 · `PickupSetting.label` · seed · 저장된 데이터가 함께 어긋난다. 공용 함수는 status.py(표시용 파일)의 책임을 바꾼다 |
| 제약 사항 | 안내 문구 · 숫자 · 우선순위 · 저장 방식이 그대로라 제약 1~3 충족 | seed 변경은 금지(CLAUDE.md), 문구가 달라질 위험 |
| 판정 | 추천 | 파일이 많고 위험이 커서 뺌 |

날짜 하루 범위의 날짜 경계는 서울 시각이어야 한다(저장은 UTC. status.py:19 주석). `make_aware`가 기본 시간대 Asia/Seoul로 만들므로 `pickup_at`이 아니라 픽업 날짜 기준으로 그날 00:00~다음 날 00:00 범위를 서울 시각으로 만들거나 `pickup_at__date=pickup_date`(Django가 현재 시간대로 변환)를 쓴다. 이 선택은 수정 단계에서 한다. 일반 코드로 고친다(테스트 값에 맞춘 분기 금지).

## 바꿀 파일 / 건드리지 않을 파일
- 바꿀 파일: `reservations/views.py`
- 건드리지 않을 파일: `reservations/status.py` · `reservations/models.py` · `reservations/urls.py` · `reservations/seeding.py` · `reservations/migrations/0001_initial.py` · `templates/reservations/new.html` · `done.html` · `_status.html` · `bakery/settings.py`(RESERVATION_* 숫자) · `bakery/urls.py` · `catalog/` 전체

## 함께 영향받는 화면
- 없음. `reservation_new`는 `/reservations/new/` 한 곳에서만 쓰인다(reservations/urls.py:8). 같은 화면 안에서 접수 결과(거절 안내 · 완료)와 아래 「예약 현황」 표(저장되는 예약이 바뀌는 것뿐)가 달라진다.
- 이미 저장된 잘못된 예약(월요일 · 한도 초과)은 코드 수정으로 지워지지 않는다(데이터 문제, seed 재실행 필요 — 사람이 판단).

## 영향을 받는 기능
- 휴무 요일 판단(C1) · 하루 한도 판단(C2, RP6): 바뀌는 기능.
- 같은 함수의 RP2 · RP3 · RP4 · RP5, 안내 우선순위(PRIO), 예약 1건 + 알림 1건 저장(OK): 같은 elif 사슬과 저장부를 지나므로 깨지지 않는지 지켜야 한다. 특히 휴무 판단이 elif 사슬 한가운데(49 → 51 → else의 RP2~RP6)라, 51줄 조건이 바뀌면 이 아래 RP2 · RP3 · RP6 판단에 도달하는 요일이 바뀐다.
- keep-3.md에 없는 기능: 현재 keep-3.md는 예시 한 줄(영업시간 RP2)뿐이라 CONTRACT-3.md 「지킬 기능」 표의 OK · RP3 · RP4 · RP5 · RP6 · PRIO와 재현 C1 · C2 줄이 체크리스트에 아직 없다. ★ 줄로 더해야 한다(C1 · C2 · RP6 · PRIO · RP2~RP3은 이번 수정 영향 ★ 후보). 추가로 「거절하면 아무것도 저장하지 않는다」(제약 2)와 「예약 현황」 표의 합계는 지킬 기능 후보로 알린다(표는 이번 수정으로 코드가 안 바뀌지만, 한도를 넘긴 예약이 더는 저장되지 않는지 화면에서 볼 수 있다).

## 추측 · 막힌 것
- 막힌 것 없음.
- 추측: 66줄의 같은 날 조건을 `pickup_at__date`로 쓸지 하루 범위 비교로 쓸지는 SQLite에서 동작을 실제로 돌려 보지 않았다(코드 설계 판단). 수정 단계에서 재현 테스트로 확인한다.
- 추측: 이미 저장된 월요일 · 한도 초과 예약(화면 DB)은 코드 수정으로 사라지지 않는다. 처리는 사람이 정한다.
