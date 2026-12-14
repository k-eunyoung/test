from collections import Counter

from django.apps import apps
from django.test import tag

from tests.support.compat import Document, Image, Page
from tests.support.params import rows
from tests.support.seed import SeededTestCase


class DataMigrationTests(SeededTestCase):
    """이관 전후 동일성(TYPE=MIG). 올린 뒤에도 같은 값이어야 한다."""

    # 기능: 페이지 · 이미지 · 문서 수가 그대로다 · F-DATA-001 · T-DATA-001-MIG-001
    @tag("F-DATA-001")
    def test_page_image_document_counts(self):
        for row in rows("data", "T-DATA-001-MIG-001"):
            with self.subTest(row["case"]):
                then = row["then"]
                # Given
                self.arrange(row["given"])
                # When
                kind = row["when"]["count"]
                # Then
                if kind == "pages":
                    self.assertEqual(Page.objects.count(), then["total"])
                    by_type = Counter(page.specific_class.__name__ for page in Page.objects.all())
                    self.assertEqual(dict(by_type), then["by_type"])
                elif kind == "images":
                    self.assertEqual(Image.objects.count(), then["total"])
                else:
                    self.assertEqual(Document.objects.count(), then["total"])

    # 기능: 부속 데이터(영업시간 · 태그 · 저자 · 원산지 · 문의 · 검색어 …)가 그대로다 · F-DATA-002 · T-DATA-002-MIG-001
    @tag("F-DATA-002")
    def test_related_data_counts(self):
        for row in rows("data", "T-DATA-002-MIG-001"):
            with self.subTest(row["case"]):
                # Given
                self.arrange(row["given"])
                # When / Then
                for label, expected in row["then"]["counts"].items():
                    with self.subTest(label):
                        self.assertEqual(apps.get_model(label).objects.count(), expected)
