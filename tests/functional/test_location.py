from django.test import tag

from tests.support import pages as P
from tests.support.params import rows
from tests.support.seed import SeededTestCase


class LocationTests(SeededTestCase):
    # 기능: 매장 목록(이름순)에 주소와 지도 링크가 있다 · F-LOCATION-001 · T-LOCATION-001-FUNC-001
    @tag("F-LOCATION-001")
    def test_list(self):
        for row in rows("location", "T-LOCATION-001-FUNC-001"):
            with self.subTest(row["case"]):
                # Given
                ctx = self.arrange(row["given"])
                # When
                response = self.act(row["when"], ctx)
                # Then
                self.assertEqual(P.locations(response), row["then"]["locations"])

    # 기능: 매장 상세의 영업시간 표 · F-LOCATION-002 · T-LOCATION-002-FUNC-001
    @tag("F-LOCATION-002")
    def test_hours_table(self):
        for row in rows("location", "T-LOCATION-002-FUNC-001"):
            with self.subTest(row["case"]):
                then = row["then"]
                # Given
                ctx = self.arrange(row["given"])
                # When
                response = self.act(row["when"], ctx)
                # Then
                self.assertEqual(P.location_hours(response), then["hours"])
                if "h1" in then:
                    self.assertEqual(P.headings(response), then["h1"])

    # 기능: 영업 상태 문구(열림 · 닫힘)와 시작 · 끝 시각 경계 · F-LOCATION-003 · T-LOCATION-003-FUNC-001
    @tag("F-LOCATION-003")
    def test_status_boundaries(self):
        for row in rows("location", "T-LOCATION-003-FUNC-001"):
            with self.subTest(row["case"]):
                # Given
                ctx = self.arrange(row["given"])
                # When
                response = self.act(row["when"], ctx)
                # Then
                self.assertEqual(P.location_status(response), row["then"]["status_text"])

    # 기능: 요일에 따른 영업 상태(월 · 수 · 금 · 토 열림, 일 휴무) · F-LOCATION-004 · T-LOCATION-004-FUNC-001
    @tag("F-LOCATION-004")
    def test_status_by_weekday(self):
        for row in rows("location", "T-LOCATION-004-FUNC-001"):
            with self.subTest(row["case"]):
                # Given
                ctx = self.arrange(row["given"])
                # When
                response = self.act(row["when"], ctx)
                # Then
                self.assertEqual(P.location_status(response), row["then"]["status_text"])

    # 기능: 화 · 목요일 영업 상태 — 원본은 영업시간 안인데도 닫힘(버그 의심, 보존) · F-LOCATION-005 · T-LOCATION-005-FUNC-001
    @tag("F-LOCATION-005")
    def test_tuesday_thursday_status_as_original(self):
        for row in rows("location", "T-LOCATION-005-FUNC-001"):
            with self.subTest(row["case"]):
                # Given
                ctx = self.arrange(row["given"])
                # When
                response = self.act(row["when"], ctx)
                # Then
                self.assertEqual(P.location_status(response), row["then"]["status_text"])

    # 기능: 매장 상세의 주소와 지도 영역 · F-LOCATION-006 · T-LOCATION-006-FUNC-001
    @tag("F-LOCATION-006")
    def test_address_and_map(self):
        for row in rows("location", "T-LOCATION-006-FUNC-001"):
            with self.subTest(row["case"]):
                # Given
                ctx = self.arrange(row["given"])
                # When
                response = self.act(row["when"], ctx)
                # Then
                self.assertEqual(P.location_address(response), row["then"]["address"])
                self.assertEqual(P.has_map(response), row["then"]["map"])
