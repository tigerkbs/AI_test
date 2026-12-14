"""문제 2 회원가 — 지킬 기능(회귀 테스트). 고치기 전후 모두 통과해야 한다.

맞다고 볼 값은 docs/rules-2.md의 업무 규칙으로 계산한 값이다. 화면에 보이는 글자로만 확인한다.
운영 설정이 나중에 바뀌어도 규칙값이 흔들리지 않게, 이 파일의 테스트는 할인율을 10%로 덮어쓰고 돌린다.

장바구니 단가(골드, 정가 4,350원)는 지금 알려진 버그가 있는 값이라 이 파일에서 확인하지 않는다 — 재현 테스트 C1이 맡는다.
"""

import re

from django.test import TestCase, override_settings

from catalog.tests.factories import make_category, make_product
from catalog.tests.pages import read_rows
from catalog.tests.pricing_flow import _rows, _text, screen_prices, set_tier

RATE_10 = {"basic": 0, "gold": 10}


def won(text):
    return int(text.replace(",", "").replace("원", ""))


def shop(client, tier, items):
    """등급을 고르고 (상품 slug, 수량) 목록을 담아 장바구니와 주문 완료 화면의 표를 읽는다(여러 상품 주문용)."""
    set_tier(client, tier)
    client.post("/cart/clear/")
    for slug, quantity in items:
        client.post(f"/cart/add/{slug}/", {"quantity": quantity})
    cart = client.get("/cart/").content.decode("utf-8")
    order = client.post("/order/", follow=True).content.decode("utf-8")
    return {
        "cart_rows": {r["slug"]: r for r in _rows(cart, "data-line")},
        "cart_total": _text(cart, "cart-total"),
        "order_rows": {r["slug"]: r for r in _rows(order, "data-line")},
        "order_total": _text(order, "order-total"),
    }


@override_settings(MEMBER_DISCOUNT_RATES=RATE_10)
class MemberPriceFeatureTests(TestCase):
    def setUp(self):
        self.cat = make_category("식빵", "bread")

    def product(self, price):
        slug = f"p{price}"
        return make_product(f"빵 {price}", self.cat, price=price, slug=slug).slug

    # --- P1 ---

    # 기능: 일반 등급에는 모든 화면에서 정가가 보인다 (P1) · F-PRICING-001 · T-PRICING-001-FUNC-001
    def test_p1_basic_sees_list_price_on_every_screen(self):
        # 정답 데이터셋: (정가, 수량, 목록 · 상세 · 장바구니 단가 · 주문 단가, 줄 금액, 배너)
        rows = [(4350, 2, "4,350원", "8,700원"), (2995, 3, "2,995원", "8,985원")]
        for price, quantity, shown, line in rows:
            with self.subTest(price=price, quantity=quantity):
                slug = self.product(price)  # Given: 정가별 상품
                seen = screen_prices(self.client, slug, quantity=quantity, tier="basic")  # When: 일반 등급으로 화면을 연다
                for screen in ("list", "detail", "cart_unit", "order_unit"):  # Then: 다섯 곳에 정가
                    self.assertEqual(seen[screen], shown, f"일반 정가 {price}원 → {screen} {seen[screen]}(기대 {shown})")
                self.assertEqual(seen["cart_line"], line, f"일반 정가 {price}원 × {quantity} → 장바구니 줄 금액 {seen['cart_line']}(기대 {line})")
                self.assertEqual(seen["order_total"], line, f"일반 정가 {price}원 × {quantity} → 주문 금액 {seen['order_total']}(기대 {line})")
                self.assertEqual(seen["banner"], "", f"일반 등급 → 배너 「{seen['banner']}」(기대: 배너 없음)")

    # 기능: 일반 등급에는 모든 화면에서 정가가 보인다 (P1) · F-PRICING-001 · T-PRICING-001-FUNC-002
    def test_p1_same_product_is_list_price_for_basic_and_member_price_for_gold(self):
        slug = self.product(4350)  # Given: 정가 4,350원 상품 하나
        for tier, shown in [("basic", "4,350원"), ("gold", "3,910원")]:  # 정답 데이터셋: 같은 상품 일반 → 4,350원 · 골드 → 3,910원
            with self.subTest(tier=tier):
                seen = screen_prices(self.client, slug, quantity=1, tier=tier)  # When
                # Then: 장바구니 단가는 골드에서 알려진 버그가 있어 C1이 맡는다 → 목록 · 상세 · 주문 단가만 본다
                for screen in ("list", "detail", "order_unit"):
                    self.assertEqual(seen[screen], shown, f"{tier} 등급 정가 4,350원 → {screen} {seen[screen]}(기대 {shown})")

    # 기능: 일반 등급에는 모든 화면에서 정가가 보인다 (P1) · F-PRICING-001 · T-PRICING-001-FUNC-003
    def test_p1_basic_hides_member_price_but_gold_shows_it(self):
        slug = self.product(4350)  # Given
        for tier, has_column in [("basic", False), ("gold", True)]:
            with self.subTest(tier=tier):
                set_tier(self.client, tier)  # When
                row = next(r for r in read_rows(self.client.get("/products/").content) if r["slug"] == slug)
                detail = self.client.get(f"/products/{slug}/").content.decode("utf-8")
                # Then: 일반 등급에는 회원가 칸 · 회원가가 없고, 골드에는 있다
                in_list, in_detail = "member_price" in row, 'id="member-price"' in detail
                self.assertEqual(in_list, has_column, f"{tier} 등급 → 목록 회원가 칸 있음={in_list}(기대 {has_column})")
                self.assertEqual(in_detail, has_column, f"{tier} 등급 → 상세 회원가 있음={in_detail}(기대 {has_column})")

    # --- P2 ---

    # 기능: 골드 회원가는 정가에서 할인율만큼 깎고 10원 미만을 버린 값이다 (P2) · F-PRICING-002 · T-PRICING-002-FUNC-001
    def test_p2_gold_price_is_discounted_and_floored(self):
        # 정답 데이터셋: 4,350원(버릴 끝자리 있음: 3,915 → 3,910) · 5,000원(버릴 끝자리 없음: 4,500)
        # 장바구니 단가는 4,350원에서 알려진 버그가 있어(C1) 버릴 것이 없는 5,000원에서만 본다
        rows = [
            (4350, "3,910원", ("list", "detail", "order_unit")),
            (5000, "4,500원", ("list", "detail", "cart_unit", "order_unit")),
        ]
        for price, shown, screens in rows:
            with self.subTest(price=price):
                slug = self.product(price)  # Given
                seen = screen_prices(self.client, slug, quantity=1, tier="gold")  # When
                for screen in screens:  # Then
                    self.assertEqual(seen[screen], shown, f"골드 정가 {price}원 → {screen} {seen[screen]}(기대 {shown})")

    # --- P3 ---

    # 기능: 줄 금액은 단가 × 수량이고, 합계는 줄 금액을 더한 값이다 (P3) · F-PRICING-003 · T-PRICING-003-FUNC-001
    def test_p3_gold_order_line_is_unit_times_quantity(self):
        slug = self.product(4350)  # Given: 회원가 3,910원 상품
        seen = screen_prices(self.client, slug, quantity=2, tier="gold")  # When: 골드로 2개 주문
        self.assertEqual(seen["order_unit"], "3,910원", f"주문 단가 {seen['order_unit']}(기대 3,910원)")
        self.assertEqual(seen["order_total"], "7,820원", f"3,910원 × 2 → 주문 금액 {seen['order_total']}(기대 7,820원)")  # Then: 줄 금액 7,820원

    # 기능: 줄 금액은 단가 × 수량이고, 합계는 줄 금액을 더한 값이다 (P3) · F-PRICING-003 · T-PRICING-003-FUNC-002
    def test_p3_gold_order_total_is_sum_of_lines(self):
        a, b = self.product(4350), self.product(5000)  # Given: 회원가 3,910원 · 4,500원 상품
        result = shop(self.client, "gold", [(a, 2), (b, 1)])  # When: 3,910원 2개 + 4,500원 1개
        self.assertEqual(result["order_rows"][a]["line_total"], "7,820원", f"3,910원 × 2 → 줄 금액 {result['order_rows'][a]['line_total']}(기대 7,820원)")
        self.assertEqual(result["order_rows"][b]["line_total"], "4,500원", f"4,500원 × 1 → 줄 금액 {result['order_rows'][b]['line_total']}(기대 4,500원)")
        self.assertEqual(result["order_total"], "12,320원", f"7,820 + 4,500 → 주문 금액 {result['order_total']}(기대 12,320원)")  # Then

    # 기능: 줄 금액은 단가 × 수량이고, 합계는 줄 금액을 더한 값이다 (P3) · F-PRICING-003 · T-PRICING-003-FUNC-003
    def test_p3_cart_lines_and_total_follow_shown_unit_price(self):
        a, b = self.product(4350), self.product(5000)  # Given
        for tier in ("basic", "gold"):
            with self.subTest(tier=tier):
                result = shop(self.client, tier, [(a, 2), (b, 3)])  # When: 4,350원 2개 + 5,000원 3개
                lines = []
                for slug, quantity in [(a, 2), (b, 3)]:  # Then: 보이는 단가 × 수량 = 보이는 줄 금액
                    row = result["cart_rows"][slug]
                    expected = won(row["unit_price"]) * quantity
                    lines.append(won(row["line_total"]))
                    self.assertEqual(won(row["line_total"]), expected, f"{tier} 장바구니 {slug}: 단가 {row['unit_price']} × {quantity} → 줄 금액 {row['line_total']}(기대 {expected:,}원)")
                self.assertEqual(won(result["cart_total"]), sum(lines), f"{tier} 장바구니 합계 {result['cart_total']}(기대 줄 금액 합 {sum(lines):,}원)")

    # --- P4 ---

    # 기능: 헤더 배너의 할인율은 실제로 적용하는 할인율과 같다 (P4) · F-PRICING-004 · T-PRICING-004-FUNC-001
    def test_p4_banner_shows_applied_rate_on_every_screen(self):
        slug = self.product(4350)  # Given: 할인율 10%(클래스에서 덮어씀)인 골드 등급
        set_tier(self.client, "gold")
        for url in ("/products/", f"/products/{slug}/", "/cart/"):  # When: 머리글이 있는 화면들
            with self.subTest(url=url):
                html = self.client.get(url).content.decode("utf-8")
                banner = _text(html, "member-banner")
                self.assertEqual(banner, "골드 회원 10% 할인", f"할인율 10% 골드 {url} → 배너 「{banner}」(기대 「골드 회원 10% 할인」)")  # Then

    # --- H1 · H2 · H3 (머리글 · 장바구니 제목) ---

    def selected_tier(self, html):
        """머리글 회원 등급 선택 칸(id="tier-select")에서 선택된 항목의 글자를 읽는다."""
        select = re.search(r'id="tier-select"[^>]*>(.*?)</select>', html, flags=re.S)
        chosen = re.search(r"<option[^>]*\sselected[^>]*>(.*?)</option>", select.group(1), flags=re.S) if select else None
        return chosen.group(1).strip() if chosen else ""

    def apply_tier(self, client, tier, next_url):
        """머리글의 「적용」과 같은 요청: 등급과 보던 화면(next)을 보낸다. 돌려보내는 주소를 돌려준다."""
        response = client.post("/member/tier/", {"tier": tier, "next": next_url})
        return response.status_code, response.headers.get("Location", "")

    # 기능: 머리글의 회원 등급 선택은 현재 등급을 선택해 보여 주고, 「적용」을 누르면 등급이 바뀌고 보던 화면으로 돌아온다 (H1) · F-COMMON-001 · T-COMMON-001-FUNC-001
    def test_h1_tier_select_shows_current_and_apply_returns_to_page(self):
        slug = self.product(4350)  # Given: 상품 하나
        detail_url = f"/products/{slug}/"
        # 정답 데이터셋 한 줄 = subTest 한 행: (설명, 먼저 고른 등급들, 적용할 등급, 적용할 때 보던 화면, 돌아와 열 화면, 선택 칸 기대, 돌아올 주소 기대)
        rows = [
            ("등급을 고른 적 없이 목록을 연다", [], None, None, "/products/", "일반", None),
            ("목록에서 골드를 적용", [], "gold", "/products/", "/products/", "골드", "/products/"),
            ("상세에서 골드를 적용", [], "gold", detail_url, detail_url, "골드", detail_url),
            ("골드 상태에서 일반을 적용", ["gold"], "basic", "/products/", "/products/", "일반", "/products/"),
        ]
        for label, before, apply, from_url, open_url, shown, back in rows:
            with self.subTest(case=label):
                client = self.client_class()  # 행마다 새 방문자
                for tier in before:
                    set_tier(client, tier)
                if apply:
                    status, location = self.apply_tier(client, apply, from_url)  # When: 「적용」
                    self.assertEqual(status, 302, f"{label} → 적용 응답 {status}(기대 302)")
                    self.assertEqual(location, back, f"{label} → 돌아온 화면 {location}(기대 {back})")  # Then: 보던 화면으로
                html = client.get(open_url).content.decode("utf-8")  # When: 화면을 연다
                seen = self.selected_tier(html)
                self.assertEqual(seen, shown, f"{label} → 선택 칸 「{seen}」(기대 「{shown}」)")  # Then: 선택된 등급

    # 기능: 머리글의 장바구니 개수는 담은 수량의 합이다 (H2) · F-COMMON-002 · T-COMMON-002-FUNC-001
    def test_h2_header_cart_count_is_sum_of_quantities(self):
        a, b = self.product(4350), self.product(5000)  # Given: 상품 A · B
        # 정답 데이터셋 한 줄 = subTest 한 행: (설명, 담기 [(상품, 수량)], 비우기, 기대)
        rows = [
            ("아무것도 담지 않았다", [], False, "장바구니 (0)"),
            ("A 2개 담기", [(a, 2)], False, "장바구니 (2)"),
            ("A 2개 + B 1개", [(a, 2), (b, 1)], False, "장바구니 (3)"),
            ("담은 뒤 장바구니 비우기", [(a, 2), (b, 1)], True, "장바구니 (0)"),
        ]
        for label, adds, clear, shown in rows:
            with self.subTest(case=label):
                client = self.client_class()  # 행마다 새 방문자
                for slug, quantity in adds:  # When
                    client.post(f"/cart/add/{slug}/", {"quantity": quantity})
                if clear:
                    client.post("/cart/clear/")
                html = client.get("/products/").content.decode("utf-8")
                seen = _text(html, "nav-cart")
                self.assertEqual(seen, shown, f"{label} → 머리글 「{seen}」(기대 「{shown}」)")  # Then

    # 기능: 장바구니 제목에 지금 회원 등급이 보인다 (H3) · F-COMMON-003 · T-COMMON-003-FUNC-001
    def test_h3_cart_title_shows_current_tier(self):
        # 정답 데이터셋 한 줄 = subTest 한 행: (등급, 기대 제목) — 문구는 업무 규칙에 없고 사람이 keep-2.md에서 정했다
        rows = [("basic", "장바구니 (일반 회원)"), ("gold", "장바구니 (골드 회원)")]
        for tier, shown in rows:
            with self.subTest(tier=tier):
                client = self.client_class()
                set_tier(client, tier)  # Given: 등급
                html = client.get("/cart/").content.decode("utf-8")  # When: 장바구니를 연다
                title = re.search(r"<h1[^>]*>(.*?)</h1>", html, flags=re.S)
                seen = " ".join(re.sub(r"<[^>]+>", "", title.group(1)).split()) if title else ""
                self.assertEqual(seen, shown, f"{tier} 등급 장바구니 제목 「{seen}」(기대 「{shown}」)")  # Then
