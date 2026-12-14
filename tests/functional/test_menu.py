from django.test import tag

from tests.support import pages as P
from tests.support.params import rows
from tests.support.seed import SeededTestCase


class MenuTests(SeededTestCase):
    # 기능: 상단 메뉴로 모든 주요 화면에 간다 · F-MENU-001 · T-MENU-001-FUNC-001
    @tag("F-MENU-001")
    def test_top_menu_links(self):
        for row in rows("menu", "T-MENU-001-FUNC-001"):
            with self.subTest(row["case"]):
                # Given
                ctx = self.arrange(row["given"])
                # When
                response = self.act(row["when"], ctx)
                # Then
                self.assertEqual([list(item) for item in P.menu_links(response)], row["then"]["menu"])

    # 기능: 로고로 홈에 간다 · F-MENU-002 · T-MENU-002-FUNC-001
    @tag("F-MENU-002")
    def test_logo_goes_home(self):
        for row in rows("menu", "T-MENU-002-FUNC-001"):
            with self.subTest(row["case"]):
                # Given
                ctx = self.arrange(row["given"])
                # When
                response = self.act(row["when"], ctx)
                # Then
                self.assertEqual(list(P.logo(response)), row["then"]["logo"])

    # 기능: 좁은 화면에서 ☰ 버튼으로 메뉴가 열린다(서버 쪽: 버튼과 접히는 메뉴 상자) · F-MENU-003 · T-MENU-003-FUNC-001
    @tag("F-MENU-003")
    def test_menu_toggle_present(self):
        for row in rows("menu", "T-MENU-003-FUNC-001"):
            with self.subTest(row["case"]):
                # Given
                ctx = self.arrange(row["given"])
                # When
                response = self.act(row["when"], ctx)
                # Then
                self.assertEqual(P.has_menu_toggle(response), row["then"]["toggle"])

    # 기능: 현재 위치의 메뉴가 강조된다 · F-MENU-004 · T-MENU-004-FUNC-001
    @tag("F-MENU-004")
    def test_active_menu(self):
        for row in rows("menu", "T-MENU-004-FUNC-001"):
            with self.subTest(row["case"]):
                # Given
                ctx = self.arrange(row["given"])
                # When
                response = self.act(row["when"], ctx)
                # Then
                self.assertEqual(P.active_menu(response), row["then"]["active"])

    # 기능: 깊은 화면에서 경로(breadcrumb)를 본다 · F-MENU-005 · T-MENU-005-FUNC-001
    @tag("F-MENU-005")
    def test_breadcrumb(self):
        for row in rows("menu", "T-MENU-005-FUNC-001"):
            with self.subTest(row["case"]):
                # Given
                ctx = self.arrange(row["given"])
                # When
                response = self.act(row["when"], ctx)
                # Then
                self.assertEqual(P.breadcrumb(response), row["then"]["breadcrumb"])
