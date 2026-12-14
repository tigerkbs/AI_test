"""기능 중심 테스트의 공통 도구.

- 테스트 DB에 셋업과 같은 예제 데이터를 앱 명령 `load_initial_data`로 넣는다(notes/decisions.md D4).
- 그 명령이 복사하는 그림 파일은 저장소의 media 폴더가 아니라 임시 폴더로 보낸다.
- 화면은 유저가 보는 글과 링크로만 확인한다. HTML 태그 · 클래스 이름은 보지 않는다.
"""
import contextlib
import io
import json
import re
import shutil
import tempfile
from html.parser import HTMLParser
from pathlib import Path

from django.core.management import call_command
from django.test import TestCase, override_settings

EXPECTED_DIR = Path(__file__).resolve().parent / 'expected'


def load_expected(name):
    """tests/expected/ 의 기대값 파일(원본 출력)을 읽기만 한다."""
    with open(EXPECTED_DIR / name, encoding='utf-8') as f:
        return json.load(f)


def load_example_data():
    """셋업과 같은 예제 데이터를 넣는다. 명령이 찍는 안내 글은 숨긴다."""
    with contextlib.redirect_stdout(io.StringIO()):
        call_command('load_initial_data')


class MediaInTempDir:
    """클래스 동안 MEDIA_ROOT를 임시 폴더로 바꾼다."""

    @classmethod
    def _start_temp_media(cls):
        cls._media_dir = tempfile.mkdtemp(prefix='bakery-test-media-')
        cls._media_override = override_settings(MEDIA_ROOT=cls._media_dir)
        cls._media_override.enable()

    @classmethod
    def _stop_temp_media(cls):
        cls._media_override.disable()
        shutil.rmtree(cls._media_dir, ignore_errors=True)


class BakeryTestCase(MediaInTempDir, TestCase):
    """예제 데이터가 든 테스트 DB에서 도는 테스트."""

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

    @classmethod
    def setUpTestData(cls):
        load_example_data()

    # --- 화면 읽기 ---

    def get_page(self, url, data=None, status=200, follow=False):
        response = self.client.get(url, data, follow=follow)
        self.assertEqual(response.status_code, status, url)
        return Screen(response.content.decode('utf-8'))

    def post_page(self, url, data, status=200):
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status, url)
        return Screen(response.content.decode('utf-8'))

    def assertInOrder(self, items, text):
        """items가 text 안에 이 순서대로 나오는지 본다."""
        position = 0
        for item in items:
            found = text.find(item, position)
            self.assertNotEqual(
                found, -1,
                f'{item!r}이(가) 앞 항목 뒤에 없다. 순서: {items!r}\n화면 글: {text}')
            position = found + len(item)


class _ScreenParser(HTMLParser):
    _hidden = {'script', 'style', 'head', 'template', 'noscript'}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.links = []
        self._hidden_depth = 0
        self._link = None

    def handle_starttag(self, tag, attrs):
        if tag in self._hidden:
            self._hidden_depth += 1
        elif tag == 'a':
            self._link = [dict(attrs).get('href'), []]

    def handle_endtag(self, tag):
        if tag in self._hidden and self._hidden_depth:
            self._hidden_depth -= 1
        elif tag == 'a' and self._link is not None:
            href, words = self._link
            self.links.append((squash(' '.join(words)), href))
            self._link = None

    def handle_data(self, data):
        if self._hidden_depth:
            return
        self.parts.append(data)
        if self._link is not None:
            self._link[1].append(data)


def squash(text):
    return re.sub(r'\s+', ' ', text).strip()


class Screen:
    """유저가 보는 글(text)과 링크(links: [(글, 주소)])."""

    def __init__(self, html):
        parser = _ScreenParser()
        parser.feed(html)
        parser.close()
        self.text = squash(' '.join(parser.parts))
        self.links = parser.links

    def link_to(self, label):
        """보이는 글이 label인 첫 링크의 주소."""
        for text, href in self.links:
            if text == label:
                return href
        raise AssertionError(f'{label!r} 링크가 없다. 링크: {self.links}')

    def link_starting(self, label):
        """보이는 글이 label로 시작하는 첫 링크의 주소(링크 안에 설명이 함께 있는 목록)."""
        for text, href in self.links:
            if text == label or text.startswith(label + ' '):
                return href
        raise AssertionError(f'{label!r}로 시작하는 링크가 없다. 링크: {self.links}')

    def labels_from(self, first_label, count):
        """보이는 글이 first_label인 링크부터 count개 링크의 글."""
        labels = [text for text, _ in self.links]
        if first_label not in labels:
            raise AssertionError(f'{first_label!r} 링크가 없다. 링크: {self.links}')
        start = labels.index(first_label)
        return labels[start:start + count]

    def between(self, start, end):
        """보이는 글에서 start 뒤부터 end 앞까지."""
        i = self.text.find(start)
        if i == -1:
            raise AssertionError(f'{start!r}이(가) 화면에 없다.\n화면 글: {self.text}')
        i += len(start)
        j = self.text.find(end, i)
        if j == -1:
            raise AssertionError(f'{end!r}이(가) {start!r} 뒤에 없다.\n화면 글: {self.text}')
        return self.text[i:j].strip()
