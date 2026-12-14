# 단계별 참고 공식 문서 · MCP 추천 리포트

작성일 2026-12-14 · 상태: **적용함 — Context7 · Playwright MCP 설치(로컬 설정), AGENTS.md §8에 매핑.** 나머지 후보는 적용하지 않았다.

## 결론 (먼저 읽을 것)
1. 이 프로젝트의 핵심 근거는 **Wagtail 공식 문서 3개**(Upgrading · 릴리스 노트 · Testing)와 **Django 6.0 릴리스 노트**다. 이 넷이면 대부분의 단계가 덮인다.
2. MCP는 **Context7**(최신 문서 조회)과 **Playwright MCP**(화면 비교) 둘만 효용이 크다. 나머지는 지금 필요 없다. 그 밖에 **MCP가 아닌 것**(Wagtail `llms.txt`, 키트의 `upgrade-wagtail` 스킬)이 비용 없이 효과가 크다.
3. **판단이 필요한 충돌 하나**: Wagtail 공식 문서는 "릴리스를 하나씩 올리라"고 권한다. 교안 · AGENTS.md의 목표는 "한 번에"다. 근거와 선택지는 맨 아래 「내가 판단할 것」.

## 확인 범위 (정직하게)
- 아래 사실은 웹 검색 결과 요약에서 가져왔다. **문서 본문을 끝까지 열어 읽지는 않았다.** 적용 전에 URL을 한 번 열어 확인한다.
- 검색에서 확인된 URL은 표시 없음, 확인 못 한 URL은 「(미확인)」을 붙였다.
- 이 프로젝트의 목표(Wagtail 8.1 · Django 6 · Python 3.12)가 공식 지원 표 안에 있다: Wagtail 8.1은 Django 5.2 · 6.0 · 6.1, Python 3.11~3.15를 지원한다. Django 6.0은 Python 3.12 이상이 필요하다. (출처: 아래 [W1] [W2] [D1])

---

## 단계별 추천

### 1. 체크리스트 설계 시 — 참고: W2 · W3 · W5
- **W2 Wagtail 8.1 릴리스 노트의 「Upgrade considerations」**: 올린 뒤 유저 화면이 달라질 수 있는 항목(예: ajax 템플릿 `X-Requested-With`, 사이트맵이 모든 로케일 포함, **v2 API 폐지 예고**)이 적혀 있다. 이 항목이 곧 체크리스트에 넣을 위험 기능이다.
- **W3 Wagtail 3.0 릴리스 노트**: 2.16에서 올라가는 첫 관문이다. `wagtail.core` → `wagtail` 이름 변경, `StreamField use_json_field`, `BASE_URL` 이름 변경이 모두 여기서 바뀐다. 이 코드가 어느 기능을 지나는지 체크리스트에서 찾는다.
- **W5 Wagtail API 문서(미확인)**: `/api/v2/pages/`가 유지할 기능이라 응답 항목의 이름과 값을 어떻게 정의하는지 기준이 된다.

### 2. 테스트 구축 기준 설계 시 — 참고: W4 · D2 · (MCP) Context7
- **W4 Wagtail Testing 문서**: `WagtailPageTestCase`와 라우팅 검증 `assertPageIsRoutable` 등 Wagtail 페이지용 테스트 기준이 있다. 클래스 이름이 버전마다 바뀐다(2.12 `wagtail.tests.utils`, 4.0 `WagtailPageTests`, 7.0 `WagtailPageTestCase`). 원본과 목표 판 양쪽에서 돌려야 하므로 이 차이를 공통 도우미로 감싸는 기준이 필요하다.
- **D2 Django Testing 문서(미확인)**: Fixture · `setUpTestData` · `subTest`(파라미터화) 근거다. AGENTS.md §5의 표준을 이 문서에 맞춘다.
- **Context7**: 판마다 달라지는 API 이름을 코딩 중 최신 문서로 바로 확인한다(아래 MCP 절).

### 3. 실제 테스트 구축 시 — 참고: W4 · D2 · (MCP) Playwright
- **W4 `form_data` 도우미**: 복잡한 페이지 데이터(StreamField 등)를 만드는 `wagtail.test.utils.form_data`가 있어 Factory 설계에 재사용한다.
- **원본 판에서는 다른 경로**: 2.16에는 `wagtail.tests.utils`다. 테스트는 원본(`.venv`)에서 먼저 통과해야 하므로 판별 import를 한 곳에 모은다.
- **Playwright MCP**: ☰ 모바일 메뉴처럼 JS가 필요한 기능은 Django 테스트 클라이언트로 못 확인한다. 브라우저로 좁은 창을 열어 동작과 스크린샷을 남길 수 있다.

### 4. 기능-코드-테스트 매핑 시 — 참고: W3 · D1 · P1
- **W3 / D1 삭제 목록**: Wagtail 3.0의 모듈 경로 변경과 Django 6.0에서 삭제된 기능(`Model.save()` 위치 인자, `format_html()` 인자 없는 호출 등)이 코드 칸 매핑의 「위험 코드」 후보다. 이 저장소에서 그 API를 쓰는 파일을 grep해 매핑에 표시한다.
- **P1 Pillow 릴리스 노트**: 이미지 기능(`DATA`, 갤러리)이 Pillow에 기대므로, 이미지 코드와 Pillow 판 사이 연결을 매핑에 적는다.

### 5. 하네스 구축 완료 후 안전한 이관(단계별 수정) 시 — 참고: W1 · W2 · W3 · D1 · D3 · K1
- **W1 Upgrading Wagtail**: 판별 호환 표(Wagtail × Django × Python)와 올리는 절차가 있다. 단계 분할이 필요할 때 순서를 정하는 근거다.
- **W3 → W2 릴리스 노트 순서**: 2.16 → 3.0 → … → 8.0 → 8.1의 각 「Upgrade considerations」가 고칠 목록이다. 올리지 않고 읽기만 해도 gap 분석이 된다.
- **D1 · D3 Django 6.0 릴리스 노트와 삭제 일정(Deprecation Timeline)**: Django 4.0 → 6.0 사이 삭제된 API 목록이다. `-Wa`로 나오는 경고와 맞춰 본다.
- **K1 키트의 `upgrade-wagtail` 스킬**(`..\optional-skills\`): Wagtail 공식 업그레이드 스킬이다. MCP 설치 없이 쓸 수 있고, 판 올리기 절차를 가장 직접 안내한다.

### 6. 코드 리뷰 설계 시 — 참고: W2 · D1 · (MCP) GitHub
- **W2 · D1의 「Upgrade considerations」**: 리뷰의 체크 기준으로 쓴다. 수정이 이 목록의 항목을 빠뜨리지 않았는지 본다.
- **지원 중단 경고**: `-Wa`로 켠 경고 출력이 리뷰의 증거다. 근거는 AGENTS.md §2 보고 형식으로 옮긴다.
- **GitHub MCP**: 지금은 필요 없다(리뷰를 로컬 git diff로 한다, 원격에는 안쪽 폴더만 올린다). PR 리뷰를 쓰기로 하면 그때 본다.

---

## 근거 URL
| ID | 문서 | 용도 |
|---|---|---|
| W1 | [Upgrading Wagtail](https://docs.wagtail.org/en/stable/releases/upgrading.html) | 지원 표 · 업그레이드 절차 |
| W2 | [Wagtail 8.1 release notes](https://docs.wagtail.org/en/stable/releases/8.1.html) | 목표 판의 고칠 목록 |
| W3 | [Wagtail 3.0 release notes](https://docs.wagtail.org/en/stable/releases/3.0.html) | 2.16 → 3.0 첫 관문 |
| W4 | [Testing your Wagtail site](https://docs.wagtail.org/en/stable/advanced_topics/testing.html) | 페이지 테스트 기준 |
| W5 | Wagtail API v2 문서 `https://docs.wagtail.org/en/stable/advanced_topics/api/v2/configuration.html` (미확인) | API 기능 정의 |
| W6 | [Wagtail docs `llms.txt`](https://docs.wagtail.org/en/v7.4/llms.txt) (v7.4 확인, stable 경로는 미확인) · [소개 글](https://wagtail.org/blog/llmstxt-preparing-wagtail-docs-for-ai-tools/) | 에이전트용 문서 색인 |
| D1 | [Django 6.0 release notes](https://docs.djangoproject.com/en/6.0/releases/6.0/) | 삭제 · 변경 목록 |
| D2 | Django Testing `https://docs.djangoproject.com/en/6.0/topics/testing/` (미확인) | 테스트 표준 |
| D3 | [Django Deprecation Timeline](https://docs.djangoproject.com/en/6.0/internals/deprecation/) | 4.0 → 6.0 삭제 일정 |
| P1 | [Pillow release notes](https://pillow.readthedocs.io/en/stable/releasenotes/) | 이미지 라이브러리 판 |
| K1 | `..\optional-skills\` (키트에 있음, 안내 `install.md`) | 공개 `upgrade-wagtail` 스킬 |

## MCP 후보 (설치하지 않았다)
| 후보 | 효용 | 단계 | 판단 근거 | 설치 시 비용 |
|---|---|---|---|---|
| **Context7** | 높음 | 2 · 3 · 5 | 판마다 달라지는 Wagtail · Django API 이름을 최신 문서로 바로 확인한다. Wagtail은 판 사이 이름이 바뀌는 것이 이번 작업의 핵심 위험이다 | 도구 정의가 컨텍스트에 늘어난다. 키 없이 쓸 수 있는지 미확인 |
| **Playwright MCP** | 높음 | 3 · 5 | ☰ 메뉴처럼 JS 동작과 화면 동일성은 테스트 클라이언트로 못 본다. 원본과 올린 뒤를 스크린샷으로 견줄 수 있다 | Node.js 20+ 필요(이 PC에서 확인하지 않음). 브라우저 내려받기 |
| Wagtail `llms.txt` + 문서 MCP(`mcpdoc`) | 중간 | 1 · 5 | 공식 문서가 에이전트용 색인을 낸다. MCP 없이 URL만 AGENTS.md에 적어도 읽게 할 수 있어 **설치가 필수는 아니다** | `mcpdoc`은 서드파티 |
| GitHub MCP | 낮음 | 6 | 리뷰를 로컬 diff로 하므로 지금은 불필요 | 토큰 필요 |
| `wagtail-mcp`(서드파티, PyPI) | 낮음 | 없음 | 문서가 아니라 Wagtail API 호출용이다. 이 작업과 무관 | |

- Django 전용 문서 MCP는 검색에서 확인되지 않았다(「확인 못 함」). Django 문서는 Context7이나 URL로 본다.

## 내가 판단할 것
1. **「한 번에」 vs 공식 권고 「한 릴리스씩」**: Wagtail은 현재 판 다음 기능 릴리스의 노트부터 읽고 하나씩 올리라고 한다(2.16 → 3.0 → … → 8.1). 교안은 먼저 한 번에 올려 보고, 실패가 많으면 기준점으로 돌아가 나누라고 한다. 이 리포트는 **한 번에 시도하되 gap 분석은 릴리스 노트를 3.0부터 순서대로 읽어 만들자**고 추천한다(근거: 테스트가 먼저 있어 나누기가 싸다).
2. **MCP**: Context7 · Playwright 둘을 설치할지. 설치하면 AGENTS.md §8에 단계별 참조 URL과 함께 매핑한다.
3. **Wagtail 8.1이 v2 API 폐지를 예고했다**: 유지할 기능에 API가 들어 있다. 이번 목표(8.1)에서는 동작하는지, 어느 판에서 사라지는지 W2에서 직접 확인이 필요하다(이 리포트에서는 열어 읽지 못함).

## 적용하려면
「위 N번 · N번을 적용해」라고 지시하면 ① 선택한 MCP 설치 ② URL과 핵심 내용을 AGENTS.md §8에 단계별로 매핑을 진행한다.
