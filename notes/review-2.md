# 문제 2 코드 리뷰 (review-diff 결과, 베이스라인 baseline-2)

**결론: 필수 수정 없음. 범위·기능·요청 모두 충족했다.**

`git status`와 `git diff baseline-2`로 바뀐 줄을 읽었고, `check.py 2`와 `check.py 2 --label after`를 한 번씩 돌렸다. 새 파일 `catalog/pricing.py`는 아직 추적되지 않아 `git diff`에 안 나오므로 직접 열어 읽었다.

| 구분 | 항목 | 결과 | 근거 |
|---|---|---|---|
| 범위 | 앱 코드가 「바꿀 파일」 5개 안에만 있나 | 충족 | `git status`: 수정 4개(`catalog/context_processors.py`, `catalog/shop_views.py`, `catalog/templatetags/member.py`, `templates/partials/header_extra.html`)와 신규 `catalog/pricing.py`뿐이다. `[범위] 통과 ? baseline-2 뒤 바꿀 파일 5개 중 5개 바뀜 · 범위 밖 0개 · 테스트와 검증 도구 그대로` |
| 범위 | 테스트·검증 기준·검증 도구·seed·`bakery/diagnostics.py`·`bakery/settings.py` | 그대로 | `git status`에 해당 파일이 없다. `MEMBER_DISCOUNT_RATES = {"basic": 0, "gold": 10}`(`bakery/settings.py:69`)도 안 바뀌어 제약 3을 지켰다. |
| 범위 | 원인과 무관한 줄 수정, 테스트 값에 맞춘 분기·상수 | 없음 | 변경은 모두 회원가 계산을 `pricing.unit_price`·`pricing.discount_rate` 호출로 바꾼 것이다. 계산식은 `catalog/pricing.py:19-22`에 일반 식으로 있다. |
| 기능 | 일반 등급 정가(P1) | 통과 | `catalog/pricing.py:19-20`: 할인율이 0이면 `return price`. 검사 출력 `통과 ★ 일반 등급에는 모든 화면에서 정가가 보인다 (P1 · 테스트 3개)` |
| 기능 | P2 · P3 · P4 | 통과 | 검사 출력 `통과 ★ 골드 회원가는 … (P2 · 테스트 1개)`, `… 줄 금액은 단가 × 수량 … (P3 · 테스트 3개)`, `… 헤더 배너의 할인율은 … (P4 · 테스트 1개)` |
| 기능 | 같은 코드를 쓰는 H1 · H2 · H3 | 통과 | 검사 출력 `[회귀 테스트] 7개 중 7개 통과`. 「영향 범위」 표의 10개 기능은 모두 테스트가 있다(`테스트가 없는 기능 0개`). `test_2_ids.py`는 3개 중 3개 통과했다. |
| 기능 | 제약 1·2·4 (설정 한 곳, 화면 코드에 숫자·끝자리 규칙 없음, 표시 형식·화면 구성 유지) | 준수 | 설정은 `catalog/pricing.py:11`에서만 읽는다. 뷰와 템플릿에서 `0.9`, `Decimal`, `10%`가 사라졌다. 배너만 `{{ member_discount_rate }}%`로 바뀌었고 문구 형식은 같다(`templates/partials/header_extra.html:11`). 금액 포맷 템플릿은 건드리지 않았다. |
| 요청 | 완료 조건 1: 골드 금액이 모든 화면에서 P1~P4대로 같다 | 충족 | 검사 출력 `C1 … ? 장바구니 단가 3,910원 · 상세 회원가 3,910원`. `--label after` 측정에서 장바구니 3,910원 / 7,820원, 주문 7,820원 |
| 요청 | 완료 조건 2: 설정 한 곳만 바꾸면 다섯 화면이 따라간다 | 충족 | 검사 출력 `G1 … ? 설정 반영 화면 5/5`, `G2 … ? 설정 참조 1곳 · 하드코딩 0곳`. 비교표에서 15%로 바꿀 곳이 4에서 1로 줄었다. |

| 구분 | 파일:줄 | 내용 | 고칠 방법 |
|---|---|---|---|
| 필수 수정 | 없음 | 해당 없음 | 해당 없음 |
| 참고 | `catalog/pricing.py` | 새 파일이 아직 git에 추가되지 않았다(`??`). 커밋 때 빠뜨리면 `shop_views.py` 등이 import에 실패한다. | 커밋할 때 `catalog/pricing.py`를 포함한다. |
| 참고 | `catalog/pricing.py:15-16` | `MEMBER_DISCOUNT_RATES[tier]`는 등급이 `basic`·`gold`가 아니면 KeyError가 난다. 이 동작은 베이스라인 목록·상세 코드에도 있었다. 장바구니·주문과 `context_processors`는 이제 같은 경로를 타서 노출이 약간 넓어졌다. | 세션 등급 값은 `member_tier` 뷰(`TIERS`)가 걸러 주므로 지금은 문제없다. 필요하면 `.get(tier, 0)`를 쓴다(제약 범위 확인 필요). |
| 참고 | `harness/results/2/measure-after.json` | after 측정이 `baseline-2-dirty` 상태에서 이뤄졌다. 비교는 유효하다는 알림이 떴다. | 커밋한 뒤 after만 다시 측정하면 기록이 깔끔하다. |
