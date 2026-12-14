"""Factory: 예제 데이터에 없는 상태만 만든다 (TEST_STANDARD §4).

- 예제 데이터에 이미 있는 것은 여기서 다시 만들지 않는다.
- 기본값은 이 파일 한 곳에만 둔다. 덮어쓸 값만 인자로 받는다.
- 페이지는 부모(예제의 인덱스 페이지) 아래 `add_child`로 만든다. 슬러그 · 제목은 연번을 붙여 겹치지 않게 한다.
"""

import datetime
import itertools

from django.utils import timezone

from bakerydemo.blog.models import BlogIndexPage, BlogPage
from bakerydemo.breads.models import BreadPage, BreadsIndexPage, BreadType, Country
from bakerydemo.locations.models import (
    LocationOperatingHours,
    LocationPage,
    LocationsIndexPage,
)

from .compat import Image

_seq = itertools.count(1)
_DEFAULT = object()


def _default_image():
    return Image.objects.order_by("id").first()


def make_bread(origin=_DEFAULT, bread_type=_DEFAULT, live=True, title=None):
    """빵 한 개를 `Breads` 아래에 더한다. origin · bread_type에 None을 주면 비운다."""
    n = next(_seq)
    parent = BreadsIndexPage.objects.get()
    if origin is _DEFAULT:
        origin = Country.objects.order_by("id").first()
    if bread_type is _DEFAULT:
        bread_type = BreadType.objects.order_by("id").first()
    bread = BreadPage(
        title=title or "Factory bread %03d" % n,
        slug="factory-bread-%03d" % n,
        introduction="factory",
        image=_default_image(),
        origin=origin,
        bread_type=bread_type,
        live=live,
        first_published_at=timezone.now() if live else None,
    )
    parent.add_child(instance=bread)
    return bread


def make_breads(count, **kwargs):
    return [make_bread(**kwargs) for _ in range(count)]


def make_search_corpus(count, word, live=True):
    """제목에 `word`가 들어간 글 `count`개(검색 결과 쪽 경계용). 글 = `Blog` 아래 BlogPage."""
    parent = BlogIndexPage.objects.get()
    posts = []
    for _ in range(count):
        n = next(_seq)
        post = BlogPage(
            title="%s story %03d" % (word, n),
            slug="factory-post-%03d" % n,
            introduction="factory",
            image=_default_image(),
            date_published=datetime.date(2020, 1, 1),
            live=live,
        )
        parent.add_child(instance=post)
        posts.append(post)
    return posts


def clear_blog_posts():
    """블로그 글을 모두 지운다(0건 상태)."""
    for post in BlogPage.objects.all():
        post.delete()


def make_location(hours=(), title=None):
    """영업시간을 지정한 매장. hours = [("SAT", "09:00", "13:00"), ("SUN", None, None)] — 시각이 없으면 휴무."""
    n = next(_seq)
    parent = LocationsIndexPage.objects.get()
    location = LocationPage(
        title=title or "Factory location %03d" % n,
        slug="factory-location-%03d" % n,
        introduction="factory",
        image=_default_image(),
        address="Factory street 1",
        lat_long="64.1, -21.9",
    )
    parent.add_child(instance=location)
    for day, opening, closing in hours:
        LocationOperatingHours.objects.create(
            location=location,
            day=day,
            opening_time=datetime.time.fromisoformat(opening) if opening else None,
            closing_time=datetime.time.fromisoformat(closing) if closing else None,
            closed=opening is None,
        )
    return location


def contact_input(**overrides):
    """문의 폼 입력. 기본값은 모두 유효한 값이다."""
    data = {
        "subject": "hi",
        "your_name": "Kim",
        "your_email": "k@example.com",
        "purpose": "Comment",
        "body": "hello",
    }
    data.update(overrides)
    return data
