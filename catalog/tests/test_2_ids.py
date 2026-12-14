"""문제 2의 기능 · 테스트 ID 검사. 규칙은 CLAUDE.md 「이름 규칙」의 ID 규칙, 공통 로직은 catalog/tests/ids.py."""

from django.test import SimpleTestCase

from catalog.tests.ids import check_ids, check_repo

HEADER = "| 기능 ID | 기능 | 코드 | 테스트 | 검증 기준 번호 |\n|---|---|---|---|---|\n"


def map_with(*rows):
    return "## 문제 2 — 골드 회원 금액\n\n" + HEADER + "\n".join(rows) + "\n"


class FeatureIdTests(SimpleTestCase):
    def test_ids_in_map_and_test_comments_agree(self):
        problems = check_repo(2)
        self.assertEqual(problems, [], "ID가 어긋나는 곳 " + str(len(problems)) + "곳\n" + "\n".join(problems))


class IdCheckerSelfTests(SimpleTestCase):
    """검사 로직 자체가 어긋남을 잡는지 확인한다(합성 자료 — 실제 매핑을 읽지 않는다)."""

    SOURCE = {
        "catalog/tests/test_2_features.py": "\n".join(
            [
                "class A:",
                "    " + "# 기능: 예시 · F-PRICING-001 · T-PRICING-001-FUNC-001",
                "    def test_p1_example(self):",
                "        pass",
            ]
        )
    }

    def test_consistent_rows_pass_and_empty_test_cell_is_skipped(self):
        text = map_with(
            "| F-PRICING-001 | 예시 | a.py:f | T-PRICING-001-FUNC-001 → test_p1_example | P1 |",
            "| F-PRICING-002 | 테스트 전 기능 | a.py:g |  | P2 |",
        )
        self.assertEqual(check_ids(2, text, self.SOURCE), [])

    def test_bad_format_duplicate_and_mismatch_are_reported(self):
        text = map_with(
            "| F-PRICING-1 | 형식 틀림 | a.py:f |  | P1 |",
            "| F-PRICING-002 | 예시 | a.py:f | T-PRICING-002-FUNC-001 → test_p1_example | P2 |",
            "| F-PRICING-002 | 기능 ID 중복 | a.py:f |  | P3 |",
        )
        problems = "\n".join(check_ids(2, text, self.SOURCE))
        self.assertIn("기능 ID가 `F-{DOMAIN}-{NNN}` 꼴이 아니다", problems)
        self.assertIn("기능 ID가 매핑 6줄과 겹친다", problems)
        self.assertIn("테스트 ID T-PRICING-001-FUNC-001가 매핑에 없다", problems)  # 주석에는 있는데 매핑에 없다
        self.assertIn("주석에 T-PRICING-002-FUNC-001가 없다", problems)  # 매핑에는 있는데 주석에 없다
