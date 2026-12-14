# 올리기 보고 — 교안 24쪽 「한 번에 올리기」

2026-12-14. 기준점 태그 `baseline`(`6335f34`)에서 한 번에 올렸다. 실제 DB(`bakerydemodb`)도 올렸다(아래 「실제 DB」). 올리기 전 복사본 `..\bakerydemodb.before`는 SHA256이 올리기 직전 DB와 같았다.

## 설치된 판

| 구성 | 원본 `.venv` | 새 `.venv312` | 근거 |
|---|---|---|---|
| Python | 3.10.22 | 3.12.16 | 키트 `..\.tools\python\cpython-3.12.16-windows-x86_64-none` |
| Django | 4.0.10 | 6.0.11 | `kituv.py pip install` 출력 |
| Wagtail | 2.16.3 | 8.1(키트 날짜 제한 2026-12-05 때문에 8.1.1이 아님) | 같음 |
| django-debug-toolbar | 3.8.1 | 8.0.0 | 같음 |
| Pillow | 9.5.0 | 13.0.0 | 같음 |
| wagtailfontawesome | 1.1.4 | 없음(P2) | `requirements/base.txt` |
| 충돌 | — | 없음 | `kituv.py pip check -p .venv312` → `All installed packages are compatible` |

## 테스트

| 판 | 결과 | 명령 |
|---|---|---|
| 원본(기준점) | 27 통과 · 건너뜀 0 | `.\.venv\Scripts\python.exe manage.py test` |
| 새 판 | 27 통과 · 건너뜀 0 (`Ran 27 tests in 14.936s` · `OK`) | `.\.venv312\Scripts\python.exe manage.py test` |
| 테스트 변경 | `tests/test_search.py` 하나 — K13 기대값에서 Bagel을 뺌(원본 버그, 사람의 판단, decisions) | `git diff baseline --stat -- tests` |
| 기대값 파일 | 변경 없음 | 같음 |

## 바꾼 파일

| 파일 | 무엇을 | 문제 |
|---|---|---|
| `requirements/base.txt` · `runtime.txt` | 목표 판, wagtailfontawesome 삭제, debug-toolbar `>=6.2`, Python 3.12.16 | P1 · P2 · P3 |
| `bakerydemo/*/models.py` · `base/blocks.py` · `urls.py` · `navigation_tags.py` · `load_initial_data.py` | `wagtail.core` → `wagtail`, `edit_handlers` → `panels`, `*ChooserPanel` · `StreamFieldPanel` → `FieldPanel` | P4 |
| `bakerydemo/*/migrations/0001` · `0002/0003` (8개) | `wagtail.core.` → `wagtail.` | P4 |
| `bakerydemo/base/migrations/0007_…` · `blog/migrations/0004_…` (새로) | 폼 필드 · 태그 필드 변경 | P7 |
| `bakerydemo/base/wagtail_hooks.py` | modeladmin 등록 삭제(다섯 모델은 스니펫으로 남음) | P5 |
| `bakerydemo/search/views.py` | `Query` import를 `wagtail.contrib.search_promotions.models`로 | P6 |
| `bakerydemo/settings/base.py` | 앱 목록 정리, `USE_L10N` · 검색 `INDEX` 삭제 | P2 · P4 · P5 · P6 · P8 |
| `bakerydemo/templates/includes/head.html` | `{% fontawesome_css %}` → 같은 `<link>` 한 줄 | P2 |
| `bakerydemo/base/fixtures/bakerydemo.json` | 페이지 31 `locale`, 검색 기록 6건 모델 이름, 권한 6건 새 형식(값 그대로) | P11 |
| `harness/CONTRACT.md` | 「테스트」 칸 · 「기준점」 표(4부 기능 고정분) | — |

## 함께 확인한 것

| 항목 | 결과 |
|---|---|
| `manage.py check` | 오류 없음. 경고 1: `wagtailadmin.W003` `WAGTAILADMIN_BASE_URL` 없음(관리 화면) |
| `makemigrations --check --dry-run` | `No changes detected` |
| 옛 import | `wagtail.core` · `edit_handlers` · `StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel` · `modeladmin` 없음 |

## 실제 DB

`.\.venv312\Scripts\python.exe manage.py migrate`(마이그레이션 59개 모두 OK) → `update_index`(72개) → `migrate --check` 통과.
개수는 저장소 밖 스크립트가 SQLite를 읽기 전용으로 열어 셌다.

| 데이터 | 올리기 전(`..\bakerydemodb.before`) | 올린 뒤(`bakerydemodb`) | 같은가 |
|---|---|---|---|
| 페이지 | 31 | 31 | 같음 |
| 이미지 | 37 | 37 | 같음 |
| 문의 기록 | 1 | 1 | 같음 |
| 태그 · 태그 연결 | 13 · 12 | 13 · 12 | 같음 |
| 빵 페이지 · 매장 영업시간 · 사람 | 11 · 42 · 4 | 11 · 42 · 4 | 같음 |
| 검색 색인 | 72 | 72(새로 만듦) | 같음 |
| 페이지 locale 없음 | 0 | 0 | 같음 |
| **검색 기록 · 일별 기록** | **3 · 3**(chocolate · london · circus) | **0 · 0** | **사라짐** |

검색 기록이 사라진 까닭: `wagtailsearch.0008_remove_query_and_querydailyhits_models`(옛 표 삭제)가 `wagtailsearchpromotions.0004_copy_queries`(새 표로 복사)보다 먼저 실행됐다(`migrate` 출력 순서). 2.16에서 8.1로 한 번에 건너뛰면 생기는 일로 보인다(추측 — 판을 나눠 올렸다면 5.x에서 복사됐을 것). gap G25에서 예상한 위험이다. 화면 · API에는 보이지 않는 관리 화면 통계다. 되살릴지는 사람이 정한다(복사본에 남아 있음).

## 남은 경고(`-Wa`)

| 경고 | 어디서 | 판단 |
|---|---|---|
| `ResourceWarning: Unclosed file <SpooledTemporaryFile>` | `wagtail/images/models.py:602`(패키지 안, 그림 변환본 만들 때) | 앱 코드 밖. 고칠지 사람이 정함 |
| `UserWarning: Not reading …\.env` | django-dotenv(`.env` 파일 없음) | 원본에서도 남. 동작 영향 없음 |
| `wagtailadmin.W003` | 설정 `WAGTAILADMIN_BASE_URL` 없음 | `settings/dev.py`의 `BASE_URL`이 이름만 바뀐 것. 변경 범위 밖이라 사람이 정함 |

`DeprecationWarning`은 없다.

## 남은 일

- fontawesome CSS · 글꼴을 `bakerydemo/static/wagtailfontawesome/`로 복사 — 이 세션은 `.venv` 안의 파일을 명령으로 읽을 수 없어 사람이 한다. 테스트는 이 파일을 부르지 않아 통과했지만, 복사 전에는 화면의 아이콘(바닥글 · 경로 표시 홈)이 보이지 않는다.
- 실제 DB의 검색 기록 3 · 일별 기록 3을 복사본에서 되살릴지 — 사람이 정한다.
- 일부러 깨 보기 K15–K26 — `notes/break-check.md`.
