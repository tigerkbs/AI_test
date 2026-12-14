"""매장 — keep K9 · K10 · K11 · K11-1 · K12.

영업 상태는 시각에 따라 바뀌어서 시각을 고정한다. 앱은 시간대 없는 `datetime.now()`를 쓴다
(bakerydemo/locations/models.py is_open). 고정한 날: 2026-12-14(월) ~ 2026-12-20(일).
"""
from datetime import datetime as real_datetime
from unittest import mock

import bakerydemo.locations.models as location_models

from .support import BakeryTestCase

OPEN = 'This location is currently open'
CLOSED = 'Sorry, this location is currently closed'

# 목록 순서: (이름, 주소)
LOCATIONS = [
    ('Akranes', 'Skagabraut 43, 300 Akranes, Iceland'),
    ('Hof', 'Hof 2, Lækjarhús, 785 Öræfi, Iceland'),
    ('Höfn', 'Hafnarbraut, 780 Höfn í Hornafirði, Iceland'),
    ('Reykjavik', 'Laugavegur 36, 101 Reykjavík, Iceland'),
    ('Selfoss', 'Eyravegur, 800 Selfoss, Iceland'),
    ('Vik', 'Klettsvegi 1, 870 Vík, Iceland'),
]

HOURS = {
    'reykjavik': ('Opening hours MON : 9 a.m. - 6 p.m. TUES : 9 a.m. - 8 p.m. WED : 6 a.m. - 6 p.m. '
                  'THUR : 9 a.m. - 10 p.m. FRI : 9 a.m. - 6 p.m. SAT : 9 a.m. - 1 p.m. SUN : Closed'),
    'new-york': ('Opening hours MON : 8 a.m. - 6 p.m. TUES : 8 a.m. - 8 p.m. WED : 8 a.m. - 8 p.m. '
                 'THUR : 8 a.m. - 5 p.m. FRI : 8 a.m. - 5 p.m. SAT : Closed SUN : Closed'),
}

DAY = {'mon': 14, 'tue': 15, 'wed': 16, 'thu': 17, 'fri': 18, 'sat': 19, 'sun': 20}


def frozen_at(day, hour, minute):
    fixed = real_datetime(2026, 12, DAY[day], hour, minute)

    class FrozenDatetime(real_datetime):
        @classmethod
        def now(cls, tz=None):
            return fixed

    return mock.patch.object(location_models, 'datetime', FrozenDatetime)


class LocationTests(BakeryTestCase):

    def status_at(self, slug, day, hour, minute):
        with frozen_at(day, hour, minute):
            text = self.get_page(f'/locations/{slug}/').text
        if OPEN in text:
            return 'open'
        if CLOSED in text:
            return 'closed'
        self.fail(f'영업 상태 문구가 없다: {text}')

    def test_k09_location_list_with_address(self):
        """K9 매장 목록을 열면 매장과 주소가 같은 순서로 보인다."""
        page = self.get_page(self.get_page('/').link_to('Locations'))
        self.assertInOrder([f'{name} {address} Map' for name, address in LOCATIONS], page.text)

    def test_k10_opening_hours_by_day(self):
        """K10 매장을 누르면 요일별 영업시간이 보인다(Reykjavik · Hof)."""
        page = self.get_page('/locations/')
        for name, slug in [('Reykjavik', 'reykjavik'), ('Hof', 'new-york')]:
            with self.subTest(location=name):
                href = page.link_to(name)
                self.assertEqual(href, f'/locations/{slug}/')
                self.assertIn(HOURS[slug], self.get_page(href).text)

    def test_k11_open_status_follows_the_clock(self):
        """K11 매장을 열면 지금 시각에 맞는 영업 상태 문구가 보인다(시각 고정).

        경계: Reykjavik 월 09:00–18:00 — 여는 시각과 닫는 시각은 열림, 그 1분 밖은 닫힘.
        """
        cases = [
            ('reykjavik', 'mon', 10, 0, 'open'),
            ('reykjavik', 'mon', 7, 0, 'closed'),
            ('reykjavik', 'mon', 19, 0, 'closed'),
            ('reykjavik', 'mon', 8, 59, 'closed'),
            ('reykjavik', 'mon', 9, 0, 'open'),
            ('reykjavik', 'mon', 18, 0, 'open'),
            ('reykjavik', 'mon', 18, 1, 'closed'),
            ('reykjavik', 'wed', 10, 0, 'open'),
            ('reykjavik', 'fri', 10, 0, 'open'),
            ('reykjavik', 'sat', 10, 0, 'open'),
            ('reykjavik', 'sun', 10, 0, 'closed'),
            ('new-york', 'sat', 10, 0, 'closed'),  # Hof
        ]
        for slug, day, hour, minute, expected in cases:
            with self.subTest(location=slug, at=f'{day} {hour:02}:{minute:02}'):
                self.assertEqual(self.status_at(slug, day, hour, minute), expected)

    def test_k11_1_tue_thu_always_closed_원본버그(self):
        """K11-1 화 · 목에 매장을 열면 영업시간 안이어도 closed가 보인다.

        원본 버그: 코드가 요일을 TUE · THU로 만들고 DB에는 TUES · THUR가 있다.
        올리기가 끝난 뒤 고친다(notes/decisions.md) — 그때 이 기대값은 사람이 바꾼다.
        """
        for slug in ['reykjavik', 'new-york']:
            for day in ['tue', 'thu']:
                with self.subTest(location=slug, day=day):
                    self.assertEqual(self.status_at(slug, day, 10, 0), 'closed')

    def test_k12_old_slugs_show_current_names_원본특이(self):
        """K12 매장 주소로 들어가면 지금 이름이 보인다.

        원본 특이: 주소(slug)와 이름이 다르다.
        """
        for slug, name, address in [
            ('new-york', 'Hof', 'Hof 2, Lækjarhús, 785 Öræfi, Iceland'),
            ('london', 'Vik', 'Klettsvegi 1, 870 Vík, Iceland'),
            ('wellington', 'Selfoss', 'Eyravegur, 800 Selfoss, Iceland'),
        ]:
            with self.subTest(slug=slug):
                text = self.get_page(f'/locations/{slug}/').text
                self.assertIn(f'Locations {name} {name}', text)
                self.assertIn(address, text)
