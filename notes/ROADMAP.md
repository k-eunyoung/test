# ROADMAP — bakerydemo 현대화 (Wagtail 2.16 → 8.1 · Django 4.0 → 6 · Python 3.10 → 3.12)

작성일 2026-12-14 · 단계: 8단계(로드맵 설계) · **이 문서는 설계만 한다. 앱 코드 · 설정 · 의존성 · 가상환경 · 작업 DB는 바꾸지 않았다.** 근거 표기: **확인**(이 저장소의 코드 · 명령 출력을 직접 봄) · **문서**(공식 문서를 조사자가 읽고 보고한 내용, 아래 §10 URL) · **추측**(확인하지 못함).

## 0. 결론 (먼저 읽을 것)

**최상위 목적**: 유저가 쓰는 기능(`notes/request.md` 8줄)을 그대로 둔 채 **Wagtail 8.1 · Django 6 · Python 3.12**로 올린다. 보안(알려진 취약점) · 묶인 의존성(Pillow) · 지원 끝난 판을 한 번에 해소하되, 기능은 테스트가 지킨다.

**경로(사용자 결정 2026-12-14)**: 「LTS 징검다리 5단계」. v2 API는 **유지하고 v3는 범위 밖**.

| 단계 | 가는 곳 | Wagtail | Django | Python | 위험 | 한 줄 이유 |
|---|---|---|---|---|---|---|
| S1 | 모듈 경로 · 패널 · JSON StreamField · Query 이동 정리 | 2.16 → **5.2 LTS** | 4.0 → **4.2 LTS** | 3.10 유지 | **높음**(코드 · 마이그레이션 변경 가장 많음) | 3.0 · 5.0의 제거 변경이 여기서 한 번에 터진다 |
| S2 | Python 3.12로 | 5.2 유지 | 4.2 유지 | 3.10 → **3.12** | 낮음~중간(패키지 호환) | Pillow 묶임 해소. 판 변경과 분리(공식 권고) |
| S3 | modeladmin 외부 패키지화 | 5.2 → 6.3 LTS → **7.0 LTS** | 4.2 → 5.2 LTS(7.0에서) | 3.12 | 중간 | 6.0에서 `wagtail.contrib.modeladmin` 제거 |
| S4 | 목표 판 | 7.0 → 7.4 LTS → **8.1** | 5.2 → **6.0** | 3.12 | 중간 | 8.0에서 지난 deprecated 대량 제거, 8.1은 Python 3.11+ · 사이트맵 변경 |
| S5 | 마무리 · 실제 DB · 종합 검증 | 8.1 | 6.0 | 3.12 | 낮음(검증 위주) | 완료 조건 4개를 한 번에 확인 |

**정량 완료 조건 (넷 모두 참, `AGENTS.md` §1)**
1. 판: `.venv312`에서 `pip show wagtail django` = 8.1.x · 6.0.x, `python --version` = 3.12.x
2. 기능: 기능 테스트 **50개 전부 통과, 수가 줄지 않음**(`manage.py test tests`), `harness.py check` 실패 0, `tests/expected` · `tests/functional` **diff 없음**
3. API · DB: F-API · F-DATA 테스트 통과 + 실제 DB 이관 후 수가 §2 표와 같음(페이지 31 · 이미지 37 · 영업시간 42 · 문의 1 · 검색어 3 …)
4. 기록: 기준점 커밋과 올린 결과 커밋(사용자가 한다), `notes/review.md`에 단계마다 리뷰 누적, 필수 수정 0

**정성 완료 조건**: 화면이 원본과 같다(Playwright 비교, 좁은 창의 ☰ 메뉴 포함) · 원본 버그가 말없이 바뀌지 않았다(바뀐 것은 목록으로 올려 사람이 정함) · 새 `-Wa` 경고가 설명되어 있다.

**사람이 정해야 해서 멈춰 있는 것(§8)**: ① 사실상 방치된 `wagtailfontawesome`(모든 화면의 `<head>`가 쓴다) 처리 방침 ② 프런트 JS(jQuery 1.12.4 · bootstrap 3.3.7) 교체를 이번 범위에 넣을지 ③ 새 가상환경 · DB 사본 도구 · 개발용 패키지(debug-toolbar · dotenv) 교체 승인.

## 1. 맥락 — 먼저 숙지한 것 (수정 워크플로우 1~2)
| 읽은 것 | 이 로드맵이 쓴 곳 |
|---|---|
| `AGENTS.md` §0~§9 (제약 · 보고 · 컨벤션 · 스킬 · 공식 문서 매핑) | 모든 단계의 규칙. 규칙은 다시 옮겨 적지 않고 가리킨다 |
| `notes/request.md` (유지할 기능 8줄) · `FEATURE_CHECKLIST.md` (기능 48 · 버그 의심 B1~B5 · 미확인 U1~U5) | 단계마다 지킬 기능 · 「바뀌면 사람이 정할」 항목 |
| `notes/FEATURE_MAP.md` · `harness/feature_map.json` · `harness/harness.py` | 단계마다 영향 범위 · 테스트 선별 · 점검 |
| `tests/` (기능 테스트 50개, 원본에서 통과, 일부러 깨 보기 39/39 포착) · `notes/TEST_STANDARD.md` | 회귀 그물. 테스트는 판이 달라도 그대로 돈다(판 차이는 `tests/support/compat.py` · `clock.py`에 가둠) |
| `notes/DOCS_MCP_REPORT.md` · `AGENTS.md` §8 | 단계별 먼저 볼 공식 문서(W · D · P · K) |
| `.claude/skills/feature-tests` · `review-step` | 테스트 보강 · 단계 리뷰 |

**지금 상태(확인)**: 기능 테스트 50개 통과(원본 `.venv`, 약 25~33초) · `harness.py check` 통과 15/주의 0/실패 0 · `AGENTS.md` · `tests/` · `harness/` · `notes/` · `.claude/`는 아직 **추적 전(커밋 안 됨)** → **기준점 커밋이 S1의 선행 조건**이다.

## 2. 문제 · 근본 원인 · 영향 기능 · 제약 (수정 워크플로우 3)
| # | 문제 | 근본 원인(근거) | 영향받는 기능 |
|---|---|---|---|
| 1 | 보안 | Pillow<10 고정(Wagtail 2.16 요구) 외 지원 끝난 판. 취약점 100건+(`AGENTS.md` §1, 2026-12-05 기준 — 이번에 다시 세지 않았다) | 이미지를 쓰는 화면 전반(PAGE-004 · BREAD-006 · API-005) |
| 2 | 묶인 의존성 | Wagtail 2.16 → Pillow<10 → Python 3.12용 설치 파일 없음. **문서**: Wagtail 8.1은 Pillow>=9.1.0(상한 없음) · Willow>=1.11.0,<2 · Python>=3.11 | 설치 가능성 전부 |
| 3 | 지원 끝난 프런트 | `base.html:42-43`의 jQuery 1.12.4 · bootstrap.js 3.3.7. ☰ 메뉴가 의존 | F-MENU-003(서버 테스트로 동작 확인 불가, 브라우저 필요) |
| 4 | 테스트 0개 | → **해결됨**(5단계): 50개 | 전부 |
| 5 | `-Wa`로 보이는 지원 중단 경고(**확인**, 원본 `.venv`, 테스트 50개 실행) | ① Pillow `ANTIALIAS`(`willow/plugins/pillow.py:67`) 376회 ② `wagtailfontawesome/wagtail_hooks.py:2` `pkg_resources` UserWarning ③ Django `USE_L10N` `RemovedInDjango50Warning` | 이미지 렌디션 · 앱 로딩 · 설정 |

**기술 제약(문서)**: Python 3.12는 Wagtail 5.2부터 지원(5.2 노트 「Add support for Python 3.12」) · Django 6.0은 Python 3.12+ · Wagtail 8.1 = Django 5.2/6.0/6.1, Python 3.11~3.15 · 공식 권고는 「릴리스 하나씩, Django · Python 업그레이드는 따로」(`upgrading.html`) → 이 로드맵은 **LTS 단위 징검다리**로 타협했다(릴리스마다 전체 테스트를 돌리는 것보다 단계가 적고, 한 번에보다 원인 추적이 쉽다). 사이 릴리스(5.2→6.3→7.0, 7.0→7.4→8.1)는 각 단계 안의 **체크포인트**로 쪼갠다.

## 3. 이 앱이 실제로 쓰는 것 — 변경 목록의 출발점 (확인: grep · 코드)
| 영역 | 사용처(파일) | 바뀌는 때 | 근거(문서) |
|---|---|---|---|
| `wagtail.core.*` import | `base/models.py` · `base/blocks.py` · `blog/` · `breads/` · `locations/models.py` · `search/views.py` · `base/templatetags/navigation_tags.py` · `base/management/commands/load_initial_data.py` · `urls.py` · `settings/base.py`(`wagtail.core` 앱) + **마이그레이션 16파일 44줄** | 3.0 개명(`wagtail.core` → `wagtail`), **5.0에서 삭제** | 3.0 노트 「Changes to module paths」(`wagtail updatemodulepaths` 제공) · 5.0 「modules `wagtail.core`… removed」 |
| 편집 패널 | `StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel` (`base/models.py` 등), `wagtail.admin.edit_handlers` | 3.0 「should be replaced with `FieldPanel`」, **5.0 삭제** | 3.0 · 5.0 노트. 관리 화면용이지만 import가 깨지면 앱이 안 뜬다 |
| `StreamField(…)` 7곳 | `base/models.py`:124 · 174 · 306 · 350, `blog/models.py`:70, `breads/models.py`:101, `locations/models.py`:142 (모두 `use_json_field` 없음) | 3.0 권장, **5.0 필수**(6.0부터 불필요) + DB 변환 마이그레이션 | 3.0 · 5.0 · 6.0 노트 |
| `Query` | `search/views.py:7` `from wagtail.search.models import Query` (+ `tests/support/compat.py`) | **5.0** `wagtail.contrib.search_promotions.models`로 이동(데이터 복사 마이그레이션), 6.0에서 옛 경로 삭제 | 5.0 · 6.0 노트. `Query.get()/add_hit()` 자체 변경은 문서에 없음 |
| `wagtail.contrib.modeladmin` | `base/wagtail_hooks.py` + `INSTALLED_APPS` | 5.1 deprecated, **6.0 제거** → 외부 패키지 `wagtail-modeladmin` | 6.0 노트. 새 import 경로 · 앱 이름은 **추측**(README 확인 필요) |
| `wagtail.contrib.search_promotions` · `redirects` · `forms` · `routable_page` · `simple_translation` · `sitemaps` | `INSTALLED_APPS`, `base/models.py` · `blog/models.py` · `urls.py` | search_promotions는 **core에 남음**(INSTALLED_APPS에서 빼면 안 됨) | 6.0 · 8.1 문서. 나머지의 직접 변경은 읽은 노트에서 발견 못함(「문서에 없음」) |
| API v2 | `api.py` (`PagesAPIViewSet` · `ImagesAPIViewSet` · `DocumentsAPIViewSet`, `WagtailAPIRouter('wagtailapi')`), `urls.py` | 8.1 「It remains available and supported… with no changes」, **8.2부터 경고, 9.0 제거**, 대체 v3(응답 모양 다름) | 8.1 노트 · v3 migration 페이지 |
| 검색 | `settings/base.py` `WAGTAILSEARCH_BACKENDS`(database, `'INDEX': 'bakerydemo'`) | 7.2 외부 라이브러리 Modelsearch로 이전, 8.0 「검색 INDEX 옵션 → INDEX_PREFIX」 | **일부 추측**(옵션명 이동은 조사자 보고) |
| 설정 이름 | `settings/dev.py:8` · `production.py:34` `BASE_URL`, `USE_L10N = True` | `BASE_URL`→`WAGTAILADMIN_BASE_URL`(3.0), **5.0에서 무시** / `USE_L10N` Django 5.0 제거 | 3.0 · 5.0 · Django 5.0 노트 |
| 프런트 템플릿 | `includes/head.html:30-31` `{% load wagtailfontawesome %}{% fontawesome_css %}`(**모든 화면**, 푸터 아이콘이 씀) · `base.html:8` `{% wagtailuserbar %}` · `{% image %}` 18곳 · `{% pageurl %}` 12곳 | `wagtailfontawesome`은 2020년 이후 방치(PyPI 1.2.1), 6.0에서 Wagtail 아이콘 폰트 삭제 | PyPI · 6.0 노트. **8.1에서 동작 여부는 추측** → §8-① |
| 개발용 패키지 | `debug_toolbar`(INSTALLED_APPS · MIDDLEWARE · `urls.py:24`에서 **무조건** include), `django-dotenv`(`manage.py` · `wsgi.py`) | debug-toolbar는 Django 6.0 지원이 6.2.0부터 | PyPI · changelog |
| 설정 유의 | `DEFAULT_AUTO_FIELD = AutoField` 명시 | Django 6.0 기본값이 `BigAutoField`로 바뀌므로 **이 줄을 지우면 마이그레이션이 생긴다**(지우지 않는다) | Django 6.0 노트 |
| 마이그레이션 | 앱 마이그레이션 20개, 위 `wagtail.core`/StreamField 참조 포함 | 개명 · JSON 전환 때 함께 갱신 | 3.0 노트 |

**문서에 변경이 없다고 확인된 것(읽은 범위 한정)**: `ImageChooserBlock` · `EmbedBlock` · `RoutablePageMixin` · `AbstractEmailForm`/`AbstractFormField` · `wagtail.search.index` · `PageChooserPanel` · `RedirectMiddleware` — 직접 변경 항목을 노트에서 못 찾았다. 「없다」가 아니라 **「못 찾았다」**이다(→ 단계마다 해당 릴리스 노트를 직접 다시 연다).

## 4. 변경 대상 · 변경하지 않을 대상 (수정 워크플로우 5)
| 변경한다(단계마다 승인 범위를 따로 정한다) | 변경하지 않는다(어기면 리뷰 필수 수정) |
|---|---|
| 앱 코드의 import · 패널 · StreamField 정의 · 설정 이름 (S1) | `tests/expected/*` · `tests/functional/*` (기준점 뒤 수정 금지) |
| 마이그레이션 파일의 모듈 경로 · 새 마이그레이션 생성(S1) | 원본 `.venv` · 태그 `legacy-start` |
| `requirements/*` 버전 고정(묻고 한다) | 작업 DB `bakerydemodb`(S5에서 백업 후에만) |
| `settings/*` (`INSTALLED_APPS` · `WAGTAILSEARCH_BACKENDS` · 이름 변경) | 템플릿의 화면 로직(예외: §8-①이 승인될 때 `head.html`) |
| `tests/support/*` 중 판 차이를 가두는 `compat.py`(묻고, 사유 `decisions.md`) | `fixtures/bakerydemo.json`의 데이터 값 · 이미지(형식 변환이 불가피하면 묻는다) |
| 새 가상환경 `.venv-s1` · `.venv312`(설치는 묻고) | 지켜야 할 원본 동작(B1~B5의 버그 의심 동작 포함) |

## 5. 단계 진행 방식 (수정 워크플로우 9 · 10 · 13)
**단계 안의 반복(작업 하나마다)**
1. 작업 **전**: `harness.py impact`로 영향 기능 · 테스트 확인(작업 전 기준선: `--base`는 직전 단계 태그).
2. 한 가지만 고친다(예: 한 파일의 import 개명). 설정 · 마이그레이션 · 의존성 · `tests/support` · 미매핑 파일이 바뀌면 `impact`가 **「전체」**를 고른다 — 이 현대화 작업의 대부분이 여기 해당하므로 **선별은 단계 안의 작은 수정(한 파일씩)에서 쓰고, 단계의 끝은 늘 전체 회귀**다. 선별이 가리키는 테스트와 전체가 어긋나면 매핑 누락으로 보고한다.
3. 작업 **후**: 선별 테스트(`--tag`) → 실패하면 아래 「실패 대응」.
4. 단계 **끝**: 전체 회귀 + `-Wa` + `check` + `makemigrations --check --dry-run` + DB 사본 이관 리허설 → `/review-step`.

**실패 대응(수정 워크플로우 10)**: 테스트가 깨지면 ① 앱 코드의 원인을 출력으로 추적 ② **한 번** 고쳐 본다 ③ 그래도 깨지면 멈추고 깨진 기능 · 출력 · 마지막 시도를 보고. **테스트 · 기대값 · 체크리스트를 통과시키려고 고치지 않는다.** 새 판이 원본 동작을 바꿔서 기대값과 달라진 경우는 「의도된 변경 후보」로 올려 사람이 정한다(`AGENTS.md` §4).

**단계 진입 규칙(수정 워크플로우 11 · 12)**: 단계가 끝나면 `/review-step`을 부른다(기준점 = 직전 단계 태그). 리뷰는 읽기 전용이고 결과는 `notes/review.md`에 **누적**된다. **필수 수정 0 + 완료 조건 전부 근거 + 전체 회귀 통과 + `check` 실패 0**일 때만 다음 단계 진입을 **추천**하고, 진입은 사람이 정한다. 커밋 · 태그는 사람이 한다(제안 태그 이름: `step0-baseline` · `step1-done` · … · `step5-final`).

**공통 선행 점검(모든 단계)**: ① 해당 릴리스 노트의 「Upgrade considerations」를 **직접 연다**(§10 URL 패턴, 가능하면 Context7 MCP로 API 이름 확인 — 조회한 문서를 보고에 적는다) ② `-Wa` 경고 목록 ③ 이 단계의 호환 표(`upgrading.html`)로 Django · Python 범위를 확인 ④ 작업 DB 사본으로 이관 리허설(§6 공통 도구).

**공통 도구 한 가지(만들기 전에 승인 필요, §8-③)**: 작업 DB 사본의 건수를 읽기 전용으로 세는 스크립트(체크리스트 §2 표 항목: 페이지 31 · 이미지 37 · 문서 0 · 영업시간 42 · 태그 연결 12 · 저자 연결 8 · 사람 4 · 원산지 25 · 종류 18 · 재료 5 · 문의 1 · 검색어 3 · 푸터 1). **기능 테스트는 fixture에서 만든 테스트 DB만 보므로, 「2.16 스키마로 쌓인 실제 DB를 새 판으로 이관해도 값이 같은가」는 지금 테스트로 지켜지지 않는다.** 이 공백을 사본 리허설과 이 스크립트가 메운다.

---

## 6. 단계 상세

### S1. Wagtail 2.16 → 5.2 LTS + Django 4.0 → 4.2 LTS (Python 3.10 유지)
| 항목 | 내용 |
|---|---|
| 목적 | 3.0 · 4.x · 5.0의 **제거 변경을 한 번에 소화**하고, StreamField를 JSON으로 옮겨 이후 단계를 가볍게 만든다 |
| 선행 조건 | ① 기준점 커밋(`AGENTS.md` · `tests/` · `harness/` · `notes/` · `.claude/` 추적) · 태그 `step0-baseline`(사용자) ② 원본에서 테스트 50개 통과 · `check` 실패 0 재확인 ③ §8-①②③ 판단 ④ 새 가상환경 `.venv-s1`(키트 Python 3.10, 설치는 승인) ⑤ DB 사본 건수 스크립트 준비 |
| 해결 대상 | §3의 `wagtail.core` · 패널 · `StreamField` 7곳 · `Query` 이동 · `BASE_URL` · `USE_L10N`(Django 4.2에서는 경고) · `requirements`(wagtail>=5.2,<5.3 · Django>=4.2,<4.3 · taggit · modelcluster는 resolver가 정함 — **확인 못함**: 정확한 하위 버전 · Pillow>=10 권장) · `debug_toolbar`가 Django 4.2를 지원하는 판 |
| 변경 범위 | 변경: `wagtail.core` 사용 파일 10개 · 마이그레이션 16개 · `settings/base.py` · `dev.py` · `production.py` · `requirements/*` · 새 마이그레이션(JSON 전환) · `tests/support/compat.py`(Query 경로, 묻고 + `decisions.md`). **변경 안 함**: §4 오른쪽 열, `base/wagtail_hooks.py`의 `modeladmin`(5.2까지는 core에 있음 — 경고만 확인), 템플릿 |
| 작업 방법 | (1) `-Wa`로 새 판의 경고 목록 확보 (2) 3.0 제공 도구 `wagtail updatemodulepaths`로 개명하고 **diff를 읽는다** (3) 패널을 `FieldPanel`로 (4) `use_json_field=True` 7곳 + `makemigrations`, **생성 마이그레이션을 읽는다**(데이터 변환 포함) (5) `Query` 경로 이동 + `search_promotions` 마이그레이션 확인(`0004_copy_queries`) (6) SQLite **JSON1** 확인(3.0 요구) (7) 4.1 안내의 `rebuild_references_index` (8) fixture `bakerydemo.json`의 StreamField 값이 JSON 모드에서 그대로 로드되는지 `load_initial_data`로 확인(**추측** — 안 되면 §4 「묻는다」) |
| 예상 결과 | 테스트 50개 통과, `wagtail.core` 경고 0, `makemigrations --check` 변경 없음. 알아 둘 위험: 이미 적용된 마이그레이션 파일을 고치는 일(Wagtail 지침을 따르되 사본 DB로 리허설), 이미지 렌디션 라이브러리가 4.2에서 Willow로 바뀜(렌디션 파일 변동 가능, F-API-005 값 확인) |
| **완료 조건** | 전체 회귀 50/50 · `check` 실패 0 · 테스트 디렉터리 diff 없음 · DB 사본 이관 성공 + 건수 §2와 동일 · `-Wa`에 `wagtail.core`/`Query`/`StreamField` 경고 0 · 리뷰 필수 수정 0 |
| 참조 기능 ID | **전체**(`settings` · 마이그레이션이 global_all). 특히 DATA-001·002 · SEARCH-005(Query) · BLOG/BREAD/LOCATION/PAGE 상세(StreamField 본문) · CONTACT-001~004(폼 · 메일) · API-001~006 |
| 관련 코드 | §3 표의 파일 · `FEATURE_MAP.md`의 global_all |
| 실행 명령(PowerShell, 이 폴더) | `.\.venv-s1\Scripts\python.exe manage.py test tests` · `... -Wa manage.py test tests` · `... manage.py makemigrations --check --dry-run` · `... harness\harness.py check` · `... harness\harness.py impact --base step0-baseline` |

### S2. Python 3.10 → 3.12 (Wagtail 5.2 · Django 4.2 유지)
| 항목 | 내용 |
|---|---|
| 목적 | Python 3.12로 옮기고 Pillow 묶임을 푼다. **판 변경과 분리**해 원인을 가른다(공식 권고) |
| 선행 조건 | S1 완료(리뷰 진입 추천 + 사람의 진입 결정, 태그 `step1-done`) · 새 가상환경 `.venv312`(키트 3.12.16, 설치 승인) |
| 해결 대상 | 문제 2(Pillow), `-Wa` ①(ANTIALIAS), ②(`pkg_resources`). **Wagtail 5.2 + Django 4.2.8+가 Python 3.12를 지원**(5.2 · 4.2 노트) |
| 변경 범위 | 변경: `requirements/*`(Pillow 등) · `runtime.txt` · `Dockerfile`의 Python 표기(있으면, 배포 파일 — 묻는다). 앱 코드는 원칙적으로 변경 없음 |
| 작업 방법 | 같은 `requirements`로 `.venv312`에 설치 → 전체 테스트. `wagtailfontawesome`이 3.12에서 `pkg_resources`(setuptools 부재) 때문에 import 실패하면 **멈추고 §8-①을 묻는다**(임시로 setuptools를 넣어 우회하지 않는다 — 의존성 변경은 묻는다) |
| 예상 결과 | S1과 같은 결과. ANTIALIAS 경고 소멸(Pillow 10+ 에서, **추측** — 확인 필요) |
| **완료 조건** | `.venv312`에서 전체 회귀 50/50 · `python --version` 3.12.x · `pip list`에 Pillow>=10 · `-Wa`에서 ANTIALIAS · pkg_resources 경고 처리 방침 기록 · 리뷰 필수 수정 0 |
| 참조 | 전체. `harness.py check`/`impact`는 `.venv312`의 python으로 실행 |

### S3. Wagtail 5.2 → 6.3 LTS → 7.0 LTS (modeladmin 외부화) · Django → 5.2 LTS
| 항목 | 내용 |
|---|---|
| 목적 | 6.0의 `modeladmin` 제거와 `Query` 완전 이동을 소화하고 7.0 LTS에 닿는다 |
| 선행 조건 | S2 완료 · 각 체크포인트 직전에 해당 릴리스 노트 · `upgrading.html` 표 직접 확인(**추측**: 6.3 = Django 4.2/5.0/5.1, 7.0 = Django 4.2/5.1/5.2 — 노트에서 확인 못한 부분은 반드시 다시 열어 확인) |
| 체크포인트 | **S3-a** Wagtail 6.3(Django 4.2 또는 5.1) → 전체 회귀 → 리뷰 기록 한 줄 / **S3-b** Wagtail 7.0 + Django 5.2 → 전체 회귀 → 단계 리뷰 |
| 해결 대상 | `wagtail.contrib.modeladmin`(→ `wagtail-modeladmin`, `INSTALLED_APPS` · `base/wagtail_hooks.py` import 교체 — 이름은 **추측**, README 확인) · `use_json_field` 인자(6.0부터 불필요, 제거 선택) · 6.0 `partial_match` 제거(이 저장소는 사용 안 함 — **확인**: grep 없음) · 6.0 비공개 레코드 갱신 방식 · 6.1 richtext 파서 `html.parser`(F-BLOG-006 본문 화면 확인) · 6.4 `allowed_http_methods`(문의 폼 POST 확인, F-CONTACT-002) · 6.4 뷰 제한 페이지 캐시 헤더 · 7.0 Django 4.0/4.2 매트릭스 변화 · 7.0 `Page.save()`가 `full_clean`을 안 부름 |
| 변경 범위 | 변경: `requirements/*`(wagtail-modeladmin 추가는 **묻고**) · `settings/base.py` · `base/wagtail_hooks.py` · 새 마이그레이션이 생기면 읽고 확인. 변경 안 함: §4 오른쪽 열 |
| 예상 결과 | 기능 동일. 관찰 후보: richtext 출력 미세 차이, 메일 날짜 현지화(6.1) |
| **완료 조건** | 체크포인트마다 전체 회귀 50/50 · `makemigrations --check` 새 변경 설명됨 · `-Wa` 새 경고 설명됨 · 리뷰 필수 수정 0 |
| 참조 | 전체 · 특히 CONTACT(폼) · BLOG-006 · API(6.2 null 문자 필터 거부) · SEARCH |

### S4. Wagtail 7.0 → 7.4 LTS → 8.1 + Django 5.2 → 6.0 (Python 3.12)
| 항목 | 내용 |
|---|---|
| 목적 | 목표 판에 닿는다. **Django 6.0 변경(S4-a)과 Wagtail 8.x 변경(S4-b)을 분리**한다 |
| 체크포인트 | **S4-a** Wagtail 7.4 + Django 6.0(7.4 = Django 5.2/6.0 지원, 노트 확인) / **S4-b** Wagtail 8.1(Django 6.0) → 단계 리뷰 |
| 해결 대상 | Django 6.0: `DEFAULT_AUTO_FIELD` 명시 유지(지우지 않음) · `USE_L10N` 이미 제거 · `format_html()` 무인자/`Model.save()` 위치 인자(이 저장소 사용 여부 **확인 필요**: grep) · 개발용 패키지(`django-debug-toolbar`>=6.2) · `django-dotenv` / Wagtail 7.2 검색 백엔드 Modelsearch 이전(`WAGTAILSEARCH_BACKENDS`) · 7.3 **fixture는 명시적 `locale_id` 필요**(우리 `bakerydemo.json`이 해당될 수 있음 — `load_initial_data` 확인, 필요하면 §4 「묻는다」) · 7.3 리다이렉트 경로 매칭 · 7.3 JPEG 기본 품질 85→76(새 렌디션) · 7.4 Django 4.2 제거 · 8.0 6.4~7.3의 **deprecated 전부 제거**(userbar 훅 · 설정 이름 등, 이 저장소의 해당 사용 grep으로 확인) · 8.0 AVIF/WebP를 PNG로 변환하지 않음 · 8.1 Python 3.11+ · 8.1 **다국어 사이트맵이 모든 로케일 포함**(`WAGTAIL_I18N_ENABLED=True` → F-PAGE-007의 30개가 늘 수 있음) |
| 변경 범위 | 변경: `requirements/*` · `settings/base.py` · 개발용 패키지 처리(묻고) · 필요 시 `head.html`(§8-①). 변경 안 함: §4 오른쪽 열 |
| 예상 결과 | 기능 동일. **「의도된 변경 후보」**: 사이트맵 항목 수(F-PAGE-007), 렌디션 파일 형식 · 품질, richtext 출력, 메일 날짜 표기. 기대값과 다르게 나오면 **고치지 말고** 후보로 올린다 |
| **완료 조건** | 전체 회귀 50/50(후보로 올린 항목은 사람이 정한 뒤 반영) · `pip show wagtail django` = 8.1.x · 6.0.x · API v2가 열린 상태에서 F-API 테스트 통과 · `-Wa` 새 경고 설명됨 · 리뷰 필수 수정 0 |
| 참조 | 전체 · 특히 PAGE-007 · API-001~006 · CONTACT-004 · DATA · SEARCH-005 |

### S5. 마무리 — 실제 DB 이관 · 화면 비교 · 종합 검증 (코드 변경 없음이 원칙)
| 항목 | 내용 |
|---|---|
| 목적 | 완료 조건 4개를 한 번에 확인하고, **작업 DB를 실제로 올린다**(백업 후) |
| 선행 조건 | S4 완료 · 백업 `..\bakerydemodb.before`(`AGENTS.md` §4) · 지워지는 데이터는 빼 두었다가 다시 넣는다는 계획(F-DATA 대상 없음, 건수만 확인) |
| 해결 대상 | 문제 1 · 2 · 3(해소 여부) · 「테스트가 못 지키는 것」: 실제 DB 이관(§5 공통 도구) · ☰ 메뉴 동작(F-MENU-003 · 004) · css/아이콘 모양 · 푸터 아이콘(`fontawesome_css` 경로) |
| 작업 방법 | (1) DB 사본 → 실제 DB 순서로 `migrate` + 건수 스크립트(§2와 비교) (2) 원본(8040)과 새 서버를 Playwright MCP로 같은 조건(데스크톱 폭 · 좁은 폭)에서 찍어 견준다(서버는 사용자가 켠다) (3) 체크리스트 §8 미확인 U1~U5 확인 (4) 「의도된 변경 후보」 목록 정리 (5) 최종 리뷰 |
| **완료 조건** | §0 정량 4개 전부 · 화면 비교에서 차이 없음 또는 사람이 승인한 차이 목록 · 리뷰 필수 수정 0 · 잔여 위험 기록(아래 §8) |
| 참조 | 전체 기능 48개 · F-MENU-003 · 004 · U1~U5 |
| 사람이 하는 일 | 마지막 커밋 · 태그 `step5-final` |

---

## 7. 단계 사이의 의존 · 위험도 (수정 워크플로우 4)
- S1 → S2 → S3 → S4 → S5는 **순서가 고정**이다. S1이 끝나야 3.12로 갈 수 있고(Pillow), S3 없이 8.x로 가면 `modeladmin` 때문에 앱이 안 뜬다.
- 위험도 높은 곳: ① S1의 마이그레이션 수정 · JSON 전환(데이터 손상 가능 → DB 사본으로만 리허설) ② S4-b의 8.0 일괄 제거 ③ 실제 DB 이관(S5).
- 되돌리기: 단계마다 사용자가 태그를 찍어 두면(`step{N}-done`) `git checkout`으로 그 상태로 돌아간다. 가상환경은 단계마다 `pip freeze` 결과를 단계 기록에 적는다.

## 8. 열린 쟁점 · 사람이 정할 것
| # | 쟁점 | 지금 아는 것 | 정하지 않으면 |
|---|---|---|---|
| ① | **`wagtailfontawesome` 처리**: `includes/head.html:30-31`이 모든 화면에서 `{% fontawesome_css %}`를 쓴다(푸터 아이콘). 패키지는 2020-01 이후 방치(PyPI 1.2.1), `pkg_resources`를 쓴다(경고 확인됨). 후속 패키지는 확인 못함 | 옵션 A 그대로 쓰고 S2 · S4에서 동작 확인 / B Font Awesome CSS를 프로젝트 `static`에 직접 두고 `head.html`의 두 줄을 바꿈(화면은 같게) / C 다른 패키지로 교체 | S2에서 멈춘다 |
| ② | **프런트 JS 교체를 범위에 넣을지**: jQuery 1.12.4 · bootstrap 3.3.7(`AGENTS.md` §1 문제 3). 완료 조건 4개에는 없다 | 기본은 **범위 밖**(기능 동일이 목표, ☰ 동작은 S5에서 확인만) | 범위 밖으로 진행 |
| ③ | 승인이 필요한 것: 새 가상환경 `.venv-s1` · `.venv312` 설치, DB 사본 건수 스크립트(`harness/`에 새 파일), `django-debug-toolbar`(>=6.2) · `django-dotenv`(방치) 교체 또는 유지, `wagtail-modeladmin` 추가 | `AGENTS.md` §4: 패키지 설치 · 의존성 파일 수정은 먼저 묻는다 | 해당 작업 직전에 묻는다 |
| ④ | 새 판이 바꾸는 출력의 처리: 사이트맵 로케일(8.1), 렌디션 형식 · 품질, richtext 출력 | 원본 버그(B1~B5) 보존 규칙과 같다: 기대값과 다르면 고치지 않고 후보로 올린다 | 사람이 정한다 |
| ⑤ | **9.0 이전 v2 API 대응**(별도 패키지 또는 v3, 사용자 결정으로 이번 범위 밖) | 8.1 노트: v2는 변경 없음 / 8.2부터 경고 / 9.0 제거. v3는 응답이 달라(`meta.total_count` → `count` 등) 외부 연동 계약과 충돌 | **잔여 위험으로 기록**하고 끝낸다 |
| ⑥ | 열린 쟁점(경로)는 사용자 결정으로 닫혔다: LTS 징검다리. 근거: 공식 권고(릴리스 하나씩)와 3~5단계 조건 사이의 타협 | — | — |

**잔여 위험(현재 시점)**: 위 ⑤ · 조사 한계(아래) · ☰ 메뉴 · 푸터 아이콘 · 실제 DB 이관이 테스트 밖에 있음.

## 9. 조사 한계 (정직하게)
- 공식 문서는 조사자 에이전트가 웹으로 읽어 요약한 보고다. **문서 본문 전체를 내가 직접 열어 재확인하지는 않았다.** 한 조사자는 Django 4.1 · 5.0 제거 목록 일부가 원문이 아닌 모델 요약이라고 밝혔다. → 단계마다 해당 릴리스 노트를 **직접** 열고, Context7 MCP로 API 이름을 확인한다(이 세션에서는 MCP를 쓸 수 없었다).
- 읽지 못한 것: Wagtail 3.x~6.x 사이 **패치** 노트, 7.x 패치 노트(8.1.1만 읽음), v2 configuration 페이지, 별도 v2 패키지 이름, 중간 릴리스(6.3 · 7.0)의 Django/Python 매트릭스 일부(→ `upgrading.html` 표로 단계 직전에 확인).
- 이 저장소 쪽 **확인하지 못한 것**: `format_html()`/`Model.save()` 위치 인자/`index_together`/`timezone.utc` 사용 여부(→ S1 · S4에서 grep), 마이그레이션 개별 파일의 구체 변경량, `fixtures/bakerydemo.json`의 locale 표기.
- 위험 평가(「높음/중간/낮음」)는 변경량과 문서에서 본 제거 변경의 수에 근거한 **판단**이며 측정값이 아니다.

## 10. 근거 URL (모두 `AGENTS.md` §8 매핑과 같은 출처)
- Wagtail 릴리스 노트: `https://docs.wagtail.org/en/stable/releases/<버전>.html` — 3.0 · 4.0 · 4.1 · 4.2 · 5.0 · 5.1 · 5.2 · 6.0 · 6.1 · 6.2 · 6.3 · 6.4 · 7.0 ~ 7.4 · 8.0 · 8.1 (인덱스: `https://docs.wagtail.org/en/stable/releases/index.html`)
- 업그레이드 · 호환 표: `https://docs.wagtail.org/en/stable/releases/upgrading.html` (「one feature release at a time」, Django/Python은 따로)
- API v3 마이그레이션(v2 폐지 일정): `https://docs.wagtail.org/en/stable/advanced_topics/api/v3/migration.html`
- Django 릴리스 노트: `https://docs.djangoproject.com/en/6.0/releases/<4.1|4.2|5.0|5.1|5.2|6.0>/` · 삭제 일정 `https://docs.djangoproject.com/en/6.0/internals/deprecation/`
- PyPI(패키지 호환): `https://pypi.org/pypi/wagtail/8.1.0/json` · `.../django-debug-toolbar/json` · `.../wagtailfontawesome/json` · `.../wagtail-modeladmin/json`
- 키트 `..\optional-skills\`의 `upgrade-wagtail` 스킬(`SKILL.md`) — 단계 중 참고(읽기만, 이번에 열어 보지는 않았다)

## 11. 기록 양식 (단계마다 이 아래에 복사해 채운다 — 수정 워크플로우 15)
리뷰 결과는 `notes/review.md`에 `review-step`이 누적하고, 이 절에는 **실행 · 검증 기록**을 적는다.

```
### S{N} 실행 기록 — {단계 이름} ({시작일} ~ {종료일})
- 기준점: {직전 태그/SHA} · 실행 환경: {가상환경 · python 버전 · wagtail/django 버전(pip show)}
- 승인받은 것: {설치 · 의존성 변경 · tests/support 변경 — 날짜 · decisions.md 줄}
#### 작업 로그 (작업마다 한 줄)
| # | 작업(파일 · 무엇을) | 작업 전 impact | 작업 후 선별 결과 | 비고 |
#### 단계 끝 검증
| 확인 | 명령 | 결과(출력 요약) |
| 전체 회귀 | manage.py test tests | 통과 N · 실패 N · 미실행 N |
| 경고 | manage.py -Wa test tests | 새 경고 N(목록) |
| 마이그레이션 | makemigrations --check --dry-run | |
| 매핑 점검 | harness.py check | 통과 N · 주의 N · 실패 N |
| DB 사본 이관 | 건수 스크립트 | §2 표와 같음/다른 항목 |
| 테스트 · 기대값 무변경 | git diff --stat -- tests/expected tests/functional | |
#### 의도된 변경 후보 (기대값과 달라진 것 — 사람이 정한다)
| 기능 ID | 원본 | 새 판 | 사람의 결정 |
#### 리뷰 · 진입
- 리뷰 항목: notes/review.md 「RV-{단계}-{회차}」 · 필수 수정 N건 · 진입 추천/보류 · **사람의 결정**: ____
- pip freeze 위치/요약:
```

### 진행 표 (사람이 · 에이전트가 갱신)
| 단계 | 상태 | 기준점 태그 | 리뷰 항목 | 진입 결정 |
|---|---|---|---|---|
| S1 | 시작 전 | | | |
| S2 | 시작 전 | | | |
| S3 | 시작 전 | | | |
| S4 | 시작 전 | | | |
| S5 | 시작 전 | | | |
