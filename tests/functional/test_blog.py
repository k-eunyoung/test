from django.test import tag

from tests.support import pages as P
from tests.support.params import rows
from tests.support.seed import SeededTestCase


class BlogTests(SeededTestCase):
    # 기능: 글 목록은 최신 날짜순이다 · F-BLOG-001 · T-BLOG-001-FUNC-001
    @tag("F-BLOG-001")
    def test_list_order(self):
        for row in rows("blog", "T-BLOG-001-FUNC-001"):
            with self.subTest(row["case"]):
                # Given
                ctx = self.arrange(row["given"])
                # When
                response = self.act(row["when"], ctx)
                # Then
                self.assertEqual([c["title"] for c in P.blog_cards(response)], row["then"]["titles"])

    # 기능: 글 카드는 제목 · 소개 · 날짜 · 저자를 보인다 · F-BLOG-002 · T-BLOG-002-FUNC-001
    @tag("F-BLOG-002")
    def test_card_contents(self):
        for row in rows("blog", "T-BLOG-002-FUNC-001"):
            with self.subTest(row["case"]):
                # Given
                ctx = self.arrange(row["given"])
                # When
                response = self.act(row["when"], ctx)
                # Then
                self.assertEqual(P.blog_cards(response), row["then"]["cards"])

    # 기능: 태그 모음은 글에 쓰인 태그를 모두 보인다 · F-BLOG-003 · T-BLOG-003-FUNC-001
    @tag("F-BLOG-003")
    def test_tag_list(self):
        for row in rows("blog", "T-BLOG-003-FUNC-001"):
            with self.subTest(row["case"]):
                # Given
                ctx = self.arrange(row["given"])
                # When
                response = self.act(row["when"], ctx)
                # Then
                self.assertEqual([list(t) for t in P.blog_tags(response)], row["then"]["tags"])

    # 기능: 태그를 누르면 그 태그의 글만 남는다 · F-BLOG-004 · T-BLOG-004-FUNC-001
    @tag("F-BLOG-004")
    def test_tag_filter(self):
        for row in rows("blog", "T-BLOG-004-FUNC-001"):
            with self.subTest(row["case"]):
                then = row["then"]
                # Given
                ctx = self.arrange(row["given"])
                # When
                response = self.act(row["when"], ctx)
                # Then
                self.assertEqual(response.status_code, then["status"])
                if "location" in then:
                    self.assertEqual(response["Location"], then["location"])
                else:
                    self.assertEqual([c["title"] for c in P.blog_cards(response)], then["titles"])
                    self.assertEqual(P.tag_notice(response), then["notice"])

    # 기능: 없는 태그 · 태그 루트는 글 목록으로 돌려보낸다 · F-BLOG-005 · T-BLOG-005-FUNC-001
    @tag("F-BLOG-005")
    def test_unknown_tag_redirects(self):
        for row in rows("blog", "T-BLOG-005-FUNC-001"):
            with self.subTest(row["case"]):
                then = row["then"]
                # Given
                ctx = self.arrange(row["given"])
                # When
                response = self.act(row["when"], ctx)
                landing = self.client.get(response["Location"])
                # Then
                self.assertEqual(response.status_code, then["status"])
                self.assertEqual(response["Location"], then["location"])
                notice = then["message_after_redirect"]
                if notice:
                    self.assertIn(notice, P.visible_text(landing).replace("“", '"').replace("”", '"'))
                else:
                    self.assertNotIn("There are no blog posts tagged with", P.visible_text(landing))

    # 기능: 글 상세 · F-BLOG-006 · T-BLOG-006-FUNC-001
    @tag("F-BLOG-006")
    def test_post_detail(self):
        for row in rows("blog", "T-BLOG-006-FUNC-001"):
            with self.subTest(row["case"]):
                # Given
                ctx = self.arrange(row["given"])
                # When
                response = self.act(row["when"], ctx)
                # Then
                self.assertEqual(response.status_code, row["then"]["status"])
                self.assertEqual(P.headings(response), row["then"]["h1"])

    # 기능: 글이 없으면 안내 문구가 나온다 · F-BLOG-007 · T-BLOG-007-FUNC-001
    @tag("F-BLOG-007")
    def test_empty_blog(self):
        for row in rows("blog", "T-BLOG-007-FUNC-001"):
            with self.subTest(row["case"]):
                then = row["then"]
                # Given
                ctx = self.arrange(row["given"])
                # When
                response = self.act(row["when"], ctx)
                # Then
                self.assertEqual(response.status_code, then["status"])
                self.assertEqual(P.blog_cards(response), then["cards"])
                self.assertEqual(P.blog_tags(response), then["tags"])
                self.assertIn(then["message"], P.visible_text(response))
