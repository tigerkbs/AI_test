# 문제 3 코드 리뷰 (review-diff 결과, 비교 기준 fixed-2)

**결론: 필수 수정 없음. 범위 · 기능 · 요청 모두 충족한다. 참고 2건.**

## 확인 표

| 구분 | 항목 | 결과 | 근거 |
|---|---|---|---|
| 범위 | 앱 코드가 「바꿀 파일」 안에만 있나 | 충족 | `git status`에 `reservations/views.py`만 변경. `git diff --stat fixed-2`는 1개 파일, 7줄 추가 · 3줄 삭제 |
| 범위 | 테스트 · 검증 기준 · 검증 도구 · seed · diagnostics 그대로 | 충족 | `[범위] 통과 ? fixed-2 뒤 바꿀 파일 1개 중 1개 바뀜 · 범위 밖 0개 · 테스트와 검증 도구 그대로` |
| 범위 | 원인과 관계없는 줄, 테스트 값에 맞춘 분기나 상수 | 없음 | 바뀐 곳은 `views.py:51`(휴무 비교)과 `views.py:65-72`(한도 합산)뿐이다. 상수 · 분기는 없다. 일반적인 날짜 비교와 하루 범위 조건이다 |
| 요청 | 원인 (a) 휴무 요일 비교 | 해결 | `views.py:51`이 `strftime("%w")` 대신 `pickup_date.weekday()`(0=월)를 쓴다. `closed_weekday`의 의미(`models.py:14` "0=월 ... 6=일")와 일치한다 |
| 요청 | 원인 (b) 하루 한도 합산 | 해결 | `views.py:65-72`가 `pickup_at=pickup_at` 대신 `pickup_at__gte=day_start, pickup_at__lt=day_end`로 합산한다. 하루 범위는 `TIME_ZONE="Asia/Seoul"`, `USE_TZ=True`(`bakery/settings.py:59,61`) 기준의 aware datetime이라 서울 날짜 기준이다. 한도 비교(`already + quantity > daily_limit`)와 안내 문구는 그대로다 |
| 기능 | 회귀 테스트 8개 (OK · RP2~RP6 · PRIO · S1) | 통과 | `check.py 3`: `[회귀 테스트] 8개 중 8개 통과`, `[영향 범위] ... 테스트가 없는 기능 0개` |
| 기능 | 재현 테스트 C1 · C2 | 통과 | `--label after`: `[재현 테스트] 2개 중 2개 통과`. C1은 `휴무 요일 경우 2건 중 2건이 규칙과 같음`, C2는 `하루 한도 경우 3건 중 3건이 규칙과 같음` |
| 기능 | 제약 1 (우선순위) | 지킴 | 규칙 판단의 `if/elif` 순서가 수량 → 날짜 → 휴무 → 영업시간 → 2시간 → 한도로 그대로다(`views.py:45-74`). PRIO 통과 |
| 기능 | 제약 2 (거절하면 저장 없음) | 지킴 | `if message:`가 `views.py:76-79`에서 저장(`Reservation.objects.create`, 3단계) 전에 반환한다. S1 통과 |
| 기능 | 제약 3 (문구와 숫자 그대로) | 지킴 | diff에 문구나 `RESERVATION_*` 변경이 없다. `settings.py`도 변경 없음 |
| 요청 | 측정 · 규칙 일치 | 달성 | `규칙과 같은 경우 2 -> 5`, `휴무 요일 경우 중 맞음 0 -> 2`, `하루 한도 경우 중 맞음 2 -> 3` |

## 지적 표

| 구분 | 파일:줄 | 내용 | 고칠 방법 |
|---|---|---|---|
| 필수 수정 | 없음 | 해당 없음 | 없음 |
| 참고 | `reservations/views.py:65-66` | 하루 범위를 `make_aware(combine(...))`로 만든다. 서울은 서머타임이 없어 안전하다. `TIME_ZONE`을 서머타임 지역으로 바꾸면 모호한 시각 오류가 날 수 있다. 직접 확인하지는 않았고 추측이다. 같은 방식의 `make_aware`가 `pickup_at`(`views.py:~42`)에도 이미 있다. | 지금은 조치할 것이 없다. 시간대를 바꿀 때 `pickup_at__date`나 `timezone.localtime` 기반 범위로 바꾸는 것을 검토한다. |
| 참고 | 비교 출력 `[알림]` | `before`는 `baseline-1-2-...-dirty`, `after`는 `fixed-2-dirty`로 측정했고, 두 측정 모두 커밋하지 않은 상태에서 했다. 도구는 비교가 유효하다고 판정했다. | 커밋한 뒤 `check.py 3 --label after --base fixed-2`만 다시 돌려 기록을 깔끔하게 한다. `before`는 다시 재지 않는다. |

한 가지 한계가 있다. 이 환경의 콘솔 인코딩 때문에 `[측정]` 줄의 한글이 깨져 보였다. 그래서 그 줄은 읽지 못했고, 같은 결과를 요약 · 비교 표의 숫자로 확인했다.
