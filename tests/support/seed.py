"""Fixture: 원본 예제 데이터를 테스트 DB에 올린다 (TEST_STANDARD §3).

- 앱의 `load_initial_data` 명령을 그대로 부른다(절차를 복사하지 않는다).
- 미디어는 프로세스에서 한 번 임시 폴더에 복사해 모든 클래스가 쓴다(실제 media/는 건드리지 않는다).
- 검색 색인은 `needs_index = True`인 클래스에서만 만든다.
- 데이터는 클래스마다 한 번 올리고, 테스트마다 트랜잭션 롤백으로 되돌린다.
"""

import atexit
import contextlib
import io
import os
import shutil
import tempfile
from unittest import mock

from django.conf import settings
from django.core.management import call_command
from django.db import transaction
from django.test import TestCase, override_settings

_MEDIA = None


def media_root():
    global _MEDIA
    if _MEDIA is None:
        _MEDIA = tempfile.mkdtemp(prefix="bakery-test-media-")
        atexit.register(shutil.rmtree, _MEDIA, ignore_errors=True)
        source = os.path.join(settings.PROJECT_DIR, "base", "fixtures", "media")
        shutil.copytree(source, _MEDIA, dirs_exist_ok=True)
    return _MEDIA


def _seed(with_index):
    from bakerydemo.base.management.commands import load_initial_data as cmd

    real_call = call_command

    def call_without_index(name, *args, **kwargs):
        if name == "update_index":
            return None
        return real_call(name, *args, **kwargs)

    out = io.StringIO()
    with contextlib.redirect_stdout(out), \
            mock.patch.object(cmd.Command, "_copy_files", lambda *a, **k: None), \
            mock.patch.object(cmd, "call_command", call_without_index):
        real_call("load_initial_data")
    if with_index:
        real_call("update_index", verbosity=0)


class SeededTestCase(TestCase):
    """예제 데이터가 올라간 시작 상태. 도메인 테스트는 이것을 상속한다."""

    needs_index = False

    @classmethod
    def setUpClass(cls):
        cls._media_override = override_settings(MEDIA_ROOT=media_root())
        cls._media_override.enable()
        try:
            super().setUpClass()
        except BaseException:
            cls._media_override.disable()
            raise

    @classmethod
    def tearDownClass(cls):
        try:
            super().tearDownClass()
        finally:
            cls._media_override.disable()

    @classmethod
    def setUpTestData(cls):
        _seed(cls.needs_index)

    @contextlib.contextmanager
    def subTest(self, *args, **kwargs):
        """행(case)마다 DB를 원래대로 되돌린다.

        한 테스트 메서드 안의 행들은 같은 트랜잭션을 쓴다. 행이 Factory로 더한 데이터나 검색어
        기록이 다음 행에 남지 않도록, 행마다 세이브포인트로 감싸 롤백한다(독립성, TEST_STANDARD §3).
        """
        with super().subTest(*args, **kwargs):
            savepoint = transaction.savepoint()
            try:
                yield
            finally:
                transaction.savepoint_rollback(savepoint)

    def get(self, url, **params):
        return self.client.get(url, params or None)

    # --- Given / When 공통 단계 (expected 행의 given · when을 실행한다) -------------

    def arrange(self, given):
        """Given: 행의 `factory` · `args`로 데이터를 더한다. 만든 것을 돌려준다."""
        from . import factories

        made = None
        name = given.get("factory")
        if name:
            made = getattr(factories, name)(**given.get("args", {}))
            extra = given.get("extra_unpublished")
            if extra:  # 비공개 글 더하기(검색 · API에서 빠지는지 확인용)
                factories.make_search_corpus(extra, given["args"]["word"], live=False)
        return {"made": made, "now": given.get("now")}

    def act(self, when, ctx=None, data=None):
        """When: 행의 `get` · `post` · `get_created`로 요청한다. `now`가 있으면 그 시각으로 고정한다."""
        from contextlib import nullcontext

        from .clock import frozen_now

        ctx = ctx or {"made": None, "now": None}
        made = ctx["made"]
        url = when.get("get") or when.get("post")
        if when.get("get_created"):
            first = made[0] if isinstance(made, (list, tuple)) else made
            url = first.url
        clock = frozen_now(ctx["now"]) if ctx["now"] else nullcontext()
        with clock:
            if "post" in when:
                return self.client.post(url, data or {})
            return self.client.get(url, when.get("params") or None, follow=when.get("follow", False) is True)
