# 차이 분석 — Wagtail 2.16.3 · Django 4.0.10 · Python 3.10 → Wagtail 8.1 · Django 6 · Python 3.12

2026-12-14 작성. 아무것도 고치거나 설치하지 않고 찾기만 했다.
근거: 저장소 파일(파일:줄), 명령 출력, 공식 문서. 직접 확인하지 못한 줄은 「추측」이라고 적었다. 「막음」 칸: ■ 올리기를 막는다 · □ 막지는 않지만 기능이 깨질 수 있다 · – 영향 적음.

## 공식 문서

| 표시 | 문서 |
|---|---|
| [A] | Upgrading Wagtail 지원 표 https://docs.wagtail.org/en/latest/releases/upgrading.html — 8.1은 Django 5.2 · 6.0 · 6.1, Python 3.11–3.15. LTS 아님. 2.16과 8.1 사이 LTS: 4.1 · 5.2 · 6.3 · 7.0 · 7.4 |
| [W x.y] | Wagtail x.y 릴리스 노트 `https://docs.wagtail.org/en/stable/releases/x.y.html` — 3.0 · 4.0 · 5.0 · 6.0 · 6.1 · 6.2 · 6.3 · 6.4 · 7.0 · 7.1 · 7.2 · 7.3 · 7.4 · 8.0 · 8.1을 읽었다 |
| [P wagtail] | https://pypi.org/pypi/wagtail/8.1/json — 8.1(2026-11-02 배포, 최신 8.1.1)의 설치 요구 |
| [P 패키지] | `https://pypi.org/pypi/<패키지>/json` — django-debug-toolbar · django-dotenv · wagtailfontawesome · wagtail-modeladmin · Pillow |
| [DT] | django-debug-toolbar 변경 기록 https://django-debug-toolbar.readthedocs.io/en/latest/changes.html |
| [D x.y] | Django x.y 릴리스 노트 `https://docs.djangoproject.com/en/stable/releases/x.y/` — 5.0 · 5.1 · 6.0 |

Wagtail 8.1이 요구하는 판([P wagtail]): Python `>=3.11` · Django `>=5.2` · django-modelcluster `>=6.5,<7` · django-taggit `>=5,<7` · django-treebeard `>=4.8,<6` · djangorestframework `>=3.18,<4` · django-filter `>=23.3` · draftjs_exporter `>=7.3,<8` · Pillow `>=9.1.0` · beautifulsoup4 `>=4.13.3,<5` · Willow[heif] `>=1.11,<2` · telepath `>=0.3.1,<1` · openpyxl · anyascii · requests. 새로 생기는 것: django-permissionedforms · django-ninja · pydantic · laces · django-tasks `>=0.9,<0.13` · modelsearch `>=1.3.2,<1.4` · swapper. l18n은 빠진다.

## 표

| # | 구분 | 무엇 | 막음 | 근거 | 깨질 수 있는 기능(keep) |
|---|---|---|---|---|---|
| G1 | 패키지 | Wagtail이 `>=2.16,<2.17`로 묶여 있다. 8.1은 Django `>=5.2`, Python `>=3.11`을 요구한다 | ■ | `requirements/base.txt:3`, [A], [P wagtail] | 전부 |
| G2 | 패키지 | Django가 `>=4.0,<4.1`로 묶여 있다. Django 6.0은 Python 3.12 · 3.13 · 3.14만 지원한다 | ■ | `requirements/base.txt:1`, [A], [D 6.0] | 전부 |
| G3 | 패키지 | Python이 3.10이다. Wagtail 8.1은 3.11부터(8.1에서 3.10 지원 끝), Django 6.0은 3.12부터. 배포 설정도 3.10을 적어 둔다 | ■ | 셋업 점검 「원본 앱 Python 3.10.22」, `runtime.txt:1` `python-3.10.2`, [W 8.1], [D 6.0] | 전부 |
| G4 | 패키지 | Pillow 9.5.0. Wagtail 2.16이 Pillow를 10 아래로 묶어 Wagtail과 함께만 올릴 수 있다. 8.1은 `Pillow>=9.1.0`이라 판 자체는 막지 않지만, 알려진 취약점의 절반이 Pillow 몫이라 최신 판으로 올린다. **교안과 다른 점:** PyPI에는 Pillow 9.5.0의 Windows용 Python 3.12 설치 파일(`cp312-win_amd64`, 2023-04-01)이 있다. 교안 1부 「9.5에는 Python 3.12용 설치 파일이 없다」와 어긋난다. Django 6.0 노트는 Python 3.12 호환을 확인한 첫 판을 Pillow 10.1.0으로 적는다 | ■ (Wagtail과 묶임) | `setup/lock-2022.txt:22`, 교안 1부 「겪는 문제」, [P wagtail], [P 패키지] Pillow 9.5.0 파일 목록, [D 6.0] | K7–K8 · K19 등 그림이 있는 화면 |
| G5 | 패키지 | `wagtailfontawesome` 1.1.4가 `from wagtail.core import hooks`(5.0에서 제거)와 `pkg_resources`를 import한다. 최신 판 1.2.1(2020-01-20) 뒤로 새 판이 없다 → 8.1에서 쓸 수 없다 | ■ | `.venv/…/wagtailfontawesome/wagtail_hooks.py:2,10`, 서버 시작 경고, `setup/lock-2022.txt:2,25`, `settings/base.py:65`, [P 패키지] wagtailfontawesome, [W 5.0]. 처리 방법은 decisions.md(P2) | 아이콘 전부: 바닥글 GitHub · Twitter · 링크(`includes/footer.html:9-27`), 경로 표시의 홈(`tags/breadcrumbs.html:11` — 글자가 숨겨져 아이콘이 없으면 홈 링크가 안 보인다) |
| G6 | 패키지 | `django-debug-toolbar` 3.8.1이 `<4`로 묶여 있다. Django 4.0 지원은 4.3.0에서 끝났고, Django 6.0 지원은 6.2.0부터다. 최신 9.0.0은 `django>=5.2`. `urls.py`와 미들웨어가 늘 불러서 안 맞으면 서버가 안 뜬다 | ■ | `requirements/base.txt:5`, `settings/base.py:66,78`, `urls.py:5,24`, [DT] 6.2.0 · 4.3.0, [P 패키지] django-debug-toolbar | 전부 |
| G7 | 패키지 | `django-dotenv` 최신 1.4.2(2017-12-11)이고, Python 3.12 지원을 밝히지 않았다(분류: Python 2 · 3.2 · 3.4). 지금은 1.4.1이다. 실제로 도는지는 추측 | □ (추측) | `requirements/base.txt:2`, `manage.py:5,9`, `wsgi.py:12,16`, [P 패키지] django-dotenv | 서버 시작 |
| G8 | 패키지 | 함께 깔리는 패키지가 모두 8.1 범위로 올라가야 한다: djangorestframework 3.15.1 → `>=3.18`, django-modelcluster 5.3 → `>=6.5`, django-taggit 2.1.0 → `>=5`, django-treebeard 4.7.1 → `>=4.8`, django-filter 21.1 → `>=23.3`, draftjs-exporter 2.1.7 → `>=7.3`, beautifulsoup4 4.9.3 → `>=4.13.3`, willow 1.4.1 → `>=1.11`. 새 패키지 7개가 생긴다(위 「Wagtail 8.1이 요구하는 판」) | ■ | `setup/lock-2022.txt:9-39`, [P wagtail]. modelcluster 6.4.1이 Django 6.0 호환, 6.5가 인라인 자식 중복 수정([W 7.3] [W 7.4]) | K4 · K5(태그), K21–K25(API), 매장 영업시간 인라인(K10) |
| G9 | 코드 | `wagtail.core` import 경로. 3.0에서 이름이 바뀌고 5.0에서 없어졌다 | ■ | `settings/base.py:60`, `urls.py:9`, `base/models.py:16-17`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9,11`, `base/blocks.py:3`, `search/views.py:5`, `base/templatetags/navigation_tags.py:3`, `base/management/commands/load_initial_data.py:8`, migrations 각 파일, [W 3.0] [W 5.0]. `wagtail updatemodulepaths`로 기계적으로 바꿀 수 있다 [W 3.0] | 전부(서버가 안 뜬다) |
| G10 | 코드 | 편집 패널 `wagtail.admin.edit_handlers`와 `StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel`. 3.0에서 `wagtail.admin.panels` · `FieldPanel`로 바뀌고 5.0에서 없어졌다 | ■ | `base/models.py:8-14,19,60,129-130,253,261,265,320-321,356-357`, `blog/models.py:13,16,18,38,82-83,156`, `breads/models.py:7-8,14,127-128,174`, `locations/models.py:10,13,123,169-170`, [W 3.0] [W 5.0] | 전부(모델 import 오류) |
| G11 | 코드 | `wagtail.contrib.modeladmin`이 6.0에서 없어졌다. 관리 화면은 범위 밖이지만 앱 목록과 hooks가 불러서 서버가 안 뜬다. 외부 패키지 wagtail-modeladmin 2.5.0은 「유지 보수 모드」이고 시험한 판이 7.0 · 7.4 · 8.0이다(8.1은 이름 없음) | ■ | `settings/base.py:57`, `base/wagtail_hooks.py:1-2,24-72`, [W 6.0], [P 패키지] wagtail-modeladmin. 처리 방법은 decisions.md(P5) | 전부(서버가 안 뜬다) |
| G12 | 코드 | 검색 기록 `wagtail.search.models.Query`와 `Query.get(…).add_hit()`이 5.0에서 `wagtail.contrib.search_promotions`로 옮겨졌다. 6.0에서는 `wagtail.search`에 없다. 앱 목록에는 이미 `wagtail.contrib.search_promotions`가 있다 | ■ | `search/views.py:6,38-41`, `settings/base.py:44`, [W 5.0] [W 6.0]. 새 경로의 `add_hit` 유무는 추측 | K13 · K14(검색 화면 전체) |
| G13 | 코드 | StreamField에 `use_json_field`가 없다. 3.0에서 생기고 5.0에서 필수였다가 6.0부터 효과가 없고 늘 JSON이다. 본문 저장 형식이 텍스트에서 JSON으로 바뀌는 마이그레이션이 생긴다 | ■ | `base/models.py:124,174,306,350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142`, [W 3.0] [W 5.0] [W 6.0] | 본문이 있는 화면 전부(K6 · K8 · K10 · K16 · K20) |
| G14 | 코드 | `USE_L10N` 설정이 Django 5.0에서 없어졌다(「The `USE_L10N` setting is removed.」). 날짜 · 시각 표시 형식이 바뀔 수 있다(추측) | □ | `settings/base.py:152`, [D 5.0] | K3(블로그 날짜 「Feb. 24, 2019」), K10(영업시간 「9 a.m.」) |
| G15 | 코드 | 배포 설정의 `STATICFILES_STORAGE` · `DEFAULT_FILE_STORAGE`가 Django 5.1에서 없어졌다. 개발 설정(`dev`)에서는 쓰지 않는다 | – | `settings/production.py:92,101,110`, [D 5.1] | 없음(배포만) |
| G16 | 코드 | 블로그 태그 목록(`get_posts`)에 정렬이 없다. DB가 주는 순서를 그대로 써서 올리면서 순서가 바뀔 수 있다 | □ | `blog/models.py:206-210`(`order_by` 없음). `/blog/`는 `blog/models.py:173`에서 정렬한다 | K5(원본 특이 순서) |
| G17 | 코드 | 검색이 7.2부터 외부 패키지 django-modelsearch로 옮겨졌다(대부분 설정 변경 없이 적용). 검색 결과를 `Page.objects.live().filter(id__in=…)`로 다시 모아 순서는 Page 기본 정렬을 따른다. 맞는 결과가 바뀌는지는 추측 | □ | `search/views.py:26-36`, `settings/base.py:179-184`, [W 7.2], [P wagtail] `modelsearch` | K13 · K14 |
| G18 | 코드 | 영업 상태가 시간대 없이 `datetime.now()`를 쓰고(`USE_TZ = True`인데), 화 · 목 요일 문자열이 DB 값과 맞지 않는다 — 올리기와 무관한 원본 버그 | – | `locations/models.py:184-197`, `locations/choices.py:4,6`, `settings/base.py:148,154`. decisions.md | K11 · K11-1 |
| G19 | 코드 | API 주소(`detail_url` · `html_url`)가 DB의 사이트 주소(`127.0.0.1:8000`)로 만들어진다. 2.16–8.1 릴리스 노트에 주소 만드는 방식의 변경은 없다. v2 API는 8.1에서 그대로이고 8.2부터 경고, 9.0에서 없어진다 | □ | DB `wagtailcore_site` = (`127.0.0.1`, 8000, 기본), `api.py:1-15`, [W 8.1]. 응답 값이 같은지는 추측(테스트가 잡는다) | K21–K23 |
| G20 | 코드 | API 응답의 meta 항목이 바뀔 수 있다. 4.0에서 이미지 `full_url`, 6.0에서 redirects 엔드포인트가 생겼다. 7.4 · 8.0에서 API 비공개 컬렉션 보안 수정이 있었다 | □ (추측) | [W 4.0] [W 6.0] [W 7.4] [W 8.0], K24 값 | K21 · K24 · K25 |
| G21 | 템플릿 | `{% load wagtailfontawesome %}{% fontawesome_css %}`가 G5 패키지에 기댄다. 패키지를 빼면 템플릿 오류로 모든 화면이 깨진다. 태그 출력은 정적 CSS 링크 한 줄이다 | ■ | `templates/includes/head.html:30-31`, `.venv/…/wagtailfontawesome/templatetags/wagtailfontawesome.py` | 전부 |
| G22 | 템플릿 | `{% pageurl %}` · `{% image %}` · `{% wagtailuserbar %}` · `|richtext` · `.specific`는 8.1에도 있다(릴리스 노트에 제거 언급 없음). 출력 HTML 세부는 바뀐다: 리치텍스트가 html5lib 대신 html.parser를 쓰고([W 6.1]), StreamField 블록 CSS 클래스에 `w-block-`이 붙고([W 7.4]), 새로 만드는 JPEG 변환본의 품질이 85 → 76이다([W 7.3]) | □ | `templates/base.html:1,8`, `base/home_page.html:7,16,43`, `search/search_results.html:20-29` 등. 그림 37개 모두 JPEG(fixture) | K1 · K3 · K6 · K7 · K19(보이는 글은 같을 것, 추측) |
| G23 | 프런트 | jQuery 1.12.4 · bootstrap.js 3.3.7 · html5shiv · respond가 저장소 안의 정적 파일이다. 파이썬 패키지와 따로라 판을 올려도 그대로 실린다. 지원이 끝난 JS라는 문제는 남는다 | – (올리기와 별개) | `templates/base.html:42-43`, `templates/includes/head.html:27,46-47`, 교안 1부 | K2(☰). 새 사용자 바(`wagtailuserbar`) JS와 부딪히는지는 추측 |
| G24 | 데이터 | 마이그레이션이 많다. wagtail 앱 마이그레이션이 2.16 기준으로 적용되어 있고(wagtailcore 68개 등) 8.1까지 이어 적용해야 한다. StreamField JSON 전환(G13), PageRevision → Revision(4.0, 지금 0건), 감사 기록 복합 인덱스([W 7.3])가 들어간다 | ■ | DB `django_migrations`(wagtailcore 68 · wagtailimages 24 · wagtailsearch 6 · wagtailsearchpromotions 2 …), [W 4.0] [W 5.0] [W 7.3] | K26(페이지 31 · 이미지 37) |
| G25 | 데이터 | **올리는 동안 지워질 수 있는 데이터:** 검색 기록(`wagtailsearch_query` 3 · `wagtailsearch_querydailyhits` 3 — chocolate · london · circus)이 5.0에서 `search_promotions`로 옮겨진다. 옮기는 명령 `copy_daily_hits_from_wagtailsearch`를 돌리지 않으면 일별 기록이 남지 않는다. 주의: 검색 화면은 열기만 해도 기록을 쓴다 — 테스트 · 확인은 실제 DB가 아니라 테스트 DB나 복사본에서 한다 | □ | [W 5.0] 「copy_daily_hits_from_wagtailsearch」, [W 6.0], `search/views.py:38-41`. 2026-12-14 확인 중 실제 DB에 3건이 더 쌓여 `setup/bootstrap.py data --force`로 되돌렸다 | 화면에는 안 보임 |
| G26 | 데이터 | 검색 색인(`wagtailsearch_indexentry` 72)은 올린 뒤 `update_index`로 다시 만든다. 6.4부터 색인 갱신이 django-tasks로 돈다 — 데이터를 쓰고 바로 검색하는 테스트는 커밋 뒤 콜백을 붙잡아야(`captureOnCommitCallbacks`) 결과가 나온다. 그림 변환본(`wagtailimages_rendition`)은 셋업 직후 0개이고 화면을 열 때 만들어지는 캐시다. 개수 비교에서 뺀다 | □ | DB 개수, 교안 부록 40쪽, [W 6.4] | K13 · K14, 그림 화면 |
| G27 | 데이터 | 문의 기록 1건, 태그 13 · 태그 연결 12, 빵 분류(나라 25 · 종류 18 · 재료 5), 사람 4, 바닥글 1이 마이그레이션 뒤에도 남아야 한다. 7.4 · 8.0에서 문의 기록 삭제 관련 보안 수정이 있었다 | □ | DB 개수, [W 7.4] | K4 · K5 · K7 · K17 |
| G28 | 데이터 | **예제 데이터 fixture에 `locale`이 없다.** 7.3부터 번역 가능 모델(Page 포함) fixture는 `locale_id`를 직접 적어야 한다. 새 판에서는 `load_initial_data`(셋업 · 테스트 DB에 예제 데이터를 넣는 명령)가 실패하거나 다르게 넣을 수 있다 | ■ (추측: 실패하는지는 돌려 봐야 안다) | `base/fixtures/bakerydemo.json`(페이지 31개, `"locale"` 0건), `base/management/commands/load_initial_data.py`, [W 7.3] | 테스트 DB를 쓰는 모든 테스트(새 판에서 기능 고정 테스트를 돌릴 때) |
| G29 | 코드 | 검색 설정의 `INDEX` 옵션이 Elasticsearch가 아닌 백엔드에서 7.2부터 쓰이지 않고 8.0에서 없어졌다. 지금 `database` 백엔드에 `'INDEX': 'bakerydemo'`가 있다. 그대로 두면 오류인지 무시인지는 추측 | □ | `settings/base.py:179-184`, [W 7.2] [W 8.0] | K13 · K14 |
| G30 | 코드 | Django 6.0에서 `DEFAULT_AUTO_FIELD` 기본값이 BigAutoField로 바뀌었다. 이 저장소는 `AutoField`로 직접 정해 두어 영향이 없다 | – | `settings/base.py:91`, [D 6.0] | 없음 |

### 올리기에 직접 걸리지 않는 공식 변경(관리 화면 · 쓰지 않는 기능)
- 스니펫 권한이 그룹에 자동 등록된다([W 6.2]). 「Snippets」 메뉴에는 자기 메뉴가 없는 스니펫만 보인다([W 7.0]) — P5에서 modeladmin을 빼면 다섯 모델이 여기에 보인다. 관리 화면이라 범위 밖이다.
- `construct_wagtail_userbar` hook 인자 변경([W 6.4] [W 8.0]), 목록 단추 클래스 제거([W 8.0]), `TAG_LIMIT` 이름 변경([W 7.0] [W 8.0]): 이 저장소에서 쓰지 않는다(`git grep`으로 확인할 것 — 추측).
- 다국어(`WAGTAIL_I18N_ENABLED = True`)에서 사이트맵이 모든 언어 페이지와 대체 링크를 넣는다([W 8.1]). `sitemap.xml`은 지킬 기능 목록에 없다.

## 체크리스트 기능별 위험

| keep | 위험 | 관련 줄 |
|---|---|---|
| K1 메뉴 링크 | 서버가 뜨지 않으면 전부 실패. 경로 표시 홈 아이콘이 없어질 수 있다 | G5 · G6 · G9–G11 · G21 |
| K2 ☰ | JS는 저장소 파일이라 그대로. 사용자 바 JS와 부딪힐 수 있다(추측) | G23 |
| K3 블로그 순서 · 날짜 | 날짜 형식이 바뀔 수 있다 | G14 |
| K4–K5 태그 | 태그 패키지 판 변경, 태그 페이지 순서가 정렬 없이 DB 순서 | G8 · G16 |
| K6 · K8 · K20 본문 | StreamField JSON 전환, 리치텍스트 파서 변경 | G13 · G22 · G24 |
| K7–K8 빵 | 그림(Pillow), 본문 | G4 · G13 |
| K9–K12 매장 | 영업시간 시각 형식, 인라인 모델 패키지, 원본 버그는 따로 | G8 · G14 · G18 |
| K13–K14 검색 | 검색 기록 모델 이동, 검색 패키지 분리, 설정 `INDEX`, 색인 재생성 | G12 · G17 · G25 · G26 · G29 |
| K15–K18 문의 | 폼 본문 StreamField, 메일 생성, 문의 기록 보존 | G13 · G27 |
| K19 갤러리 | 그림 변환본 | G4 · G22 · G26 |
| K21–K25 API | 함께 깔리는 패키지 판, 주소 · meta 항목 | G8 · G19 · G20 |
| K26 데이터 수 | 마이그레이션 | G24 · G27 |
| 모든 테스트(새 판) | 예제 데이터 fixture에 `locale`이 없다 | G28 |
