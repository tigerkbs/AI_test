# 일부러 깨 보기 (교안 23쪽 4단계) — 진행 기록

2026-12-14. 버그를 하나씩 넣고 → 해당 영역 테스트를 원본 `.venv`로 돌리고 → `git restore <파일>`로 되돌렸다. 중단 시점에 앱 코드 변경은 없다(`git status`: `bakerydemo/` 변경 없음).

| keep | 넣은 버그 | 고친 곳 | 결과 |
|---|---|---|---|
| K1 | 메뉴 순서를 뒤집음 | `base/templatetags/navigation_tags.py:42` `.reverse()` | FAIL(K1 · K2) |
| K2 | ☰가 여는 대상을 없는 id로 | `templates/includes/header.html:8` `data-target` | FAIL(K2만) |
| K3 | 최신 순 → 오래된 순 | `blog/models.py:174` | FAIL(K3만) |
| K4 | 태그를 거꾸로 정렬 | `blog/models.py:218` | FAIL(K4만) |
| K5 | 태그로 거르지 않음 | `blog/models.py:209` | FAIL(K5만) |
| K6 | 글 본문을 뺌 | `templates/blog/blog_page.html:33` | FAIL(K6 여섯 글 모두) |
| K7 | 목록에서 원산지를 뺌 | `templates/breads/breads_index_page.html:28` | FAIL(K7만) |
| K8 | 상세의 원산지 자리에 종류 | `templates/breads/bread_page.html:35` | FAIL(K8만) |
| K9 | 매장 목록 역순 | `locations/models.py:118` | FAIL(K9만) |
| K10 | 여는 시각을 24시간 표기로 | `templates/locations/location_page.html:52` | FAIL(K10 두 매장) |
| K11 | 닫는 시각 비교 `gte` → `gt` | `locations/models.py:193` | FAIL(K11 월 18:00 한 칸만 — 경계값이 잡음) |
| K11-1 | 화 · 목 원본 버그를 고쳐 봄 | `locations/models.py:188` | FAIL(K11-1 네 칸) |
| K12 | 매장 제목에 slug | `templates/locations/location_page.html:20` | FAIL(K12 세 주소) |
| K13 | 매장 검색 결과를 뺌 | `search/views.py:35` | FAIL(K13만) |
| K14 | 안내 문구를 바꿈 | `templates/search/search_results.html:34` | FAIL(K14만) |
| K15 | 필수 `*` 표시를 뺌 | `templates/base/form_page.html:40` | 1차: 사람이 중단. 2차(아래): FAIL |

## 이어서 — K15–K26 (2026-12-14, 올리기 커밋 `e54b6b5` 뒤)

새 판(`.venv312`)에서 같은 방법으로 했다. 버그마다 해당 테스트 파일만 돌리고 `git restore <파일>`로 되돌렸다. 끝난 뒤 `git status --short`는 비어 있다.

| keep | 넣은 버그 | 고친 곳 | 결과 |
|---|---|---|---|
| K15 | 필수 `*` 표시를 뺌 | `templates/base/form_page.html:40` | FAIL(K15 · K18 — K18도 다시 나온 폼을 `*`로 확인) |
| K16 | 감사 문구를 뺌 | `templates/base/form_page_landing.html:10` | FAIL(K16만) |
| K17 | `FormPage.send_mail`을 아무것도 안 하게 덮음 | `base/models.py` FormPage | FAIL(K17만 — 메일 0통) |
| K18 | 이메일 칸을 `CharField`로(형식 검사 없음) | `base/models.py` FormPage `form_builder` | FAIL(K18만 — 틀린 이메일에 감사 화면) |
| K19 | 갤러리 그림 역순 | `base/templatetags/gallery_tags.py:11` | FAIL(K19만) |
| K20 | 소개 본문을 뺌(제안한 「제목 제거」는 테스트가 본문 문구를 보므로 바꿈) | `templates/base/standard_page.html:10` | FAIL(K20만) |
| K21 | `WAGTAILAPI_LIMIT_MAX = 10` | `settings/base.py` | FAIL(K21 · K22 · K23 — 둘 다 `limit=20`으로 나눠 받음) |
| K22 | 페이지 API를 id 역순으로 | `api.py` PagesAPIViewSet 덮기 | FAIL(K22 · K23 — K23이 첫 항목 id 60을 봄) |
| K23 | `WAGTAILAPI_BASE_URL = 'http://example.com'` | `settings/base.py` | FAIL(K22 · K23 · K24 — 기대값 응답에 주소가 들어 있음) |
| K24 | `BreadPage`에 `api_fields = [APIField('origin')]` | `breads/models.py` | **PASS — 테스트가 못 잡음** |
| K25 | 그림 엔드포인트 등록을 뺌 | `api.py:14` | FAIL(K25만 — 404) |
| K26 | 데이터를 넣은 뒤 그림 하나 삭제 | `base/management/commands/load_initial_data.py:41` | FAIL(K26 — 36 ≠ 37) |

### K24가 못 잡은 까닭

K24의 네 요청은 모두 `type=` 없는 목록 주소(`/api/v2/pages/?fields=*&id=…`)다. Wagtail 목록 API는 이때 기본 `Page` 모델로 필드를 고른다(`.venv312/Lib/site-packages/wagtail/api/v2/views.py:381` `model = self.get_queryset().model`). 그래서 `BreadPage` 등에 `api_fields`가 더해져도 응답이 바뀌지 않는다. keep K24가 지키려는 「빵 원산지 · 영업시간 같은 필드는 API에 없다」를 잡으려면 상세 주소(`/api/v2/pages/39/`)나 `type=breads.BreadPage&fields=*`로도 불러야 한다. 기준점 뒤라 테스트는 고치지 않았다 — 고칠지는 사람이 정한다.

### K24 고침 (사람 지시, decisions.md)

`tests/test_api.py` K24에 상세 주소와 `type=<종류>&fields=*` 목록 확인을 더했다(맨 위 항목이 `id · meta · title`뿐인지). 기대값 파일은 그대로다.

| 확인 | 결과 |
|---|---|
| 원본(저장소 밖 기준점 사본 + `.venv`) `manage.py test tests.test_api` | `Ran 5 tests` OK |
| 새 판 `.venv312` `manage.py test tests.test_api` | `Ran 5 tests` OK |
| 같은 버그(`BreadPage.api_fields = [APIField('origin')]`) 다시 넣음 | FAIL 2건(`/api/v2/pages/39/`, `?type=breads.BreadPage&fields=*&id=39` — `origin`이 더 있음) → 되돌림 |
| 새 판 전체 `manage.py test` | `Ran 27 tests in 15.616s` OK |
