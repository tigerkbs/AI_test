# 문제 1 원인 분석 — 상품 목록이 점점 느려진다

코드는 고치지 않고 읽기만 했다. 근거는 `파일:줄`로 적는다.

## 1. 왜 느린가 (원인)

요청을 따라간 길: `/products/` → `catalog/urls.py:9` → `catalog/views.py:27 product_list` → `templates/catalog/product_list.html` → `catalog/models.py`의 `Product` 속성.

- 뷰는 상품 쿼리 하나만 만들고(`catalog/views.py:29`) 종류 · 재료 · 재고 · 리뷰를 미리 가져오지 않는다.
- 템플릿이 상품 한 줄마다 관련 객체를 따로 읽어 쿼리가 나간다(N+1).

| 줄마다 읽는 곳 | 어디서 | 쿼리 |
|---|---|---|
| 종류 이름 `product.category.name` | `product_list.html:20` | 1 |
| 주요 재료 `ingredient_names` | `product_list.html:23` → `models.py:54` (`self.ingredients.order_by("name")`) | 1 |
| 재고 `stock_total` | `product_list.html:24` → `models.py:62` (`self.stocks.filter(...).aggregate`) | 1 |
| 별점 `rating_summary` | `product_list.html:27`에서 **두 번** 부른다(`리뷰 없음` 비교 + 출력) → `models.py:68` | 2 |
| **합계** | | **상품 1개당 5개** |

고정 쿼리: 상품 목록 1 + 종류 필터 칸 `category_nav()` 1(`views.py:37`) + 종류를 고른 경우 `get_object_or_404(Category)` 1(`views.py:33`).
`products|length`(`product_list.html:5`)는 같은 쿼리셋을 재사용해 추가 쿼리가 없고, `context_processors.member`는 세션만 읽는다(쿼리 없음).

### 계산 vs 측정

| 화면 | 계산 | 잰 값(`harness/results/1/measure-repro.json`) | 맞나 |
|---|---|---|---|
| 케이크(20개) | 5×20 + 3 = 103 | 103 | 맞음 |
| 식빵·하드빵(120개) | 5×120 + 3 = 603 | 603 | 맞음 |
| 전체(600개) | 5×600 + 2 = 3,002 | 3,002 | 맞음 |

세 숫자가 모두 일치하므로 원인으로 본다. 시간도 상품 수에 비례해 늘었다(108ms → 658ms → 3,367ms).

## 2. 어떻게 고칠까 — 두 방법 비교

| | A. 뷰에서 미리 가져오기 + 모델 속성이 가져온 값을 쓰기 | B. 뷰에서 DB 집계(annotate)로 계산해 템플릿이 그 값을 읽기 |
|---|---|---|
| 내용 | 뷰: `select_related("category")` + `prefetch_related`(재료 · 재고(+매장) · 리뷰). 모델: 세 속성이 `.all()`로 가져온 값을 파이썬에서 계산(정렬 · 영업 매장 합 · 숨김 제외 평균, 반올림은 지금 그대로 `ROUND_HALF_UP`) | 뷰: `annotate`로 재고 합 · 리뷰 합 · 개수를 계산, 재료는 prefetch. 템플릿: 새 이름의 값을 읽도록 고침 |
| 바꿀 파일 | `catalog/views.py` · `catalog/models.py` (**2개**) | `catalog/views.py` · `templates/catalog/product_list.html` · `catalog/models.py`(**3개**) |
| 쿼리 수 | 종류 포함 약 5~6개(상품 수와 무관) | 약 3~4개 |
| 화면 값 위험 | 속성 하나에 규칙이 그대로 남는다. 상세 화면도 같은 속성이라 값이 갈라지지 않는다 | 평균 반올림 규칙을 템플릿 · 뷰에 또 써야 해서 상세 화면 값과 갈라질 수 있다 |
| 제약 | 저장해 두지 않는다(제약 2), 한 화면에 모두 보인다(제약 1) — 지킨다 | 같음 |

**추천: A.** 바꾸는 파일이 적고, 규칙 계산이 모델 속성 한 곳에 남아 목록과 상세가 같은 값을 낸다. 쿼리는 약 5~6개로 G1 기준(8개 이하, 증가 0)을 만족한다. B는 쿼리가 조금 더 적지만 파일이 하나 늘고 반올림 규칙이 중복된다.

조심할 점: 모델 속성이 prefetch된 값(`.all()`)을 쓰게 바꾸면, prefetch 없이 부르는 곳(상품 상세)은 속성을 부를 때 쿼리 1~2개가 나간다(지금도 1개). 재고는 `stock.store`를 함께 가져오지 않으면 줄마다 다시 쿼리가 나가므로 prefetch에 `select_related("store")`가 필요하다.

## 3. 고치면 어디까지 영향이 가나

| 바꿀 코드 | 쓰는 곳 | 영향을 받는 화면 · 기능 |
|---|---|---|
| `views.py:product_list` | `catalog/urls.py:9` | 상품 목록 전체(전체 · `?category=` 목록) |
| `models.py:Product.ingredient_names` | `product_list.html:23` (다른 곳 없음) | 목록의 주요 재료 칸 (R3) |
| `models.py:Product.stock_total` | `product_list.html:24` (다른 곳 없음) | 목록의 재고 칸 (R4) |
| `models.py:Product.rating_summary` | `product_list.html:27`, **`product_detail.html:21`** | 목록의 별점 칸 (R5), **상품 상세의 리뷰 머리 별점 (R5)** |

- 함께 영향받는 화면: 상품 상세 `/products/<slug>/` (`rating_summary`를 같이 쓴다). `catalog/urls.py:10` · `catalog/shop_views.py`.
- 지킬 기능 후보(R1 · R2 · R6 · R7 포함): 판매 중지 제외(R1)와 정렬(R2)은 뷰의 쿼리셋을, 상품 상세 링크(R6)는 같은 템플릿 줄을, 바뀐 값이 바로 보이는 것(R7)은 prefetch가 요청마다 새로 가져오는지를 본다.
- `notes/keep-1.md`에 없는 기능(알림): **상품 상세에서 별점을 보여 주는 부분**. 체크리스트에는 예시 한 줄뿐이라 R1~R7 모두 아직 적혀 있지 않다. 상세의 별점도 테스트로 지켜야 한다.

## 건드리지 않을 파일

- `templates/catalog/product_list.html`: 속성 이름이 그대로라 고칠 필요가 없다(방법 A). 별점을 두 번 부르는 줄도 prefetch 뒤에는 쿼리가 없다.
- `catalog/shop_views.py` · `templates/catalog/product_detail.html`: 상세 화면 — 읽기만 한다.
- 회원가 칸(`show_member_price`)과 픽업 예약: 다른 요청(`notes/problems.md`).
- seed · `bakery/diagnostics.py` · `harness/` `.py` · 테스트 도구: 고치지 않는 파일.
