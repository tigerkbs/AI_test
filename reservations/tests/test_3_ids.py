"""문제 3의 기능 · 테스트 ID 검사. 규칙은 CLAUDE.md 「이름 규칙」의 ID 규칙, 공통 로직은 catalog/tests/ids.py."""

from django.test import SimpleTestCase

from catalog.tests.ids import check_repo


class FeatureIdTests(SimpleTestCase):
    def test_ids_in_map_and_test_comments_agree(self):
        problems = check_repo(3)
        self.assertEqual(problems, [], "ID가 어긋나는 곳 " + str(len(problems)) + "곳\n" + "\n".join(problems))
