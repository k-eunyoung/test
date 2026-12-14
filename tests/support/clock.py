"""시각 고정.

영업 상태(LocationPage.is_open)가 쓰는 현재 시각을 고정한다.
앱 모듈 `bakerydemo.locations.models`의 `datetime` 이름을 바꿔 끼우는 방식이라
앱의 구현에 결합한다 — 그 결합은 이 파일에만 둔다(TEST_STANDARD §7, §8-1).
올린 뒤 앱 코드가 바뀌면 이 파일만 고친다(사유는 notes/decisions.md).
"""

import datetime as _dt
from contextlib import contextmanager
from unittest import mock

_TARGET = "bakerydemo.locations.models.datetime"


class _Frozen(_dt.datetime):
    _value = None

    @classmethod
    def now(cls, tz=None):
        return cls._value


@contextmanager
def frozen_now(value):
    """value: datetime 또는 'YYYY-MM-DDTHH:MM' 문자열(시간대 없는 현지 시각)."""
    if isinstance(value, str):
        value = _dt.datetime.fromisoformat(value)
    _Frozen._value = value
    with mock.patch(_TARGET, _Frozen):
        yield
