"""기능 · 테스트 ID 검사의 공통 로직(규칙은 CLAUDE.md 「이름 규칙」의 ID 규칙).

`notes/FEATURE_MAP.md`(매핑)와 테스트 파일 주석의 ID가 규칙대로인지, 서로 어긋나지 않는지 본다.
- 모든 절(문제 1 · 2 · 3)에 같은 검사: ID 형식 · 중복 · 테스트 ID가 기능 ID와 이어지는지 · 매핑의 테스트 이름이 실제로 있는지
- 문제 N 절에만 더하는 검사: 매핑의 테스트 ID가 테스트 바로 위 주석에 있는지(기능 ID · 함수 이름이 같은지)
- 문제 1은 ID 규칙을 도입하기 전에 만든 테스트라 주석에 ID가 없다. 그래서 주석 대조는 문제 2 · 3 절만 한다.
- 테스트 칸이 빈 행(테스트를 만들기 전의 기능)은 건너뛴다.
"""

import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
MAP_PATH = BASE_DIR / "notes" / "FEATURE_MAP.md"
TEST_DIRS = ("catalog/tests", "reservations/tests")

DOMAINS = "CATALOG|PRICING|PICKUP|COMMON"
TYPES = "FUNC|REG|INT|PERF"
FEATURE_RE = re.compile(rf"^F-({DOMAINS})-(\d{{3}})$")
TEST_RE = re.compile(rf"^T-({DOMAINS})-(\d{{3}})-({TYPES})-(\d{{3}})$")
TEST_ENTRY_RE = re.compile(r"^(\S+)\s*→\s*(\S+)$")
COMMENT_IDS_RE = re.compile(r"·\s*(F-\S+)\s*·\s*(T-\S+)\s*$")
DEF_RE = re.compile(r"^\s*def (test_\w+)\(")


class MapRow:
    def __init__(self, section, line, feature_id, name, tests, contract):
        self.section = section  # 문제 번호
        self.line = line
        self.feature_id = feature_id
        self.name = name
        self.tests = tests  # [(테스트 ID, 테스트 이름)]
        self.contract = contract


def parse_map(text):
    """매핑 파일에서 「문제 N」 절의 표 행을 읽는다. (행 목록, 문제 목록)"""
    rows, problems = [], []
    section = None
    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        heading = re.match(r"^## 문제 (\d+)", line)
        if heading:
            section = int(heading.group(1))
            continue
        if line.startswith("## "):
            section = None
            continue
        if section is None or not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if cells[0] == "기능 ID" or set(cells[0]) <= set("-: "):
            continue  # 머리 줄 · 구분 줄
        if len(cells) != 5:
            problems.append(f"매핑 {number}줄: 칸이 {len(cells)}개다(기능 ID | 기능 | 코드 | 테스트 | 검증 기준 번호 = 5개)")
            continue
        tests = []
        if cells[3]:
            for entry in cells[3].split("<br>"):
                found = TEST_ENTRY_RE.match(entry.strip())
                if not found:
                    problems.append(f"매핑 {number}줄: 테스트 칸 「{entry.strip()}」이 `T-… → 이름` 꼴이 아니다")
                    continue
                tests.append((found.group(1), found.group(2)))
        rows.append(MapRow(section, number, cells[0], cells[1], tests, cells[4]))
    return rows, problems


def parse_comments(path, text):
    """테스트 파일에서 `# 기능:` 주석의 ID와 바로 아래 테스트 함수 이름을 읽는다. (주석 목록, 문제 목록)"""
    comments, problems = [], []
    lines = text.splitlines()
    for index, raw in enumerate(lines):
        if not raw.strip().startswith("# 기능:"):
            continue
        where = f"{path}:{index + 1}"
        ids = COMMENT_IDS_RE.search(raw)
        if not ids:
            problems.append(f"{where}: 주석 끝에 `· F-… · T-…`가 없다")
            continue
        function = None
        for below in lines[index + 1 :]:  # 데코레이터(`@override_settings(...)`, 여러 줄 포함)는 건너뛰고 첫 `def`를 찾는다
            if below.strip().startswith(("# 기능:", "class ")):
                break
            found = DEF_RE.match(below)
            if found:
                function = found.group(1)
                break
        if function is None:
            problems.append(f"{where}: 주석 바로 아래에 테스트 함수가 없다")
            continue
        comments.append({"where": where, "path": path, "feature_id": ids.group(1), "test_id": ids.group(2), "function": function})
    return comments, problems


def check_ids(problem, map_text, sources):
    """어긋나는 곳의 목록을 돌려준다(없으면 빈 목록). sources = {파일 경로: 내용} (테스트 폴더의 test*.py 전부)."""
    rows, problems = parse_map(map_text)
    defined = {name for text in sources.values() for name in re.findall(r"^\s*def (test_\w+)\(", text, re.M)}

    # --- 모든 절: 형식 · 중복 · 이어짐 · 이름 ---
    seen_features, seen_tests, counters = {}, {}, {}
    map_tests = {}  # 테스트 ID -> (행, 이름)
    for row in rows:
        where = f"매핑 {row.line}줄({row.feature_id})"
        feature = FEATURE_RE.match(row.feature_id)
        if not feature or feature.group(2) == "000":
            problems.append(f"{where}: 기능 ID가 `F-{{DOMAIN}}-{{NNN}}` 꼴이 아니다")
        if row.feature_id in seen_features:
            problems.append(f"{where}: 기능 ID가 매핑 {seen_features[row.feature_id]}줄과 겹친다")
        seen_features.setdefault(row.feature_id, row.line)
        for test_id, test_name in row.tests:
            test = TEST_RE.match(test_id)
            if not test or test.group(2) == "000" or test.group(4) == "000":
                problems.append(f"{where}: 테스트 ID {test_id}가 `T-{{DOMAIN}}-{{NNN}}-{{TYPE}}-{{NNN}}` 꼴이 아니다")
            else:
                if feature and (test.group(1), test.group(2)) != (feature.group(1), feature.group(2)):
                    problems.append(f"{where}: 테스트 ID {test_id}의 앞부분이 기능 ID와 다르다")
                key = (row.feature_id, test.group(3))
                counters[key] = counters.get(key, 0) + 1
                if int(test.group(4)) != counters[key]:
                    problems.append(f"{where}: 테스트 ID {test_id}의 뒤 번호가 {counters[key]:03d}이어야 한다(기능 · TYPE 안에서 001부터 이어 매긴다)")
            if test_id in seen_tests:
                problems.append(f"{where}: 테스트 ID {test_id}가 매핑 {seen_tests[test_id]}줄과 겹친다")
            seen_tests.setdefault(test_id, row.line)
            map_tests.setdefault(test_id, (row, test_name))
            if test_name not in defined:
                problems.append(f"{where}: 테스트 {test_name}이(가) 테스트 폴더에 없다")

    # --- 테스트 주석: 모든 파일의 형식 · 중복 ---
    comments = []
    for path, text in sources.items():
        found, comment_problems = parse_comments(path, text)
        comments.extend(found)
        problems.extend(comment_problems)
    seen_comment_ids = {}
    for comment in comments:
        if not FEATURE_RE.match(comment["feature_id"]) or not TEST_RE.match(comment["test_id"]):
            problems.append(f"{comment['where']}: 주석의 ID 형식이 규칙과 다르다({comment['feature_id']} · {comment['test_id']})")
        if comment["test_id"] in seen_comment_ids:
            problems.append(f"{comment['where']}: 테스트 ID {comment['test_id']}가 {seen_comment_ids[comment['test_id']]}과 겹친다")
        seen_comment_ids.setdefault(comment["test_id"], comment["where"])

    # --- 문제 N: 주석과 매핑 대조 ---
    own_files = [p for p in sources if re.search(rf"test_{problem}_(features|problem)\.py$", p.replace("\\", "/"))]
    for comment in comments:
        if comment["path"] not in own_files:
            continue
        entry = map_tests.get(comment["test_id"])
        if entry is None:
            problems.append(f"{comment['where']}: 테스트 ID {comment['test_id']}가 매핑에 없다")
            continue
        row, test_name = entry
        if comment["feature_id"] != row.feature_id:
            problems.append(f"{comment['where']}: 주석의 기능 ID {comment['feature_id']}가 매핑({row.feature_id})과 다르다")
        if comment["function"] != test_name:
            problems.append(f"{comment['where']}: 아래 함수 {comment['function']}가 매핑의 이름({test_name})과 다르다")
    commented = {c["test_id"]: c for c in comments}
    for row in rows:
        if row.section != problem:
            continue
        for test_id, test_name in row.tests:  # 테스트 칸이 빈 행은 tests가 비어 건너뛴다
            if test_id not in commented:
                problems.append(f"매핑 {row.line}줄({row.feature_id}): 테스트 {test_name}의 주석에 {test_id}가 없다")
    return problems


def load_repo():
    """실제 매핑 파일과 테스트 파일을 읽는다."""
    map_text = MAP_PATH.read_text(encoding="utf-8")
    sources = {}
    for folder in TEST_DIRS:
        for path in sorted((BASE_DIR / folder).glob("test*.py")):
            sources[f"{folder}/{path.name}"] = path.read_text(encoding="utf-8")
    return map_text, sources


def check_repo(problem):
    map_text, sources = load_repo()
    return check_ids(problem, map_text, sources)
