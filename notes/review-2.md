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

---

# 문제 2 두 번째 리뷰 (requesting-code-review 절차, 범위 baseline-2..fixed-2 = aee16fc..00e90eb)

**1. 결론: 예 (병합해도 된다).** 필수 수정은 없고, 참고 2건만 있다.

## 점검 표

| 구분 | 항목 | 결과 | 근거 |
|---|---|---|---|
| 범위 | 바뀐 앱 파일이 「바꿀 파일」 안에만 있는가 | 통과 | `git diff --stat aee16fc 00e90eb`: `catalog/pricing.py`(새 파일) · `shop_views.py` · `templatetags/member.py` · `context_processors.py` · `templates/partials/header_extra.html`. 나머지는 `notes/review-2.md`뿐이다 |
| 범위 | 테스트 · 검증 도구 · seed · diagnostics · `bakery/settings.py`가 그대로인가 | 통과 | `git diff --stat aee16fc 00e90eb -- harness catalog/tests reservations`가 빈 출력이다. `bakery/settings.py`와 `bakery/diagnostics.py`도 stat에 없다 |
| 기능 | P1: 일반 등급 정가 | 통과 | `catalog/pricing.py:16-17` `if not rate: return price`. 할인율 0이면 끝자리를 버리지 않는다. 설정은 `{"basic": 0, "gold": 10}`(`bakery/settings.py:69`)이다 |
| 기능 | P2: 골드 회원가 | 통과 | `catalog/pricing.py:18-19`는 `price*(100-rate)//100` 뒤 `-% 10`이다. 정수 연산이라 부동소수 오차가 없다. 4,350 → 3,910, 5,000 → 4,500, 2,990 → 2,690이다. 15%이면 4,350 → 3,697 → 3,690이다. 끝자리 0인 정가는 그대로 처리되고, 아주 작은 정가(예: 5원)는 0원이 되며 규칙상 맞다 |
| 기능 | 이전 버그 제거 | 통과 | 장바구니의 `Decimal(price*0.9).quantize(1E1, ROUND_HALF_UP)`(반올림, 부동소수)와 주문의 `int(price*0.9)//10*10`이 사라졌다. 다섯 화면(목록 필터 · 상세 · 장바구니 · 주문)이 모두 `pricing.unit_price`를 부른다 |
| 기능 | P3: 줄 금액 · 합계 | 통과 | `shop_views.py`의 `line_total = unit_price * quantity`와 합계 계산은 그대로다 |
| 기능 | P4: 배너 할인율 | 통과 | `header_extra.html`이 `{{ member_discount_rate }}`를 쓰고, `context_processors.py`가 `pricing.discount_rate(tier)`로 넘긴다. 배너 문구 형식은 그대로다 |
| 요청 | 제약 1: 설정 한 곳에서만 읽기 | 통과 | `grep MEMBER_DISCOUNT_RATES`로 앱 코드에서 읽는 곳은 `catalog/pricing.py:11` 하나다. `shop_views.py`와 `templatetags/member.py`의 `settings` import도 제거됐다 |
| 요청 | 제약 2: 화면 코드에 숫자 · 끝자리 규칙 없음 | 통과 | 뷰 · 필터 · 템플릿에 `0.9` · `10%` · `% 10`이 남아 있지 않다 |
| 요청 | 제약 4: 표시 형식 · 화면 구성 | 통과 | 템플릿 변경은 배너 한 줄의 숫자 자리뿐이다 |
| 요청 | 제약 3: 설정값 | 통과 | `bakery/settings.py`는 바뀌지 않았다 |
| 기능 | 등급 선택 · 장바구니 개수 · 목록 화면 | 통과 | `set_tier`와 `cart_count`는 변경이 없다. 목록은 같은 `member_price` 필터가 호출 경로만 바뀌었다. 상품 목록의 쿼리 구조는 변경이 없다 |
| 코드 품질 | import · 미사용 코드 | 통과 | `Decimal`, `ROUND_HALF_UP`, `settings` import가 함께 정리됐다. 새 import는 모두 사용된다 |
| 테스트 | `check.py 2` 직접 실행 | 통과 | `[회귀 테스트] 7개 중 7개 통과`, `[재현 테스트] 3개 중 3개 통과`, `[그 밖의 테스트] test_2_ids.py ? 3개 중 3개 통과`, `[영향 범위] 바꿀 코드 7곳 → 영향을 받는 기능 10개 · 그중 테스트가 없는 기능 0개` |

## 지적 표

| 구분 | 파일:줄 | 내용 | 고칠 방법 |
|---|---|---|---|
| 필수 수정 | 없음 | 해당 없음 | 없음 |
| 참고 | `catalog/context_processors.py:13` | `pricing.discount_rate(tier)`가 모든 화면에서 불린다. 세션 등급이 `MEMBER_DISCOUNT_RATES`에 없는 값이면 `KeyError`가 난다. 이전에는 이 줄이 없었고, 등급 라벨은 `TIER_LABELS.get(tier, "일반")`로 안전하게 처리했다. 다만 `set_tier`(`shop_views.py` 약 27-31줄)가 `TIERS` 안의 값만 세션에 넣으므로 정상 경로에서는 생기지 않는다. 장바구니는 이전에는 알 수 없는 등급을 일반 취급했고 지금은 `KeyError`다(상세는 원래 `KeyError`였다). | 필요하면 `discount_rate`를 `settings.MEMBER_DISCOUNT_RATES.get(tier, 0)`로 하거나 컨텍스트에서 `member_tier == "gold"`일 때만 넘긴다. 지금 그대로여도 무방하다. |
| 참고 | `templates/partials/header_extra.html:11` | 배너가 `member_tier == "gold"`일 때만 뜨고 등급 이름이 템플릿에 하드코딩돼 있다. 요구 범위 밖이라 현상 유지다. | 조치 불필요. |

**Declined to judge(판단하지 않은 것)**
- `notes/review-2.md`: 메모이고 비교 범위의 앱 코드가 아니어서 평가하지 않았다.
- 할인율이 100 이상이거나 음수인 설정값: 업무 규칙에 없어서 판단하지 않았다.
- 문제 3의 변경(`00e90eb` 이후): 비교 범위 밖이다.

**잘 된 점**
- 계산 규칙이 `catalog/pricing.py` 한 함수로 모였다. 정수 연산이고, 할인율 0이면 정가를 그대로 돌려준다.
- 뷰 · 필터 · 템플릿에서 숫자와 끝자리 규칙이 모두 사라졌다. 변경은 최소이고 범위를 지켰다.

**추측**
- 화면에서 직접 열어 보지는 않았다. 위 판단은 diff와 `check.py 2` 출력을 근거로 한다. 목록 화면의 렌더링이 그대로라는 판단은 diff상 변경이 없다는 점에서 온 추측이다.
