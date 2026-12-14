# 판단 기록

한 줄에 하나씩, 날짜 · 판단 · 까닭.

| 날짜 | 판단 | 까닭 |
|---|---|---|
| 2026-12-14 | GitHub 원격(`origin`)에는 안쪽 `bakerydemo/` 폴더만 올린다. 로컬 저장소는 그대로 두고 푸시하지 않는다 | 사용자 요청. 로컬 `legacy-start` 기준점 보존 |
| 2026-12-14 | 스킬의 모델 · 강도는 `model: inherit` · `effort: medium`(고정 · 라우팅 없음) | 모듈 규칙 따름(AGENTS.md §7) |
| 2026-12-14 | Context7 · Playwright MCP를 로컬 설정으로 설치하고 AGENTS.md §8에 매핑 | 사용자 지시 |
| 2026-12-14 | 5단계는 4단계 「권장안」으로 진행: ① 시계 고정은 `unittest.mock.patch`(freezegun 설치 안 함) ② `tests/expected/` · `tests/functional/`은 기준점 뒤 수정 금지, `tests/support/`는 묻고 고치며 사유를 여기에 적는다 ③ 테스트는 저장소 맨 위 `tests/`에 둔다 | 사용자 지시 「권장안으로」. 원본 `.venv`를 고치지 않는 규칙(AGENTS.md §4)과 맞음 |
| 2026-12-14 | `tests/expected/*.json`은 쓰는 도구 없이 편집 도구로 적는다. 값은 원본에서 도우미로 관측한 출력을 옮긴다 | AGENTS.md §4 「명령으로 파일을 쓰지 않는다」 |
| 2026-12-14 | 6단계: 매핑 원본은 `harness/feature_map.json`(기계용), 사람용 표는 `notes/FEATURE_MAP.md`. 코드 → 기능 연결은 코드 읽기 · grep으로 사람이 정한 표(정적 분석 아님). 설정 · 마이그레이션 · fixture · `tests/support` · 미매핑 파일이 바뀌면 전체 테스트를 고른다 | 챌린지 6단계 요구(영향 범위 불명확 → 전체). 도구는 표준 라이브러리만 쓰고 파일을 쓰지 않는다 |
| 2026-12-14 | 7단계: 코드 리뷰 스킬 이름은 `review-step`(기본 `/code-review`와 겹침 방지). 두 축(기준 · 명세)을 병렬 읽기 전용 리뷰어로 따로 읽고 합치지 않는다. 리뷰 지적 ID는 `RV-{단계}-{회차}-{NN}`(테스트 기준의 R1~R10 점검 규칙과 구분) — 새 용어라 승인 필요 | 모듈 스킬 분석(review-diff · code-review · requesting-code-review). `AGENTS.md` §6은 DOMAIN · TYPE 용어만 정하므로 리뷰 ID 꼴은 사람이 확정해야 함 |
| 2026-12-14 | 8단계 결정(사용자 선택): 올리는 경로는 「LTS 징검다리 5단계」(S1 Wagtail 5.2+Django 4.2 / S2 Python 3.12 / S3 6.3→7.0 / S4 7.4→8.1+Django 6.0 / S5 종합). 8.1의 v2 API 폐지 예고는 「v2 유지, v3 범위 밖」 | 공식 권고(릴리스 하나씩)와 3~5단계 조건의 타협. v3는 응답 모양이 달라 「API 항목 이름과 값 그대로」와 충돌 |
| 2026-12-14 | 8단계 조사에서 발견: `includes/head.html`의 `{% fontawesome_css %}`가 방치된 `wagtailfontawesome`에 의존(모든 화면) — 처리 방침은 사용자 판단 대기(`ROADMAP.md` §8-①). 기능 테스트는 fixture로 만든 DB만 봐서 「실제 DB 이관 후 값 동일」은 아직 테스트 밖 — DB 사본 건수 스크립트 승인 대기 | 단계 진행 전 해소해야 할 공백 |
| 2026-12-14 | `tests/support/`(compat · clock · seed · factories · params · pages)를 5단계에서 새로 만들었다. 초안의 `make_blog_posts` · `make_unpublished`는 만들지 않음 | 예제 글로 충분, 비공개는 `arrange(extra_unpublished)`로 처리. 한 메서드 안 행 간 데이터 누수를 막으려 `subTest`를 savepoint 롤백으로 덮어씀 |
