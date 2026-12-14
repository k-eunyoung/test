"""판(version)마다 다른 import를 한 곳에 모은다.

테스트 · Factory는 Wagtail의 모델을 여기서만 가져온다(TEST_STANDARD §7).
옛 경로(Wagtail 2.x)와 새 경로(3.0 이후)를 모두 받는다.
이 파일의 변경은 사유를 notes/decisions.md에 적는다(AGENTS.md §4).
"""

try:  # Wagtail 3.0 이후
    from wagtail.models import Page, Site
except ImportError:  # Wagtail 2.x
    from wagtail.core.models import Page, Site

from wagtail.contrib.forms.models import FormSubmission  # noqa: F401
from wagtail.documents.models import Document  # noqa: F401
from wagtail.images.models import Image  # noqa: F401
from wagtail.search.models import Query  # noqa: F401

__all__ = ["Page", "Site", "FormSubmission", "Document", "Image", "Query"]
