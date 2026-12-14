"""데이터 — keep K26.

모델은 import 경로가 아니라 앱 이름으로 찾는다(판을 올리며 import 경로가 바뀌어도 테스트를 고치지 않게).
실제 DB 개수 비교는 「실제 DB 올리기」에서 따로 한다(harness/CONTRACT.md C3).
"""
from django.apps import apps

from .support import BakeryTestCase


class DataTests(BakeryTestCase):

    def test_k26_page_and_image_counts(self):
        """K26 데이터를 넣은 뒤 세면 페이지와 이미지 수가 같다."""
        self.assertEqual(apps.get_model('wagtailcore', 'Page').objects.count(), 31)
        self.assertEqual(apps.get_model('wagtailimages', 'Image').objects.count(), 37)
