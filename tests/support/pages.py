"""검증 도우미: 응답에서 「보이는 결과」만 뽑는다 (TEST_STANDARD §6).

글자 · 목록 순서 · 링크 · 입력칸 · JSON 값만 돌려준다. HTML을 정규식으로 읽지 않는다(bs4).
화면이 CSS 클래스 · id로만 구분되는 곳은 이 파일 안에만 선택자를 둔다 — 템플릿이 바뀌면 이 파일만 본다.
"""

import json
import re

from bs4 import BeautifulSoup


def soup(response):
    return BeautifulSoup(response.content.decode("utf-8"), "html.parser")


def clean(text):
    """보이는 글자처럼 공백을 하나로 모은다."""
    return re.sub(r"\s+", " ", text or "").strip()


def visible_text(response):
    doc = soup(response)
    for tag in doc(["script", "style"]):
        tag.decompose()
    return clean(doc.get_text(" "))


def json_body(response):
    return json.loads(response.content.decode("utf-8"))


def page_title(response):
    return clean(soup(response).title.get_text())


def headings(response, level="h1"):
    return [clean(h.get_text()) for h in soup(response).find_all(level)]


def menu_links(response):
    """상단 메뉴: [(글자, 주소)] 순서대로."""
    doc = soup(response)
    return [(clean(a.get_text()), a.get("href")) for a in doc.select("#main-navigation > ul > li > a")]


def has_menu_toggle(response):
    """좁은 화면용 ☰ 버튼과 접히는 메뉴 상자가 있는가(동작은 브라우저에서 본다)."""
    doc = soup(response)
    button = doc.select_one("button.navbar-toggle")
    target = doc.select_one("#main-navigation.collapse")
    return bool(button and target and button.get("data-target") == "#main-navigation")


def active_menu(response):
    return [clean(li.a.get_text()) for li in soup(response).select("#main-navigation > ul > li.active")]


def link_href(response, text):
    """보이는 글자가 `text`인 링크의 주소(없으면 None)."""
    for a in soup(response).find_all("a"):
        if clean(a.get_text()) == text:
            return a.get("href")
    return None


def search_form(response):
    """헤더 검색창: (보내는 주소, 입력칸 이름, 방식)."""
    form = soup(response).select_one(".header form.search")
    field = form.find("input")
    return (form.get("action"), field.get("name"), (form.get("method") or "").lower())


def figure_image_widths(response):
    """대표 이미지(`figure img`)의 화면 폭 값 목록."""
    return [img.get("width") for img in soup(response).select("figure img")]


def logo(response):
    a = soup(response).select_one(".header a.logo")
    return (clean(a.get_text()), a.get("href"))


def breadcrumb(response):
    return [clean(li.get_text()) for li in soup(response).select("ol.breadcrumb > li")]


def footer_text(response):
    return clean(soup(response).footer.get_text(" "))


def blog_cards(response):
    cards = []
    for item in soup(response).select(".blog-list-item"):
        cards.append({
            "title": clean(item.select_one(".blog-list-title").get_text()),
            "intro": clean(item.select_one(".text p").get_text()),
            "byline": clean(item.select_one(".footer").get_text()),
            "href": item.a.get("href"),
        })
    return cards


def blog_tags(response):
    return [(clean(a.get_text()), a.get("href")) for a in soup(response).select("ul.blog-tags a")]


def tag_notice(response):
    node = soup(response).select_one("span.outline")
    return clean(node.parent.get_text()) if node else None


def breads(response):
    items = []
    for item in soup(response).select(".bread-list-item"):
        meta = {}
        for li in item.select("ul.bread-meta li"):
            label = clean(li.span.get_text())
            meta[label] = clean(li.get_text())[len(label):].strip()
        items.append({"title": clean(item.h2.get_text()), "href": item.get("href"),
                      "origin": meta.get("Origin"), "type": meta.get("Type")})
    return items


def has_pagination(response):
    return soup(response).select_one("ul.pagination") is not None


def bread_detail(response):
    doc = soup(response)
    meta = {}
    for li in doc.select(".bread-detail ul.bread-meta > li"):
        meta[clean(li.h4.get_text())] = clean(li.p.get_text()) if li.p else None
    return {"title": clean(doc.h1.get_text()), "meta": meta}


def locations(response):
    items = []
    for item in soup(response).select(".location-list-item"):
        items.append({
            "title": clean(item.select_one(".title").get_text()),
            "address": clean(item.address.get_text()),
            "map": item.select_one("a.btn").get("href"),
        })
    return items


def location_status(response):
    node = soup(response).select_one("p.stand-first")
    return clean(node.get_text()) if node else None


def location_hours(response):
    return [clean(t.get_text()) for t in soup(response).select("time.location-time")]


def location_address(response):
    node = soup(response).select_one(".location-address address")
    return clean(node.get_text(" ")) if node else None


def has_map(response):
    doc = soup(response)
    return doc.select_one("#map") is not None and "maps.googleapis.com" in response.content.decode("utf-8")


def search_results(response):
    """[(라벨, 제목, 주소)] 순서대로. 라벨은 화면의 글자 그대로."""
    out = []
    for h4 in soup(response).select("h4"):
        link = h4.a
        if link is None:
            continue
        label = clean(h4.get_text()).replace(clean(link.get_text()), "").strip()
        out.append((label, clean(link.get_text()), link.get("href")))
    return out


def search_notice(response):
    text = visible_text(response)
    for message in ("No results found", "You didn’t search for anything!"):
        if message in text:
            return message
    return None


def _post_form(doc):
    for form in doc.find_all("form"):
        if (form.get("method") or "").lower() == "post":
            return form
    return doc


def form_fields(response):
    """[(name, 종류)] — 문의 폼 입력칸 순서(헤더 검색창은 제외)."""
    out = []
    form = _post_form(soup(response))
    for node in form.select("input, textarea, select"):
        name = node.get("name")
        if name in (None, "csrfmiddlewaretoken"):
            continue
        out.append((name, node.name if node.name != "input" else node.get("type", "text")))
    return out


def select_options(response, name):
    node = soup(response).select_one('select[name="%s"]' % name)
    return [o.get("value") for o in node.find_all("option") if o.get("value")]


def labels(response):
    return [clean(label.get_text()) for label in _post_form(soup(response)).find_all("label")]


def form_errors(response):
    """폼 위에 나온 오류 문구(원본은 Subject 오류만 보여 준다)."""
    form = _post_form(soup(response))
    return [clean(e.get_text()) for e in form.select("ol[role=alertdialog] li")]


def thanks_shown(response):
    return "Thanks!" in visible_text(response)


def gallery(response):
    return [clean(c.get_text()) for c in soup(response).select("figure.gallery-figure figcaption")]


def home_sections(response):
    """홈 추천 구역: [(구역 제목, [항목 제목…])]."""
    doc = soup(response)
    sections = []
    for block in doc.select(".featured-children"):
        heading = block.find_previous("h2")
        titles = []
        for h in block.find_all(["h3", "h4"]):
            titles.append(clean(h.get_text()))
        sections.append((clean(heading.get_text()) if heading else None, titles))
    return sections
