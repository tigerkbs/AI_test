"""회원가 계산 한 곳. 모든 화면(목록 · 상세 · 장바구니 · 주문 · 머리글 배너)이 여기를 부른다.

할인율은 운영 설정 `MEMBER_DISCOUNT_RATES`(bakery/settings.py)에서만 읽는다. 화면 코드에는 숫자나 끝자리 규칙을 적지 않는다.
"""

from django.conf import settings


def discount_rate(tier):
    """회원 등급의 할인율(%)."""
    return settings.MEMBER_DISCOUNT_RATES[tier]


def unit_price(price, tier):
    """정가와 회원 등급으로 화면에 보일 단가(원). 할인이 없으면 정가 그대로, 있으면 할인한 값에서 10원 미만을 버린다."""
    rate = discount_rate(tier)
    if not rate:
        return price
    discounted = price * (100 - rate) // 100
    return discounted - discounted % 10
