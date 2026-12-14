"""문제 1 상품 목록 — 지킬 기능(회귀 테스트). 고치기 전후 모두 통과해야 한다.

맞다고 볼 값은 docs/rules-1.md의 업무 규칙으로 계산한 값이다. 화면에 보이는 글자로만 확인한다.
"""

import re

from django.test import TestCase

from catalog.models import Review, Stock
from catalog.tests.factories import make_category, make_product, make_products, make_store
from catalog.tests.pages import by_name, names, read_rows

DETAIL_RATING = re.compile(r"<h2>리뷰\s*<span[^>]*>(.*?)</span>", re.S)


def list_rows(client, url="/products/"):
    return read_rows(client.get(url).content)


def detail_rating(client, slug):
    html = client.get(f"/products/{slug}/").content.decode("utf-8")
    return " ".join(DETAIL_RATING.search(html).group(1).split())


class ProductListFeatureTests(TestCase):
    def setUp(self):
        self.cake = make_category("케이크", "cake", display_order=1)
        self.open1 = make_store("본점")
        self.open2 = make_store("강남점")
        self.closed = make_store("수원점", is_open=False)

    def one_row(self, product):
        return by_name(list_rows(self.client))[product.name]

    # --- R1 ---

    # 판매 중인 상품만 목록에 보인다
    def test_r1_only_active_products_are_listed(self):
        for i in range(5):
            make_product(f"판매 {i}", self.cake)
        make_product("판매 중지 빵", self.cake, is_active=False)
        rows = list_rows(self.client)
        self.assertEqual(len(rows), 5, f"판매 중 5개 + 판매 중지 1개 → 목록 {len(rows)}줄(기대 5줄)")
        self.assertNotIn("판매 중지 빵", names(rows))

    # 판매 중인 상품만 목록에 보인다
    def test_r1_inactive_hidden_in_category_filter_too(self):
        make_product("판매 케이크", self.cake)
        make_product("중지 케이크", self.cake, is_active=False)
        rows = list_rows(self.client, "/products/?category=cake")
        self.assertEqual(names(rows), ["판매 케이크"], f"종류 선택 목록 → {names(rows)}")

    # --- R2 ---

    # 종류 순서대로, 같은 종류 안에서는 상품명 가나다순으로 나열한다
    def test_r2_category_order_then_name_order(self):
        bread = make_category("식빵", "bread", display_order=2)
        # 종류 순서 · 이름순과 다르게 등록한다
        make_product("우유 식빵", bread)
        make_product("호두 롤", self.cake)
        make_product("녹차 롤", self.cake)
        self.assertEqual(
            names(list_rows(self.client)), ["녹차 롤", "호두 롤", "우유 식빵"],
            "케이크(1) 호두 롤·녹차 롤 / 식빵(2) 우유 식빵 → 녹차 롤, 호두 롤, 우유 식빵",
        )

    # 종류 순서대로, 같은 종류 안에서는 상품명 가나다순으로 나열한다
    def test_r2_name_order_holds_in_category_filter(self):
        bread = make_category("식빵", "bread", display_order=2)
        make_product("우유 식빵", bread)
        make_product("호두 롤", self.cake)
        make_product("녹차 롤", self.cake)
        rows = list_rows(self.client, "/products/?category=cake")
        self.assertEqual(names(rows), ["녹차 롤", "호두 롤"], f"케이크만 고른 목록 → {names(rows)}(기대 녹차 롤, 호두 롤)")

    # --- R3 ---

    # 주요 재료는 가나다순으로 3개까지 보이고, 더 있으면 「외 N개」로 줄인다
    def test_r3_three_ingredients_all_shown(self):
        p = make_product("재료3", self.cake, ingredients=["호두", "버터", "밀가루"])
        self.assertEqual(self.one_row(p)["ingredients"], "밀가루, 버터, 호두", "재료 3개 → 3개 모두(가나다순)")

    # 주요 재료는 가나다순으로 3개까지 보이고, 더 있으면 「외 N개」로 줄인다
    def test_r3_four_ingredients_shows_three_and_rest_count(self):
        p = make_product("재료4", self.cake, ingredients=["호두", "버터", "밀가루", "설탕"])
        self.assertEqual(self.one_row(p)["ingredients"], "밀가루, 버터, 설탕 외 1개", "재료 4개 → 3개 + 외 1개")

    # 주요 재료는 가나다순으로 3개까지 보이고, 더 있으면 「외 N개」로 줄인다
    def test_r3_ingredients_sorted_by_name_not_insertion(self):
        p = make_product("재료5", self.cake, ingredients=["호두", "버터", "밀가루", "설탕", "달걀"])
        self.assertEqual(
            self.one_row(p)["ingredients"], "달걀, 밀가루, 버터 외 2개",
            "넣은 순서(호두, 버터, 밀가루, 설탕, 달걀)와 달리 가나다순",
        )

    # 주요 재료는 가나다순으로 3개까지 보이고, 더 있으면 「외 N개」로 줄인다
    def test_r3_each_product_shows_only_its_own_ingredients(self):
        # 재료 「버터」를 여러 상품이 함께 쓴다. 상품끼리 재료가 섞이면 안 된다
        a = make_product("재료A", self.cake, ingredients=["호두", "버터", "밀가루", "설탕"])
        b = make_product("재료B", self.cake, ingredients=["달걀", "버터"])
        c = make_product("재료C", self.cake)
        rows = by_name(list_rows(self.client))
        self.assertEqual(rows[a.name]["ingredients"], "밀가루, 버터, 설탕 외 1개")
        self.assertEqual(rows[b.name]["ingredients"], "달걀, 버터", "재료 2개 → 2개 모두(다른 상품 재료가 섞이지 않는다)")
        self.assertEqual(rows[c.name]["ingredients"], "", "재료 0개 → 빈 칸")

    # --- R4 ---

    # 재고는 영업 중인 매장만 더하고, 0이면 「품절」로 보인다
    def test_r4_sum_counts_open_stores_only(self):
        # 리뷰도 함께 넣어, 재고 합이 리뷰 수만큼 부풀려지는 실수도 잡는다
        p = make_product("재고합", self.cake, stocks=[(self.open1, 3), (self.open2, 4), (self.closed, 10)], reviews=[4, 5, 3])
        self.assertEqual(self.one_row(p)["stock"], "7개", "본점 3 + 강남점 4 + 수원점(휴업) 10 → 7개")

    # 재고는 영업 중인 매장만 더하고, 0이면 「품절」로 보인다
    def test_r4_only_closed_store_stock_is_soldout(self):
        p = make_product("휴업만", self.cake, stocks=[(self.closed, 5)])
        self.assertEqual(self.one_row(p)["stock"], "품절", "영업 매장 재고 없음 + 휴업 매장 5개 → 품절")

    # 재고는 영업 중인 매장만 더하고, 0이면 「품절」로 보인다
    def test_r4_zero_is_soldout_and_one_is_one(self):
        zero = make_product("재고0", self.cake, stocks=[(self.open1, 0)])
        one = make_product("재고1", self.cake, stocks=[(self.open1, 1)])
        rows = by_name(list_rows(self.client))
        self.assertEqual(rows[zero.name]["stock"], "품절", "영업 매장 재고 0개 → 품절")
        self.assertEqual(rows[one.name]["stock"], "1개", "영업 매장 재고 1개 → 1개")

    # 재고는 영업 중인 매장만 더하고, 0이면 「품절」로 보인다
    def test_r4_product_without_any_stock_row_is_soldout(self):
        none = make_product("재고행없음", self.cake)
        other = make_product("재고있음", self.cake, stocks=[(self.open1, 2)], reviews=[5])
        rows = by_name(list_rows(self.client))
        self.assertEqual(rows[none.name]["stock"], "품절", "재고 기록이 아예 없음 → 품절")
        self.assertEqual(rows[other.name]["stock"], "2개", "다른 상품의 재고는 섞이지 않는다 → 2개")

    # --- R5 ---

    # 별점은 숨김 리뷰를 뺀 평균과 리뷰 수로 보이고, 없으면 「리뷰 없음」이다
    def test_r5_average_excludes_hidden_and_rounds_half_up(self):
        p = make_product("별점", self.cake, reviews=[4, 4, 5, 4, (1, True)])
        self.assertEqual(self.one_row(p)["rating"], "4.3 (4)", "보이는 4·4·5·4 + 숨김 1 → 평균 4.25 → 4.3 (4)")

    # 별점은 숨김 리뷰를 뺀 평균과 리뷰 수로 보이고, 없으면 「리뷰 없음」이다
    def test_r5_just_below_half_rounds_down(self):
        p = make_product("별점아래", self.cake, reviews=[4, 4, 4, 4, 5])  # 21/5 = 4.2
        self.assertEqual(self.one_row(p)["rating"], "4.2 (5)", "4·4·4·4·5 → 평균 4.2 → 4.2 (5)")

    # 별점은 숨김 리뷰를 뺀 평균과 리뷰 수로 보이고, 없으면 「리뷰 없음」이다
    def test_r5_no_visible_review_and_single_review(self):
        none = make_product("리뷰0", self.cake)
        hidden_only = make_product("숨김만", self.cake, reviews=[(1, True)])
        single = make_product("리뷰1", self.cake, reviews=[5])
        rows = by_name(list_rows(self.client))
        self.assertEqual(rows[none.name]["rating"], "리뷰 없음", "리뷰 0개 → 리뷰 없음")
        self.assertEqual(rows[hidden_only.name]["rating"], "리뷰 없음", "숨김 리뷰만 1개 → 리뷰 없음")
        self.assertEqual(rows[single.name]["rating"], "5.0 (1)", "리뷰 1개(5점) → 5.0 (1)")

    # 별점은 숨김 리뷰를 뺀 평균과 리뷰 수로 보이고, 없으면 「리뷰 없음」이다
    def test_r5_exact_half_rounds_up_without_float_error(self):
        # 4점 13개 + 5점 7개 → 합 87, 20개 → 평균 4.35 (float로는 4.3499…라 4.3이 되기 쉽다)
        p = make_product("별점4.35", self.cake, reviews=[4] * 13 + [5] * 7)
        self.assertEqual(self.one_row(p)["rating"], "4.4 (20)", "(4×13 + 5×7) ÷ 20 = 4.35 → 4.4 (20)")

    # --- R6 ---

    # 상품명을 누르면 그 상품의 상세 화면으로 간다
    def test_r6_name_links_to_product_detail(self):
        p = make_product("링크 빵", self.cake, slug="cake-001")
        q = make_product("링크 롤", self.cake, slug="cake-002")
        rows = by_name(list_rows(self.client))
        self.assertEqual(rows[p.name]["href"], "/products/cake-001/")
        self.assertEqual(rows[q.name]["href"], "/products/cake-002/")
        self.assertEqual(self.client.get(rows[p.name]["href"]).status_code, 200, "링크를 따라가면 상세 화면이 열린다")

    # --- R7 ---

    # 재고 · 리뷰를 바꾸면 다음 요청에 바로 보인다
    def test_r7_stock_change_visible_on_next_request(self):
        p = make_product("바로반영", self.cake, stocks=[(self.open1, 3), (self.open2, 4)])
        self.assertEqual(self.one_row(p)["stock"], "7개")
        Stock.objects.filter(product=p, store=self.open1).update(quantity=8)
        self.assertEqual(self.one_row(p)["stock"], "12개", "본점 재고 3 → 8로 바꾼 뒤 새로 고침 → 12개(8 + 4)")

    # 재고 · 리뷰를 바꾸면 다음 요청에 바로 보인다
    def test_r7_review_change_visible_on_next_request(self):
        p = make_product("리뷰반영", self.cake, reviews=[4])
        self.assertEqual(self.one_row(p)["rating"], "4.0 (1)")
        Review.objects.create(product=p, rating=5)
        self.assertEqual(self.one_row(p)["rating"], "4.5 (2)", "리뷰 5점을 더한 뒤 새로 고침 → 4.5 (2)")
        Review.objects.filter(product=p, rating=5).update(is_hidden=True)
        self.assertEqual(self.one_row(p)["rating"], "4.0 (1)", "5점 리뷰를 숨긴 뒤 새로 고침 → 4.0 (1)")

    # 재고 · 리뷰를 바꾸면 다음 요청에 바로 보인다
    def test_r7_store_closing_visible_on_next_request(self):
        p = make_product("휴업반영", self.cake, stocks=[(self.open1, 3), (self.open2, 4)])
        self.assertEqual(self.one_row(p)["stock"], "7개")
        self.open2.is_open = False
        self.open2.save()
        self.assertEqual(self.one_row(p)["stock"], "3개", "강남점(4)을 휴업으로 바꾼 뒤 새로 고침 → 3개")

    # --- R8 ---

    # 상품 상세의 별점도 목록과 같게 보인다
    def test_r8_detail_rating_matches_list(self):
        with_reviews = make_product("상세별점", self.cake, reviews=[4, 4, 5, 4, (1, True)])
        no_reviews = make_product("상세없음", self.cake)
        rows = by_name(list_rows(self.client))
        self.assertEqual(detail_rating(self.client, with_reviews.slug), "4.3 (4)", "상세: 4·4·5·4 + 숨김 1 → 4.3 (4)")
        self.assertEqual(detail_rating(self.client, no_reviews.slug), "리뷰 없음", "상세: 리뷰 0개 → 리뷰 없음")
        self.assertEqual(rows[with_reviews.name]["rating"], detail_rating(self.client, with_reviews.slug))
        self.assertEqual(rows[no_reviews.name]["rating"], detail_rating(self.client, no_reviews.slug))

    # --- R9 ---

    # 판매 중인 상품을 한 화면에 모두 보인다(페이지를 나누지 않는다)
    def test_r9_all_active_products_on_one_screen(self):
        make_products(120, self.cake, [self.open1, self.open2, self.closed])
        make_product("판매 중지", self.cake, is_active=False)
        rows = list_rows(self.client)
        self.assertEqual(len(rows), 120, f"판매 중 120개 → 목록 {len(rows)}줄(기대 120줄, 페이지를 나누지 않는다)")
        filtered = list_rows(self.client, "/products/?category=cake")
        self.assertEqual(len(filtered), 120, f"종류 선택 목록 → {len(filtered)}줄(기대 120줄)")
