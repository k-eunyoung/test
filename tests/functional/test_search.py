from django.test import tag

from tests.support import pages as P
from tests.support.compat import Query
from tests.support.params import rows
from tests.support.seed import SeededTestCase


class SearchTests(SeededTestCase):
    needs_index = True

    # 기능: 헤더 검색창으로 검색한다 · F-SEARCH-001 · T-SEARCH-001-FUNC-001
    @tag("F-SEARCH-001")
    def test_header_search_form(self):
        for row in rows("search", "T-SEARCH-001-FUNC-001"):
            with self.subTest(row["case"]):
                then = row["then"]
                # Given
                ctx = self.arrange(row["given"])
                # When
                response = self.act(row["when"], ctx)
                # Then
                if "search_form" in then:
                    self.assertEqual(list(P.search_form(response)), then["search_form"])
                else:
                    self.assertEqual(response.status_code, then["status"])
                    self.assertEqual(response["Location"], then["location"])

    # 기능: 검색하면 맞는 글 · 빵 · 매장이 나온다 · F-SEARCH-002 · T-SEARCH-002-FUNC-001
    @tag("F-SEARCH-002")
    def test_results(self):
        for row in rows("search", "T-SEARCH-002-FUNC-001"):
            with self.subTest(row["case"]):
                # Given
                ctx = self.arrange(row["given"])
                # When
                response = self.act(row["when"], ctx)
                # Then
                self.assertEqual([list(r) for r in P.search_results(response)], row["then"]["results"])

    # 기능: 결과 앞의 대상 구분 라벨(Blog post: · Location: · Bread) · F-SEARCH-003 · T-SEARCH-003-FUNC-001
    @tag("F-SEARCH-003")
    def test_result_labels(self):
        for row in rows("search", "T-SEARCH-003-FUNC-001"):
            with self.subTest(row["case"]):
                # Given
                ctx = self.arrange(row["given"])
                # When
                response = self.act(row["when"], ctx)
                # Then
                self.assertEqual(P.search_results(response)[0][0], row["then"]["first_label"])

    # 기능: 결과 없음 · 빈 검색 안내 · F-SEARCH-004 · T-SEARCH-004-FUNC-001
    @tag("F-SEARCH-004")
    def test_no_results_and_empty(self):
        for row in rows("search", "T-SEARCH-004-FUNC-001"):
            with self.subTest(row["case"]):
                # Given
                ctx = self.arrange(row["given"])
                # When
                response = self.act(row["when"], ctx)
                # Then
                self.assertEqual(P.search_results(response), row["then"]["results"])
                self.assertEqual(P.search_notice(response), row["then"]["notice"])

    # 기능: 결과를 10건씩 나누고 검색어를 기록한다 · F-SEARCH-005 · T-SEARCH-005-FUNC-001
    @tag("F-SEARCH-005")
    def test_pagination_and_query_log(self):
        for row in rows("search", "T-SEARCH-005-FUNC-001"):
            with self.subTest(row["case"]):
                then = row["then"]
                given = row["given"]
                # Given
                if "query_before" in given:
                    self.assertEqual(sorted(Query.objects.values_list("query_string", flat=True)), given["query_before"])
                ctx = self.arrange(given)
                # When
                response = self.act(row["when"], ctx)
                # Then
                if "count" in then:
                    self.assertEqual(len(P.search_results(response)), then["count"])
                if "query_after" in then:
                    self.assertEqual(sorted(Query.objects.values_list("query_string", flat=True)), then["query_after"])
                for text, hits in then.get("hits", {}).items():
                    self.assertEqual(Query.objects.get(query_string=text).hits, hits)

    # 기능: 화면 검색과 API 검색이 같은 결과를 같은 순서로 낸다 · F-SEARCH-002 · T-SEARCH-002-INT-001
    @tag("F-SEARCH-002")
    def test_screen_search_matches_api_search(self):
        # Given: 예제 데이터와 검색 색인
        # When
        screen = [title for _, title, _ in P.search_results(self.get("/search/", q="bread"))]
        api = [item["title"] for item in P.json_body(self.get("/api/v2/pages/", search="bread"))["items"]]
        # Then
        self.assertEqual(screen, api)
