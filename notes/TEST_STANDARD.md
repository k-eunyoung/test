# 테스트 구축 기준 — Fixture · Factory · Parameterized

작성일 2026-12-14 · 단계: 4단계(테스트 구축 기준 설계) · **문서만 작성했다. 테스트 · 도구 · 앱 코드는 만들거나 바꾸지 않았다.**
입력: `notes/FEATURE_CHECKLIST.md`(기능 48개) · `AGENTS.md` §5 · §6 / 출력: 5단계(테스트 구축)의 설계도

## 결론 (먼저 읽을 것)
1. **Django 테스트 러너 + 표준 라이브러리만 쓴다**(`manage.py test`, `subTest`, `unittest.mock`). 외부 도구(pytest · factory_boy · freezegun)는 쓰지 않는다 — 원본 `.venv`에 없고, 원본 `.venv`는 고치지 않는 규칙이기 때문이다. 쓸 수 있는 것은 이미 깔린 `beautifulsoup4 4.9.3`(Wagtail 의존)뿐이다.
2. 테스트는 **같은 코드 그대로 두 판에서 돈다**: 지금(Wagtail 2.16 · Django 4.0 · Py 3.10)에서 전부 통과해 기준점이 되고, 올린 뒤(8.1 · 6 · 3.12)에서 **수정 없이** 통과해야 한다. 그래서 판마다 다른 것(import 경로 · 시계)은 한 파일(`tests/support/`)에 가두고, 테스트 본문과 기대값은 판을 모른다.
3. 데이터는 **원본 예제 데이터(fixture)를 테스트 DB에 한 번 올리고**, 변형(빵 13개 · 글 0개 · 영업시간 변경)은 **Factory**가 더한다. 기대값은 **JSON 행(Parameterized)** 으로 두고, 테스트 본문은 행을 `subTest`로 돌린다.
4. **판단이 필요한 것 두 가지**: 시계 고정 방식(§8-1) · `tests/support/` 변경 허용 범위(§8-2).

## 1. 기술 스택과 제약
| 항목 | 원본(기준점) | 목표 | 테스트 설계에 주는 영향 |
|---|---|---|---|
| Python · Django · Wagtail | 3.10 · 4.0.10 · 2.16.3 | 3.12 · 6 · 8.1 | 테스트는 양쪽 모두에서 같은 파일로 돈다 |
| `wagtail.core.models` ↔ `wagtail.models` | 앞 경로만 있음 | 뒤 경로(3.0에서 이름 변경, 이후 앞 경로 제거) | import를 `tests/support/compat.py` 한 곳에 모은다(출처: Wagtail 3.0 릴리스 노트) |
| 테스트 기반 클래스 | `WagtailPageTests`(`wagtail.tests.utils`) | `WagtailPageTestCase`(`wagtail.test.utils`) | **쓰지 않는다**. `django.test.TestCase` + `Client`만 쓴다(이름 · 경로가 판마다 바뀜) |
| 설치된 도구 | bs4 4.9.3 · pytest · factory_boy · freezegun 없음 | 미확인(Wagtail 8.1도 bs4를 쓰는지 **추측**) | 위 결론 1 |
| DB · 이메일 · 검색 | SQLite · 콘솔 메일 · `wagtail.search.backends.database` | 같음 | 테스트 러너가 메모리 DB · 메모리 메일함(locmem)을 자동으로 쓴다 |
| 외부 호출 | Google Maps 스크립트(브라우저가 호출) | 같음 | 서버 쪽 테스트는 호출하지 않는다(검증 대상 아님) |

**측정값(원본 `.venv`, 테스트 DB 기준)**: 예제 데이터 올리기(`load_initial_data` = 미디어 복사 + `loaddata` + `update_index`) **6.4초**, 첫 화면 요청(이미지 변환 생성) 2.6초, 이후 요청 0.7초 안팎. → 데이터 올리기를 테스트마다 하면 안 되고, **클래스마다 한 번 · 미디어 복사는 프로세스에서 한 번**으로 둔다(§2).

## 2. 폴더 구조 (`AGENTS.md` §3 갱신 대상)
```
tests/
├── __init__.py
├── support/                 ← 공통 도구(판 차이를 가두는 곳). 변경은 §8-2 규칙
│   ├── compat.py            ← 판별 import (Page · Site · Image …)
│   ├── clock.py             ← 시계 고정 (영업 상태 · 기대 시각)
│   ├── seed.py              ← Fixture: SeededTestCase · 미디어 임시 폴더
│   ├── factories.py         ← Factory: 변형 데이터 만들기
│   ├── pages.py             ← 검증 도우미: 응답에서 「보이는 결과」 뽑기
│   └── params.py            ← Parameterized: expected 행 읽기 · 행별 subTest
├── expected/                ← 기대값 JSON (원본 출력 캡처). 기준점 커밋 뒤 고치지 않는다
│   └── <domain>.json        ← 예: location.json · blog.json …
└── functional/              ← 기능 테스트(도메인마다 파일 하나)
    ├── test_menu.py  test_page.py  test_blog.py  test_bread.py  test_location.py
    ├── test_search.py  test_contact.py  test_api.py
    └── test_data_mig.py     ← 이관 전후 동일성(TYPE=MIG)
```
- 실행은 `manage.py test tests`(저장소 맨 위에서). 앱 코드 `bakerydemo/` 안에는 테스트를 두지 않는다 — 앱 코드를 고쳐도 테스트가 섞이지 않게 하고, 하네스 변경 범위를 한 폴더로 가두기 위해서다.

## 3. Fixture 표준 — 환경 설정 · 초기화 · 정리
**원칙**: 모든 테스트는 같은 시작 상태에서 출발하고, 서로의 데이터를 바꾸지 못한다(독립성 · 재현성).

| 항목 | 기준 | 근거 |
|---|---|---|
| 시작 데이터 | 앱의 예제 데이터(`base/fixtures/bakerydemo.json`, 252개 항목)를 테스트 DB에 올린다. 작업 DB(`bakerydemodb`)는 열지 않는다. 이 fixture는 작업 DB와 건수가 같다(페이지 31 · 이미지 37 · 영업시간 42 …) | `load_initial_data` 코드, 체크리스트 §2 |
| 올리는 순서 | 기본 설치가 만든 기본 사이트(`localhost`)와 기본 페이지(`Welcome to your new Wagtail site!`)를 지운 뒤 `loaddata` — `load_initial_data` 명령과 같은 절차를 **그 명령을 불러서** 쓴다(절차를 복사하지 않는다) | 중복 구현 방지 |
| 기본 클래스 | `SeededTestCase(django.test.TestCase)` 하나. `setUpTestData`에서 데이터를 **클래스마다 한 번** 올린다(테스트마다는 트랜잭션 롤백으로 원상복구). 도메인마다 테스트 클래스는 많아야 한두 개 | 올리기 6.4초 → 클래스 수 × 6.4초 |
| 검색 색인 | 기본은 올리지 않는다. 검색이 필요한 클래스만 `needs_index = True`로 `update_index`를 한 번 부른다(SEARCH · API 검색 · 색인 확인) | 색인이 6.4초의 대부분을 차지할 것으로 **추측**(5단계에서 측정) |
| 미디어 | 프로세스에서 한 번 임시 폴더를 만들어 예제 이미지를 복사하고(`MEDIA_ROOT` 덮어쓰기), 모든 클래스가 그것을 쓴다. 실제 `bakerydemo/media/`는 건드리지 않는다. 끝나면 임시 폴더를 지운다 | 화면이 이미지 변환 파일을 `MEDIA_ROOT`에 쓰기 때문 |
| 시계 | 시각에 따라 달라지는 기능(F-LOCATION-003~005)은 `clock.frozen_now(datetime)` 컨텍스트로 고정한다. 그 밖의 테스트는 시각에 기대지 않는다(날짜 표시는 fixture의 고정 값) | 체크리스트 §7-B4 |
| 요청 | 테스트 클라이언트의 기본 호스트로 요청한다. 사이트는 fixture의 기본 사이트(`127.0.0.1:8000`)로 찾는다. API 응답의 `detail_url`에 이 주소가 들어가므로 fixture의 사이트 값을 바꾸지 않는다 | 체크리스트 F-API-001 |
| 이메일 | Django 테스트 러너의 메모리 메일함을 쓴다(발송 확인은 그 메일함으로) | F-CONTACT-004 |
| 정리 | 클래스 끝에 DB 롤백(자동) + 임시 폴더 삭제. 테스트가 `bakerydemodb` · `bakerydemo/media/` · 저장소 파일을 바꾸면 위반(§10) | |

## 4. Factory 표준 — 도메인별 데이터 생성
**원칙**: 예제 데이터에 없는 상태(경계 · 0건 · 변형)만 Factory가 만든다. 예제 데이터에 이미 있는 것은 Factory로 다시 만들지 않는다(중복 방지). 모든 생성은 `tests/support/factories.py`를 거친다.

**공통 형식**
- 함수 이름 `make_<대상>(**overrides)`. 기본값은 함수 안에 한 곳에만 둔다. 덮어쓸 값만 인자로 받는다(`make_bread(origin=None)`).
- 부모 관계는 인자로 받는다(기본은 예제 데이터의 인덱스 페이지: 빵 → `Breads`, 매장 → `Locations`, 글 → `Blog`). 부모가 없으면 만들지 않고 실패한다(조용히 만들지 않는다).
- 페이지는 앱의 공개 모델 API(`add_child`)로 만든다. 슬러그 · 제목이 겹치지 않게 연번을 붙인다(`bread-001`).
- 만든 객체는 시작 상태 기준으로 롤백되므로 정리 코드를 따로 두지 않는다.
- 이미지 · 본문(StreamField) · 지도 좌표 같은 필수 값은 기본값으로 채워, 테스트가 관심 없는 값을 쓰지 않게 한다.

**확정 목록 (5단계 구현, `tests/support/factories.py`)** — 초안의 `make_blog_posts` · `make_unpublished`는 만들지 않았다(예제 글로 충분하고, 비공개 페이지는 `arrange`의 `extra_unpublished`로 처리).
| 함수 | 만드는 것 | 쓰는 기능(체크리스트 ID) |
|---|---|---|
| `make_bread(…)` / `make_breads(n)` | 빵 1개 / n개를 `Breads` 아래에 더한다(12 · 13개 경계) | F-BREAD-003 · 004 |
| `clear_blog_posts()` | 글을 모두 비운다(0건) | F-BLOG-007 |
| `make_location(hours=[(요일, "HH:MM"\|None, …)])` | 영업시간을 지정한 매장 | F-LOCATION-003~005 |
| `make_search_corpus(n, word)` | 검색어를 포함한 글 n개(10 · 11건 경계) | F-SEARCH-005 · F-API-003 |
| `contact_input(**overrides)` | 문의 폼 입력(정상 기본값 + 덮어쓰기) | F-CONTACT-002~004 |

**subTest 격리**: `SeededTestCase.subTest`를 덮어써 각 행을 savepoint 안에서 실행하고 끝나면 롤백한다. 한 메서드 안의 행끼리 데이터가 새지 않는다.

## 5. Parameterized 표준 — 하나의 흐름, 여러 입력
**원칙**: 같은 실행 · 검증 흐름을 쓰는 케이스는 코드를 복사하지 않고 **행(row)** 만 더한다. 케이스를 늘리는 일 = JSON 행을 더하는 일(코드 수정 없음).

**행 스키마** (`tests/expected/<domain>.json`)
```json
{
  "test": "T-LOCATION-003-FUNC-001",
  "feature": ["F-LOCATION-003"],
  "rows": [
    {
      "case": "c03", "kind": "boundary-in",
      "given": {"location": "reykjavik", "now": "2026-12-19T09:00"},
      "when":  {"get": "/locations/reykjavik/"},
      "then":  {"status_text": "This location is currently open"},
      "note": "토 09:00(시작 시각 포함)", "source": "legacy-start", "suspect": false
    }
  ]
}
```
- `test`는 테스트 메서드 하나의 ID이고, `case`는 그 메서드 안에서만 고유한 행 번호(`c01`…)다. 보고 · 선별에서는 `<test>#<case>`로 부른다.
- `kind`: `normal` · `boundary-in`(경계 값) · `boundary-before` · `boundary-after`(직전 · 직후) · `invalid` · `missing` · `state`(데이터 상태).
- `given` · `when` · `then`: Given–When–Then. `then`에는 **보이는 결과만** 쓴다(글자 · 순서 · 링크 · JSON 값 · 저장된 수). HTML 태그 구조 · 클래스 이름 · 쿼리 모양은 쓰지 않는다.
- `suspect: true`: 원본의 버그로 의심되는 동작을 그대로 지키는 행이다(체크리스트 §7). 같은 행을 올린 뒤에도 통과해야 한다. 버그를 고치기로 결정하면 행을 고치지 않고 **새 행 + 사유를 `notes/decisions.md`에 적고** 내가 결정한다.
- 테스트 본문은 행을 읽어 `with self.subTest(row["case"]):`로 돌고 세 부분(Given 준비 → When 요청 → Then 확인)만 둔다. 행을 줄이거나 합치지 않는다.
- 파일 하나가 기능 여럿을 덮으면 `feature`에 목록으로 적는다(다대다 매핑 입력).

**설계 규칙**
- 한 테스트 메서드 = 한 흐름. 흐름이 다르면 메서드를 나눈다(예: 영업 상태 판정 / 영업시간 표 표시).
- 경계가 있는 기능은 경계 · 직전 · 직후 행을 **세트로** 둔다(체크리스트 §5의 값 그대로).
- 행에 쓰는 값은 체크리스트의 기대 결과에서 가져오되, 캡처는 §9 절차로만 한다.

## 6. 검증 도우미 — 「보이는 결과」만 확인한다 (`tests/support/pages.py`)
- 응답에서 **글자 · 목록 순서 · 링크 · 입력칸**을 뽑는 함수만 둔다. bs4로 파싱한다(정규식으로 HTML을 읽지 않는다).
- 예: `visible_text(resp)` · `titles_in_order(resp, "목록")` · `links(resp, "메뉴")` · `form_fields(resp)` · `json_body(resp)`. 선택 기준은 「사용자에게 보이는 이름」(제목 · 라벨)이고 CSS 클래스에 기대지 않는다. 클래스 이름이 불가피하면 **이 파일 한 곳에만** 둔다(올린 뒤 템플릿이 바뀌어도 도우미만 보면 된다).
- 같은 검증이 두 테스트에 필요하면 도우미로 올린다(복사 금지).

## 7. 호환 계층 (`tests/support/compat.py` · `clock.py`)
- `compat.py`: `Page · Site · Image · FormSubmission · Query` 같은 판별 import를 `try: 새 경로 except ImportError: 옛 경로`로 한 곳에 모은다. 테스트 · Factory는 여기서만 가져온다.
- `clock.py`: `frozen_now(dt)`. 앱의 영업 상태 판정이 쓰는 현재 시각을 고정한다. 앱 모듈에 있는 이름을 가려 바꾸는 방식이라 **구현에 결합**한다(§8-1). 그 결합은 이 파일에만 둔다.
- 테스트 본문 · expected는 판 이름 · 판별 분기를 갖지 않는다.

## 8. 사람이 판단할 것
1. **시계 고정 방식**: ⓐ(권장) 앱 모듈의 `datetime` 이름을 `unittest.mock.patch`로 바꾼다 — 설치가 필요 없고 원본 `.venv`를 안 고친다. 단 앱의 영업 판정 구현에 결합하므로, 올린 뒤 코드가 바뀌면 `clock.py`만 고친다. ⓑ `freezegun` · `time-machine` — 구현에 덜 결합하지만 원본 `.venv`에 설치해야 해서 규칙(원본 가상환경 유지)과 부딪친다. 별도 가상환경에서 기준점을 만드는 방법도 있으나 기준점이 달라진다.
2. **`tests/support/` 변경 허용**: 판 차이는 support에만 있으므로 올리는 도중 이 폴더를 고쳐야 할 수 있다. 제안: `tests/expected/`와 `tests/functional/`은 기준점 커밋 뒤 **고치지 않음(deny)**, `tests/support/`는 **묻고 고침(ask)** 하고 고칠 때마다 `notes/decisions.md`에 사유를 적는다.
3. (확인 요청) 테스트 위치를 앱 안이 아니라 저장소 맨 위 `tests/`로 두는 것에 동의하는지(§2).

## 9. 기대값 캡처 절차 (5단계에서 실행)
1. **원본에서만** 캡처한다: 태그 `legacy-start` + `.venv`, 테스트 DB에 예제 데이터를 올린 상태에서.
2. 캡처 도구는 앱 코드를 읽지 않고 **요청 → 응답에서 보이는 결과**만 기록해 `tests/expected/*.json`을 쓴다(한 번만 쓰는 도구, 5단계에서 만들고 이 절 기준으로 검토).
3. 캡처한 값은 체크리스트의 기대 결과와 대조한다. 어긋나면 어느 쪽이 맞는지 근거(파일:줄 · 출력)를 달아 나에게 묻는다.
4. 기준점 커밋(`baseline` 태그) 이후 `tests/expected/` · `tests/functional/`을 고치지 않는다.

## 10. 하네스 점검 규칙 (6단계에서 도구로 구현 — 위반 시 보고)
| # | 규칙 | 감지 방법(예정) |
|---|---|---|
| R1 | 모든 테스트 메서드는 기능 ID 태그(`@tag("F-…")`)와 테스트 ID 주석을 가진다 | 테스트 파일 파싱 |
| R2 | ID 형식(`F-{DOMAIN}-{NNN}`, `T-{DOMAIN}-{NNN}-{TYPE}-{NNN}`) · 고유성 · 용어 사전 안의 DOMAIN/TYPE | 정규식 + 사전 |
| R3 | expected의 `test` · `feature`가 실제 테스트 · 체크리스트 기능에 존재한다(끊어진 참조 없음) | 교차 조회 |
| R4 | 테스트 · expected가 기능 · 테스트 매핑(`notes/FEATURE_MAP.md`)에 있다. 누락은 보고 | 매핑 대조 |
| R5 | 테스트 본문은 `wagtail.core` · `wagtail.models` · `Page.objects.create` · `add_child`를 직접 쓰지 않는다(support 경유) | grep |
| R6 | 같은 일을 하는 도우미 · Factory가 새로 생기면 보고(재사용 우선 검토) | 이름 · 본문 유사도 점검 + 리뷰 |
| R7 | 테스트 본문에 CSS 클래스 이름 · 태그 구조 검증이 없다 | grep + 리뷰 |
| R8 | 시각에 기대는 테스트는 `frozen_now` 안에서만 요청한다 | 리뷰 |
| R9 | 테스트가 저장소 파일 · `bakerydemodb` · `bakerydemo/media/`를 바꾸지 않는다 | 실행 전후 `git status` · 해시 |
| R10 | 기준점 이후 `tests/expected/` · `tests/functional/`이 바뀌지 않았다 | `git diff <baseline>` |

신규 테스트 · 확장 시: 먼저 **기존 Fixture · Factory · 도우미 · 행 스키마를 재사용할 수 있는지 검토**하고, 새로 만들었다면 이유를 보고에 적는다(§AGENTS 보고 형식).

## 11. 도메인 → 테스트 파일 초안 (5단계 입력)
| 파일 | 기능(체크리스트) | Fixture 수준 | 특이 사항 |
|---|---|---|---|
| `test_menu.py` | F-MENU-001~005 | 기본 | ☰ 동작(F-MENU-003)은 Django 테스트로 못 본다 → 서버 쪽은 버튼 · 메뉴 목록 존재까지, 동작은 브라우저(Playwright)로 분리 |
| `test_page.py` | F-PAGE-001~007 | 기본 | 사이트맵 건수는 API 건수와 같은 값을 expected에 둔다 |
| `test_blog.py` | F-BLOG-001~007 | 기본 + 변형(글 0건) | 태그 순서(버그 의심) 행은 `suspect` |
| `test_bread.py` | F-BREAD-001~006 | 기본 + 변형(12 · 13개) | 쪽 번호 항상 표시(버그 의심) |
| `test_location.py` | F-LOCATION-001~006 | 기본 + `frozen_now` | 경계 · 직전 · 직후 행 세트, 화 · 목(버그 의심) |
| `test_search.py` | F-SEARCH-001~005 | 기본 + 색인 | 10 · 11건 경계는 `make_search_corpus` |
| `test_contact.py` | F-CONTACT-001~004 | 기본 | 저장 건수와 메일함 확인 |
| `test_api.py` | F-API-001~006 | 기본 + 색인(검색 행) | JSON 값 비교 |
| `test_data_mig.py` | F-DATA-001~002 | 기본 | 건수 · 값. 올린 뒤에는 **작업 DB를 올린 결과**도 같은 expected로 확인(5단계 이후 별도 실행 대상) |

## 12. 아직 정하지 못한 것 (추측 아님 — 확인 방법 포함)
| # | 내용 | 확인 방법 |
|---|---|---|
| Q1 | 클래스 수 대비 총 실행 시간(올리기 6.4초 중 색인 비중) | 5단계에서 Fixture 구현 후 측정 |
| Q2 | bs4가 목표 판에서도 설치되는지 | 올릴 때 `pip show beautifulsoup4`, 없으면 도우미만 대체 |
| Q3 | 올린 뒤 `compat.py`의 새 경로 분기가 실제로 동작하는지 | 올린 뒤 첫 테스트 실행(분기는 지금 실행해 볼 수 없다) |
| Q4 | fixture(2022년 JSON)를 Wagtail 8.1의 테스트 DB에 그대로 올릴 수 있는지 | 올릴 때 확인. 안 되면 support의 올리기 절차만 판별 분기로 보강(§8-2 절차) |
| Q5 | 메일 · 검색 색인 · 이미지 변환이 목표 판에서 같은 값을 내는지 | 올린 뒤 테스트 결과 |

## 13. 이 기준의 검토 결과
| 요구 | 반영 |
|---|---|
| 현 스택에 맞는 Fixture · Factory · Parameterized 기준 정의 | §1~5 |
| Fixture: 설정 · 초기화 · 정리 공통화, 독립성 · 재현성 | §3 (클래스 단위 롤백, 임시 미디어, 시계 고정) |
| Factory: 도메인별 공통화 · 기본값 · 덮어쓰기 · 의존 · 중복 방지 | §4 |
| Parameterized: 같은 흐름 · 정상 / 경계 / 예외 행 · 일관된 데이터 구조 · 테스트 ID | §5 |
| 재사용 우선 검토와 위반을 하네스 대상으로 | §10 R5~R6, 말미 문장 |
| 소스 · 테스트 코드 변경 없음 | 문서만 작성 |
