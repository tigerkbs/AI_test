# 검증 기준 — bakerydemo를 Wagtail 8.1 · Django 6 · Python 3.12로 올린다

- 검증 기준 = 올리기가 끝났다고 볼 조건(완료 기준)과, 올리기 전후에 바뀌면 안 되는 기능(유지할 기능), 고쳐도 되는 파일(변경 범위)의 목록이다. 판을 올리기 전에 쓴다.
- 요청: `notes/request.md` · 지킬 기능: `notes/keep.md` · 풀 문제: `notes/problems.md` · 사람의 판단: `notes/decisions.md`
- 테스트가 「맞다」고 볼 값은 **2022년 원본(태그 `legacy-start` · `.venv`)이 실제로 낸 출력**이다(특성 테스트). 옳은 동작이 아니라 지금 동작을 지킨다. 원본 버그도 지키고 표시만 한다.

| 이 문서의 절 | 채우는 때 | 채우는 사람 |
|---|---|---|
| 목표 · 완료 기준 · 변경 범위 | 3부 하네스(지금) | Claude가 쓰고 내가 쓰기 확인 창에서 승인 |
| 유지할 기능 표의 「테스트」 칸 | 4부 기능 고정 | feature-tests 스킬(내가 확인) |
| 완료 기준 표의 「결과」 칸 | 4부 완료 확인 | 전후 비교 보고(`notes/report.md`)를 보고 내가 |

## 목표

올리기가 끝나면 참이 되는 것 — 판 번호로.

| 구성 | 지금(원본 `.venv`) | 목표(새 가상환경 `.venv312`) |
|---|---|---|
| Python | 3.10.22 | 3.12.x(키트 `..\.tools\python\cpython-3.12.16-*`) |
| Django | 4.0.10 | 6.0.x |
| Wagtail | 2.16.3 | 8.1.x |
| 함께 깔리는 패키지 | `setup/lock-2022.txt` 38개 | Wagtail 8.1이 요구하는 범위(`notes/gap.md` 「공식 문서」 아래) 안, `pip check` 충돌 없음 |

- 그대로 둘 것: 유저가 쓰는 화면과 외부 연동 API의 결과(아래 「유지할 기능」), 실제 DB의 데이터.
- 범위 밖: 관리 화면(`/admin/`), 배포 설정(`settings/production.py` · `requirements/production.txt` · Docker · Heroku · Vagrant 파일), 지원 끝난 JS 교체(`notes/problems.md` 「올리지 않은 줄」).

## 유지할 기능 (기능 중심 테스트: 원본과 새 판에서 모두 통과)

`notes/keep.md`의 한 줄이 테스트 하나다. 값은 `notes/keep.md`의 「값:」과 `tests/expected/`(원본 출력)에 있다. 「테스트」 칸은 4부 기능 고정에서 채운다.

| keep | 지킬 기능 (사람이 읽는 이름) | 표시 | 테스트 |
|---|---|---|---|
| K1 | 위 메뉴로 모든 화면에 가고, 로고로 홈에 간다 | | `tests/test_menu.py` `test_k01_menu_and_logo_reach_every_page` |
| K2 | 좁은 창에서 ☰로 메뉴가 열리고 닫힌다 | 브라우저 테스트 | `tests/test_menu.py` `test_k02_hamburger_opens_and_closes_menu` (+ `tests/browser/k02_menu_toggle.mjs`) |
| K3 | 블로그 글이 최신 순으로 날짜 · 글쓴이와 함께 보인다 | | `tests/test_blog.py` `test_k03_posts_newest_first_with_date_and_authors` |
| K4 | 블로그 태그 단추가 보인다 | | `tests/test_blog.py` `test_k04_tag_buttons` |
| K5 | 태그를 누르면 그 태그의 글만 같은 순서로 남는다 | 원본 특이(날짜순 아님) | `tests/test_blog.py` `test_k05_tag_shows_only_its_posts_원본특이` |
| K6 | 블로그 글이 열린다 | | `tests/test_blog.py` `test_k06_post_opens` |
| K7 | 빵 목록에 빵마다 원산지와 종류가 같은 순서로 보인다 | | `tests/test_breads.py` `test_k07_bread_list_with_origin_and_type` |
| K8 | 빵 상세에 원산지와 종류가 보인다 | | `tests/test_breads.py` `test_k08_bread_detail_shows_origin_and_type` |
| K9 | 매장 목록에 매장과 주소가 같은 순서로 보인다 | | `tests/test_locations.py` `test_k09_location_list_with_address` |
| K10 | 매장 상세에 요일별 영업시간이 보인다 | | `tests/test_locations.py` `test_k10_opening_hours_by_day` |
| K11 | 매장 영업 상태 문구가 시각에 따라 지금처럼 나온다 | 시각 고정 | `tests/test_locations.py` `test_k11_open_status_follows_the_clock` |
| K11-1 | 화 · 목에는 영업시간 안이어도 closed로 나온다 | 원본 버그(올리기 뒤 고친다 — decisions) | `tests/test_locations.py` `test_k11_1_tue_thu_always_closed_원본버그` |
| K12 | 매장 주소(slug)로 들어가면 지금 이름이 보인다 | 원본 특이 | `tests/test_locations.py` `test_k12_old_slugs_show_current_names_원본특이` |
| K13 | 검색하면 맞는 빵 · 글 · 매장이 같은 순서로 나온다 | | `tests/test_search.py` `test_k13_search_finds_breads_posts_and_locations_in_order` |
| K14 | 맞는 것이 없으면 안내 문구가 나온다 | | `tests/test_search.py` `test_k14_no_match_shows_notice` |
| K15 | 문의 화면에 입력 항목이 보인다 | | `tests/test_contact.py` `test_k15_form_fields` |
| K16 | 문의를 보내면 감사 화면이 뜬다 | | `tests/test_contact.py` `test_k16_send_shows_thanks` |
| K17 | 문의를 보내면 기록이 저장되고 알림 메일이 만들어진다 | 화면에 안 보이는 결과 | `tests/test_contact.py` `test_k17_send_saves_record_and_makes_mail` |
| K18 | 잘못 보내면 폼이 다시 나오고 기록이 늘지 않는다 | | `tests/test_contact.py` `test_k18_bad_input_shows_form_again_without_saving` |
| K19 | 갤러리에 그림이 같은 순서로 보인다 | | `tests/test_gallery_about.py` `test_k19_gallery_pictures_in_order` |
| K20 | About에 소개 글이 보인다 | | `tests/test_gallery_about.py` `test_k20_about_text` |
| K21 | `/api/v2/pages/`의 개수 · 항목 이름 · limit이 같다 | | `tests/test_api.py` `test_k21_count_item_names_and_limit` |
| K22 | API 페이지 30개의 id · 종류 · slug · 제목 · 순서가 같다 | | `tests/test_api.py` `test_k22_every_page_same_as_original` (`tests/expected/k22_api_pages.json`) |
| K23 | API 주소의 호스트가 같다(`127.0.0.1:8000`) | 원본 특이 | `tests/test_api.py` `test_k23_urls_use_site_host_원본특이` |
| K24 | API `fields=*` 항목이 같다 | 원본 특이 | `tests/test_api.py` `test_k24_fields_all_returns_same_items_원본특이` (`tests/expected/k24_api_fields_all.json`) |
| K25 | `/api/v2/images/`가 열리고 개수가 같다 | | `tests/test_api.py` `test_k25_images_endpoint` |
| K26 | 페이지와 이미지 수가 같다 | | `tests/test_data.py` `test_k26_page_and_image_counts` |

## 완료 기준

내가 돌릴 명령과 기대하는 결과다. 명령은 `modernize\bakerydemo`의 명령 창에서 친다. 넷이 모두 참이면 끝이다(교안 1부 「완료 조건」).

| # | 완료 조건 | 명령 · 확인 방법 | 기대하는 결과 | 결과 |
|---|---|---|---|---|
| C1 | 목표 판으로 돈다 | `.\.venv312\Scripts\python.exe --version` · `.\.venv312\Scripts\python.exe -m pip show wagtail django` · `.\.venv312\Scripts\python.exe -m pip check` | Python 3.12 · Wagtail 8.1.x · Django 6.0.x · 「No broken requirements found.」 | |
| C2 | 유저가 쓰는 기능이 그대로다 | `.\.venv312\Scripts\python.exe manage.py test`(+ K2 브라우저 테스트) · 새 서버에서 교안 1부의 화면 다시 보기 | 모두 통과, 건너뛴 테스트 0, 테스트 수가 기준점보다 줄지 않음 · 화면이 원본과 같음 | |
| C3 | 외부 연동 API 응답과 DB 데이터가 그대로다 | 같은 테스트(K21–K26) · 실제 DB를 올린 뒤 페이지 · 이미지 · 문의 · 태그 수 | 테스트 통과 · 페이지 31 · 이미지 37 · 문의 1 · 태그 13(올리기 전과 같음). 그림 변환본(캐시)은 세지 않는다 | |
| C4 | 기준점과 올린 결과가 커밋되어 있다 | `git log --oneline` · `git tag` · `git status` | 기준점 태그와 올린 커밋이 있고, 남은 변경이 없다 | |

4부 기능 고정이 끝날 때 채운다(C2의 비교 기준):

| 항목 | 값 |
|---|---|
| 기준점 태그 | `baseline` (커밋 `6335f34`) |
| 기준점의 테스트 수 · 통과 · 건너뜀 | `Found 27 test(s).` · `Ran 27 tests in 34.271s` · `OK` — 27 통과 · 건너뜀 0 (`.\.venv\Scripts\python.exe manage.py test`) |
| K2 브라우저 테스트 실행 명령과 기준점 결과 | 따로 없음 — `manage.py test` 안에서 돈다(`tests.test_menu.MenuToggleBrowserTests`, Edge 헤드리스 + Node). 기준점 결과 통과(decisions D3) |

함께 확인할 것(완료 조건을 받치는 것):
- `.\.venv312\Scripts\python.exe manage.py check` → 「System check identified no issues」
- `.\.venv312\Scripts\python.exe manage.py makemigrations --check --dry-run` → 「No changes detected」
- `git diff <기준점 태그> --stat -- tests` → 출력 없음(테스트와 기대값이 기준점 그대로)
- `notes/problems.md`의 P1–P11마다 「확인 방법」이 「완료 상태」를 보인다
- 남은 지원 중단 경고(`-Wa`)는 목록으로 `notes/report.md`에 남기고, 고칠지는 내가 정한다

## 변경 범위

올리기 단계(fix-issue)에서 고쳐도 되는 파일과 고치면 안 되는 파일이다. 근거는 `notes/problems.md`의 P 번호.

### 고칠 파일

| 파일 · 폴더 | 무엇을 | 문제 |
|---|---|---|
| `requirements/base.txt` | 목표 판 범위, wagtailfontawesome 빼기, debug-toolbar 판 | P1 · P2 · P3 |
| `runtime.txt` | Python 3.12 | P1 |
| `bakerydemo/settings/base.py` | 앱 목록(`wagtail.core` · `modeladmin` · `wagtailfontawesome`), `USE_L10N`, 검색 `INDEX` | P2 · P4 · P5 · P6 · P8 |
| `bakerydemo/urls.py` | `wagtail.core` import, debug-toolbar | P3 · P4 |
| `bakerydemo/base/models.py` · `blog/models.py` · `breads/models.py` · `locations/models.py` · `base/blocks.py` | import 경로, 편집 패널, StreamField | P4 · P7 |
| `bakerydemo/*/migrations/*.py` | 기존 파일의 `wagtail.core` import, 새 마이그레이션 추가 | P4 · P7 |
| `bakerydemo/base/wagtail_hooks.py` | modeladmin 등록 빼기 | P5 |
| `bakerydemo/search/views.py` | 검색 기록 모델 import | P4 · P6 |
| `bakerydemo/base/templatetags/navigation_tags.py` · `base/management/commands/load_initial_data.py` | import 경로 | P4 |
| `bakerydemo/base/fixtures/bakerydemo.json` | `locale` (P11을 풀 방법이 fixture 수정일 때만. 내용 값은 바꾸지 않는다) | P11 |
| `bakerydemo/templates/includes/head.html` | `{% fontawesome_css %}`를 같은 `<link>` 한 줄로 | P2 |
| `bakerydemo/static/wagtailfontawesome/` (새로) | fontawesome.css와 글꼴 6개 — 패키지 파일 그대로(복사 명령은 그때 묻는다) | P2 |
| `manage.py` · `bakerydemo/wsgi.py` | django-dotenv가 돌지 않을 때만 | P3 |

- 이 밖의 앱 코드 · 템플릿은 테스트가 실패해 원인 분석(`analyze-cause`)이 가리키고 내가 승인할 때만 고친다.

### 고치지 않을 파일

| 파일 · 폴더 | 이유 |
|---|---|
| `tests/` · `tests/expected/` | 기준점 뒤 테스트와 기대값은 그대로(CLAUDE.md) |
| `notes/request.md` · `notes/keep.md` | 지킬 기능의 기준 |
| `harness/CONTRACT.md` | 이 문서. 「결과」 · 「테스트」 칸만 정한 때에 채운다 |
| `.venv/` · 태그 `legacy-start` | 원본 — 기대값의 출처 |
| `bakerydemodb` | 실제 DB — 테스트가 모두 통과한 뒤 「실제 DB 올리기」에서만, 복사본(`..\bakerydemodb.before`)을 둔 뒤 |
| `bakerydemo/locations/models.py`의 영업 상태(`is_open`) · `locations/choices.py` | 원본 버그(K11-1) — 올리기 뒤 따로 고친다(decisions) |
| `bakerydemo/static/js/` · `static/css/`(jQuery · bootstrap 등) | 올리기와 별개(gap G23) |
| `bakerydemo/settings/production.py` · `requirements/production.txt` · `requirements.txt` · 배포 파일(Dockerfile · docker-compose · Procfile · app.json · Vagrantfile · vagrant/ · .gitpod* · .travis.yml · stellar.yaml) | 범위 밖(배포) |
| `../setup/` · `../optional-skills/` · `../.tools/` | 키트 파일 |

## 하지 말 것

- 기준점 태그 뒤 테스트 · 기대값 · 이 문서(「결과」 · 「테스트」 칸 빼고) 수정
- 테스트를 통과시키려고 테스트 데이터의 값에 맞춘 분기나 상수 넣기
- 원본 동작을 바꾸는 수정을 내 판단(`notes/decisions.md`) 없이 하기
