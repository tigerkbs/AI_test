"""문제 3 픽업 예약 — 지킬 기능(회귀 테스트). 고치기 전후 모두 통과해야 한다.

맞다고 볼 값은 docs/rules-3.md의 업무 규칙(RP1~RP6 · 제약 사항)으로 계산한 값이다. 화면 글자(#result-message)와 저장된 수만 확인한다.
공통 조건: 지금 = 2026-12-01(화) 14:00 서울 시각, 본점 08:00~20:00 · 월요일 휴무, 호두 깜빠뉴 하루 한도 12개.
날짜는 화~토로 잡는다 — 월요일 · 일요일은 고칠 휴무 요일 판단(재현 테스트 C1)이 걸려 있어 test_3_problem.py에서 본다.
"""

from django.test import TestCase

from catalog.tests.factories import make_category, make_product
from reservations.models import DailyCapacity, Reservation
from reservations.tests.flow import at, frozen_now, make_pickup_store, product, reserve, saved_counts

WALNUT = "walnut-campagne"
PLAIN = "plain-bread"

MSG_RP2 = "픽업 시각은 08:00~19:30 사이여야 합니다."
MSG_RP3 = "픽업은 지금부터 2시간 뒤부터 예약할 수 있습니다."
MSG_RP4 = "픽업은 오늘부터 7일 이내로만 예약할 수 있습니다."
MSG_RP5 = "한 번에 1~10개까지 예약할 수 있습니다."


def msg_rp6(left):
    return f"선택한 날의 예약 가능 수량을 넘었습니다(남은 수량 {left}개)."


class PickupFixtureMixin:
    """지금 시각 고정 + 본점 + 호두 깜빠뉴(한도 12개) + 한도 행이 없는 상품. 재현 테스트도 같이 쓴다."""

    def setUp(self):
        clock = frozen_now("2026-12-01 14:00")  # Given: 지금은 2026-12-01(화) 14:00
        clock.__enter__()
        self.addCleanup(clock.__exit__, None, None, None)
        self.store = make_pickup_store("본점", opens=8, closes=20, closed_weekday=0)
        cat = make_category("빵", "bread")
        walnut = make_product("호두 깜빠뉴", cat, slug=WALNUT)
        make_product("플레인 식빵", cat, slug=PLAIN)
        DailyCapacity.objects.create(store=self.store, product=walnut, daily_limit=12)

    def book(self, quantity, date, time, slug=WALNUT):
        return reserve(self.client, self.store, slug, quantity, date, time)

    def clear(self):
        Reservation.objects.all().delete()  # 알림도 함께 지워진다

    def assert_rejected(self, label, result, message, before):
        self.assertEqual(result["message"], message, f"{label} → 화면 「{result['message']}」")
        self.assertEqual(saved_counts(), before, f"{label} → 거절인데 저장된 수가 {saved_counts()} (거절 전 {before})")

    def assert_accepted(self, label, result, before):
        self.assertRegex(result["message"], r"^예약 완료: 확인 번호 P\d{5}$", f"{label} → 화면 「{result['message']}」")
        after = {"reservations": before["reservations"] + 1, "notifications": before["notifications"] + 1}
        self.assertEqual(saved_counts(), after, f"{label} → 저장된 수 {saved_counts()} (기대 {after})")


class PickupFeatureTests(PickupFixtureMixin, TestCase):
    # --- OK ---

    # 기능: 규칙을 모두 지킨 예약은 받고, 예약 1건과 매장 알림 1건을 저장한다 (OK) · F-PICKUP-001 · T-PICKUP-001-FUNC-001
    def test_ok_valid_reservation_is_saved_with_one_notification(self):
        for date, time, quantity in [("2026-12-02", "11:00", 2)]:  # 수요일 11:00, 2개
            with self.subTest(date=date, time=time, quantity=quantity):
                self.clear()
                before = saved_counts()  # Given: 저장된 것이 없다
                result = self.book(quantity, date, time)  # When: 예약한다
                self.assert_accepted(f"{date} {time} {quantity}개", result, before)  # Then: 예약 완료 · 예약 1건 · 알림 1건
                code = Reservation.objects.get().confirmation_code
                self.assertEqual(result["message"], f"예약 완료: 확인 번호 {code}", f"확인 번호 {result['message']}")

    # --- RP2 ---

    # 기능: 픽업 시각은 영업시간 안, 마감 30분 전까지만 받는다 (RP2) · F-PICKUP-002 · T-PICKUP-002-FUNC-001
    def test_rp2_pickup_time_within_hours_until_30_minutes_before_close(self):
        rows = [
            ("19:30", None),  # 마감 30분 전 — 받는다
            ("19:31", MSG_RP2),  # 한 칸 넘음
            ("19:45", MSG_RP2),  # 결정 테이블 E4
            ("08:00", None),  # 여는 시각 — 받는다
            ("07:59", MSG_RP2),  # 한 칸 모자람
        ]
        for time, expected in rows:
            with self.subTest(time=time):
                self.clear()  # Given: 저장된 것 없음, 12-02(수)
                before = saved_counts()
                result = self.book(2, "2026-12-02", time)  # When
                if expected is None:  # Then
                    self.assert_accepted(f"수요일 {time}", result, before)
                else:
                    self.assert_rejected(f"수요일 {time}", result, expected, before)

    # --- RP3 ---

    # 기능: 픽업은 지금부터 2시간 뒤부터 받는다 (RP3) · F-PICKUP-003 · T-PICKUP-003-FUNC-001
    def test_rp3_pickup_from_two_hours_later(self):
        rows = [
            ("16:00", None),  # 지금 14:00 + 2시간 정각 — 받는다
            ("15:59", MSG_RP3),  # 1분 전
            ("15:30", MSG_RP3),  # 결정 테이블 E5
        ]
        for time, expected in rows:
            with self.subTest(time=time):
                self.clear()  # Given: 오늘(12-01 화) 픽업
                before = saved_counts()
                result = self.book(2, "2026-12-01", time)  # When
                if expected is None:  # Then
                    self.assert_accepted(f"오늘 {time}", result, before)
                else:
                    self.assert_rejected(f"오늘 {time}", result, expected, before)

    # --- RP4 ---

    # 기능: 픽업 날짜는 오늘부터 7일 이내만 받는다 (RP4) · F-PICKUP-004 · T-PICKUP-004-FUNC-001
    def test_rp4_pickup_date_within_seven_days(self):
        rows = [
            ("2026-12-08", None),  # 7일째(화) — 받는다
            ("2026-12-09", MSG_RP4),  # 8일째 — 결정 테이블 E6
            ("2026-11-30", MSG_RP4),  # 어제 — 오늘부터가 아니다
        ]
        for date, expected in rows:
            with self.subTest(date=date):
                self.clear()  # Given
                before = saved_counts()
                result = self.book(2, date, "11:00")  # When
                if expected is None:  # Then
                    self.assert_accepted(f"{date} 11:00", result, before)
                else:
                    self.assert_rejected(f"{date} 11:00", result, expected, before)

    # --- RP5 ---

    # 기능: 한 번에 1~10개만 받는다 (RP5) · F-PICKUP-005 · T-PICKUP-005-FUNC-001
    def test_rp5_quantity_one_to_ten(self):
        rows = [
            (10, None),  # 최대 — 받는다
            (11, MSG_RP5),  # 한 칸 넘음 — 결정 테이블 E7
            (1, None),  # 최소 — 받는다
            (0, MSG_RP5),  # 한 칸 모자람
        ]
        for quantity, expected in rows:
            with self.subTest(quantity=quantity):
                self.clear()  # Given
                before = saved_counts()
                result = self.book(quantity, "2026-12-02", "11:00")  # When
                if expected is None:  # Then
                    self.assert_accepted(f"{quantity}개", result, before)
                else:
                    self.assert_rejected(f"{quantity}개", result, expected, before)

    # --- RP6 ---

    # 기능: 같은 시각에 몰린 예약이 하루 한도를 넘으면 남은 수량을 안내하고 거절한다 (RP6) · F-PICKUP-006 · T-PICKUP-006-FUNC-001
    def test_rp6_same_time_bookings_over_daily_limit_are_rejected(self):
        # 한도 12개, 12-02 12:00에 이미 이 수량이 있을 때 같은 12:00에 이 수량을 더 예약한다
        rows = [
            (10, 2, None),  # 10 + 2 = 12 — 한도를 딱 채운다
            (10, 3, msg_rp6(2)),  # 한도 + 1
            (12, 1, msg_rp6(0)),  # 이미 가득 — 남은 수량 0개
        ]
        for existing, quantity, expected in rows:
            with self.subTest(existing=existing, quantity=quantity):
                self.clear()  # Given: 12:00에 먼저 있던 예약
                for chunk in ([10, existing - 10] if existing > 10 else [existing]):
                    first = self.book(chunk, "2026-12-02", "12:00")
                    self.assertTrue(first["ok"], f"먼저 있던 {chunk}개 예약이 받아지지 않음: {first['message']}")
                before = saved_counts()
                result = self.book(quantity, "2026-12-02", "12:00")  # When
                if expected is None:  # Then
                    self.assert_accepted(f"12:00에 {existing}개 + {quantity}개", result, before)
                else:
                    self.assert_rejected(f"12:00에 {existing}개 + {quantity}개", result, expected, before)

    # 기능: 같은 시각에 몰린 예약이 하루 한도를 넘으면 남은 수량을 안내하고 거절한다 (RP6) · F-PICKUP-006 · T-PICKUP-006-FUNC-002
    def test_rp6_product_without_limit_row_uses_default_limit_20(self):
        for existing, quantity, expected in [(20, 1, msg_rp6(0))]:  # 한도 행이 없는 상품은 하루 20개 — 20개가 있으면 1개도 넘는다
            with self.subTest(existing=existing, quantity=quantity):
                self.clear()  # Given: 12:00에 10개 + 10개 = 20개(한도를 딱 채움)
                for chunk in (10, 10):
                    first = self.book(chunk, "2026-12-02", "12:00", PLAIN)
                    self.assertTrue(first["ok"], f"먼저 있던 {chunk}개 예약이 받아지지 않음: {first['message']}")
                before = saved_counts()
                result = self.book(quantity, "2026-12-02", "12:00", PLAIN)  # When
                self.assert_rejected(f"기본 한도 20개, 이미 {existing}개 + {quantity}개", result, expected, before)  # Then

    # --- PRIO ---

    # 기능: 여러 규칙을 함께 어기면 우선순위가 가장 높은 안내 하나만 보인다 (PRIO) · F-PICKUP-007 · T-PICKUP-007-FUNC-001
    def test_prio_highest_priority_message_only(self):
        # 수량(RP5) → 날짜 범위(RP4) → (휴무) → 영업시간(RP2) → 2시간(RP3) → 한도(RP6). 휴무 쌍은 재현 테스트 C1에서 본다.
        rows = [
            # (이름, 수량, 날짜, 시각, 안내)
            ("수량 + 날짜 범위 + 영업시간 위반", 11, "2026-12-09", "19:45", MSG_RP5),
            ("날짜 범위 + 영업시간 위반", 2, "2026-12-09", "19:45", MSG_RP4),
            ("영업시간 + 2시간 위반(오늘 07:00)", 2, "2026-12-01", "07:00", MSG_RP2),
        ]
        for label, quantity, date, time, expected in rows:
            with self.subTest(case=label):
                self.clear()  # Given
                before = saved_counts()
                result = self.book(quantity, date, time)  # When
                self.assert_rejected(f"{label}: {quantity}개 {date} {time}", result, expected, before)  # Then: 안내 하나, 저장 없음

        with self.subTest(case="2시간 + 한도 위반(오늘 15:00에 12개가 이미 있다)"):
            self.clear()  # Given: 15:00에 12개(한도 가득)
            Reservation.objects.create(
                store=self.store, product=product(WALNUT), quantity=12, pickup_at=at("2026-12-01 15:00"), created_at=at("2026-12-01 14:00")
            )
            result = self.book(1, "2026-12-01", "15:00")  # When
            self.assertEqual(result["message"], MSG_RP3, f"2시간 + 한도 → 화면 「{result['message']}」")  # Then
            self.assertEqual(saved_counts()["reservations"], 1, "거절인데 예약이 늘었다")

    # --- S1 ---

    # 기능: 거절하면 예약과 매장 알림을 하나도 저장하지 않는다 (S1) · F-PICKUP-010 · T-PICKUP-010-FUNC-001
    def test_s1_rejection_saves_no_reservation_and_no_notification(self):
        # (이름, 먼저 있던 수량, 수량, 날짜, 시각, 안내 — None이면 받는다). 한도 줄은 같은 시각(11:00)이다.
        rows = [
            ("받는 값 10개", 0, 10, "2026-12-02", "11:00", None),
            ("한 칸 넘은 값 11개", 0, 11, "2026-12-02", "11:00", MSG_RP5),
            ("영업시간 밖 19:45 2개", 0, 2, "2026-12-02", "19:45", MSG_RP2),
            ("한도 12개, 11:00에 10개 + 3개", 10, 3, "2026-12-02", "11:00", msg_rp6(2)),
        ]
        for label, existing, quantity, date, time, expected in rows:
            with self.subTest(case=label):
                self.clear()  # Given: 먼저 있던 예약(있다면 예약 1건 · 알림 1건)
                if existing:
                    first = self.book(existing, date, time)
                    self.assertTrue(first["ok"], f"먼저 있던 {existing}개 예약이 받아지지 않음: {first['message']}")
                before = saved_counts()
                result = self.book(quantity, date, time)  # When
                if expected is None:  # Then: 받으면 예약 · 알림이 1건씩 늘고, 거절하면 늘지 않는다
                    self.assert_accepted(f"{label}: {date} {time} {quantity}개", result, before)
                else:
                    self.assert_rejected(f"{label}: {date} {time} {quantity}개", result, expected, before)
                    self.assertEqual(saved_counts()["notifications"], before["notifications"], f"{label} → 거절인데 알림이 늘었다")
