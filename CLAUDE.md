# bakerydemo — 2022년 원본을 현행 판으로 올린다

Wagtail 공식 예제 사이트(2022-04-11 원본, 태그 `legacy-start`)를 **Wagtail 8.1 · Django 6 · Python 3.12**로 한 번에 올린다. 유저가 쓰는 기능과 외부 연동 API는 그대로 둔다. 관리 화면(`/admin/`)은 범위 밖이다.

**Claude는 이 저장소 맨 위(`modernize\bakerydemo`)에서 켠다.** 다른 폴더에서 켜면 권한 파일(`.claude/settings.json` · `settings.local.json`)과 스킬이 읽히지 않아 아래 규칙을 지켜 줄 장치가 없다. 다른 폴더에서 켜진 것을 알면 일을 시작하지 말고 알린다.

| 무엇 | 어디 |
|---|---|
| 요청 · 지킬 기능 | `notes/request.md` · `notes/keep.md` |
| 차이 분석 · 풀 문제 | `notes/gap.md` · `notes/problems.md` |
| 사람이 내린 판단 | `notes/decisions.md` |
| 검증 기준 | `harness/CONTRACT.md` |

## 실행 명령

가상환경을 활성화하지 않고 앱 Python을 경로로 부른다. 명령은 이 저장소 맨 위(`modernize\bakerydemo`)에서 Windows PowerShell 표기로 친다.

| 하는 일 | 명령 |
|---|---|
| 서버(원본) | `.\.venv\Scripts\python.exe manage.py runserver 8040` → http://127.0.0.1:8040/ |
| 테스트 | `.\.venv\Scripts\python.exe manage.py test` |
| 경고까지 보며 테스트 | `.\.venv\Scripts\python.exe -Wa manage.py test` |
| Django 점검 | `.\.venv\Scripts\python.exe manage.py check` |
| 빠진 마이그레이션 | `.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run` |

- `.venv`는 원본(Python 3.10 · Wagtail 2.16.3 · Django 4.0.10)이다. 올릴 때는 새 가상환경 `.venv312`(키트 Python `..\.tools\python\cpython-3.12.16-*`)를 만들고, 그 뒤로 위 명령의 `.venv`를 `.venv312`로 바꿔 쓴다.
- 패키지 설치 전에는 그 가상환경으로 켠 서버를 끈다(Windows는 쓰는 파일이 잠긴다).
- 명령은 한 줄에 하나씩 친다. `;` · `&&` · `cd`를 붙이지 않는다.

## 폴더 규칙

| 폴더 · 파일 | 역할 | Claude 권한 |
|---|---|---|
| `notes/` | 기록 — 요청 · 체크리스트 · 차이 분석 · 문제 · 판단 · 리뷰 · 보고 | 묻지 않고 쓴다 |
| `tests/expected/` | 원본이 실제로 낸 출력(기대값) | 고치지 않는다. 기능 고정 때 한 번만 쓴다 |
| `tests/` (그 밖) | 기능 중심 테스트 | 기능 고정 때 쓴다. 기준점 태그 뒤에는 고치지 않는다 |
| `harness/` | 검증 기준 `CONTRACT.md` | 쓸 때마다 사람이 확인한다 |
| `requirements/` · `requirements.txt` · `runtime.txt` | 의존성 | 고칠 때마다 묻는다 |
| `.claude/` · `CLAUDE.md` | 권한 · 스킬 · 이 규칙 | 고칠 때마다 묻는다 |
| `bakerydemo/` | 앱 코드 · 템플릿 · 정적 파일 · 마이그레이션 | 올리기 단계에서만 고친다. 그 전에는 읽기만 한다 |
| `.venv/` | 원본 가상환경 | 바꾸지 않는다(설치 · 삭제 금지) |
| `bakerydemodb` | 실제 DB | 바꾸지 않는다. 「실제 DB 올리기」를 요청받을 때만, 저장소 밖 복사본(`..\bakerydemodb.before`)을 확인한 뒤 올린다 |

## 공통 규칙

- 목표 판으로 한 번에 올린다. 실패가 많아 원인을 가릴 수 없으면 멈추고 보고한다(판을 나눌지는 사람이 정한다).
- 테스트가 실패하면 테스트와 기대값은 그대로 두고 멈춘다. 무엇이 깨졌는지와 근거를 보고한다.
- 테스트가 지키는 것은 「옳은 동작」이 아니라 「지금 동작」이다. 원본의 버그도 지키고 「원본 버그」로 표시만 한다.
- 원본 버그를 고칠지, 경고를 남길지, 기대값을 바꿀지는 사람이 정한다. 정한 판단은 `notes/decisions.md`에 까닭과 함께 한 줄로 적는다.
- 확인은 테스트 DB나 DB 복사본에서 한다. 원본 서버라도 검색 화면은 열기만 해도 실제 DB에 기록을 쓴다(`search/views.py:38-41`).
- 태그 `legacy-start`와 원본 가상환경 `.venv`는 건드리지 않는다.
- 커밋은 사람이 요청할 때만 Claude가 한다. 태그와 push는 사람이 한다. 요청받지 않으면 `git commit`을 하지 않고, `git tag` · `git push`는 하지 않는다.
- 파일은 편집 도구로만 고친다. 명령(셸 · 스크립트)으로 저장소 안 파일을 쓰지 않는다.

## 보고 형식

1. 결론 한 줄
2. 근거가 있는 표: 항목 | 결과 | 근거(파일:줄 또는 실행한 명령과 출력)
3. 사람이 판단할 것 1~3줄
- 직접 확인하지 못한 것은 「추측」이라고 쓴다. 답과 보고는 한국어로 쓴다.
