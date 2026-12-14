from django.test import tag

from tests.support import pages as P
from tests.support.params import rows
from tests.support.seed import SeededTestCase


class ApiTests(SeededTestCase):
    needs_index = True

    # 기능: 페이지 목록 응답의 항목 이름과 값 · F-API-001 · T-API-001-FUNC-001
    @tag("F-API-001")
    def test_pages_list_shape_and_values(self):
        for row in rows("api", "T-API-001-FUNC-001"):
            with self.subTest(row["case"]):
                then = row["then"]
                # Given
                ctx = self.arrange(row["given"])
                # When
                response = self.act(row["when"], ctx)
                body = P.json_body(response)
                # Then
                self.assertEqual(response.status_code, then["status"])
                if "meta" in then:
                    self.assertEqual(body["meta"], then["meta"])
                    self.assertEqual(len(body["items"]), then["item_count"])
                    self.assertEqual(sorted(body), then["top_keys"])
                    self.assertEqual(sorted(body["items"][0]), then["item_keys"])
                    self.assertEqual(sorted(body["items"][0]["meta"]), then["meta_keys"])
                    self.assertEqual(body["items"][0], then["item0"])
                else:
                    entries = [[i["id"], i["meta"]["type"], i["meta"]["slug"], i["title"]] for i in body["items"]]
                    self.assertEqual(entries, then["entries"])

    # 기능: 쪽 나누기(limit 최대 20, offset) · F-API-002 · T-API-002-FUNC-001
    @tag("F-API-002")
    def test_paging(self):
        for row in rows("api", "T-API-002-FUNC-001"):
            with self.subTest(row["case"]):
                then = row["then"]
                # Given
                ctx = self.arrange(row["given"])
                # When
                response = self.act(row["when"], ctx)
                body = P.json_body(response)
                # Then
                self.assertEqual(response.status_code, then["status"])
                if "body" in then:
                    self.assertEqual(body, then["body"])
                if "meta" in then:
                    self.assertEqual(body["meta"], then["meta"])
                if "titles" in then:
                    self.assertEqual([i["title"] for i in body["items"]], then["titles"])
                if "item_count" in then:
                    self.assertEqual(len(body["items"]), then["item_count"])

    # 기능: 유형 · 부모 · 슬러그 · 검색 필터 · F-API-003 · T-API-003-FUNC-001
    @tag("F-API-003")
    def test_filters(self):
        for row in rows("api", "T-API-003-FUNC-001"):
            with self.subTest(row["case"]):
                then = row["then"]
                # Given
                ctx = self.arrange(row["given"])
                # When
                response = self.act(row["when"], ctx)
                body = P.json_body(response)
                # Then
                self.assertEqual(response.status_code, then["status"])
                if "body" in then:
                    self.assertEqual(body, then["body"])
                if "meta" in then:
                    self.assertEqual(body["meta"], then["meta"])
                if "titles" in then:
                    self.assertEqual([i["title"] for i in body["items"]], then["titles"])

    # 기능: 페이지 상세 · 오류 응답 · F-API-004 · T-API-004-FUNC-001
    @tag("F-API-004")
    def test_detail_and_errors(self):
        for row in rows("api", "T-API-004-FUNC-001"):
            with self.subTest(row["case"]):
                then = row["then"]
                # Given
                ctx = self.arrange(row["given"])
                # When
                response = self.act(row["when"], ctx)
                # Then
                self.assertEqual(response.status_code, then["status"])
                self.assertEqual(P.json_body(response), then["body"])

    # 기능: 이미지 목록 · F-API-005 · T-API-005-FUNC-001
    @tag("F-API-005")
    def test_images(self):
        for row in rows("api", "T-API-005-FUNC-001"):
            with self.subTest(row["case"]):
                then = row["then"]
                # Given
                ctx = self.arrange(row["given"])
                # When
                response = self.act(row["when"], ctx)
                body = P.json_body(response)
                # Then
                self.assertEqual(response.status_code, then["status"])
                if "body" in then:
                    self.assertEqual(body, then["body"])
                if "meta" in then:
                    self.assertEqual(body["meta"], then["meta"])
                    self.assertEqual(len(body["items"]), then["item_count"])
                    self.assertEqual(body["items"][0], then["item0"])
                if "ids" in then:
                    self.assertEqual([i["id"] for i in body["items"]], then["ids"])

    # 기능: 문서 목록(0건) · F-API-006 · T-API-006-FUNC-001
    @tag("F-API-006")
    def test_documents(self):
        for row in rows("api", "T-API-006-FUNC-001"):
            with self.subTest(row["case"]):
                # Given
                ctx = self.arrange(row["given"])
                # When
                response = self.act(row["when"], ctx)
                # Then
                self.assertEqual(response.status_code, row["then"]["status"])
                self.assertEqual(P.json_body(response), row["then"]["body"])
