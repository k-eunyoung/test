from django.test import tag

from tests.support import pages as P
from tests.support.params import rows
from tests.support.seed import SeededTestCase


class BreadTests(SeededTestCase):
    # 기능: 빵 목록은 최근 공개순이다 · F-BREAD-001 · T-BREAD-001-FUNC-001
    @tag("F-BREAD-001")
    def test_list_order(self):
        for row in rows("bread", "T-BREAD-001-FUNC-001"):
            with self.subTest(row["case"]):
                # Given
                ctx = self.arrange(row["given"])
                # When
                response = self.act(row["when"], ctx)
                # Then
                self.assertEqual([b["title"] for b in P.breads(response)], row["then"]["titles"])

    # 기능: 빵마다 원산지(Origin) · 종류(Type)가 보인다 · F-BREAD-002 · T-BREAD-002-FUNC-001
    @tag("F-BREAD-002")
    def test_origin_and_type(self):
        for row in rows("bread", "T-BREAD-002-FUNC-001"):
            with self.subTest(row["case"]):
                # Given
                ctx = self.arrange(row["given"])
                # When
                response = self.act(row["when"], ctx)
                # Then
                self.assertEqual(P.breads(response), row["then"]["breads"])

    # 기능: 원산지 · 종류가 없으면 그 줄을 숨긴다 · F-BREAD-003 · T-BREAD-003-FUNC-001
    @tag("F-BREAD-003")
    def test_missing_origin_and_type_hidden(self):
        for row in rows("bread", "T-BREAD-003-FUNC-001"):
            with self.subTest(row["case"]):
                then = row["then"]
                # Given
                ctx = self.arrange(row["given"])
                # When
                response = self.act(row["when"], ctx)
                # Then
                if "card" in then:
                    card = next(b for b in P.breads(response) if b["title"] == then["card"]["title"])
                    self.assertEqual({k: card[k] for k in ("title", "origin", "type")}, then["card"])
                else:
                    self.assertEqual(P.bread_detail(response)["meta"], then["detail_meta"])

    # 기능: 빵 목록의 쪽 나누기(12개씩) · F-BREAD-004 · T-BREAD-004-FUNC-001
    @tag("F-BREAD-004")
    def test_pagination(self):
        for row in rows("bread", "T-BREAD-004-FUNC-001"):
            with self.subTest(row["case"]):
                then = row["then"]
                # Given
                ctx = self.arrange(row["given"])
                # When
                response = self.act(row["when"], ctx)
                # Then
                self.assertEqual(len(P.breads(response)), then["count"])
                self.assertEqual(P.has_pagination(response), then["pagination"])
                if "first_title" in then:
                    self.assertEqual(P.breads(response)[0]["title"], then["first_title"])

    # 기능: 빵 상세는 원산지 · 종류를 보이고 재료가 없으면 칸이 없다 · F-BREAD-005 · T-BREAD-005-FUNC-001
    @tag("F-BREAD-005")
    def test_detail_meta(self):
        for row in rows("bread", "T-BREAD-005-FUNC-001"):
            with self.subTest(row["case"]):
                then = row["then"]
                # Given
                ctx = self.arrange(row["given"])
                # When
                response = self.act(row["when"], ctx)
                # Then
                self.assertEqual(response.status_code, then["status"])
                detail = P.bread_detail(response)
                self.assertEqual(detail["title"], then["title"])
                self.assertEqual(detail["meta"], then["meta"])

    # 기능: 빵 상세는 경로와 대표 이미지를 보인다 · F-BREAD-006 · T-BREAD-006-FUNC-001
    @tag("F-BREAD-006")
    def test_detail_breadcrumb_and_image(self):
        for row in rows("bread", "T-BREAD-006-FUNC-001"):
            with self.subTest(row["case"]):
                then = row["then"]
                # Given
                ctx = self.arrange(row["given"])
                # When
                response = self.act(row["when"], ctx)
                # Then
                self.assertEqual(P.breadcrumb(response), then["breadcrumb"])
                self.assertEqual(P.figure_image_widths(response), then["image_widths"])
