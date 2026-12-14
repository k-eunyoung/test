# 기능 중심 체크리스트 — bakerydemo (2022 원본)

작성일 2026-12-14 · 단계: 3단계(체크리스트 설계) · **문서만 작성했다. 테스트 데이터 · 테스트 코드 · 소스 변경은 하지 않았다.**
규칙 근거: `AGENTS.md` §5 테스트 표준 · §6 컨벤션(ID 형식 `F-{DOMAIN}-{NNN}`)

## 결론
- 유저 화면 · 외부 API 기능 **48개**를 식별했다(MENU 5 · PAGE 7 · BLOG 7 · BREAD 6 · LOCATION 6 · SEARCH 5 · CONTACT 4 · API 6 · DATA 2 — 표 아래 「기능 목록」). 이 중 **버그 의심 4건**(§7), **브라우저로만 확인 가능한 것 2건**(§8)이다.
- 기대 결과는 모두 **원본(`legacy-start` + `.venv`)이 실제로 낸 출력**이다. 작업 DB를 복사한 사본에서 Django 테스트 클라이언트로 직접 요청해 관측했다(원본 DB는 바꾸지 않았다. 읽기 전용으로 건수만 별도 확인).
- 이 문서는 4단계(테스트 기준)와 6단계(매핑)의 입력이다. 기능 ID는 이후 바꾸지 않는다.

## 0. 요청(`notes/request.md`) ↔ 기능 ID 대응
요청의 「유지할 기능」 8줄이 이 체크리스트의 출발점이다. 줄마다 아래 기능 ID가 이어진다(핵심 = 요청 문장이 직접 말하는 기능, 보조 = 같은 영역의 확장). 어느 줄도 비지 않았다.
| 요청 줄 | 핵심 기능 | 보조 기능 |
|---|---|---|
| 1 메뉴: 홈과 위 메뉴로 모든 화면에 간다 · ☰로 메뉴가 열린다 | F-MENU-001 · F-MENU-002 · **F-MENU-003(☰, 브라우저 확인 필요 §8-U1)** | F-MENU-004 · 005 · F-PAGE-001 |
| 2 블로그: 글 목록 순서 그대로 · 태그를 누르면 그 태그의 글만 | F-BLOG-001 · F-BLOG-004 | F-BLOG-002 · 003 · 005 · 006 · 007 |
| 3 빵: 원산지와 종류가 보인다 | F-BREAD-002 | F-BREAD-001 · 003 · 004 · 005 · 006 |
| 4 매장: 영업시간과 영업 상태 문구 | F-LOCATION-002 · F-LOCATION-003 | F-LOCATION-001 · 004 · 005 · 006 |
| 5 검색: 맞는 글 · 빵 · 매장이 나온다 | F-SEARCH-002 | F-SEARCH-001 · 003 · 004 · 005 |
| 6 문의: 보내면 감사 화면이 뜬다 | F-CONTACT-002 | F-CONTACT-001 · 003 · 004 |
| 7 외부 연동 API: `/api/v2/pages/` 응답의 항목 이름과 값 | F-API-001 | F-API-002 ~ 006 |
| 8 데이터: DB의 페이지와 이미지 | F-DATA-001 | F-DATA-002 |
- 요청에 없지만 이 체크리스트가 더한 기능: F-PAGE-002 ~ 007(홈 추천 · About · 갤러리 · 푸터 · 404 · 사이트맵). 요청 범위(유저가 쓰는 화면)에 속해 더했다. 빼려면 내가 정한다.

## 1. 범위와 분류
| 축 | 내용 |
|---|---|
| 사용자 역할 | ① 방문자(비로그인, 모든 화면) ② 외부 시스템(`/api/v2/` 읽기). 로그인 · 권한 분기는 유저 화면에 없다(관리 화면 `/admin/` 제외) |
| 사이트 구조 | 사이트 루트 = 홈 페이지(`/`). 그래서 URL에 `/home/`이 붙지 않는다(`/home/`은 404). 사이트 `127.0.0.1:8000`, 로케일 `en` 하나 |
| 업무 도메인 | MENU · PAGE · BLOG · BREAD · LOCATION · SEARCH · CONTACT · API · DATA (`AGENTS.md` §6 용어 사전) |
| 제외 | `/admin/` · `/django-admin/` · DEBUG 전용 경로(`/test404/` `/test500/` `/__debug__/`) · `/documents/`(문서 0건이라 화면 없음) · 외부 서비스(Google Maps 스크립트, 이메일 서버) 호출 자체 |

## 2. 데이터 현황 (실제 DB, 읽기 전용 확인)
| 데이터 | 건수 | 비고 |
|---|---|---|
| 페이지 | 31 (루트 제외 라이브 30) | Home 1 · BreadsIndex 1 · Bread 11 · LocationsIndex 1 · Location 6 · BlogIndex 1 · Blog 6 · Gallery 1 · Form 1 · Standard 1 |
| 이미지 · 문서 | 37 · 0 | 컬렉션 4(갤러리가 `Bakeries` 컬렉션 사용) |
| 블로그 태그 연결 · 저자 연결 · 사람 | 12 · 8 · 4 | 글에 쓰인 태그 8종, 전체 태그 13종 |
| 빵 부속 | 원산지 25 · 종류 18 · 재료 5 | 빵 11개 모두 재료 연결 0 |
| 영업시간 행 | 42 (6곳 × 7요일) | |
| 문의 제출 | 1 (Scot Hacker, Feedback) | 검색어 기록 3(`chocolate` `london` `circus`) |
| 푸터 문구 · 사이트 · 로케일 · 사용자 | 1 · 1 · 1 · 1 | |

## 3. 공통 데이터 구축 흐름 (모든 기능에 적용)
1. **초기 상태**: 원본 서버와 같은 예제 데이터(`load_initial_data`)를 별도 테스트 DB에 넣는다. 작업 DB(`bakerydemodb`)는 건드리지 않는다.
2. **사전 데이터**: 기능마다 필요한 것만 위 구조 위에 더한다(예: 영업시간 경계 확인은 한 매장의 시간 고정).
3. **입력 데이터**: 기능 카드의 「입력」 열. 정상 · 경계 · 직전/직후 · 비정상 · 누락 값을 한 행씩 데이터 구조(입력 → 기대 결과 → 근거)로 둔다.
4. **기대 결과**: 원본이 실제로 낸 값. 시각에 따라 바뀌는 값(영업 상태)은 시각을 고정해 만든다.
5. **의존 관계**: 홈 추천 구역 → 빵/매장/블로그 목록, 메뉴 → 메뉴 표시 페이지 6개, 검색 → 색인(`update_index`), 상세 → 부속 데이터(원산지 · 종류 · 태그 · 저자). 공통 데이터는 한 곳에서 만들어 재사용한다(4단계 Fixture/Factory).
6. **재사용 도구(예정)**: Fixture(예제 데이터 · 고정 시각) · Factory(페이지 · 영업시간 · 태그 · 문의 입력) · Parameterized(입력 → 기대 한 행). 지금은 설계만 한다.

## 4. 기능 목록 (카드)
표기: **확인** = 원본에서 직접 관측 · **버그 의심** = 원본 동작이 의도와 어긋나 보임(그대로 보존) · **미확인** = 코드만 읽음. 「근거」의 파일은 `bakerydemo/bakerydemo/` 기준.

### 4-1. MENU — 메뉴 · 내비게이션
| ID | 기능 · 목적 | 사전 조건 | 입력 · 행동 | 기대 결과 (원본 관측) | 근거 · 상태 |
|---|---|---|---|---|---|
| F-MENU-001 | 상단 메뉴로 모든 주요 화면에 간다 | 메뉴 표시 페이지 6개 | 아무 화면의 상단 메뉴 | 순서대로 `Breads`(/breads/) · `Locations`(/locations/) · `Blog`(/blog/) · `Gallery`(/gallery/) · `Contact Us`(/contact-us/) · `About`(/about/) | `navigation_tags.py:top_menu`, `header.html` · **확인** |
| F-MENU-002 | 로고로 홈에 간다 | 없음 | 로고 `The Wagtail Bakery` 클릭 | `/` (홈) | `header.html` · **확인** |
| F-MENU-003 | 좁은 화면에서 ☰ 버튼으로 메뉴가 열린다 | 화면 폭 좁음(모바일), JS 로드 | ☰(`navbar-toggle`) 클릭 | 접혀 있던 `#main-navigation`이 열려 메뉴 6항목이 보인다 | jQuery 1.12.4 + bootstrap.js 3.3.7(`data-toggle="collapse"`). HTML 존재는 확인, **동작은 브라우저에서 미확인**(§8) |
| F-MENU-004 | 현재 위치의 메뉴가 강조된다 | 메뉴 항목 페이지 아래 화면 | 예: `/breads/bagel/` | `Breads` 항목에 `active` 클래스 | `navigation_tags.py:top_menu`(url_path 접두어) · **미확인**(값 미관측) |
| F-MENU-005 | 빵 · 매장 · 글 상세에서 경로(breadcrumb)를 본다 | 깊이 3 이상 페이지 | `/breads/bagel/` | `Home > Breads > Bagel`(마지막은 링크 아님). 깊이 ≤ 2(홈)는 없음 | `navigation_tags.py:breadcrumbs` · **확인** |

### 4-2. PAGE — 홈 · 갤러리 · 일반 · 공통
| ID | 기능 · 목적 | 사전 조건 | 입력 · 행동 | 기대 결과 | 근거 · 상태 |
|---|---|---|---|---|---|
| F-PAGE-001 | 홈 첫 화면 | 홈 페이지 | `/` | 200. 제목(`<title>`) `Wagtail demo bakery Home`, 큰 제목 `Welcome to the Wagtail Bakery!`, 소개 문구 `A sample site designed to demonstrate…`, 링크 `Learn more about Wagtail` → `/about/` | `base/home_page.html` · **확인** |
| F-PAGE-002 | 홈 추천 구역 3개 | 추천 구역 3개 연결 | `/` | `Breads`: 빵 **4개**(Anadama · Anpan · Appam · Arepa) / `Locations`: 매장 **3개**(Hof · Reykjavik · Vik) / `Blog`: 글 **6개 전부**(5단계 관찰: 예제 데이터 글 6개가 모두 나옴, 첫 글 Tracking Wild Yeast) | `home_page.html`(`slice:"4"` `"3"` `"6"`) · **확인**(목록 값), 링크 대상은 기능 간 일치로 점검(§6) |
| F-PAGE-003 | About 일반 페이지 | 일반 페이지 | `/about/` | 200, 제목 `About` | **확인** |
| F-PAGE-004 | 갤러리: 컬렉션의 이미지를 보여 준다 | 컬렉션 `Bakeries` 이미지 | `/gallery/` | 이미지 **11개**, 캡션 `Breads 1` · `Breads 2` · `Breads 3` … | `gallery_tags.py` · **확인** |
| F-PAGE-005 | 모든 화면 하단의 푸터 문구 · 저작권 | 푸터 문구 1건 | 아무 화면 | `Copyright The Wagtail Bakery, 2019. All rights reserved. "If you read a lot you're well read / If you eat a lot you're well bread."` | `navigation_tags.py:get_footer_text` · **확인** |
| F-PAGE-006 | 없는 주소의 404 화면 | 없음 | `/nope/` · `/home/` | 404, 제목 `Page not found (404)` | `404.html` · **확인** |
| F-PAGE-007 | 사이트맵 | 라이브 페이지 30 | `/sitemap.xml` | 200, `application/xml`, `<loc>` **30개**(API 전체 건수와 같다) | `urls.py` · **확인**. Wagtail 8.1 노트에 「사이트맵이 모든 로케일 포함」 변경 있음 |

### 4-3. BLOG — 블로그
| ID | 기능 · 목적 | 사전 조건 | 입력 · 행동 | 기대 결과 | 근거 · 상태 |
|---|---|---|---|---|---|
| F-BLOG-001 | 글 목록: 최신순 | 글 6개 | `/blog/` | 순서: The Great Icelandic Baking Show(2019-03-21) → Desserts with Benefits(02-24) → Bread and Circuses(02-14) → The Joy of (Baking) Soda(02-08) → The Greatest Thing Since Sliced Bread(02-02) → Tracking Wild Yeast(01-12) | `blog/models.py:BlogIndexPage.get_context`(`-date_published`) · **확인** |
| F-BLOG-002 | 글 카드: 제목 · 소개 15단어 · 날짜 · 저자 | 글에 날짜 · 저자 | `/blog/` | 푸터 예: `March 21, 2019 by Lightnin' Hopkins` · `Feb. 8, 2019 by Lightnin' Hopkins, Roberta Johnson`(저자 쉼표 나열) | `blog_index_page.html` · **확인** |
| F-BLOG-003 | 태그 모음: 글에 쓰인 태그를 모두 보인다 | 글 태그 | `/blog/` | 8개, 알파벳순: baking · dessert · fermentation · fire · grain · sandwich · soda · yeast. 링크는 `/blog/tags/<이름>`(끝 `/` 없음) | `get_child_tags` · **확인** |
| F-BLOG-004 | 태그를 누르면 그 태그의 글만 남는다 | 태그 있는 글 | `/blog/tags/yeast/` 등 | `yeast` → 3편(Tracking Wild Yeast · Bread and Circuses · The Joy of (Baking) Soda), 안내문 `Viewing all blog posts by yeast`. `grain` → 2편, `dessert` → 1편. 끝 `/` 없는 링크는 301로 `/…/yeast/`에 간다 | `tag_archive` · **확인** · **버그 의심**: 태그 화면 순서가 목록(최신순)과 다르다(§7-B1) |
| F-BLOG-005 | 없는 태그 · 태그 루트는 목록으로 돌려보낸다 | 없는 태그 이름 | `/blog/tags/nope/` · `/blog/tags/` | 302 → `/blog/`. 이동한 화면에 `There are no blog posts tagged with "nope"` 안내(태그 루트는 안내 없음) | `tag_archive` · **확인** |
| F-BLOG-006 | 글 상세 | 글 | `/blog/wild-yeast/` | 200, 제목 `Tracking Wild Yeast`(본문 · 태그 · 저자 표시) | **확인**(제목) · 본문 세부는 **미확인** |
| F-BLOG-007 | 글이 없을 때 안내 | 글 0건(상태 변형) | `/blog/` | `Oh, snap. Looks like we were too busy baking to write any blog posts. Sorry.` | `blog_index_page.html` · **미확인**(현재 데이터엔 없음, 데이터 상태 변형으로 확인) |

### 4-4. BREAD — 빵
| ID | 기능 · 목적 | 사전 조건 | 입력 · 행동 | 기대 결과 | 근거 · 상태 |
|---|---|---|---|---|---|
| F-BREAD-001 | 빵 목록(최신 공개순) | 빵 11개 | `/breads/` | 11개. 순서: Bolani · Black bread · Bhakri · Bazin · Bammy · Baguette · Bagel · Arepa · Appam · Anpan · Anadama | `breads/models.py:get_breads`(`-first_published_at`) · **확인** |
| F-BREAD-002 | 빵마다 원산지(Origin) · 종류(Type)가 보인다 | 빵에 원산지 · 종류 | `/breads/` | 예: Bolani = Afghanistan / Flatbread · Black bread = Scandinavia / Rye bread · Bagel = Polish/Ashkenazi Jewish / Yeast bread · Bhakri = `India`⏎`Pakistan` / Unleavened Flatbread · Appam = `India (Kerala)`⏎`Sri Lanka` / Varies widely (전체 11행은 데이터 표로 확정) | `breads_index_page.html` · **확인**(11행) |
| F-BREAD-003 | 원산지 · 종류가 없으면 그 줄을 숨긴다 | 원산지 비움(상태 변형) | `/breads/`, 상세 | 해당 `Origin`/`Type` 줄 없음 | 템플릿 `{% if %}` · **미확인** |
| F-BREAD-004 | 목록 쪽 번호(페이지네이션) | 빵 12개/쪽 | `/breads/?page=2` · `?page=abc` · 없음 | 현재 11개라 모두 같은 화면(200, 11개). 쪽 번호가 **항상** 보인다 | `paginate` · **확인** · **버그 의심**(§7-B2) |
| F-BREAD-005 | 빵 상세: 원산지 · 종류 · 재료 | 빵 | `/breads/bhakri/` | 200, Origin = `India Pakistan` · Type = Unleavened Flatbread, 재료 칸은 숨김(빵 11개 재료 0) | `bread_page.html` · **확인** |
| F-BREAD-006 | 빵 상세가 경로 · 대표 이미지를 보인다 | 이미지 | `/breads/bagel/` | 경로 `Home > Breads > Bagel`, 이미지 폭 500 | **확인**(경로) · 이미지 세부 **미확인** |

### 4-5. LOCATION — 매장
| ID | 기능 · 목적 | 사전 조건 | 입력 · 행동 | 기대 결과 | 근거 · 상태 |
|---|---|---|---|---|---|
| F-LOCATION-001 | 매장 목록(이름순) | 매장 6곳 | `/locations/` | Akranes · Hof · Höfn · Reykjavik · Selfoss · Vik. 각 매장에 주소와 `Map` 버튼(`https://google.com/maps/?q=<위도,경도>`) | `locations/models.py:LocationsIndexPage` · **확인**(이름) |
| F-LOCATION-002 | 매장 상세: 주소 · 소개 · 영업시간 표 | 영업시간 7행 | `/locations/reykjavik/` | 요일 코드와 시간: `MON : 9 a.m. - 6 p.m.` · `TUES : 9 a.m. - 8 p.m.` · `WED : 6 a.m. - 6 p.m.` · `THUR : 9 a.m. - 10 p.m.` · `FRI : 9 a.m. - 6 p.m.` · `SAT : 9 a.m. - 1 p.m.` · `SUN : Closed` | `location_page.html` · **확인**(Reykjavik) |
| F-LOCATION-003 | 영업 상태 문구: 지금 열었는지 | 시각 고정, 영업시간 | Reykjavik, 토요일(09:00~13:00): 08:59 · 09:00 · 10:00 · 13:00 · 13:01 | 08:59 → `Sorry, this location is currently closed` / 09:00 → `This location is currently open` / 10:00 → open / **13:00 → open(끝 시각 포함)** / 13:01 → closed | `is_open`(`opening <= now <= closing`) · **확인** |
| F-LOCATION-004 | 영업 상태: 평일 · 일요일 | 시각 고정 | Reykjavik 10:00: 월 · 수 · 금 · 토 / 일 | 월 · 수 · 금 · 토 → open / **일 → closed**(휴무 `closed`=참, 시각 없음) | **확인** |
| F-LOCATION-005 | 화요일 · 목요일 영업 상태 | 시각 고정 | Reykjavik 화 10:00 · 목 10:00 | **둘 다 `closed`**(실제 영업시간 안인데도) | **버그 의심**(§7-B3). 원본 동작 그대로 보존 |
| F-LOCATION-006 | 주소 · 지도 영역 | 위도/경도 값 | `/locations/reykjavik/` | `Address`에 주소 줄바꿈 표시, 지도 영역과 Google Maps 스크립트 삽입(위도 · 경도 값 포함). 외부 호출 자체는 검증 대상 아님 | `get_context` · **확인**(스크립트 존재) · API 키가 `settings/base.py`에 하드코딩 |

### 4-6. SEARCH — 검색
| ID | 기능 · 목적 | 사전 조건 | 입력 · 행동 | 기대 결과 | 근거 · 상태 |
|---|---|---|---|---|---|
| F-SEARCH-001 | 헤더 검색창으로 검색한다 | 검색창(`q`) | 검색어 입력 후 제출(`/search?q=…`) | `/search`는 301로 `/search/`에 간 뒤 결과 화면 | `header.html`, `search/views.py` · **확인** |
| F-SEARCH-002 | 검색하면 맞는 글 · 빵 · 매장이 나온다 | 검색 색인(데이터베이스 검색) | `bread` | 6건: `Bread` Bagel · `Bread` Black bread · `Blog post:` Bread and Circuses · The Great Icelandic Baking Show · The Joy of (Baking) Soda · The Greatest Thing Since Sliced Bread | `views.py` · **확인** |
| F-SEARCH-003 | 대상 구분 라벨 | 글 · 빵 · 매장 결과 | `yeast` / `Reykjavik` / `Icelandic` | 글 → `Blog post: Tracking Wild Yeast` / 매장 → `Location: Reykjavik` / 글 → `Blog post: The Great Icelandic Baking Show`. 글이나 매장이 아니면 `Bread` | `search_results.html` · **확인** |
| F-SEARCH-004 | 결과 없음 · 빈 검색 | 없음 | `zzzxx` / (빈 `q`) | `No results found` / `You didn’t search for anything!` | **확인** |
| F-SEARCH-005 | 결과 쪽 나누기 · 검색어 기록 | 결과 10건/쪽 | `bread`, `page=2` · `page=x` · `page=999` | 현재 6건이라 모두 같은 화면(200, 6건). 빈 쪽 → 마지막 쪽, 숫자 아님 → 1쪽. 검색할 때마다 검색어(소문자)가 기록되고 하루 조회수가 쌓인다(원본 기록 3건) | `views.py`(Paginator · `Query.add_hit`) · **확인**(6건 범위). 10건 경계는 **데이터 구축 필요** |

### 4-7. CONTACT — 문의
| ID | 기능 · 목적 | 사전 조건 | 입력 · 행동 | 기대 결과 | 근거 · 상태 |
|---|---|---|---|---|---|
| F-CONTACT-001 | 문의 폼 표시 | 폼 페이지 | `/contact-us/` | 입력칸: `Subject` · `Your Name` · `Your Email` · `Purpose`(드롭다운 `Comment` `Question` `Feedback`) · `Body`, 모두 필수 | `base/models.py:FormPage` · **확인** |
| F-CONTACT-002 | 문의를 보내면 감사 화면이 뜬다 | 필수 항목 모두 | Subject=hi · Name=Kim · Email=k@example.com · Purpose=Comment · Body=hello | 200(주소 그대로), `Thanks! We've received your message and will get back to you shortly.` | **확인** |
| F-CONTACT-003 | 입력 오류는 폼에 다시 알린다 | 필수 누락 · 형식 오류 | 모두 빈 값 + 이메일 `bad` | 200, 폼이 다시 나오고 `This field is required.`, 감사 문구 없음, 제출 저장 없음 | **확인** |
| F-CONTACT-004 | 문의 저장과 알림 메일 | 제출 성공 | F-CONTACT-002와 같은 입력 | 제출 기록 1건 추가(저장 값 5개 키 · 값), 메일은 `us@example.com`으로 발송(개발 설정: 콘솔 출력). 본문 `Your Name: Kim … Body: hello` | `FormPage` · **확인** |

### 4-8. API — 외부 연동 (`/api/v2/`)
| ID | 기능 · 목적 | 사전 조건 | 입력 · 행동 | 기대 결과 | 근거 · 상태 |
|---|---|---|---|---|---|
| F-API-001 | 페이지 목록의 항목 이름과 값 | 라이브 페이지 30 | `GET /api/v2/pages/` | 200 JSON. 최상위 키 `meta`(`total_count`=30) · `items`(20개). 항목 키 `id` · `meta` · `title`, `meta` 키 `type` · `detail_url` · `html_url` · `slug` · `first_published_at` · `locale`. 첫 항목 `{id:60, type:"base.HomePage", slug:"home", html_url:"http://127.0.0.1:8000/", locale:"en", title:"Welcome to the Wagtail Bakery!"}` | `api.py` · **확인** |
| F-API-002 | 쪽 나누기 | 30건 | `?offset=20` · `?limit=100` | offset 20 → 10건(Blog · 글 6편 · Gallery · Contact Us · About) / limit > 20 → **400** `{"message": "limit cannot be higher than 20"}` | **확인** |
| F-API-003 | 필터 · 검색 | 유형 · 부모 · 슬러그 | `?type=locations.LocationPage` · `?child_of=3` · `?slug=bagel` · `?search=bread` · `?type=nope.X` | 6건 · 11건 · 1건 · 6건(Bagel · Black bread · Bread and Circuses · Icelandic · Joy · Sliced) · **400** `{"message": "type doesn't exist"}` | **확인** |
| F-API-004 | 페이지 상세와 오류 | 페이지 | `/api/v2/pages/65/` · `/api/v2/pages/99999/` · `/api/v2/pages/4/` · `?fields=origin` | 65 → 200, `meta`에 `show_in_menus` · `seo_title` · `search_description` 등이 더해짐 / 없는 id → **404** `{"message": "No Page matches the given query."}` / `?fields=origin`(빵 필드) → **400** `unknown fields: origin` (원본은 유형별 필드를 API로 노출하지 않는다) | **확인** |
| F-API-005 | 이미지 목록 | 이미지 37 | `/api/v2/images/` · `?limit=2` · `/api/v2/images/1/` | `total_count`=37, 항목 키 `id` · `meta`(`tags` · `download_url` 등) · `title`, 첫 항목 id=8 / `/images/1/` → 404 `No Image matches the given query.` | **확인** |
| F-API-006 | 문서 목록 | 문서 0건 | `/api/v2/documents/` | 200, `total_count`=0 | **확인** |

### 4-9. DATA — 이관 전후 동일성 (TYPE `MIG`)
| ID | 기능 · 목적 | 사전 조건 | 입력 · 행동 | 기대 결과 | 근거 · 상태 |
|---|---|---|---|---|---|
| F-DATA-001 | 페이지 · 이미지 수가 그대로다 | 작업 DB | 올리기 전후 같은 질의 | 페이지 31(Root 포함, 유형별 §2) · 이미지 37 · 문서 0 | §2 · **확인** |
| F-DATA-002 | 부속 데이터가 그대로다 | 작업 DB | 올리기 전후 같은 질의 | 영업시간 42 · 태그 연결 12 · 저자 연결 8 · 사람 4 · 빵 원산지 25 · 종류 18 · 재료 5 · 문의 제출 1 · 검색어 기록 3 · 푸터 문구 1 | §2 · **확인** |

## 5. 검증 커버리지 설계 (정상 · 경계 · 직전/직후 · 비정상 · 누락 · 상태)
| 기능 | 정상 | 경계 · 직전/직후 | 비정상 | 누락 · 빈값 | 데이터 상태(권한 대신) | 선정 근거 |
|---|---|---|---|---|---|---|
| F-LOCATION-003 | Sat 10:00 → open | **09:00 → open · 08:59 → closed · 13:00 → open · 13:01 → closed** | 일요일 휴무(`closed`) | 영업시간 행 없음 → closed | 시간 NULL인 행 | 실제 판정이 `<=` `>=`라 양끝이 포함이다. 직전 · 직후가 원본의 논리를 드러낸다 |
| F-LOCATION-004/005 | 월 · 수 · 금 · 토 → open | 화 · 목(요일 코드 `TUES` `THUR`) | — | — | — | 요일 비교 코드(`strftime('%a')`=`TUE` `THU`)와 저장된 코드가 달라 판정이 어긋난다 |
| F-BLOG-004/005 | `yeast`(3편) · `grain`(2편) | 글 1편 태그 `dessert` | 없는 태그 `nope` → 302 | `/tags/` 루트 → 302 | 글이 없는 태그 | 필터가 하나 이상 · 0건 · 1건에서 모두 같은 규칙인지 |
| F-BREAD-004 | `page=2`(현재 같은 화면) | 12 · 13개(쪽이 2개가 되는 경계, 데이터 구축 필요) | `page=abc` → 1쪽 · `page=9` → 마지막 쪽 | 쪽 번호 없음 | 빵 0 · 1개 | 쪽 번호가 항상 보이는 동작(버그 의심)을 12/13개 경계에서도 확정 |
| F-SEARCH-002/005 | `bread` · `yeast` | 결과 10 · 11건(쪽이 갈리는 경계, 데이터 구축 필요) | `zzzxx` → 0건 · `page=x` | 빈 `q` | 비공개 페이지(검색 제외) · 색인 전 | 한 쪽 10건 규칙과 라이브 필터를 지키는지 |
| F-CONTACT-002/003 | 모든 필드 유효 | Subject 최대 길이 · 이메일 형식 경계(확인 필요) | 이메일 `bad` · Purpose에 없는 값 | 필수 항목 하나씩 비움 | — | 필수 · 형식 검증 규칙이 올린 뒤에도 같은지 |
| F-API-002/003 | `limit=20` · `offset=20` | **limit 20 허용 · 21 → 400** | `type=nope.X` · 없는 id | `fields` 생략 | 비공개 페이지(목록에서 제외) | 최대값 경계를 확정한다 |
| F-API-001/004 | 목록 · 상세 | `total_count` 30 | 없는 필드 → 400 | — | — | 응답의 항목 이름과 값이 외부 연동의 계약이다 |
| F-DATA-001/002 | 올리기 전후 수 같음 | — | — | — | — | 이관 마지막 게이트 |

**실제 입력 · 기대 예시(선정 근거 포함)** 
- 영업 상태: `(Reykjavik, 2026-12-19(토) 13:00)` → `This location is currently open`. 근거: 끝 시각 포함 규칙을 한 건으로 확정한다.
- 태그: `/blog/tags/grain/` → `The Great Icelandic Baking Show`, `The Joy of (Baking) Soda`. 근거: 두 편이 최신순이 아닌 트리 순서로 나오는지(§7-B1)를 이 입력으로 본다.
- API: `GET /api/v2/pages/?limit=21` → `400 {"message": "limit cannot be higher than 20"}`. 근거: 최대값 경계.

## 6. 연계 동작 · 데이터 정합성 (실제 코드 + 실행 결과)
| # | 연계 | 의미 | 확인 |
|---|---|---|---|
| L1 | F-PAGE-007 ↔ F-API-001 | 사이트맵 `<loc>` 수(30) = API `total_count`(30) | 확인 |
| L2 | F-SEARCH-002 ↔ F-API-003 | 화면 검색과 API `?search=` 결과가 같은 6건, 같은 순서 | 확인 |
| L3 | F-API-001 `html_url` ↔ 화면 URL | API가 알려 주는 주소가 실제 화면(예: 빵 `/breads/anadama-bread/`)으로 간다 | 미확인(값만 관측) |
| L4 | F-MENU-001 ↔ 메뉴 표시 페이지 | 메뉴는 「메뉴에 표시」 켠 페이지 6개에서 만든다 | 확인 |
| L5 | F-PAGE-002 ↔ F-BREAD · F-LOCATION · F-BLOG | 홈 추천 구역의 항목이 각 목록의 상세와 같은 주소로 간다. 예: 홈의 `Hof` → `/locations/new-york/` | 확인(주소) |
| L6 | F-CONTACT-004 ↔ F-DATA-002 | 문의를 보내면 제출 기록이 1건 늘어난다(1 → 2) | 확인 |
| L7 | F-SEARCH-005 ↔ F-DATA-002 | 검색할 때마다 검색어 기록이 쌓인다 | 확인 |
| L8 | F-BLOG-003 ↔ F-BLOG-004 | 태그 모음의 8개 링크가 모두 그 태그 화면으로 간다(끝 `/` 없는 링크는 301) | 확인 |
| L9 | 데이터 특성 | 슬러그와 제목이 다르다: `Hof`=`/locations/new-york/` · `Vik`=`/locations/london/` · `Selfoss`=`/locations/wellington/` · `Anadama`=`/breads/anadama-bread/` · `Appam`=`/breads/appam-hoppers/`. 테스트가 제목이 아니라 **주소 값을 그대로** 써야 한다 | 확인 |

## 7. 버그 의심 · 원본 특이 동작 (보존 — 올린 뒤에도 같아야 한다, 표시만 한다)
| # | 내용 | 근거 | 기능 |
|---|---|---|---|
| B1 | 태그 화면의 글 순서가 목록(최신순)과 다르다. 목록은 `-date_published`, 태그 화면은 정렬이 없어 트리 순서(예: yeast → Tracking Wild Yeast · Bread and Circuses · The Joy…) | `blog/models.py:get_posts`는 `order_by` 없음 | F-BLOG-004 |
| B2 | 쪽 번호가 빵이 1개만 있어도 항상 보인다. 조건 `breads.paginator.count > 1`은 쪽 수가 아니라 **항목 수**를 센다. 쪽 링크의 `?page={{ query_string|urlencode }}&page=N` 형태도 이상하다 | `breads_index_page.html`, `includes/pagination.html` | F-BREAD-004 |
| B3 | 화요일 · 목요일은 영업시간 안에도 항상 `closed`. 저장 값은 `TUES` `THUR`인데 비교 값은 `strftime('%a').upper()`=`TUE` `THU` | `locations/choices.py`, `locations/models.py:is_open` | F-LOCATION-005 |
| B4 | 영업 상태가 서버 로컬 시각(`datetime.now()`, 시간대 없음)을 쓴다. `TIME_ZONE='UTC'`와 별개라 서버 시간대에 따라 달라진다 | `locations/models.py:is_open` | F-LOCATION-003 |
| B5 | 문의 폼은 `subject` 오류만 템플릿에 표시한다. 이메일 · 목적 · 본문 · 이름이 잘못되면 폼만 다시 나오고 오류 문구가 없다(저장은 안 됨). F-CONTACT-003의 "필수 오류 문구" 기대는 Subject에 한해 성립 | 문의 폼 템플릿 | F-CONTACT-003 (5단계 관찰) |

참고(버그 아님, 특이): 검색 결과의 `Bread` 라벨은 글 · 매장이 아니면 모두 쓰인다 / 갤러리 템플릿에 화면에 나오지 않는 `{{ image.title }}` 잔여 코드 / Google Maps API 키가 설정 파일에 하드코딩.

## 8. 아직 확인하지 못한 것 (추측 아님 — 방법과 함께)
| # | 내용 | 확인 방법 |
|---|---|---|
| U1 | **F-MENU-003 ☰ 버튼 동작**(JS) | Playwright MCP로 좁은 창을 열어 클릭 전후 메뉴 표시를 확인한다(새 세션에서 사용 가능). 올린 뒤 jQuery · bootstrap.js가 바뀌므로 가장 위험한 기능이다 |
| U2 | F-MENU-004 활성 메뉴 강조 값 | 위 브라우저 확인 때 함께 본다 |
| U3 | F-API-001 · F-API-004의 목표 판 동작 | Wagtail 8.1 노트의 v2 API 폐지 예고가 이 챌린지의 `/api/v2/pages/`에 미치는 영향은 `AGENTS.md` §8의 열린 쟁점이다 |
| U4 | 일부 상세 본문 · 이미지(F-BLOG-006 · F-BREAD-006) | 본문(StreamField) 텍스트는 4단계에서 대표 1건씩 값을 뽑아 고정한다 |
| U5 | 쪽 경계(12 · 13개, 10 · 11건) | 테스트 단계에서 데이터를 만들어 확인한다 |

## 9. 후속 단계 입력
- **4단계(테스트 구축 기준)**: §3 데이터 흐름 → Fixture/Factory 설계. §5 → Parameterized 행 설계. 기대값은 이 문서의 「기대 결과」에서 가져온다.
- **6단계(매핑)**: 기능 ID(48개) ↔ 코드(`근거` 열) ↔ 테스트 ID. 코드 칸 초안은 위 「근거 · 상태」 열.
- 새 기능 · 도메인이 필요하면 `AGENTS.md` §6 용어 사전에 승인을 받고 더한다. 기능 ID는 한 번 부여하면 바꾸지 않는다.

## 10. 최종 검토 결과
| 점검 | 결과 |
|---|---|
| ID 형식 `F-{DOMAIN}-{NNN}`, 대문자 · 3자리 | 통과 — 아래 개수 확인 |
| ID 중복 · 누락 | 도메인별 연번(001부터 빠짐 없음) |
| 도메인이 용어 사전 안 | 통과(MENU PAGE BLOG BREAD LOCATION SEARCH CONTACT API DATA) |
| 유지할 기능 8줄(메뉴 · 블로그 · 빵 · 매장 · 검색 · 문의 · API · 데이터) 모두 포함 | 통과 |
| 기대 결과 출처 | 원본 DB 사본에서 직접 관측, 미관측은 「미확인」 표시 |
| 구현 단위가 아니라 사용자 · 시스템 동작 | 통과(내부 함수는 「근거」 열에만) |
| 코드 · 테스트 · 데이터 생성 | 하지 않았다 |

기능 수: MENU 5 · PAGE 7 · BLOG 7 · BREAD 6 · LOCATION 6 · SEARCH 5 · CONTACT 4 · API 6 · DATA 2 = **48**.
