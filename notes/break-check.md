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
| K15 | 필수 `*` 표시를 뺌 | `templates/base/form_page.html:40` | **확인 못 함** — 실행 중 사람이 중단, 파일은 되돌림 |

## 남은 것 — 여기서부터 다시

K15 · K16 · K17 · K18(문의) → K19 · K20(갤러리 · 소개) → K21–K25(API) → K26(데이터).
제안: K16 감사 문구 제거(`form_page_landing.html:10`), K17 FormPage에 `send_mail`을 아무것도 안 하게 덮기, K18 이메일 칸 검사를 빼기, K19 갤러리 역순(`gallery_tags.py:11`), K20 제목 제거(`header-hero.html:22`), K21 `WAGTAILAPI_LIMIT_MAX = 10`, K22–K24 `BreadPage`에 `api_fields`, K25 그림 엔드포인트 제거(`api.py:14`), K26 `load_initial_data.py:41` 데이터 일부 제외.
