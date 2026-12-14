"""문제 3 픽업 예약 — 재현 테스트. 고치기 전에는 실패가 정상이고, 고친 뒤 통과해야 한다.

맞다고 볼 값은 docs/rules-3.md의 업무 규칙(RP1 · RP6)으로 계산한 값이다. 지금 화면의 결과를 베끼지 않는다.
"""

from django.test import TestCase

from reservations.tests.flow import saved_counts
from reservations.tests.test_3_features import PickupFixtureMixin, msg_rp6

MSG_CLOSED = "선택한 날(월요일)은 본점 휴무일입니다."
MSG_RP2 = "픽업 시각은 08:00~19:30 사이여야 합니다."
MSG_RP4 = "픽업은 오늘부터 7일 이내로만 예약할 수 있습니다."


class PickupProblemTests(PickupFixtureMixin, TestCase):
    # 기능: 휴무 요일에는 거절하고, 휴무가 아닌 요일에는 받는다 (C1) · F-PICKUP-008 · T-PICKUP-008-REG-001
    def test_c1_closed_weekday_rejected_and_other_days_accepted(self):
        rows = [
            ("2026-12-07", "월요일(휴무)", MSG_CLOSED),  # 결정 테이블 E2
            ("2026-12-06", "일요일(휴무 아님)", None),  # 결정 테이블 E3
            ("2026-12-08", "화요일(휴무 아님)", None),  # 월요일 바로 다음 날
        ]
        for date, label, expected in rows:
            with self.subTest(date=date, day=label):
                self.clear()  # Given: 본점은 월요일 휴무
                before = saved_counts()
                result = self.book(2, date, "11:00")  # When
                if expected is None:  # Then
                    self.assert_accepted(f"{date} {label} 11:00 2개", result, before)
                else:
                    self.assert_rejected(f"{date} {label} 11:00 2개", result, expected, before)

    # 기능: 휴무 요일에는 거절하고, 휴무가 아닌 요일에는 받는다 (C1) · F-PICKUP-008 · T-PICKUP-008-REG-002
    def test_c1_closed_day_has_priority_between_date_range_and_hours(self):
        rows = [
            # (이름, 날짜, 시각, 안내) — 날짜 범위(RP4) → 휴무(RP1) → 영업시간(RP2) 순서
            ("월요일 + 영업시간 위반", "2026-12-07", "19:45", MSG_CLOSED),
            ("월요일이지만 날짜 범위(8일 넘음)도 위반", "2026-12-14", "19:45", MSG_RP4),
        ]
        for label, date, time, expected in rows:
            with self.subTest(case=label):
                self.clear()  # Given
                before = saved_counts()
                result = self.book(2, date, time)  # When
                self.assert_rejected(f"{label}: {date} {time} 2개", result, expected, before)  # Then

    # 기능: 하루 한도는 시각이 달라도 그날 합계로 센다 (C2) · F-PICKUP-009 · T-PICKUP-009-REG-001
    def test_c2_daily_limit_sums_bookings_of_the_same_day(self):
        # 한도 12개. existing = [(날짜, 시각, 수량)] 이미 있는 예약, 마지막 칸 = 기대 결과(None이면 예약 완료)
        rows = [
            ([("2026-12-02", "11:00", 10)], ("2026-12-02", "12:00", 3), msg_rp6(2)),  # 10 + 3 = 13 > 12
            ([("2026-12-02", "11:00", 10)], ("2026-12-02", "12:00", 2), None),  # 10 + 2 = 12 — 딱 채운다
            ([("2026-12-03", "11:00", 10)], ("2026-12-02", "12:00", 10), None),  # 다른 날의 예약은 세지 않는다
            ([("2026-12-02", "11:00", 5), ("2026-12-02", "13:00", 5)], ("2026-12-02", "15:00", 3), msg_rp6(2)),  # 시각이 여럿이어도 그날 합계
        ]
        for existing, (date, time, quantity), expected in rows:
            with self.subTest(existing=existing, request=(date, time, quantity)):
                self.clear()  # Given: 먼저 있던 예약
                for e_date, e_time, e_qty in existing:
                    first = self.book(e_qty, e_date, e_time)
                    self.assertTrue(first["ok"], f"먼저 있던 {e_date} {e_time} {e_qty}개가 받아지지 않음: {first['message']}")
                before = saved_counts()
                result = self.book(quantity, date, time)  # When
                label = f"이미 {existing} → {date} {time} {quantity}개"
                if expected is None:  # Then
                    self.assert_accepted(label, result, before)
                else:
                    self.assert_rejected(label, result, expected, before)
