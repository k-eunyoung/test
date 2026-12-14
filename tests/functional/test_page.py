from django.test import tag

from tests.support import pages as P
from tests.support.params import rows
from tests.support.seed import SeededTestCase


class PageTests(SeededTestCase):
    # 기능: 홈 첫 화면 · F-PAGE-001 · T-PAGE-001-FUNC-001
    @tag("F-PAGE-001")
    def test_home_page(self):
        for row in rows("page", "T-PAGE-001-FUNC-001"):
            with self.subTest(row["case"]):
                then = row["then"]
                # Given
                ctx = self.arrange(row["given"])
                # When
                response = self.act(row["when"], ctx)
                # Then
                self.assertEqual(response.status_code, then["status"])
                if then["status"] == 200:
                    self.assertEqual(P.page_title(response), then["title"])
                    self.assertEqual(P.headings(response), then["h1"])
                    self.assertIn(then["hero_text"], P.visible_text(response))
                    self.assertEqual(P.link_href(response, then["cta"][0]), then["cta"][1])

    # 기능: 홈 추천 구역 3개(빵 · 매장 · 글) · F-PAGE-002 · T-PAGE-002-FUNC-001
    @tag("F-PAGE-002")
    def test_home_featured_sections(self):
        for row in rows("page", "T-PAGE-002-FUNC-001"):
            with self.subTest(row["case"]):
                # Given
                ctx = self.arrange(row["given"])
                # When
                response = self.act(row["when"], ctx)
                # Then
                self.assertEqual([[title, items] for title, items in P.home_sections(response)], row["then"]["sections"])

    # 기능: About 일반 페이지 · F-PAGE-003 · T-PAGE-003-FUNC-001
    @tag("F-PAGE-003")
    def test_about_page(self):
        for row in rows("page", "T-PAGE-003-FUNC-001"):
            with self.subTest(row["case"]):
                # Given
                ctx = self.arrange(row["given"])
                # When
                response = self.act(row["when"], ctx)
                # Then
                self.assertEqual(response.status_code, row["then"]["status"])
                self.assertEqual(P.headings(response), row["then"]["h1"])

    # 기능: 갤러리는 컬렉션의 이미지를 보여 준다 · F-PAGE-004 · T-PAGE-004-FUNC-001
    @tag("F-PAGE-004")
    def test_gallery_images(self):
        for row in rows("page", "T-PAGE-004-FUNC-001"):
            with self.subTest(row["case"]):
                # Given
                ctx = self.arrange(row["given"])
                # When
                response = self.act(row["when"], ctx)
                # Then
                self.assertEqual(response.status_code, row["then"]["status"])
                self.assertEqual(P.gallery(response), row["then"]["captions"])

    # 기능: 모든 화면 하단의 푸터 문구 · 저작권 · F-PAGE-005 · T-PAGE-005-FUNC-001
    @tag("F-PAGE-005")
    def test_footer_text(self):
        for row in rows("page", "T-PAGE-005-FUNC-001"):
            with self.subTest(row["case"]):
                # Given
                ctx = self.arrange(row["given"])
                # When
                response = self.act(row["when"], ctx)
                # Then
                self.assertEqual(P.footer_text(response), row["then"]["footer"])

    # 기능: 없는 주소는 404 화면이 나온다 · F-PAGE-006 · T-PAGE-006-FUNC-001
    @tag("F-PAGE-006")
    def test_not_found_page(self):
        for row in rows("page", "T-PAGE-006-FUNC-001"):
            with self.subTest(row["case"]):
                # Given
                ctx = self.arrange(row["given"])
                # When
                response = self.act(row["when"], ctx)
                # Then
                self.assertEqual(response.status_code, row["then"]["status"])
                self.assertEqual(P.headings(response), row["then"]["h1"])

    # 기능: 사이트맵에 라이브 페이지가 모두 나온다 · F-PAGE-007 · T-PAGE-007-FUNC-001
    @tag("F-PAGE-007")
    def test_sitemap(self):
        for row in rows("page", "T-PAGE-007-FUNC-001"):
            with self.subTest(row["case"]):
                # Given
                ctx = self.arrange(row["given"])
                # When
                response = self.act(row["when"], ctx)
                # Then
                self.assertEqual(response.status_code, row["then"]["status"])
                self.assertEqual(response["Content-Type"].split(";")[0], row["then"]["content_type"])
                self.assertEqual(response.content.decode("utf-8").count("<loc>"), row["then"]["loc_count"])

    # 기능: 사이트맵의 주소 수와 API 전체 건수가 같다 · F-PAGE-007 · T-PAGE-007-INT-001
    @tag("F-PAGE-007")
    def test_sitemap_matches_api_total(self):
        # Given: 예제 데이터
        # When
        sitemap = self.get("/sitemap.xml")
        api = P.json_body(self.get("/api/v2/pages/"))
        # Then
        self.assertEqual(sitemap.content.decode("utf-8").count("<loc>"), api["meta"]["total_count"])
