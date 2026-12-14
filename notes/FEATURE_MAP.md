# 기능 ↔ 코드 ↔ 테스트 매핑 — bakerydemo

작성일 2026-12-14 · 단계: 6단계 · 앱 코드는 바꾸지 않았다(새 파일: 이 문서, `harness/feature_map.json`, `harness/harness.py`).

## 결론
- 기능 **48개**를 코드 파일과 테스트 **50개**에 다대다로 이었다. 기계가 읽는 원본은 `harness/feature_map.json`, 이 문서의 표는 사람용이다. 둘이 어긋나면 `harness.py check`가 실패한다.
- 바뀐 파일로 **돌릴 테스트를 고르는 명령**이 있다: `python harness/harness.py impact`. 영향 범위를 확정할 수 없으면(설정 · 마이그레이션 · fixture · 테스트 공통 코드 · 어느 기능에도 안 걸린 파일) **전체 테스트**를 고른다.
- 코드 → 기능 연결은 **내가 코드를 읽고 grep으로 확인해 사람이 정한 표**다(정적 분석 아님 — 「추측」 포함). 직접(기능을 구현) · 간접(깨지면 영향 가능)으로 나눴고, 틀렸다고 판단되면 내가 고친다.

## 1. 구조 — 어디에 무엇이 있나
| 자리 | 내용 | 맞는지 보는 곳 |
|---|---|---|
| `notes/FEATURE_CHECKLIST.md` §4 | 기능 ID · 목적 · 기대 결과(기능의 정의) | `check` 3번: 체크리스트 ↔ 매핑 |
| `harness/feature_map.json` | 기능 → 직접/간접 코드 · 테스트 ID. 그룹 · 전체영향 · 제외 규칙 | `check` 전부 |
| `tests/expected/*.json` | 테스트 ID마다 `feature`(검증 기능 목록)와 입력 → 기대 행 | `check` 5번: 매핑 ↔ 기대값 |
| `tests/functional/*.py` | 메서드 위 `# 기능: … · F-… · T-…` 주석과 `@tag("F-…")` | `check` 5번: 기대값 ↔ 코드, 테스트 선별 실행(`--tag`) |
| `notes/FEATURE_MAP.md` (이 문서) | 사람이 읽는 표 | `check` 8번 |
| `harness/harness.py` | 점검(`check`) · 영향 선별(`impact`) · 표 출력(`table`) | — |

다대다 관계: 한 기능에 테스트 여러 개(F-PAGE-007 → FUNC · INT), 한 테스트가 기능 여러 개를 가리킬 수도 있다(기대값의 `feature`가 목록). 현재는 테스트마다 기능 1개다.

## 2. 쓰는 법
```
python harness/harness.py check                     # ID · 매핑 점검 (실패 있으면 종료 코드 1)
python harness/harness.py impact                    # HEAD 대비 바뀐 파일 + 추적 전 새 파일 → 영향 기능 → 돌릴 명령
python harness/harness.py impact --base legacy-start   # 기준점 태그 대비
python harness/harness.py impact --files A B        # 파일을 직접 지정
python harness/harness.py impact --run              # 선별한 테스트를 바로 실행
python harness/harness.py table                     # 이 문서의 표를 다시 뽑는다(내용은 편집 도구로 붙인다)
```
- 실행은 가상환경의 파이썬으로 한다(원본: `.venv\Scripts\python.exe`). 도구는 표준 라이브러리만 쓰고, 파일을 쓰지 않는다.
- `impact` 판정 규칙(AGENTS.md §5-5):
  1. 전체영향 파일(`global_all`)이 있거나 **어느 기능에도 안 걸린 파일**이 있으면 → 전체 테스트(`manage.py test tests`).
  2. 그렇지 않으면 직접 · 간접으로 걸린 기능의 `--tag F-…`만 돌린다.
  3. 문서 · 화면 모양(css) 등 `ignore` 파일만 바뀌면 선별할 테스트가 없다. 「서버 테스트로 검증되지 않음」으로 보고한다.
  4. **커밋(병합) 전에는 위와 상관없이 전체 회귀**를 돌린다.

## 3. 전체영향 · 제외 · 그룹 (feature_map.json)
| 구분 | 대상 | 까닭 |
|---|---|---|
| 전체영향 `global_all` | `bakerydemo/settings/*` · `*/migrations/*` · `base/fixtures/*` · `base/management/*` · `requirements*` · `manage.py` · `setup.cfg` · `tests/support/*` · `harness/*` | 모든 기능의 환경 · 데이터 · 공통 도우미라 범위를 좁힐 수 없다(버전 올리기 단계의 변경 대부분이 여기 해당 → 그 단계는 늘 전체를 돌린다) |
| 제외 `ignore` | 문서 · css · 글꼴 · 이미지 · `wagtail_hooks.py`(관리 화면) · `500.html` · 안 쓰는 템플릿 2개 · 배포 파일 | 서버 테스트 대상이 아님. 파일마다 사유가 json에 적혀 있다 |
| 그룹 `@layout` | `base.html` · `includes/head.html` · `includes/messages.html` | 화면 있는 모든 기능이 거친다 → 간접 코드로 일괄 연결 |
| 그룹 `@hero` · `@blocks` | `header-hero.html` · 본문 블록 코드와 템플릿 | 일부 기능만 쓴다 |

## 4. 유지 규칙 — 바뀔 때마다 같이 고친다
| 일 | 같이 할 것 |
|---|---|
| 기능 추가 | 체크리스트 §4에 카드 → `feature_map.json`에 기능(직접/간접 코드) → 테스트 추가(아래) → 이 문서 표에 행 → `check` |
| 테스트 추가 | `tests/expected`에 테스트 ID · `feature` · 행, `tests/functional`에 `# 기능:` 주석 + `@tag`, `feature_map.json`의 `tests`에 ID → `check` |
| 코드 파일 추가 · 이동 · 이름 변경 | `feature_map.json`의 경로를 고친다(ID는 그대로, 규칙 AGENTS.md §6-3). 안 고치면 `check`가 「없는 경로」 실패 또는 「미매핑」 주의로 알린다 |
| 기능 · 테스트 삭제 | 매핑과 표에서 지우고 ID를 `retired`에 적는다. 이후 재사용하면 `check`가 실패한다 |
| 모든 수정 작업 | 작업 전후 `impact`로 영향 기능 → 테스트를 고른다(ROADMAP 8단계 워크플로우 9번) |
| 누락 보고 | `check`의 `[주의]` · `[실패]`는 그대로 보고한다. 조용히 넘기지 않는다 |

`check`가 보는 것: ID 형식 · 중복 · 삭제 ID 재사용 · 체크리스트 ↔ 매핑 · 테스트 없는 기능 · 직접 코드 없는 기능 · 매핑 ↔ 기대값 ↔ 테스트 코드(@tag · 주석)의 일치 · 없는 경로 · 미매핑 파일 · 이 문서 표 일치.
INT 유형 테스트(두 화면 결과 비교)는 기대값 행이 없어 기대값 파일 검사에서 빠지고, 매핑 · 코드(@tag · 주석)로만 맞춘다.

## 5. 알려진 한계 (「추측」 포함)
- 코드 → 기능 연결은 사람이 정한 것이라, 간접 의존을 빠뜨릴 수 있다. 빠지면 선별 실행이 놓친다 → 그래서 커밋 전 전체 회귀를 유지한다. 놓친 사례가 나오면 매핑에 더한다.
- `base/models.py`는 홈 · About · 갤러리 · 푸터 · 문의 · 저자(People)를 한 파일이 맡아 여러 기능에 걸린다 → 이 파일이 바뀌면 선택되는 기능이 많다(정상).
- 지도의 파일은 `bakerydemo/` 앱 기준이고 목표 판에서 파일이 바뀌면(예: `wagtail.core` → `wagtail` 이동으로 import만 바뀜) 경로가 그대로여서 매핑은 유지된다.
- ☰ 열림(F-MENU-003) · css 모양은 서버 테스트로 확인할 수 없다 — 브라우저 확인(Playwright MCP)이 따로 필요하다.

## 6. 기능 · 코드 · 테스트 표
표기: 코드 경로는 `bakerydemo/` 앱 폴더 기준, `@이름`은 §3의 그룹. 이 표는 `harness.py table`로 뽑은 것이다.

| 기능 ID | 기능 | 직접 코드 | 간접 코드 | 테스트 |
|---|---|---|---|---|
| F-MENU-001 | 상단 메뉴로 모든 주요 화면에 간다 | `base/templatetags/navigation_tags.py`<br>`templates/includes/header.html`<br>`templates/tags/top_menu.html`<br>`templates/tags/top_menu_children.html` | `@layout`<br>`base/models.py` | T-MENU-001-FUNC-001 |
| F-MENU-002 | 로고로 홈에 간다 | `templates/includes/header.html` | `@layout`<br>`urls.py` | T-MENU-002-FUNC-001 |
| F-MENU-003 | 좁은 화면에서 ☰ 버튼으로 메뉴가 열린다(서버 쪽 HTML까지만) | `templates/includes/header.html`<br>`static/js/*` | `@layout` | T-MENU-003-FUNC-001 |
| F-MENU-004 | 현재 위치의 메뉴가 강조된다 | `base/templatetags/navigation_tags.py`<br>`templates/tags/top_menu.html` | `@layout`<br>`templates/includes/header.html` | T-MENU-004-FUNC-001 |
| F-MENU-005 | 깊은 화면에서 경로(breadcrumb)를 본다 | `base/templatetags/navigation_tags.py`<br>`templates/tags/breadcrumbs.html` | `@layout` | T-MENU-005-FUNC-001 |
| F-PAGE-001 | 홈 첫 화면 | `base/models.py`<br>`templates/base/home_page.html` | `@layout` | T-PAGE-001-FUNC-001 |
| F-PAGE-002 | 홈 추천 구역 3개(빵 · 매장 · 글) | `base/models.py`<br>`templates/base/home_page.html` | `@layout`<br>`breads/models.py`<br>`locations/models.py`<br>`blog/models.py` | T-PAGE-002-FUNC-001 |
| F-PAGE-003 | About 일반 페이지 | `base/models.py`<br>`templates/base/standard_page.html`<br>`templates/base/include/header.html` | `@layout`<br>`@blocks` | T-PAGE-003-FUNC-001 |
| F-PAGE-004 | 갤러리는 컬렉션의 이미지를 보여 준다 | `base/models.py`<br>`templates/base/gallery_page.html`<br>`base/templatetags/gallery_tags.py`<br>`templates/tags/gallery.html` | `@layout`<br>`@hero` | T-PAGE-004-FUNC-001 |
| F-PAGE-005 | 모든 화면 하단의 푸터 문구 · 저작권 | `base/templatetags/navigation_tags.py`<br>`templates/includes/footer.html`<br>`templates/base/include/footer_text.html`<br>`base/models.py` | `@layout` | T-PAGE-005-FUNC-001 |
| F-PAGE-006 | 없는 주소는 404 화면이 나온다 | `templates/404.html` | `@layout`<br>`urls.py` | T-PAGE-006-FUNC-001 |
| F-PAGE-007 | 사이트맵에 라이브 페이지가 모두 나온다 | `urls.py` | `api.py` | T-PAGE-007-FUNC-001<br>T-PAGE-007-INT-001 |
| F-BLOG-001 | 글 목록은 최신 날짜순이다 | `blog/models.py`<br>`templates/blog/blog_index_page.html`<br>`templates/base/include/header-index.html` | `@layout` | T-BLOG-001-FUNC-001 |
| F-BLOG-002 | 글 카드는 제목 · 소개 · 날짜 · 저자를 보인다 | `blog/models.py`<br>`templates/blog/blog_index_page.html` | `@layout`<br>`base/models.py` | T-BLOG-002-FUNC-001 |
| F-BLOG-003 | 태그 모음은 글에 쓰인 태그를 모두 보인다 | `blog/models.py`<br>`templates/blog/blog_index_page.html` | `@layout` | T-BLOG-003-FUNC-001 |
| F-BLOG-004 | 태그를 누르면 그 태그의 글만 남는다 | `blog/models.py`<br>`templates/blog/blog_index_page.html` | `@layout`<br>`urls.py` | T-BLOG-004-FUNC-001 |
| F-BLOG-005 | 없는 태그 · 태그 루트는 글 목록으로 돌려보낸다 | `blog/models.py` | `@layout`<br>`templates/blog/blog_index_page.html` | T-BLOG-005-FUNC-001 |
| F-BLOG-006 | 글 상세 | `blog/models.py`<br>`templates/blog/blog_page.html` | `@layout`<br>`@hero`<br>`@blocks`<br>`base/models.py` | T-BLOG-006-FUNC-001 |
| F-BLOG-007 | 글이 없으면 안내 문구가 나온다 | `templates/blog/blog_index_page.html`<br>`blog/models.py` | `@layout` | T-BLOG-007-FUNC-001 |
| F-BREAD-001 | 빵 목록은 최근 공개순이다 | `breads/models.py`<br>`templates/breads/breads_index_page.html` | `@layout` | T-BREAD-001-FUNC-001 |
| F-BREAD-002 | 빵마다 원산지(Origin) · 종류(Type)가 보인다 | `breads/models.py`<br>`templates/breads/breads_index_page.html` | `@layout` | T-BREAD-002-FUNC-001 |
| F-BREAD-003 | 원산지 · 종류가 없으면 그 줄을 숨긴다 | `templates/breads/breads_index_page.html`<br>`templates/breads/bread_page.html` | `@layout`<br>`breads/models.py` | T-BREAD-003-FUNC-001 |
| F-BREAD-004 | 빵 목록의 쪽 나누기(12개씩) | `breads/models.py`<br>`templates/includes/pagination.html`<br>`templates/breads/breads_index_page.html` | `@layout` | T-BREAD-004-FUNC-001 |
| F-BREAD-005 | 빵 상세는 원산지 · 종류를 보이고 재료가 없으면 칸이 없다 | `breads/models.py`<br>`templates/breads/bread_page.html` | `@layout` | T-BREAD-005-FUNC-001 |
| F-BREAD-006 | 빵 상세는 경로와 대표 이미지를 보인다 | `templates/breads/bread_page.html`<br>`templates/tags/breadcrumbs.html` | `@layout`<br>`breads/models.py`<br>`base/templatetags/navigation_tags.py` | T-BREAD-006-FUNC-001 |
| F-LOCATION-001 | 매장 목록(이름순)에 주소와 지도 링크가 있다 | `locations/models.py`<br>`templates/locations/locations_index_page.html` | `@layout` | T-LOCATION-001-FUNC-001 |
| F-LOCATION-002 | 매장 상세의 영업시간 표 | `locations/models.py`<br>`locations/choices.py`<br>`templates/locations/location_page.html` | `@layout` | T-LOCATION-002-FUNC-001 |
| F-LOCATION-003 | 영업 상태 문구(열림 · 닫힘)와 시작 · 끝 시각 경계 | `locations/models.py`<br>`templates/locations/location_page.html` | `@layout`<br>`locations/choices.py` | T-LOCATION-003-FUNC-001 |
| F-LOCATION-004 | 요일에 따른 영업 상태(월 · 수 · 금 · 토 열림, 일 휴무) | `locations/models.py`<br>`locations/choices.py` | `@layout`<br>`templates/locations/location_page.html` | T-LOCATION-004-FUNC-001 |
| F-LOCATION-005 | 화 · 목요일 영업 상태(원본 버그 보존) | `locations/models.py`<br>`locations/choices.py` | `@layout`<br>`templates/locations/location_page.html` | T-LOCATION-005-FUNC-001 |
| F-LOCATION-006 | 매장 상세의 주소와 지도 영역 | `locations/models.py`<br>`templates/locations/location_page.html` | `@layout` | T-LOCATION-006-FUNC-001 |
| F-SEARCH-001 | 헤더 검색창으로 검색한다 | `templates/includes/header.html`<br>`templates/search/search_box.html`<br>`search/views.py`<br>`urls.py` | `@layout` | T-SEARCH-001-FUNC-001 |
| F-SEARCH-002 | 검색하면 맞는 글 · 빵 · 매장이 나온다 | `search/views.py`<br>`templates/search/search_results.html` | `@layout`<br>`blog/models.py`<br>`breads/models.py`<br>`locations/models.py`<br>`api.py` | T-SEARCH-002-FUNC-001<br>T-SEARCH-002-INT-001 |
| F-SEARCH-003 | 결과 앞의 대상 구분 라벨(Blog post: · Location: · Bread) | `templates/search/search_results.html`<br>`search/views.py` | `@layout` | T-SEARCH-003-FUNC-001 |
| F-SEARCH-004 | 결과 없음 · 빈 검색 안내 | `templates/search/search_results.html`<br>`search/views.py` | `@layout` | T-SEARCH-004-FUNC-001 |
| F-SEARCH-005 | 결과를 10건씩 나누고 검색어를 기록한다 | `search/views.py`<br>`templates/search/search_results.html` | `@layout`<br>`blog/models.py` | T-SEARCH-005-FUNC-001 |
| F-CONTACT-001 | 문의 폼의 입력칸 · 라벨 · 드롭다운 | `base/models.py`<br>`templates/base/form_page.html` | `@layout`<br>`@hero` | T-CONTACT-001-FUNC-001 |
| F-CONTACT-002 | 문의를 보내면 감사 화면이 뜬다 | `base/models.py`<br>`templates/base/form_page_landing.html` | `@layout`<br>`@hero`<br>`templates/base/form_page.html` | T-CONTACT-002-FUNC-001 |
| F-CONTACT-003 | 입력 오류는 폼에 다시 알린다(Subject 오류만 문구 — 원본 동작) | `base/models.py`<br>`templates/base/form_page.html` | `@layout`<br>`@hero` | T-CONTACT-003-FUNC-001 |
| F-CONTACT-004 | 문의를 저장하고 알림 메일을 보낸다 | `base/models.py` | `@layout`<br>`templates/base/form_page_landing.html` | T-CONTACT-004-FUNC-001 |
| F-API-001 | 페이지 목록 응답의 항목 이름과 값 | `api.py`<br>`urls.py` | — | T-API-001-FUNC-001 |
| F-API-002 | 쪽 나누기(limit 최대 20, offset) | `api.py`<br>`urls.py` | — | T-API-002-FUNC-001 |
| F-API-003 | 유형 · 부모 · 슬러그 · 검색 필터 | `api.py` | `urls.py`<br>`blog/models.py`<br>`breads/models.py`<br>`locations/models.py` | T-API-003-FUNC-001 |
| F-API-004 | 페이지 상세 · 오류 응답 | `api.py` | `urls.py` | T-API-004-FUNC-001 |
| F-API-005 | 이미지 목록 | `api.py` | `urls.py` | T-API-005-FUNC-001 |
| F-API-006 | 문서 목록(0건) | `api.py` | `urls.py` | T-API-006-FUNC-001 |
| F-DATA-001 | 페이지 · 이미지 · 문서 수가 그대로다 | `base/models.py`<br>`blog/models.py`<br>`breads/models.py`<br>`locations/models.py` | — | T-DATA-001-MIG-001 |
| F-DATA-002 | 부속 데이터(영업시간 · 태그 · 저자 · 원산지 · 문의 · 검색어 …)가 그대로다 | `base/models.py`<br>`blog/models.py`<br>`breads/models.py`<br>`locations/models.py` | — | T-DATA-002-MIG-001 |
