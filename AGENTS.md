# AGENTS.md — bakerydemo 현대화 챌린지

이 파일은 모든 지시에서 에이전트가 가져가는 맥락이다. 규칙은 한 곳(여기)에만 둔다. `CLAUDE.md`는 이 파일을 `@AGENTS.md`로 가져온다.

## 0. 자원 맥락
| 항목 | 값 |
|---|---|
| OS · 셸 | Windows 10 Home 10.0.19045 · PowerShell 7.7.1(기본), Git Bash도 가능 |
| CPU · 메모리 · 디스크 | Intel i7-7700 8스레드 · RAM 16GB · D: 여유 약 900GB |
| GPU | NVIDIA GTX 1070 — 이 작업(웹 앱 올리기 · 테스트)은 GPU를 쓰지 않는다 |
| git | 2.55 (`core.longpaths true`) |
| 키트 Python | `..\.tools\python\cpython-3.10.22-*` · `cpython-3.12.16-*` (PATH에 없음) |
| 원본 앱 가상환경 | `.venv` — Python 3.10.22 · Wagtail 2.16.3 · Django 4.0.10. **고치지 않는다** |
| 목표 가상환경 | `.venv312` — Python 3.12 · Wagtail 8.1 · Django 6 (만들기 전) |
| DB | `bakerydemodb`(SQLite, 예제 데이터 페이지 31 · 이미지 37) |

- 가상환경은 활성화하지 않고 경로로 부른다. PowerShell `.\.venv\Scripts\python.exe`, Git Bash `.venv/Scripts/python.exe`. 명령은 이 폴더(`bakerydemo`)에서 실행한다.
- 서버: `.\.venv\Scripts\python.exe manage.py runserver 8040` → http://127.0.0.1:8040/ (가상환경에 설치하기 전에 끈다 — Windows는 쓰는 파일이 잠긴다)
- 테스트: `manage.py test` (경고까지 `-Wa`) · 점검: `manage.py check`, `manage.py makemigrations --check --dry-run`
- 새 가상환경: `& (Get-ChildItem ..\.tools\python\cpython-3.12.16-*\python.exe).FullName -m venv .venv312`
- 설치된 판(pip 없는 venv): `py -3.12 ..\setup\kituv.py pip list -p .venv`

## 1. 현황 · 문제 · 목표

### 현황
- Wagtail 공식 예제 빵집 사이트 bakerydemo. 2022-04-11 원본(커밋 64a1021, 태그 `legacy-start`)에서 멈춰 있다.
- 유저는 `/`에서 빵 · 매장 · 블로그 · 갤러리를 보고, 검색하고, 문의를 보낸다. 외부 시스템은 `/api/v2/pages/`로 페이지 · 그림 JSON을 읽는다.
- 범위는 유저 화면과 외부 연동 API뿐이다. 관리 화면(`/admin/`)은 범위 밖이다.

| 구성 | 현재 | 문제 |
|---|---|---|
| Python | 3.10.22 | 목표 Wagtail 8.1은 3.11+ 필요 |
| Django | 4.0.10 | Wagtail 5.0부터 Django 4.0 미지원 |
| Wagtail | 2.16.3 | Python 3.12는 Wagtail 5.2부터 지원 |
| 화면 JS | jQuery 1.12.4 · bootstrap.js 3.3.7 · html5shiv · respond | 지원 종료. ☰ 모바일 메뉴가 의존 |
| 아이콘 | FontAwesome 글꼴 | 글꼴 글자로 그림 |

### 겪는 문제
1. **보안**: 알려진 취약점 100건 이상(절반은 Pillow, 2026-12-05 기준). 고친 판으로 올려야 막힌다.
2. **묶인 의존성**: Wagtail 2.16이 Pillow<10으로 묶고, Pillow 9.5는 Python 3.12용 설치 파일이 없다. 하나만 올리면 다른 것이 깨진다.
3. **지원 끝난 프런트**: 고친 판이 더 안 나오는 JS에 모바일 메뉴가 기댄다.
4. **테스트 0개**: 올리다 깨져도 알 방법이 없다.
→ 넷은 이어져 있어 따로 올릴 수 없다. 기능을 테스트로 먼저 고정하고 목표 판으로 올린다.

### 목표와 완료 조건 (넷 모두 참이어야 끝)
목표: **Wagtail 8.1 · Django 6 · Python 3.12**, 유저가 쓰는 기능은 그대로.
| 조건 | 확인 방법 |
|---|---|
| 목표 판으로 돈다 | `.\.venv312\Scripts\python.exe -m pip show wagtail django`, `--version` |
| 유저 기능 그대로 | 기능 중심 테스트 전부 통과(수가 줄지 않음), 화면이 원본과 같음 |
| API · DB 그대로 | 같은 테스트, 페이지 · 이미지 수가 올리기 전과 같음 |
| 기준점과 올린 결과 커밋 | `git log --oneline`, `git status` |

### 유지할 기능 (기준 문서: `notes/request.md` — 내 요청이며 고치지 않는다. 기능 ID는 `notes/FEATURE_CHECKLIST.md`에서 부여하고, 요청 8줄 ↔ 기능 ID 대응표가 그 문서 §0에 있다)
메뉴(☰ 포함) · 블로그(순서 · 태그 필터) · 빵(원산지 · 종류) · 매장(영업시간 · 영업 상태 문구) · 검색(글 · 빵 · 매장) · 문의(감사 화면) · `/api/v2/pages/` 항목 이름과 값 · DB 페이지와 이미지.

## 2. 보고 체계와 문서 작성 체계

### 단계적 진행과 보고
- 한 번에 한 단계만 한다. 단계를 시작하기 전에 무엇을 왜 하는지 먼저 설명하고, 끝나면 보고한 뒤 멈춘다. 다음 단계는 내가 지시한다.
- 분석 · 계획 지시에는 파일을 고치지 않는다. 지시에 쓴 경로 밖에는 파일을 만들지 않는다.
- 보고 형식: ① 결론 한 줄 ② 표 하나(구분 | 항목 | 결과 | 근거 — 파일:줄 또는 명령 출력) ③ 읽을 곳(바꾼 파일과 절) ④ 내가 판단할 것 1~3줄.
- 테스트 결과는 명령 출력에서만 옮긴다. 직접 확인하지 못한 것은 「추측」, 원본의 버그로 의심되는 것은 「버그 의심」이라 쓴다.
- 답과 문서는 한국어로 쓴다(코드 식별자 · 명령은 원문).

### md 파일 작성 체계
- 두괄식: 첫머리에 목적과 결론, 이어서 표 · 근거 순서. 명료한 어휘로 핵심만 쓴다.
- 판단은 내가 한다. 분석 · 추천 문서는 근거(공식 문서 URL, 파일:줄, 명령 출력)를 달고 적용은 지시를 기다린다.
- 문서 자리는 아래 「구조도」를 따른다. 문서에는 추측과 확인한 사실을 구분해 쓴다.
- 판단 · 결정은 `notes/decisions.md`에 날짜 · 까닭과 함께 한 줄씩 적는다.

## 3. 프로젝트 구조도
```
bakerydemo/                         ← 저장소 맨 위, Claude를 켜는 곳
├── AGENTS.md · CLAUDE.md           ← 맥락(CLAUDE.md는 @AGENTS.md만 가져온다)
├── .claude/                        ← 권한(settings.json) · 스킬(skills/<이름>/SKILL.md)  [작성 예정]
├── harness/                        ← feature_map.json(매핑 원본) · harness.py(check · impact · table) [6단계 만듦]
├── notes/                          ← 기록
│   ├── request.md                  ← 요청: 목표 · 유지할 기능 8줄 (내가 쓴 기준 문서, 고치지 않는다)
│   ├── FEATURE_CHECKLIST.md        ← 기능 중심 체크리스트(기능 ID · 데이터 · 기대 결과) [3단계]
│   ├── TEST_STANDARD.md            ← 테스트 구축 기준(Fixture · Factory · Parameterized · 호환 계층) [4단계]
│   ├── FEATURE_MAP.md              ← 기능 ↔ 코드 ↔ 테스트 매핑(사람용 표 · 유지 규칙)   [6단계 만듦]
│   ├── DOCS_MCP_REPORT.md          ← 단계별 참고 공식 문서 · MCP 추천                    [2단계]
│   ├── ROADMAP.md                  ← 수정 워크플로우 로드맵(S1~S5 · 기록 양식)            [8단계 만듦]
│   ├── review.md                   ← 단계별 리뷰 누적 기록
│   └── decisions.md                ← 판단 기록
├── tests/                          ← 기능 중심 테스트 · 공통 fixture · factory · 기대값(expected/) [5단계 만듦: functional/ 50개 · support/ · expected/]
├── bakerydemo/                     ← 앱 코드: base · blog · breads · locations · search · settings · templates · static
├── requirements/ · manage.py …     ← 원본 파일
├── .venv/                          ← 원본 가상환경(고치지 않음)
└── bakerydemodb                    ← 작업 DB
```
- 이 구조는 예시이며 단계가 진행되면서 확정되면 이 절을 갱신한다. `[작성 예정]`과 `[N단계]` 표시가 붙은 것은 아직 없다.
- 키트 `..\setup\` · `..\.tools\` · `..\optional-skills\`는 저장소 밖이다. 읽기만 한다.
- 폴더별 권한(고치지 않음 / 묻고 고침 / 그냥 씀)은 권한 파일을 만들 때 이 표대로 정한다: 앱 코드 · `requirements/` → 묻고 고침, `notes/` → 그냥 씀, `tests/expected/` · `.venv` · `bakerydemodb` · `.git` → 고치지 않음(DB는 지정한 단계에서만), `.claude/` → 사람이 확인.

## 4. 제약과 공통 기준
- **모호한 지점이나 지시끼리 충돌하면 추측하지 말고 나에게 반드시 역으로 질문한다.**
- 목표 판으로 올리는 일은 기능을 테스트로 고정하고 기준점을 커밋한 **뒤에만** 한다. 새 가상환경 `.venv312`에 설치하고, 원본 `.venv` · 태그 `legacy-start`는 건드리지 않는다.
- 테스트와 기대값은 통과시키려고 고치지 않는다. 실패하면 멈추고 원인부터 보고한다. 새 판이 원본의 버그를 고쳐 결과가 달라진 경우는 내가 정한다.
- 기대값은 옳은 동작이 아니라 **2022년 원본이 실제로 낸 출력**이다(원본 버그도 보존하고 「버그 의심」으로 표시). 계산한 값으로 바꾸지 않는다.
- 실제 DB는 백업(`..\bakerydemodb.before`)한 뒤 테스트가 통과한 다음에만 올린다. 지워지는 데이터는 빼 두었다가 다시 넣는다.
- 패키지 설치 · 의존성 파일 수정은 먼저 묻는다. 데이터를 지우는 명령도 먼저 묻는다.
- 커밋 · 태그 · 푸시는 내가 한다. GitHub 원격(`origin`)에는 안쪽 `bakerydemo/` 폴더만 올리기로 했으므로 푸시하지 않는다.
- 파일은 편집 도구로 고친다. 명령(셸 · 스크립트)으로 파일을 쓰지 않는다.
- 소스를 바꾸는 단계가 아니면 앱 코드를 고치지 않는다.

## 5. 테스트 표준 (설계 원칙 — 세부 기준은 4단계에서 문서화)
1. 기능 중심 체크리스트의 기능마다 고유 ID를 부여하고, 테스트 작성 · 확장에 쓸 공통 표준을 정의해 나에게 설명한다.
2. 모든 기능 중심 테스트는 **Given(입력 데이터) → When(동작 실행) → Then(결과)** 구조를 따른다. 내부 구현이 아니라 밖에서 보이는 동작과 결과(화면 글자 · 순서 · 링크 · JSON 값 · 저장된 수)만 검증한다.
3. 테스트 데이터 생성 · 실행 환경 설정 · 결과 검증 로직은 공통화(fixture · factory · 검증 도우미)하고 중복 구현을 줄인다. 새 도우미를 만들기 전에 기존 것을 먼저 찾는다.
4. 같은 기능의 케이스 확장은 **parameterized testing**으로 한다. 입력과 기대 결과를 한 행으로 더하는 방식이며, 줄을 빼거나 합치지 않는다(Django `subTest`).
5. 기능 · 코드 · 테스트의 의존 관계를 `notes/FEATURE_MAP.md`에서 관리한다. 변경 때는 git diff로 영향을 받는 기능을 찾아 그 테스트만 먼저 돌린다(`python harness/harness.py impact` — 원본 판은 `.venv\Scripts\python.exe`로 실행). 영향 범위를 확정할 수 없으면(설정 · 마이그레이션 · fixture · `tests/support` · 미매핑 파일) 전체를 돌리고, 병합(커밋) 전에는 늘 전체 회귀 테스트를 돌린다. 기계 판독 원본은 `harness/feature_map.json`이고 `notes/FEATURE_MAP.md` 표와 함께 갱신한다.
6. **세부 기준은 `notes/TEST_STANDARD.md`를 따른다**(Django 테스트 러너 + 표준 라이브러리만 쓴다, `tests/support/`에 판 차이를 가둔다, 기대값은 `tests/expected/*.json` 행, 신규 테스트 전에 기존 Fixture · Factory · 도우미 재사용을 먼저 검토하고 위반은 하네스에서 보고한다).
7. 테스트는 시각에 따라 바뀌는 값을 고정하고, 원본 서버와 같은 예제 데이터로 만든 별도 테스트 DB를 쓴다. 작업 DB(`bakerydemodb`)를 바꾸지 않는다.

## 6. 공통 컨벤션
1. **기능 ID** `F-{DOMAIN}-{NNN}`, **테스트 ID** `T-{DOMAIN}-{NNN}-{TYPE}-{NNN}`. 대문자 영문과 세 자리 고정 숫자를 쓴다.
2. DOMAIN은 업무 도메인, TYPE은 검증 유형이다. 아래 용어 사전에 있는 것만 쓰고, 새 용어는 나에게 승인받은 뒤 이 표에 더한다.

| DOMAIN | 뜻 | | TYPE | 뜻 |
|---|---|---|---|---|
| `MENU` | 메뉴 · 내비게이션(☰ 포함) | | `FUNC` | 지킬 기능(정상 · 경계 · 예외 입력) |
| `BLOG` | 블로그 목록 · 태그 | | `REG` | 회귀(지난 문제 재발 방지) |
| `BREAD` | 빵 목록 · 상세 | | `INT` | 화면 사이 연계 · 데이터 정합성 |
| `LOCATION` | 매장 · 영업시간 · 영업 상태 | | `MIG` | 이관 전후 동일성(페이지 · 이미지 수, API 값) |
| `SEARCH` | 사이트 검색 | | | |
| `CONTACT` | 문의 폼 | | | |
| `API` | `/api/v2/` 외부 연동 | | | |
| `PAGE` | 홈 · 갤러리 · 일반 페이지 | | | |
| `DATA` | DB 페이지 · 이미지 | | | |

3. ID는 저장소 안에서 고유하다. 리팩터링 · 파일 이동 · 함수 이름 변경에도 유지하고, 지운 ID는 다시 쓰지 않는다.
4. 모든 테스트는 검증 대상 기능 ID를 명시한다(테스트 바로 위 주석 끝에 기능 ID · 테스트 ID). 한 테스트가 여러 기능을 검증하면 다대다 매핑을 `notes/FEATURE_MAP.md`에 따로 기록한다.
5. 기능 · 테스트를 추가 · 변경 · 삭제할 때 매핑을 함께 갱신한다. ID 중복 · 형식 위반 · 누락 · 끊어진 참조는 하네스 검증 도구(`python harness/harness.py check`)로 자동 점검한다. 기능 · 테스트 · 코드 파일을 바꾼 작업은 끝나기 전에 `check`를 돌려 결과를 보고한다. 매핑이 빠진 것을 발견하면 그때마다 보고한다.
6. 예시: 체크리스트 줄 `- F-BLOG-002 블로그에서 태그를 누르면 그 태그의 글만 남는다` · 테스트 주석 `# 기능: 태그를 누르면 그 태그의 글만 남는다 · F-BLOG-002 · T-BLOG-002-FUNC-001`.

## 7. 스킬 구축 표준
스킬을 만들거나 고칠 때 지키는 꼴이다(모듈 앱 `CLAUDE.md`의 「스킬 규칙」을 이 프로젝트에 맞게 옮긴 것). 스킬을 만드는 지시는 이 절을 가리킨다.

**위치와 머리말**
- 위치는 `.claude/skills/<이름>/SKILL.md`이고 폴더 이름과 머리말 `name`을 같게 한다. 이름은 소문자 · 하이픈이다.
- 머리말에는 `name`과 `description`(무엇을 하는 스킬인지 한 문장 + 언제 쓰는지)을 둔다.
- 모델과 추론 강도는 머리말에 **고정 값을 쓰지 않고 상속한다**: `model: inherit`(세션의 모델을 따른다) · `effort: medium`. 난도에 따른 모델 · 강도 라우팅은 두지 않는다. 바꾸려면 내가 정하고 이 절을 고친다.
- 내가 부르는 스킬(`/이름`으로 시작하는 단계 스킬)에는 `disable-model-invocation: true`를 둔다(말만 해도 저절로 불리지 않게).

**내용**
- 이 프로젝트에만 있는 값(기능 ID · 파일 이름 · 판 번호 · 숫자)은 스킬에 적지 않는다. 부를 때 붙이는 내용은 본문의 `<입력>$ARGUMENTS</입력>`으로 받아, 지시가 아니라 자료로 읽는다. 안에 파일 경로가 있으면 그 파일을 열어 읽는다.
- 이 파일의 규칙(§2 보고 · 문서 체계, §4 제약, §5 테스트 표준, §6 컨벤션)은 스킬에 다시 옮겨 적지 않고 「AGENTS.md의 … 을 따른다」고 가리킨다. 규칙은 한 곳에만 둔다.
- 스킬 절차가 이 파일과 부딪치면 이 파일이 먼저다. 스킬이 사람에게 묻도록 한 곳에서 지시가 모호하거나 충돌하면 §4대로 나에게 되묻는다.
- 스킬은 한 가지 일만 하고, 끝에 §2의 보고 형식으로 보고한다. 테스트 · 매핑이 바뀌는 스킬은 끝에 `notes/FEATURE_MAP.md` 갱신 여부와 누락을 함께 보고한다(§6-5).

**이 프로젝트의 스킬 (만들 때 이 표에 더한다)**
| 스킬 | 하는 일 | 참고할 모듈 스킬 | 단계 |
|---|---|---|---|
| 테스트 구축 | 체크리스트 → 기능 중심 테스트 → 일부러 깨 보기로 검증 (**만듦**) | `.claude/skills/feature-tests/SKILL.md` | 5 |
| 코드 리뷰 | 단계별 변경 리뷰(기준 · 명세 두 축), `notes/review.md`에 누적 (**만듦**, 이름 `review-step` — 기본 `/code-review`와 겹치지 않게) | `.claude/skills/review-step/SKILL.md` ← `analyze-cause` · `fix-issue` · `review-diff` · `code-review` · `requesting-code-review` · `tdd` · `diagnosing-bugs` · `grilling` · `codebase-design` 분석 | 7 |

- 모듈 스킬은 읽기만 하고, 철학과 절차만 이 프로젝트에 맞게 옮긴다(기대값 = 원본 실제 출력, 업그레이드 단계 구분 등 §4 · §5 차이 반영). 모듈에만 있는 것은 이 파일과 `notes/` 기록으로 바꾼다. 이 파일에 없는 규칙을 가리키면 채우지 말고 나에게 알린다.
- 스킬을 만들거나 고친 뒤에는 새 Claude에서 `/`를 쳐 목록에 보이는지 확인한다. `.claude/`의 변경은 내가 확인한다.

## 8. 워크플로우 단계별 참조 (공식 문서 · MCP)
근거와 추천 이유는 `notes/DOCS_MCP_REPORT.md`(ID: W=Wagtail, D=Django, P=Pillow, K=키트). **설계와 수정은 아래 URL을 기준으로 삼는다.** 기억이나 다른 출처와 다르면 이 URL이 먼저이고, URL로 확인하지 못한 것은 「추측」이라 쓴다.

**MCP (적용함, 로컬 설정 · 이 폴더에서만, 새 Claude 세션부터 쓸 수 있다)**
| MCP | 언제 쓴다 |
|---|---|
| `context7` | Wagtail · Django · Pillow의 판별 API 이름을 코드에 쓰기 전에 조회한다. 라이브러리 이름과 질문을 함께 준다 |
| `playwright` | ☰ 모바일 메뉴 등 JS 동작과 화면 동일성을 확인한다. 원본(8040)과 올린 뒤의 화면을 같은 조건으로 찍어 견준다. 좁은 창(모바일 폭)을 함께 본다 |

- MCP 호출 결과는 코드 근거(파일:줄)가 아니라 참고 자료다. 보고에는 어떤 문서를 조회했는지 적는다.
- Playwright는 열려 있는 서버만 본다. 서버는 내가 켠다(원본 8040).

**단계별 참조**
| 단계 | 먼저 볼 것 | MCP |
|---|---|---|
| 체크리스트 설계 | [W2 Wagtail 8.1 노트](https://docs.wagtail.org/en/stable/releases/8.1.html)의 Upgrade considerations · [W3 Wagtail 3.0 노트](https://docs.wagtail.org/en/stable/releases/3.0.html) | context7 |
| 테스트 기준 · 구축 | [W4 Wagtail Testing](https://docs.wagtail.org/en/stable/advanced_topics/testing.html) · [D2 Django Testing](https://docs.djangoproject.com/en/6.0/topics/testing/) (미확인) | context7 · playwright |
| 매핑 | W3 · [D1 Django 6.0 노트](https://docs.djangoproject.com/en/6.0/releases/6.0/) · [P1 Pillow 노트](https://pillow.readthedocs.io/en/stable/releasenotes/) | context7 |
| 단계별 수정 | [W1 Upgrading Wagtail](https://docs.wagtail.org/en/stable/releases/upgrading.html)(지원 표) · W3→W2 노트 · [D3 삭제 일정](https://docs.djangoproject.com/en/6.0/internals/deprecation/) · 키트 `..\optional-skills\`의 `upgrade-wagtail` | context7 · playwright |
| 코드 리뷰 | W2 · D1의 Upgrade considerations · `-Wa` 경고 출력 | |
- 문서 색인: [Wagtail llms.txt](https://docs.wagtail.org/en/v7.4/llms.txt)(v7.4 확인). 목표 지원 표: Wagtail 8.1 = Django 5.2 · 6.0 · 6.1, Python 3.11~3.15 / Django 6.0 = Python 3.12+.
- 결정됨(2026-12-14): ① 경로 = **LTS 징검다리 5단계**(`notes/ROADMAP.md`) ② 8.1의 v2 API 폐지 예고(8.1 변경 없음 · 8.2 경고 · 9.0 제거)는 **v2 유지, v3는 범위 밖**(잔여 위험으로 기록).
- 열린 쟁점(내 판단 전까지 해당 단계를 진행하지 않는다): `notes/ROADMAP.md` §8 — ① `wagtailfontawesome` 처리(모든 화면 `head.html`이 사용) ② 프런트 JS 교체 범위 ③ 새 가상환경 · DB 사본 도구 · 개발용 패키지 교체 승인.

## 9. 앞으로 이 파일에 더할 항목 (단계마다 지시를 받아 채운다)
- 수정 워크플로우는 `notes/ROADMAP.md`에 만들었다(8단계) — 단계적 수정(9단계)은 이 문서의 S1부터 한 단계씩, 선행 조건(기준점 커밋 포함)과 §8 쟁점이 정해진 뒤에 한다. 테스트 구축 · 코드 리뷰 스킬과 매핑 유지 규칙은 만들었다(§6-5 · §7).
- 단계별 리뷰 규칙(7단계): 각 수정 단계가 끝나면 `/review-step`으로 리뷰하고 `notes/review.md`에 쌓는다. **리뷰의 필수 수정이 0이고 완료 조건에 근거가 있어야만** 다음 단계로 진입한다(진입은 내가 정한다). 리뷰는 파일을 고치지 않는다.
