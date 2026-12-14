"""빵 — keep K7 · K8.

원산지 데이터 중 두 개는 이름 안에 줄바꿈이 있다(`India\\nPakistan`, `India (Kerala)\\nSri Lanka`).
화면에서는 빈칸 하나로 보여서 원본이 보이는 대로 「India Pakistan」으로 적는다(keep.md는 쉼표로 적음).
"""
from .support import BakeryTestCase

# 빵 목록 순서: (이름, 원산지, 종류)
BREADS = [
    ('Bolani', 'Afghanistan', 'Flatbread'),
    ('Black bread', 'Scandinavia', 'Rye bread'),
    ('Bhakri', 'India Pakistan', 'Unleavened Flatbread'),
    ('Bazin', 'Libya', 'Unleavened bread'),
    ('Bammy', 'Jamaica', 'Flatbread'),
    ('Baguette', 'France', 'Yeast bread'),
    ('Bagel', 'Polish/Ashkenazi Jewish', 'Yeast bread'),
    ('Arepa', 'South America (Northern)', 'Cornbread'),
    ('Appam', 'India (Kerala) Sri Lanka', 'Varies widely'),
    ('Anpan', 'Japan', 'Sweet bun'),
    ('Anadama', 'United States (New England)', 'Yeast bread'),
]


class BreadTests(BakeryTestCase):

    def test_k07_bread_list_with_origin_and_type(self):
        """K7 빵 목록을 열면 빵마다 원산지와 종류가 같은 순서로 보인다."""
        breads = self.get_page(self.get_page('/').link_to('Breads'))
        self.assertInOrder(
            [f'{name} Origin {origin} Type {kind}' for name, origin, kind in BREADS], breads.text)
        listed = [text for text, href in breads.links if ' Origin ' in text]
        self.assertEqual(
            listed, [f'{name} Origin {origin} Type {kind}' for name, origin, kind in BREADS])

    def test_k08_bread_detail_shows_origin_and_type(self):
        """K8 빵을 누르면 상세 화면에 원산지와 종류가 보인다."""
        breads = self.get_page('/breads/')
        bagel = self.get_page(breads.link_starting('Bagel'))
        self.assertIn('Bagel', bagel.text)
        self.assertIn('Origin Polish/Ashkenazi Jewish Type Yeast bread', bagel.text)
