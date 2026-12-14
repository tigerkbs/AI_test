# 기능 · 코드 · 테스트 매핑

고친 파일에서 다시 돌릴 테스트를 바로 찾는 표다. 읽는 길: 바뀐 파일 → 「코드」 칸에서 찾는다 → 그 행의 테스트만 먼저 돌린다. 선별 규칙은 CLAUDE.md 「공통 규칙」, ID 규칙은 「이름 규칙」을 따른다.

- 열: 기능 ID | 기능 | 코드(파일:함수) | 테스트(ID → 이름) | 검증 기준 번호
- 테스트 칸은 `T-… → 테스트 이름`을 `<br>`로 이어 쓴다. 테스트 칸이 빈 행은 테스트를 만들기 전의 기능이다(ID 검사가 건너뛴다).
- 기능 번호(NNN)는 DOMAIN마다 따로 001부터 매기고, 같은 DOMAIN을 다른 문제가 쓰면 이어서 매긴다.
- 문제마다 절이 따로다. 문제 2 · 3의 행은 각 문제의 3단계(테스트)에서 채우고, 코드 칸의 바뀐 파일은 4단계(수정) 뒤에 고쳐 적는다.
- 문제 1은 ID 규칙을 도입하기 전(`baseline-1`)에 만든 테스트라 테스트 주석에 ID가 없다. 그래서 ID는 이 표에만 있다.

## 공용 코드 — 바뀌면 모든 화면이 영향을 받으므로 테스트를 전부 돌린다

| 코드 | 공용인 이유 |
|---|---|
| templates/base.html | 모든 화면의 뼈대(머리글 · 메뉴 · 본문 틀) |
| templates/partials/header_extra.html · templates/partials/nav_extra.html | 모든 화면의 머리글 안(등급 선택 · 배너 · 메뉴 추가 칸) |
| catalog/context_processors.py:member | 모든 화면에 회원 등급 · 장바구니 개수를 넘긴다 |
| bakery/settings.py · bakery/urls.py | 모든 화면의 설정 · 주소 |

## 문제 1 — 상품 목록

| 기능 ID | 기능 | 코드(파일:함수) | 테스트(ID → 이름) | 검증 기준 번호 |
|---|---|---|---|---|
| F-CATALOG-001 | 판매 중인 상품만 목록에 보인다 | catalog/views.py:product_list | T-CATALOG-001-FUNC-001 → test_r1_only_active_products_are_listed<br>T-CATALOG-001-FUNC-002 → test_r1_inactive_hidden_in_category_filter_too | R1 |
| F-CATALOG-002 | 종류 순서대로, 같은 종류 안에서는 상품명 가나다순으로 나열한다 | catalog/views.py:product_list | T-CATALOG-002-FUNC-001 → test_r2_category_order_then_name_order<br>T-CATALOG-002-FUNC-002 → test_r2_name_order_holds_in_category_filter | R2 |
| F-CATALOG-003 | 주요 재료는 가나다순 3개까지 보이고, 더 있으면 「외 N개」로 줄인다 | catalog/models.py:Product.ingredient_names · templates/catalog/product_list.html | T-CATALOG-003-FUNC-001 → test_r3_three_ingredients_all_shown<br>T-CATALOG-003-FUNC-002 → test_r3_four_ingredients_shows_three_and_rest_count<br>T-CATALOG-003-FUNC-003 → test_r3_ingredients_sorted_by_name_not_insertion<br>T-CATALOG-003-FUNC-004 → test_r3_each_product_shows_only_its_own_ingredients | R3 |
| F-CATALOG-004 | 재고는 영업 중인 매장만 더하고, 0이면 「품절」로 보인다 | catalog/models.py:Product.stock_total · templates/catalog/product_list.html | T-CATALOG-004-FUNC-001 → test_r4_sum_counts_open_stores_only<br>T-CATALOG-004-FUNC-002 → test_r4_only_closed_store_stock_is_soldout<br>T-CATALOG-004-FUNC-003 → test_r4_zero_is_soldout_and_one_is_one<br>T-CATALOG-004-FUNC-004 → test_r4_product_without_any_stock_row_is_soldout | R4 |
| F-CATALOG-005 | 별점은 숨김 리뷰를 뺀 평균과 리뷰 수로 보이고, 없으면 「리뷰 없음」이다 | catalog/models.py:Product.rating_summary · templates/catalog/product_list.html | T-CATALOG-005-FUNC-001 → test_r5_average_excludes_hidden_and_rounds_half_up<br>T-CATALOG-005-FUNC-002 → test_r5_just_below_half_rounds_down<br>T-CATALOG-005-FUNC-003 → test_r5_no_visible_review_and_single_review<br>T-CATALOG-005-FUNC-004 → test_r5_exact_half_rounds_up_without_float_error | R5 |
| F-CATALOG-006 | 상품명을 누르면 그 상품의 상세 화면으로 간다 | templates/catalog/product_list.html · catalog/urls.py · catalog/shop_views.py:product_detail | T-CATALOG-006-FUNC-001 → test_r6_name_links_to_product_detail | R6 |
| F-CATALOG-007 | 재고 · 리뷰를 바꾸면 다음 요청에 바로 보인다 | catalog/views.py:product_list · catalog/models.py:Product.stock_total · catalog/models.py:Product.rating_summary | T-CATALOG-007-FUNC-001 → test_r7_stock_change_visible_on_next_request<br>T-CATALOG-007-FUNC-002 → test_r7_review_change_visible_on_next_request<br>T-CATALOG-007-FUNC-003 → test_r7_store_closing_visible_on_next_request | R7 |
| F-CATALOG-008 | 상품 상세의 별점도 목록과 같게 보인다 | catalog/shop_views.py:product_detail · templates/catalog/product_detail.html · catalog/models.py:Product.rating_summary | T-CATALOG-008-FUNC-001 → test_r8_detail_rating_matches_list | R8 |
| F-CATALOG-009 | 판매 중인 상품을 한 화면에 모두 보인다(페이지를 나누지 않는다) | catalog/views.py:product_list | T-CATALOG-009-FUNC-001 → test_r9_all_active_products_on_one_screen | R9 |
| F-CATALOG-010 | 목록을 여는 쿼리 수가 상품 수와 무관하다 | catalog/views.py:product_list · catalog/models.py:Product.ingredient_names · catalog/models.py:Product.stock_total · catalog/models.py:Product.rating_summary · templates/catalog/product_list.html | T-CATALOG-010-REG-001 → test_g1_query_count_does_not_grow_with_product_count | G1 |

## 문제 2 — 골드 회원 금액

2단계(원인 분석)에서 기능 · 코드 칸을 채웠다. 테스트 칸은 3단계에서 채운다. 코드 칸은 수정 전 기준이다 — 추천안대로 4단계에 새 파일 `catalog/pricing.py`를 만들면 여기에 적고, 모든 화면이 실행하면 「공용」으로 표시한다. 「(공용)」은 위 「공용 코드」 절의 파일이다.

| 기능 ID | 기능 | 코드(파일:함수) | 테스트(ID → 이름) | 검증 기준 번호 |
|---|---|---|---|---|
| F-PRICING-001 | 일반 등급에는 모든 화면에서 정가가 보인다 | catalog/shop_views.py:product_detail · catalog/shop_views.py:cart_view · catalog/shop_views.py:order_create · catalog/templatetags/member.py:member_price · templates/catalog/product_list.html | T-PRICING-001-FUNC-001 → test_p1_basic_sees_list_price_on_every_screen<br>T-PRICING-001-FUNC-002 → test_p1_same_product_is_list_price_for_basic_and_member_price_for_gold<br>T-PRICING-001-FUNC-003 → test_p1_basic_hides_member_price_but_gold_shows_it | P1 |
| F-PRICING-002 | 골드 회원가는 정가에서 할인율만큼 깎고 10원 미만을 버린 값이다 | catalog/shop_views.py:product_detail · catalog/shop_views.py:cart_view · catalog/shop_views.py:order_create · catalog/templatetags/member.py:member_price | T-PRICING-002-FUNC-001 → test_p2_gold_price_is_discounted_and_floored | P2 |
| F-PRICING-003 | 줄 금액은 단가 × 수량이고, 합계는 줄 금액을 더한 값이다 | catalog/shop_views.py:cart_view · catalog/shop_views.py:order_create · catalog/shop_views.py:order_complete · templates/catalog/cart.html · templates/catalog/order_complete.html | T-PRICING-003-FUNC-001 → test_p3_gold_order_line_is_unit_times_quantity<br>T-PRICING-003-FUNC-002 → test_p3_gold_order_total_is_sum_of_lines<br>T-PRICING-003-FUNC-003 → test_p3_cart_lines_and_total_follow_shown_unit_price | P3 |
| F-PRICING-004 | 헤더 배너의 할인율은 실제로 적용하는 할인율과 같다 | templates/partials/header_extra.html (공용) · catalog/context_processors.py:member (공용) | T-PRICING-004-FUNC-001 → test_p4_banner_shows_applied_rate_on_every_screen | P4 |
| F-PRICING-005 | 장바구니 단가도 상세 화면의 회원가와 같다 | catalog/shop_views.py:cart_view · catalog/shop_views.py:order_create · catalog/shop_views.py:product_detail | T-PRICING-005-REG-001 → test_c1_cart_unit_equals_detail_member_price | C1 |
| F-PRICING-006 | 할인율 설정만 바꾸면 다섯 화면이 모두 따라간다 | catalog/shop_views.py:product_detail · catalog/shop_views.py:cart_view · catalog/shop_views.py:order_create · catalog/templatetags/member.py:member_price · catalog/context_processors.py:member (공용) · templates/partials/header_extra.html (공용) | T-PRICING-006-REG-001 → test_g1_changing_only_the_setting_moves_all_five_screens | G1 |
| F-PRICING-007 | 할인율은 설정 한 곳에서만 읽고, 화면 코드에 숫자를 적지 않는다 | catalog/shop_views.py · catalog/templatetags/member.py · catalog/context_processors.py (공용) · templates/partials/header_extra.html (공용) | T-PRICING-007-REG-001 → test_g2_rate_is_read_in_one_place_and_never_written_in_screen_code | G2 |
| F-COMMON-001 | 머리글의 회원 등급 선택은 현재 등급을 선택해 보여 주고, 「적용」을 누르면 등급이 바뀌고 보던 화면으로 돌아온다 | templates/partials/header_extra.html (공용) · catalog/context_processors.py:member (공용) · catalog/shop_views.py:set_tier | T-COMMON-001-FUNC-001 → test_h1_tier_select_shows_current_and_apply_returns_to_page | H1 |
| F-COMMON-002 | 머리글의 장바구니 개수는 담은 수량의 합이다 | templates/partials/nav_extra.html (공용) · catalog/context_processors.py:member (공용) · catalog/shop_views.py:cart_add · catalog/shop_views.py:cart_clear | T-COMMON-002-FUNC-001 → test_h2_header_cart_count_is_sum_of_quantities | H2 |
| F-COMMON-003 | 장바구니 제목에 지금 회원 등급이 보인다 | templates/catalog/cart.html · catalog/context_processors.py:member (공용) | T-COMMON-003-FUNC-001 → test_h3_cart_title_shows_current_tier | H3 |

머리글 · 장바구니 개수 · 장바구니 제목은 업무 규칙이 없는 공통 기능이라 DOMAIN이 COMMON이다(문제 2 담당 파일을 바꿀 때 함께 영향받는다. `notes/analysis-2.md`). 위 세 행은 문제 2 절에 두지만 COMMON 번호는 001부터 따로 매긴다.

## 문제 3 — 픽업 예약

2단계(원인 분석)에서 기능 · 코드 칸을 채웠다. 테스트 칸은 3단계에서 채운다.

| 기능 ID | 기능 | 코드(파일:함수) | 테스트(ID → 이름) | 검증 기준 번호 |
|---|---|---|---|---|
| F-PICKUP-001 | 규칙을 모두 지킨 예약은 받고, 예약 1건과 매장 알림 1건을 저장한다 | reservations/views.py:reservation_new · reservations/models.py:Reservation · reservations/models.py:Notification | T-PICKUP-001-FUNC-001 → test_ok_valid_reservation_is_saved_with_one_notification | OK |
| F-PICKUP-002 | 픽업 시각은 영업시간 안, 마감 30분 전까지만 받는다 | reservations/views.py:reservation_new | T-PICKUP-002-FUNC-001 → test_rp2_pickup_time_within_hours_until_30_minutes_before_close | RP2 |
| F-PICKUP-003 | 픽업은 지금부터 2시간 뒤부터 받는다 | reservations/views.py:reservation_new | T-PICKUP-003-FUNC-001 → test_rp3_pickup_from_two_hours_later | RP3 |
| F-PICKUP-004 | 픽업 날짜는 오늘부터 7일 이내만 받는다 | reservations/views.py:reservation_new | T-PICKUP-004-FUNC-001 → test_rp4_pickup_date_within_seven_days | RP4 |
| F-PICKUP-005 | 한 번에 1~10개만 받는다 | reservations/views.py:reservation_new | T-PICKUP-005-FUNC-001 → test_rp5_quantity_one_to_ten | RP5 |
| F-PICKUP-006 | 같은 시각에 몰린 예약이 하루 한도를 넘으면 남은 수량을 안내하고 거절한다 | reservations/views.py:reservation_new | T-PICKUP-006-FUNC-001 → test_rp6_same_time_bookings_over_daily_limit_are_rejected<br>T-PICKUP-006-FUNC-002 → test_rp6_product_without_limit_row_uses_default_limit_20 | RP6 |
| F-PICKUP-007 | 여러 규칙을 함께 어기면 우선순위가 가장 높은 안내 하나만 보인다 | reservations/views.py:reservation_new | T-PICKUP-007-FUNC-001 → test_prio_highest_priority_message_only | PRIO |
| F-PICKUP-008 | 휴무 요일에는 거절하고, 휴무가 아닌 요일에는 받는다 | reservations/views.py:reservation_new | T-PICKUP-008-REG-001 → test_c1_closed_weekday_rejected_and_other_days_accepted<br>T-PICKUP-008-REG-002 → test_c1_closed_day_has_priority_between_date_range_and_hours | C1 |
| F-PICKUP-009 | 하루 한도는 시각이 달라도 그날 합계로 센다 | reservations/views.py:reservation_new | T-PICKUP-009-REG-001 → test_c2_daily_limit_sums_bookings_of_the_same_day | C2 |
| F-PICKUP-010 | 거절하면 예약과 매장 알림을 하나도 저장하지 않는다 | reservations/views.py:reservation_new | T-PICKUP-010-FUNC-001 → test_s1_rejection_saves_no_reservation_and_no_notification | S1 |

「예약 현황」 표(`reservations/status.py:daily_status`)를 지킬 기능으로 따로 세울지는 사람이 정한다(현재 검증 기준 표에는 없다). 세운다면 F-PICKUP-011로 이어 매긴다.
