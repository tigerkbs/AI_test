"""문제 2 회원가 — 재현 테스트. 고치기 전에는 실패가 정상이고, 고친 뒤 통과해야 한다.

맞다고 볼 값은 docs/rules-2.md의 업무 규칙으로 계산한 값이다(지금 화면 값을 베끼지 않는다).
"""

from django.test import TestCase, override_settings

from catalog.tests.factories import make_category, make_product
from catalog.tests.pricing_flow import screen_prices
from harness.problems.p2_member_price import EXPECTED_15, describe_follow, follow_report, source_report


class MemberPriceProblemTests(TestCase):
    def setUp(self):
        # 호두 깜빠뉴 정가 4,350원: 골드 10% → 4,350 × 90 ÷ 100 = 3,915 → 10원 미만 버림 → 3,910원
        make_product("호두 깜빠뉴", make_category("하드빵", "hard"), price=4350, slug="walnut-campagne")

    # 기능: 장바구니 단가도 상세 화면의 회원가와 같다 (C1) · F-PRICING-005 · T-PRICING-005-REG-001
    @override_settings(MEMBER_DISCOUNT_RATES={"basic": 0, "gold": 10})
    def test_c1_cart_unit_equals_detail_member_price(self):
        seen = screen_prices(self.client, "walnut-campagne", quantity=2, tier="gold")  # Given · When: 골드, 2개
        self.assertEqual(seen["detail"], "3,910원", f"상세 회원가 {seen['detail']}(기대 3,910원)")  # Then: 규칙 값
        self.assertEqual(seen["cart_unit"], seen["detail"], f"장바구니 단가 {seen['cart_unit']} ≠ 상세 회원가 {seen['detail']}")
        self.assertEqual(seen["cart_total"], seen["order_total"], f"장바구니 합계 {seen['cart_total']} ≠ 주문 금액 {seen['order_total']}")
        self.assertEqual(seen["order_total"], "7,820원", f"주문 금액 {seen['order_total']}(기대 3,910원 × 2 = 7,820원)")

    # 기능: 할인율 설정만 바꾸면 다섯 화면이 모두 따라간다 (G1) · F-PRICING-006 · T-PRICING-006-REG-001
    def test_g1_changing_only_the_setting_moves_all_five_screens(self):
        with override_settings(MEMBER_DISCOUNT_RATES={"basic": 0, "gold": 15}):  # Given: 할인율만 15%로(테스트 안에서만)
            seen = screen_prices(self.client, "walnut-campagne", quantity=2, tier="gold")  # When
        report = follow_report(seen)
        # Then: 규칙 15% 값(4,350 × 85 ÷ 100 = 3,697.5 → 3,690원, 「골드 회원 15% 할인」)을 다섯 곳이 따른다
        for screen, (key, expected) in EXPECTED_15.items():
            with self.subTest(screen=screen):
                self.assertTrue(report[screen][0], f"할인율 15% → {screen} {report[screen][1]}(기대 {expected})")
        self.assertEqual(sum(ok for ok, _ in report.values()), len(EXPECTED_15), describe_follow(report))

    # 기능: 할인율은 설정 한 곳에서만 읽고, 화면 코드에 숫자를 적지 않는다 (G2) · F-PRICING-007 · T-PRICING-007-REG-001
    def test_g2_rate_is_read_in_one_place_and_never_written_in_screen_code(self):
        found = source_report()  # When: 앱 코드(catalog/ · templates/)를 훑는다
        self.assertEqual(len(found["setting_reads"]), 1, f"설정 참조 {len(found['setting_reads'])}곳(기대 1곳): {found['setting_reads']}")  # Then
        self.assertEqual(found["literals"], [], f"하드코딩 {len(found['literals'])}곳(기대 0곳): {found['literals']}")
