"""검색 — keep K13 · K14.

유저처럼 위 검색칸의 주소(`/search?q=…`)로 보내고, 넘겨주는 주소를 따라간다.
검색 화면은 검색 기록을 쓴다 — 테스트 DB에서만 돈다.
"""
from .support import BakeryTestCase

END_OF_RESULTS = 'Copyright'


class SearchTests(BakeryTestCase):

    def search(self, words):
        return self.get_page('/search', {'q': words}, follow=True)

    def test_k13_search_finds_breads_posts_and_locations_in_order(self):
        """K13 검색하면 맞는 빵 · 글 · 매장이 같은 순서로 나온다.

        원본 버그(고침): 원본(Wagtail 2.16 SQLite 검색)은 `bread`에 Bagel도 냈다. Bagel에는 「bread」가 없고,
        같은 번호 39의 그림 「Rye Bread」 색인이 모델 종류를 가리지 않고 이어 붙었다. 새 판은 내지 않는다.
        기대값에서 Bagel을 뺐다(notes/decisions.md, 사람의 판단).
        """
        bread = self.search('bread')
        self.assertEqual(
            bread.between('You searched for “bread”', END_OF_RESULTS),
            'Bread Black bread '
            'Blog post: Bread and Circuses Blog post: The Great Icelandic Baking Show '
            'Blog post: The Joy of (Baking) Soda Blog post: The Greatest Thing Since Sliced Bread')
        self.assertEqual(bread.link_to('Black bread'), '/breads/black-bread/')
        self.assertEqual(bread.link_to('Bread and Circuses'), '/blog/bread-circuses/')

        reykjavik = self.search('reykjavik')
        self.assertEqual(
            reykjavik.between('You searched for “reykjavik”', END_OF_RESULTS), 'Location: Reykjavik')
        self.assertEqual(reykjavik.link_to('Reykjavik'), '/locations/reykjavik/')

    def test_k14_no_match_shows_notice(self):
        """K14 맞는 것이 없는 말로 검색하면 안내 문구가 나온다."""
        page = self.search('zzzz')
        self.assertEqual(page.between('Search results', END_OF_RESULTS), 'No results found')
