# 풀 문제 (초안)

`notes/gap.md`에서 올리기를 막는 줄(■)과 `notes/keep.md`의 기능을 깨뜨릴 수 있는 줄(□)만 문제로 올렸다. 무엇을 풀지는 사람이 고른다.
확인 명령은 `modernize\bakerydemo`의 명령 창에서 친다. `.venv312`는 올린 뒤 새로 만들 가상환경이다.

## 얽힌 문제 — 함께 풀어야 한다
- **P1 · P4 · P5 · P7은 한 덩어리다.** 판을 올리면(P1) 옛 import(P4) · modeladmin(P5) · 마이그레이션(P7)이 한꺼번에 깨진다. 하나만 먼저 풀 수 없다. 교안의 「한 번에 올린다」가 이 묶음이다.
- **P2는 P1과 얽힌다.** 새 가상환경에서는 setuptools와 wagtailfontawesome 판이 함께 정해진다.
- **P6은 P7과 얽힌다.** 검색 기록 표가 옮겨지는 것은 마이그레이션 때 일어난다.
- **P11은 기능 고정(4부)과 얽힌다.** 테스트 DB에 예제 데이터를 넣는 방법을 정할 때, 새 판에서도 같은 데이터가 들어가는지를 함께 봐야 한다. 원본에서 통과하던 테스트가 새 판에서 데이터 단계부터 깨질 수 있다.
- 근거 표시 [A] · [W x.y] · [P …] · [DT] · [D x.y]는 `notes/gap.md` 「공식 문서」 표를 따른다.

## 문제

| # | 문제 | 근거 | 완료 상태 | 확인 방법 |
|---|---|---|---|---|
| P1 | 판이 서로 묶여 하나만 올릴 수 없다. Wagtail `<2.17` · Django `<4.1` · Python 3.10 · Pillow 9.5와 함께 깔리는 패키지들(drf · modelcluster · taggit · treebeard · django-filter · draftjs-exporter · bs4 · willow). 8.1은 새 패키지 7개(django-ninja · pydantic · django-tasks · modelsearch 등)도 요구한다 | gap G1 · G2 · G3 · G4 · G8. `requirements/base.txt:1,3`, `runtime.txt:1`, `setup/lock-2022.txt:9-39`, [A] 지원 표, [P wagtail] | 새 가상환경이 Python 3.12이고, Wagtail 8.1.x · Django 6.x가 깔렸으며, 의존성 충돌이 없다 | `.\.venv312\Scripts\python.exe --version` → 3.12 · `.\.venv312\Scripts\python.exe -m pip show wagtail django` → 8.1 · 6 · `.\.venv312\Scripts\python.exe -m pip check` → 충돌 없음 |
| P2 | wagtailfontawesome가 5.0에서 없어진 `wagtail.core`와 없어질 `pkg_resources`를 import해 8.1에서 쓸 수 없다(최신 1.2.1, 2020년 뒤 새 판 없음). 템플릿이 늘 그 태그를 부른다. 안 맞으면 모든 화면이 깨지고, 빼면 아이콘(바닥글 · 경로 표시의 홈)이 사라진다 | gap G5 · G21. `wagtailfontawesome/wagtail_hooks.py:2,10`, [P 패키지] wagtailfontawesome, `templates/includes/head.html:30-31`, `templates/tags/breadcrumbs.html:11`, `templates/includes/footer.html:9-27` | (decisions: 패키지를 빼고 CSS · 글꼴을 저장소 정적 파일로) wagtailfontawesome가 설치 목록 · 앱 목록에 없고, 서버가 `pkg_resources` 경고 없이 뜨며, `<head>`의 `fontawesome.css` 링크와 바닥글 아이콘 셋 · 경로 표시의 홈 아이콘이 원본과 같다 | `.\.venv312\Scripts\python.exe -m pip show wagtailfontawesome` → 없음 · `.\.venv312\Scripts\python.exe -Wa manage.py check` 출력에 `pkg_resources` 없음 · `/static/wagtailfontawesome/css/fontawesome.css` 200 · 새 서버에서 `/blog/wild-yeast/` 경로 표시와 바닥글을 원본 화면과 견준다 |
| P3 | 개발 도구 debug-toolbar가 `<4`로 묶여 있는데 Django 6.0 지원은 6.2.0부터다(최신 9.0.0은 `django>=5.2`). `urls.py`와 미들웨어가 늘 불러서 안 맞으면 서버가 안 뜬다. django-dotenv는 최신 1.4.2(2017)이고 Python 3.12 지원을 밝히지 않았다(도는지는 추측) | gap G6 · G7. `requirements/base.txt:2,5`, `settings/base.py:66,78`, `urls.py:5,24`, `manage.py:5,9`, [DT], [P 패키지] | debug-toolbar가 Django 6을 지원하는 판이고, `manage.py check`가 오류 없이 끝나고 서버가 뜬다 | `.\.venv312\Scripts\python.exe manage.py check` → 「System check identified no issues」 · `.\.venv312\Scripts\python.exe manage.py runserver 8040` 후 `/` 200 |
| P4 | 옛 import 경로(`wagtail.core`)와 옛 편집 패널(`StreamFieldPanel` 등)이 5.0에서 없어졌다. 앱 코드와 마이그레이션 파일이 쓴다 | gap G9 · G10. `settings/base.py:60`, `urls.py:9`, 앱마다 `models.py`, `base/blocks.py:3`, `search/views.py:5`, migrations 각 파일, [W 3.0] [W 5.0] | 저장소 코드에 `wagtail.core` · `edit_handlers` · `StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel`이 남지 않고, check가 통과한다 | `git grep -n -E "wagtail\.core\|edit_handlers\|StreamFieldPanel\|ImageChooserPanel\|SnippetChooserPanel" -- bakerydemo` → 0줄 · `manage.py check` 통과 |
| P5 | `wagtail.contrib.modeladmin`이 6.0에서 없어졌다. 관리 화면은 범위 밖이지만 앱 목록과 hooks가 불러서 서버가 안 뜬다 | gap G11. `settings/base.py:57`, `base/wagtail_hooks.py:1-2,71-72`, [W 6.0] | (decisions: 빼기) 앱 목록과 `wagtail_hooks.py`에 modeladmin이 없고, 서버가 뜨며, 다섯 모델(BreadIngredient · BreadType · Country · People · FooterText)이 스니펫으로 남는다 | `manage.py check` 통과 · `git grep -n "modeladmin" -- bakerydemo` → 0줄 · `git grep -n "@register_snippet" -- bakerydemo` → 5줄 |
| P6 | 검색 화면이 쓰는 검색 기록 모델(`Query`)이 `search_promotions`로 옮겨졌다. 옮기지 않으면 검색 화면이 깨지고, 일별 검색 기록이 남지 않는다. 검색은 7.2부터 django-modelsearch로 옮겨졌고, 검색 설정의 `INDEX` 옵션은 8.0에서 없어졌다 | gap G12 · G17 · G25 · G29. `search/views.py:6,38-41`, `settings/base.py:179-184`, DB `wagtailsearch_query` 3 · `querydailyhits` 3, [W 5.0] `copy_daily_hits_from_wagtailsearch`, [W 7.2] [W 8.0] | 검색 화면이 원본과 같은 결과를 내고(K13 · K14), 검색 기록의 단어와 일별 기록이 올리기 전과 같다 | 기능 중심 테스트 K13 · K14 통과 · 올리기 전후 검색 기록 수를 센다(`notes/report.md`의 데이터 줄) |
| P7 | StreamField 저장 형식이 JSON으로 바뀌고, 2.16 → 8.1 마이그레이션을 이어 적용해야 한다. 실제 DB의 본문 · 페이지 · 그림 · 문의 · 태그가 그대로 남아야 한다 | gap G13 · G24 · G26 · G27. 앱 `models.py`의 `StreamField(` 7곳, DB `django_migrations`, 교안 부록 40쪽 | 빠진 마이그레이션이 없고, 실제 DB를 올린 뒤 페이지 31 · 이미지 37 · 문의 1 · 태그 13이 그대로이며, 본문 화면이 원본과 같다 | `.\.venv312\Scripts\python.exe manage.py makemigrations --check --dry-run` → 「No changes detected」 · 올리기 전후 개수 표 · 테스트 K6 · K8 · K16 · K20 · K26 통과 |
| P8 | `USE_L10N` 설정이 Django 5.0에서 없어졌다. 날짜 · 시각 표시 형식이 바뀔 수 있다(추측) | gap G14. `settings/base.py:152`, [D 5.0] | 블로그 날짜(「Feb. 24, 2019」)와 영업시간(「9 a.m.」)이 원본과 같다 | 테스트 K3 · K10 통과 |
| P9 | 외부 연동 API의 주소와 항목이 새 판에서 바뀔 수 있다(추측). 릴리스 노트에 주소 변경은 없고, v2 API는 8.1에서 그대로다(8.2부터 경고, 9.0에서 제거) | gap G19 · G20. `api.py:1-15`, DB 사이트 주소 `127.0.0.1:8000`, [W 4.0] [W 6.0] [W 8.1] | `/api/v2/pages/` · `/api/v2/images/`의 개수, 항목 이름, 값, 주소가 원본과 같다 | 테스트 K21–K25 통과 |
| P10 | 정렬 없이 DB 순서를 쓰는 목록이 있다. 올리면서 순서가 바뀔 수 있다 | gap G16 · G17. `blog/models.py:206-210`, `search/views.py:35-36` | 태그 페이지와 검색 결과의 순서가 원본과 같다 | 테스트 K5 · K13 통과 |
| P11 | 예제 데이터 fixture에 `locale`이 없다. 7.3부터 페이지 fixture는 `locale_id`를 직접 적어야 해서, 새 판에서 `load_initial_data`(셋업 · 테스트 DB에 예제 데이터를 넣는 명령)가 실패하거나 다르게 넣을 수 있다(실패하는지는 추측) | gap G28. `base/fixtures/bakerydemo.json`(페이지 31개, `"locale"` 0건), `base/management/commands/load_initial_data.py`, [W 7.3] | 새 판에서 예제 데이터가 원본과 같은 수(페이지 31 · 이미지 37)로 들어가고, 그 데이터로 기능 중심 테스트가 돈다 | `.\.venv312\Scripts\python.exe manage.py test` → 데이터 준비 단계에서 오류 없음 · 테스트 DB의 페이지 · 이미지 수 |

## 올리지 않은 줄

| gap | 이유 |
|---|---|
| G15 배포 설정의 저장소 설정 | `settings/production.py`에만 있고 이 챌린지는 `dev` 설정으로 돈다. 유저 기능에 영향 없음 |
| G18 영업 상태 시간대 · 화목 버그 | 올리기와 무관한 원본 버그. 올리기가 끝난 뒤 따로 고친다(`notes/decisions.md`) |
| G22 템플릿 태그 · 출력 HTML | 8.1에도 있는 태그다(릴리스 노트에 제거 없음). 바뀌는 것은 HTML 세부(리치텍스트 파서 · 블록 CSS 클래스 · JPEG 품질)라 유저가 보는 글은 같을 것이다(추측). 글이 바뀌면 기능 중심 테스트(K1 · K3 · K6 · K7 · K19)가 잡는다 |
| G30 `DEFAULT_AUTO_FIELD` 기본값 변경 | `settings/base.py:91`에서 `AutoField`로 직접 정해 두어 영향이 없다([D 6.0]) |
| G23 지원 끝난 JS(jQuery 1.12.4 · bootstrap.js 3.3.7) | 저장소 안의 정적 파일이라 판을 올려도 그대로 실린다. 올리기를 막지 않는다. JS 교체는 완료 조건 밖이고, ☰가 깨지면 K2 브라우저 테스트가 잡는다 |
