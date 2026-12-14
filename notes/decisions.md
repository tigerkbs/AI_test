# 판단 기록

한 줄에 판단 하나, 까닭과 함께 적는다. 근거는 교안 `modernize-챌린지.html`의 쪽.

| 날짜 | 판단 | 까닭 |
|---|---|---|
| 2026-12-14 | 화 · 목 영업 상태 버그(keep K11-1)는 기능 고정 테스트에서 지금 동작(closed)으로 고정하고 「원본 버그」로 표시한다. 고치는 것은 올리기가 끝나 테스트가 모두 통과한 뒤 따로 하고, 그때 그 줄 기대값은 사람이 고친다 | 기능 고정은 「지금 동작」을 지킨다(부록 37쪽). 올리는 동안 테스트와 기대값은 고치지 않는다(1부 · 24쪽). 올리기 차이와 버그 수정 차이를 나눠야 실패 원인을 가릴 수 있다 |
| 2026-12-14 | 원본 특이 동작 K5(태그 페이지 순서) · K12(slug와 이름이 다름) · K23(API 주소가 `:8000`) · K24(API에 빵 · 매장 필드 없음)는 지금 동작 그대로 지킨다 | 「지금 동작」을 지킨다(부록 37쪽). 완료 조건 「API 응답과 DB 데이터가 그대로다」(1부) |
| 2026-12-14 | K2(☰ 메뉴)는 브라우저 테스트로 넣는다. 열고 닫히는 결과만 보고 jQuery · bootstrap 같은 부품은 보지 않는다. 실행 방식(manage.py test에 넣을지, 따로 돌릴지)은 4부 기능 고정에서 정한다 | 요청서에 ☰가 있다. ☰가 기대는 jQuery 1.12.4 · bootstrap.js 3.3.7이 「지원 끝난 프런트」(1부)라 올리며 깨지기 쉽다. 「화면 뒤의 부품이 바뀌어도 깨지지 않게」(부록 37쪽). 이 PC의 Edge 헤드리스 + Node 26으로 동작을 확인했다 |
| 2026-12-14 | 실제 DB를 `setup/bootstrap.py data --force`로 셋업 상태로 되돌렸다 | 확인 중 검색 화면을 열어 검색 기록 3건이 실제 DB에 쌓였다(`search/views.py:38-41`). 기대값은 셋업 상태 DB에서 뽑는다. 이후 확인은 테스트 DB나 복사본에서 한다 |
| 2026-12-14 | `notes/problems.md`의 P1–P11을 모두 푼다. P8–P10은 따로 고치지 않고 기능 중심 테스트로 지켜보다가 실패할 때만 손댄다 | P1–P7은 올리기를 막는다(부록 32쪽 기준). P8–P10은 추측 위험이라 테스트로 확인하는 편이 비용이 없다 |
| 2026-12-14 | 하네스 스킬: 모듈의 analyze-cause · feature-tests · fix-issue · review-diff를 이 저장소에 맞게 옮기고, 키트의 upgrade-wagtail을 설치한다. tdd 등 나머지 공개 스킬은 가져오지 않는다. upgrade-wagtail은 「CLAUDE.md의 명령으로 파일 쓰지 않기」의 예외로 `Copy-Item`으로 복사했다(고정본과 해시 같음) | 교안 20쪽. 키트 `optional-skills/install.md`가 고정본 그대로 복사를 요구한다. upgrade-wagtail은 판 순서 · 릴리스 노트 고려 사항 · 보고서에 쓴다. 쓸 때 「단계마다 커밋」 · 「테스트를 고쳐라」보다 CLAUDE.md(커밋은 사람 · 테스트는 고치지 않음)가 우선이라고 프롬프트에 적는다(`optional-skills/SOURCE.md`) |
| 2026-12-14 | 기준점 태그 이름과 테스트 이름 규칙(파일 위치 · keep 번호와 테스트를 잇는 법)은 4부 기능 고정 때 정한다 | 테스트를 어떤 꼴로 만들지 볼 때 함께 정하는 편이 자연스럽다. 스킬은 이 둘을 입력이나 CLAUDE.md에서 받도록 비워 두었다 |
| 2026-12-14 | 하네스 점검의 구멍: ① Claude를 이 저장소 밖에서 켜면 권한 파일이 읽히지 않는다 → CLAUDE.md 맨 위에 「`modernize\bakerydemo`에서 켠다」를 넣었다. ② 경로 없이 작업 폴더 전체를 되돌리는 git 명령 → `.claude/settings.json` deny에 `git restore .` · `git restore -- .` · `git checkout .` · `git checkout -- .` · `git stash*`를 더했다(일부러 깨 보기에서는 `git restore <파일>`로 하나씩 되돌린다). ③ `.venv` · 실제 DB를 바꾸는 나머지 명령은 allow에 없어 실행 전 확인 창이 뜨므로 그대로 둔다. ④ 기준점의 테스트 수와 K2 실행 명령은 4부 기능 고정이 끝날 때 `harness/CONTRACT.md` 「완료 기준」에 채운다 | 교안 21쪽 하네스 점검(부록 36쪽). ①이 열려 있으면 다른 규칙이 모두 무의미해진다(이 대화가 `modernize`에서 켜져 규칙이 적용되지 않았다). ③은 4부 「실제 DB 올리기」에서 `migrate`가 필요해 deny로 막지 않는다 |
| 2026-12-14 | P11(예제 데이터 fixture에 `locale` 없음)을 풀 문제에 넣는다. 테스트 데이터를 넣는 방법은 4부 기능 고정에서 새 판에서도 같은 데이터가 들어가는지와 함께 정한다 | 7.3부터 페이지 fixture는 `locale_id`를 직접 적어야 한다([W 7.3]). fixture의 페이지 31개에 `locale`이 0건이라, 새 판에서 셋업 · 테스트 DB에 예제 데이터를 넣는 단계가 깨질 수 있다. 새 판에서 기능 중심 테스트를 돌리려면 풀어야 한다 |
| 2026-12-14 | P5: `base/wagtail_hooks.py`의 modeladmin 등록을 빼고 `wagtail.contrib.modeladmin`을 앱 목록에서 뺀다. 대신 패키지(wagtail-modeladmin)나 SnippetViewSet은 쓰지 않는다 | 다섯 모델이 모두 이미 `@register_snippet`(`breads/models.py:19,40,62`, `base/models.py:26,85`)이라 관리 화면 「Snippets」에서 계속 편집할 수 있다. 관리 화면은 범위 밖(1부). 외부 패키지는 8.1 지원을 확인하지 못해 묶인 의존성이 될 수 있다 |
| 2026-12-14 | P2: wagtailfontawesome 패키지를 빼고, 그 `fontawesome.css`와 `fonts/` 6개를 같은 경로(`static/wagtailfontawesome/…`)로 저장소에 옮겨 `{% fontawesome_css %}`를 같은 `<link>` 한 줄로 바꾼다 | 1.1.4가 `from wagtail.core import hooks`(5.0에서 제거)를 써서 8.1에서 import가 실패한다. 태그 출력은 정적 CSS 링크 한 줄이라 옮겨도 화면 HTML과 아이콘이 같다. 잃는 것은 관리 화면용 CSS 훅(범위 밖)뿐이다 |
