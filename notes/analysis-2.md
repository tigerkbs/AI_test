# 문제 2 원인 분석 — 골드 회원 금액이 화면마다 다르다

근거: `docs/request-2.md` · `docs/rules-2.md` · `notes/problems.md` 「요청 2」 · `harness/CONTRACT-2.md` 「문제 기록」 · `harness/results/2/measure-repro.json` · 직접 연 코드. 코드는 고치지 않았다. (분석: 문제 2 담당 서브에이전트, `analyze-cause` 절차. 메인 대화가 확인한 줄: `catalog/shop_views.py:70` · `:92`)

## 원인
회원가 계산식이 화면 코드에 네 벌로 흩어져 있고 서로 다르다. 설정을 읽는 곳(상세 · 목록)은 업무 규칙 P2와 같고, 장바구니는 반올림, 주문은 버림, 배너는 글자가 박혀 있다.

| 화면 | 계산 | 코드 | 지금 값(골드, 호두 깜빠뉴 4,350원) | 설정 따름 |
|---|---|---|---|---|
| 상세 | `rate = settings.MEMBER_DISCOUNT_RATES[tier]` → `price*(100-rate)//100` → `d - d%10`(버림) | `catalog/shop_views.py:17-19` | 3,915 → 3,910원 | O |
| 목록 | 같은 식(템플릿 필터) | `catalog/templatetags/member.py:16-18`, `templates/catalog/product_list.html:22` | 3,910원 | O |
| 장바구니 | `Decimal(price*0.9).quantize(Decimal("1E1"), ROUND_HALF_UP)`(**반올림**, 0.9 직접) | `catalog/shop_views.py:70` | 3,915 → **3,920원**, 줄 금액·합계 3,920×2 = **7,840원** | X |
| 주문 | `int(price*0.9)//10*10`(버림, 0.9 직접) | `catalog/shop_views.py:92` | 3,915 → 3,910원, 주문 금액 7,820원 | X |
| 배너 | 글자 「골드 회원 10% 할인」 | `templates/partials/header_extra.html:11` | 「골드 회원 10% 할인」 | X |

## 코드 따라가기
- 주소: `catalog/urls.py:9`(목록 → `catalog/views.py:27-49` → `product_list.html:2·14·22`) · `:10`(상세 → `shop_views.py:14-28` → `product_detail.html:9`) · `:12`(장바구니 → `shop_views.py:59-75` → `cart.html:13·15·20`) · `:15`(주문 만들기 → `shop_views.py:79-101`, 단가·금액을 OrderLine에 저장) · `:16`(주문 완료 → `shop_views.py:104-106` → `order_complete.html:12·14·19`, 저장된 값을 읽기만 함).
- 배너: `templates/base.html:57`이 `partials/header_extra.html`을 모든 화면에 포함. 등급은 `catalog/context_processors.py:7-12`(`bakery/settings.py:43`)가 세션에서 읽어 넘긴다. 장바구니 개수는 `templates/partials/nav_extra.html:1`.
- 설정: `bakery/settings.py:69` `MEMBER_DISCOUNT_RATES = {"basic": 0, "gold": 10}`.
- 일반 등급: 장바구니 `shop_views.py:72`, 주문 `:94`는 `product.price` 그대로(P1 충족), 목록은 `show_member_price`가 거짓이라 칸이 없고 상세도 회원가를 안 보인다.

## 후보와 계산 (두 금액 3,910원 · 3,920원이 모두 나와야 원인)
| 후보 | 코드에서 읽은 식으로 계산 | 3,910 | 3,920 | 판정 |
|---|---|---|---|---|
| ㉮ 장바구니는 10원 단위 반올림(`ROUND_HALF_UP`), 상세는 버림 | 상세: 4,350×(100−10)//100 = 3,915 → 3,915−5 = **3,910**. 장바구니: 4,350×0.9 = 3,915.0 → 10원 단위 반올림 → **3,920** | O | O | 원인 |
| ㉯ 0.9 부동소수점 오차만으로 갈라짐 | 4,350×0.9가 3,915.0 이상이면 반올림해도 3,920이고, 미만이면 반올림 결과가 3,910이 되어 3,920이 안 나온다. 3,920이 나오므로 오차가 원인이 아니다 | 상세만 | 다른 이유 필요 | 버림(원인이 아니라 ㉮의 결과를 설명 못 함) |
| ㉰ 설정값이 화면마다 다르다 | 설정은 하나(10), 목록 · 상세 모두 3,910 | O | X | 버림 |
| ㉱ 세션 등급이 화면마다 다르다 | 배너 · 장바구니 제목 모두 골드로 표시 | O | X | 버림 |

같은 원인(㉮, 식이 흩어져 있음)으로 나머지도 설명된다.
- 장바구니 합계: 3,920×2 = 7,840원(P3 식은 맞고 단가가 틀림). 규칙 값은 3,910×2 = 7,820원.
- 주문 완료 7,820원: 주문 식(`:92`)은 int()로 3,915를 얻고 `//10*10`으로 3,910, ×2 = 7,820 → 규칙과 같음. 그래서 한 고객이 장바구니 7,840원을 보고 7,820원을 결제한다.
- 목록 3,910원 · 상세 3,910원 · 배너 「10% 할인」은 지금 설정 10%에서 규칙과 같다. 단 배너는 설정이 아니라 글자라서 15%로 바꾸면 따라가지 않는다.
- 15%로 덮어쓴 측정(`measure-repro.json` `screens_15`): 목록 3,690 · 상세 3,690(설정 따름), 장바구니 4,350×0.9 = 3,915 → 3,920, 주문 3,910, 배너 10% → 5곳 중 2곳만 따름. 코드 식과 모두 맞는다.

## 할인율을 15%로 바꾸려면 지금 코드로 몇 곳인가
(`catalog/` · `bakery/` · `templates/` · `reservations/`를 grep으로 찾음. 테스트 · harness · docs는 제외)

| 구분 | 위치 | 고쳐야 하나 |
|---|---|---|
| 값이 정의된 곳(1) | `bakery/settings.py:69` | 값만 15로(운영팀이 바꾼다, 제약 3) |
| 설정을 읽는 곳(2) | `catalog/shop_views.py:17`(상세) · `catalog/templatetags/member.py:16`(목록) | 아니오(자동으로 따라간다) |
| 값을 직접 적어 둔 곳(3) | `catalog/shop_views.py:70`(장바구니 `0.9`) · `catalog/shop_views.py:92`(주문 `0.9`) · `templates/partials/header_extra.html:11`(문구 「골드 회원 10% 할인」) | 예 |
| (참고) 주석 | `catalog/shop_views.py:69` · `:92` 끝의 「10%」 설명 글 | 동작에는 영향 없음 |

→ 15%로 바꾸려면 값 1곳 + 직접 적은 3곳 = **4곳**(하네스 측정 「15%로 바꿀 곳 4」와 같다). 고쳐야 할 코드 · 템플릿은 3곳이고, 이 중 장바구니 · 주문 둘은 끝자리 처리까지 제각각이라 15%로 바꿔도 금액이 규칙과 다르다. 설정을 읽는 곳 2곳은 따라가지만 읽는 식이 한 벌이 아니다(상세 · 목록이 같은 식을 두 번 적은 것). 「완료 조건」은 4곳이 아니라 설정 1곳이 되어야 한다.

## 고칠 방법 두 가지
| | 방법 A: 계산을 한 곳에 모은다(추천) | 방법 B: 뷰 식만 맞춘다 |
|---|---|---|
| 내용 | 새 `catalog/pricing.py`에 「할인율 읽기 + 할인 + 10원 미만 버림」 함수를 둔다. 상세 · 장바구니 · 주문(`shop_views.py`)과 목록 필터(`member.py`)가 그것을 부른다. `context_processors.py`가 같은 곳의 할인율을 넘기고 `header_extra.html`은 `골드 회원 {{ 값 }}% 할인`으로 쓴다 | 장바구니 `:70`과 주문 `:92`의 식을 상세와 같은 식으로 고치고, 배너만 설정에서 읽게 한다 |
| 바꿀 파일 수 | 5(새 1 · 기존 4) | 3(`shop_views.py` · `context_processors.py` · `header_extra.html`) |
| 값이 갈라질 위험 | 계산이 한 벌이라 낮다 | 같은 식이 세 곳(상세 · 장바구니 · 주문)에 남아 다시 갈라진다 |
| 제약 1(설정 한 곳) | 설정 참조 1곳 | 설정 참조 3곳 이상 |
| 제약 2(화면 코드에 숫자 · 끝자리 규칙 직접 적지 않음) | 뷰 · 템플릿에 숫자 · 끝자리 처리가 없다 | 뷰에 `% 10`이 남는다(어긋남) |
| 제약 3 · 4(설정값 · 금액 형식) | 지킨다(설정 안 바꿈, `won` 필터 · 화면 구성 그대로) | 지킨다 |
| 하네스 | `harness/problems/p2_member_price.py`의 `APP_CODE` 목록에 `catalog/pricing.py`가 이미 들어 있다 | 해당 없음 |

추천: **방법 A**. 스킬의 「바꾸는 파일이 적은 쪽 추천」 기준으로는 B가 적지만(3개 대 5개), B는 제약 2를 어기고 계산식이 세 벌 남아 같은 문제가 되풀이된다. 제약 충족과 갈라질 위험에서 A가 앞서 A를 추천한다. 파일 수 기준을 우선할지는 사람이 판단한다.

## 바꿀 파일
`catalog/pricing.py`(새 파일) · `catalog/shop_views.py` · `catalog/templatetags/member.py` · `catalog/context_processors.py` · `templates/partials/header_extra.html`

## 건드리지 않을 파일
`bakery/settings.py`(제약 3, 설정값은 운영팀 몫) · `catalog/views.py` · `catalog/models.py` · `catalog/urls.py` · `templates/catalog/product_list.html` · `product_detail.html` · `cart.html` · `order_complete.html`(값을 읽어 보여 줄 뿐이고 필터 이름 · 변수 이름이 그대로다) · `templates/base.html` · `templates/partials/nav_extra.html` · `reservations/` 전체 · `catalog/tests/` · `harness/` · `catalog/seeding.py` · `bakery/diagnostics.py`

## 함께 영향받는 화면
- 상품 목록 `/products/` 회원가 칸 · 상품 상세 `/products/<slug>/` · 장바구니 `/cart/` · 주문 완료 `/order/<번호>/`(주문 때 저장하는 값).
- 모든 화면의 머리글: `catalog/context_processors.py:member`는 `base.html` → `header_extra.html`(등급 선택 · 배너)과 `nav_extra.html`(장바구니 개수), `product_list.html` · `product_detail.html` · `cart.html`의 회원 등급 글자가 함께 쓴다. 문제 3의 예약 화면도 같은 머리글을 쓴다.
- 문제 1의 파일과 겹침: `shop_views.py:product_detail`은 문제 1의 「상품 상세의 별점」(F-CATALOG-008)도 실행하고, `member.py`는 목록 화면(F-CATALOG-001~010)의 회원가 칸에 쓰인다(상세 · 목록의 회원가 줄만 바꾼다).

## 영향을 받는 기능과 지킬 기능 후보
- P1 일반 등급 정가 · P2 골드 회원가 · P3 줄 금액과 합계 · P4 배너 할인율 · C1 장바구니 단가 = 상세 회원가 · G1 설정만 바꾸면 다섯 화면이 따라감 · G2 설정 참조 1곳 · 하드코딩 0곳.
- `notes/keep-2.md`에 없는 기능(지켜야 한다): ① 머리글 회원 등급 선택 상자가 현재 등급을 선택해 보여 주는 것 · 등급을 적용하면 바뀌는 것(`header_extra.html:2-10`, `shop_views.py:set_tier`) ② 일반 등급에는 배너가 없는 것(`header_extra.html:11`) ③ 머리글의 장바구니 개수(`nav_extra.html:1`, `context_processors.py:12`) ④ 회원가 칸 · 회원가는 일반 등급에서는 보이지 않는 것(`show_member_price`, `product_list.html:14·22`, `product_detail.html:9`) ⑤ 장바구니 제목의 「(골드 회원)」(`cart.html:5`). keep-2.md에는 지금 P1 예시 한 줄만 있다(P2~P4 · C1 · G1 · G2는 3단계에서 정한다).

## 추측 · 막힌 것
- 4,350×0.9의 부동소수점 값(3,915.0인지)은 실행해 보지 않았다. 장바구니가 3,920으로 나온다는 측정값에서 3,915.0 이상임을 추정했다(추측).
- 막힌 것 없음.
