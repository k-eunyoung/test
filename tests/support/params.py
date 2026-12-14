"""Parameterized: tests/expected/<domain>.json의 행을 읽는다 (TEST_STANDARD §5).

테스트 메서드 하나 = `test` ID 하나. 행(case)을 늘리는 일은 JSON에 행을 더하는 일이다.
"""

import json
import os

_EXPECTED = os.path.join(os.path.dirname(os.path.dirname(__file__)), "expected")


def load(domain):
    with open(os.path.join(_EXPECTED, domain + ".json"), encoding="utf-8") as handle:
        return json.load(handle)


def rows(domain, test_id):
    """한 테스트의 행 목록. 없으면 실패한다(조용히 건너뛰지 않는다)."""
    for entry in load(domain)["tests"]:
        if entry["test"] == test_id:
            return entry["rows"]
    raise KeyError("expected/%s.json에 %s 가 없다" % (domain, test_id))
