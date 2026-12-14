"""메뉴 — keep K1 · K2."""
import json
import os
import shutil
import subprocess
from pathlib import Path

from django.contrib.staticfiles.testing import StaticLiveServerTestCase

from .support import BakeryTestCase, MediaInTempDir, load_example_data

MENU = ['Breads', 'Locations', 'Blog', 'Gallery', 'Contact Us', 'About']
MENU_PAGES = {
    'Breads': 'Breads',
    'Locations': 'Locations',
    'Blog': 'Blog',
    'Gallery': 'Gallery',
    'Contact Us': 'Contact Us',
    'About': 'Welcome to the Wagtail Demo Site!',
}
HOME_TITLE = 'Welcome to the Wagtail Bakery!'


class MenuTests(BakeryTestCase):

    def test_k01_menu_and_logo_reach_every_page(self):
        """K1 홈에서 위 메뉴 항목을 누르면 그 화면이 열리고, 로고를 누르면 홈으로 간다."""
        home = self.get_page('/')
        self.assertIn(HOME_TITLE, home.text)
        self.assertEqual(home.labels_from('Breads', 6), MENU)

        for label in MENU:
            with self.subTest(menu=label):
                page = self.get_page(home.link_to(label))
                self.assertIn(MENU_PAGES[label], page.text)
                # 열린 화면에서도 같은 메뉴와 로고가 있고, 로고는 홈으로 간다
                self.assertEqual(page.labels_from('Breads', 6), MENU)
                back = self.get_page(page.link_to('The Wagtail Bakery'))
                self.assertIn(HOME_TITLE, back.text)


def find_edge():
    candidates = [
        os.environ.get('BAKERY_EDGE'),
        r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
        r'C:\Program Files\Microsoft\Edge\Application\msedge.exe',
        shutil.which('msedge'),
    ]
    for path in candidates:
        if path and Path(path).exists():
            return path
    return None


class MenuToggleBrowserTests(MediaInTempDir, StaticLiveServerTestCase):
    """K2 브라우저 테스트(notes/decisions.md D3).

    테스트 DB로 띄운 서버를 Edge 헤드리스로 열고 ☰를 실제로 누른다.
    Edge나 Node가 없으면 건너뛰지 않고 실패한다(완료 기준 C2 「건너뛴 테스트 0」).
    """

    script = Path(__file__).resolve().parent / 'browser' / 'k02_menu_toggle.mjs'

    @classmethod
    def setUpClass(cls):
        cls._start_temp_media()
        try:
            super().setUpClass()
        except Exception:
            cls._stop_temp_media()
            raise

    @classmethod
    def tearDownClass(cls):
        try:
            super().tearDownClass()
        finally:
            cls._stop_temp_media()

    def setUp(self):
        load_example_data()

    def run_browser(self):
        node = shutil.which('node')
        edge = find_edge()
        self.assertIsNotNone(node, 'K2 브라우저 테스트에 Node가 필요하다(PATH에 node 없음)')
        self.assertIsNotNone(edge, 'K2 브라우저 테스트에 Edge가 필요하다(BAKERY_EDGE로 경로 지정 가능)')
        result = subprocess.run(
            [node, str(self.script), self.live_server_url + '/', edge],
            capture_output=True, text=True, encoding='utf-8', timeout=120)
        self.assertEqual(result.returncode, 0, result.stderr or result.stdout)
        return json.loads(result.stdout)

    def test_k02_hamburger_opens_and_closes_menu(self):
        """K2 좁은 창에서 ☰를 누르면 메뉴가 열리고, 다시 누르면 닫힌다. 넓은 창에서는 ☰ 없이 메뉴가 보인다."""
        seen = self.run_browser()

        narrow = seen['narrow']
        self.assertTrue(narrow['initial']['toggleVisible'], narrow)
        self.assertFalse(narrow['initial']['menuOpen'], narrow)
        self.assertTrue(narrow['afterFirstClick']['menuOpen'], narrow)
        self.assertEqual(narrow['afterFirstClick']['links'], MENU)
        self.assertFalse(narrow['afterSecondClick']['menuOpen'], narrow)

        wide = seen['wide']
        self.assertFalse(wide['toggleVisible'], wide)
        self.assertTrue(wide['menuOpen'], wide)
        self.assertEqual(wide['links'], MENU)
