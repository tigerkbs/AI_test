"""외부 연동 API — keep K21 · K22 · K23 · K24 · K25.

기대값 파일(tests/expected/k22_…, k24_…)은 원본이 같은 테스트 데이터에서 낸 응답 그대로다.
"""
from .support import BakeryTestCase, load_expected

PAGES = '/api/v2/pages/'
LIST_ITEM_KEYS = {'id', 'meta', 'title'}
LIST_META_KEYS = {'type', 'detail_url', 'html_url', 'slug', 'first_published_at', 'locale'}
HOST = 'http://127.0.0.1:8000/'


class ApiTests(BakeryTestCase):

    def get_json(self, url, status=200):
        response = self.client.get(url)
        self.assertEqual(response.status_code, status, url)
        return response.json()

    def all_pages(self):
        first = self.get_json(PAGES)
        rest = self.get_json(PAGES + '?limit=20&offset=20')
        return first['items'] + rest['items']

    def test_k21_count_item_names_and_limit(self):
        """K21 /api/v2/pages/ 의 개수 · 항목 이름 · limit이 같다."""
        body = self.get_json(PAGES)
        self.assertEqual(body['meta']['total_count'], 30)
        self.assertEqual(len(body['items']), 20)
        for item in body['items']:
            self.assertEqual(set(item), LIST_ITEM_KEYS, item)
            self.assertEqual(set(item['meta']), LIST_META_KEYS, item)

        self.assertEqual(len(self.get_json(PAGES + '?limit=20')['items']), 20)
        too_many = self.get_json(PAGES + '?limit=21', status=400)
        self.assertEqual(too_many, {'message': 'limit cannot be higher than 20'})

    def test_k22_every_page_same_as_original(self):
        """K22 페이지 목록을 끝까지 받으면 30개의 id · 종류 · slug · 제목 · 순서가 같다(응답 전체를 원본과 비교)."""
        expected = load_expected('k22_api_pages.json')['responses']
        self.assertEqual(self.get_json(PAGES), expected[PAGES])
        self.assertEqual(self.get_json(PAGES + '?limit=20&offset=20'),
                         expected[PAGES + '?limit=20&offset=20'])
        self.assertEqual(len(self.all_pages()), 30)

    def test_k23_urls_use_site_host_원본특이(self):
        """K23 받은 주소는 지금과 같은 호스트다.

        원본 특이: 요청한 호스트가 아니라 DB의 사이트 주소(127.0.0.1:8000)로 만든다.
        """
        for item in self.all_pages():
            with self.subTest(id=item['id']):
                self.assertTrue(item['meta']['detail_url'].startswith(HOST), item)
                self.assertTrue(item['meta']['html_url'].startswith(HOST), item)
        self.assertEqual(self.all_pages()[0]['meta']['detail_url'], HOST + 'api/v2/pages/60/')

    def test_k24_fields_all_returns_same_items_원본특이(self):
        """K24 fields=* 로 부르면 같은 항목만 온다(HomePage · BreadPage · LocationPage · BlogPage).

        원본 특이: 빵 원산지 · 매장 영업시간 같은 필드는 API에 없다.

        목록 주소는 type= 이 없으면 Page 공통 필드만 고르므로(break-check K24),
        상세 주소와 type= 을 준 목록 주소로도 불러 페이지 종류별 필드가 없는지 본다.
        """
        expected = load_expected('k24_api_fields_all.json')['responses']
        self.assertEqual(len(expected), 4)
        for url, body in expected.items():
            with self.subTest(url=url):
                self.assertEqual(self.get_json(url), body)

            item = body['items'][0]
            page_id, page_type = item['id'], item['meta']['type']
            detail = PAGES + f'{page_id}/'
            typed = PAGES + f'?type={page_type}&fields=*&id={page_id}'
            with self.subTest(url=detail):
                self.assertEqual(set(self.get_json(detail)), LIST_ITEM_KEYS)
            with self.subTest(url=typed):
                self.assertEqual(set(self.get_json(typed)['items'][0]), LIST_ITEM_KEYS)

    def test_k25_images_endpoint(self):
        """K25 /api/v2/images/ 를 부르면 그림 목록이 온다."""
        body = self.get_json('/api/v2/images/')
        self.assertEqual(body['meta']['total_count'], 37)
