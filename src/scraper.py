import logging

import requests
import trafilatura
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

GEEKNEWS_BASE = "https://news.hada.io"
_HEADERS = {"User-Agent": "GeekNews-Podcast-Bot/1.0"}
_TIMEOUT = 10
_MAX_CONTENT_CHARS = 3000


def _extract_topic_id(row) -> str | None:
    """topic_row에서 topic ID를 추출한다. (points span id: tp12345 → 12345)"""
    points_tag = row.select_one("div.topicinfo span[id^='tp']")
    if points_tag and points_tag.get("id", "").startswith("tp"):
        return points_tag["id"][2:]  # "tp12345" → "12345"
    return None


def _fetch_article_content(url: str) -> str:
    """trafilatura로 외부 기사의 본문 텍스트를 추출한다."""
    try:
        downloaded = trafilatura.fetch_url(url)
        if not downloaded:
            return ""
        text = trafilatura.extract(downloaded) or ""
        if len(text) > _MAX_CONTENT_CHARS:
            text = text[:_MAX_CONTENT_CHARS] + "..."
        return text
    except Exception:
        logger.warning("외부 원문 크롤링 실패: %s", url, exc_info=True)
        return ""


def _fetch_detail_page(topic_id: str) -> tuple[str, str]:
    """GeekNews 상세 페이지에서 외부 원문 URL과 한국어 요약을 추출한다.

    Returns:
        (external_url, summary) 튜플. 실패 시 빈 문자열.
    """
    detail_url = f"{GEEKNEWS_BASE}/topic?id={topic_id}"
    try:
        resp = requests.get(detail_url, headers=_HEADERS, timeout=_TIMEOUT)
        resp.raise_for_status()
    except Exception:
        logger.warning("상세 페이지 fetch 실패: %s", detail_url, exc_info=True)
        return "", ""

    soup = BeautifulSoup(resp.text, "html.parser")

    # 외부 원문 URL: topictitle > a 의 href가 http로 시작하면 외부 링크
    external_url = ""
    title_link = soup.select_one("div.topictitle > a")
    if title_link:
        href = title_link.get("href", "")
        if href.startswith("http"):
            external_url = href

    # 한국어 요약: topic_contents 영역의 텍스트
    summary = ""
    contents_div = soup.select_one("div.topic_contents")
    if contents_div:
        summary = contents_div.get_text(strip=True)

    return external_url, summary


def scrape_geeknews(top_n: int = 5) -> list[dict]:
    """GeekNews 프론트 페이지에서 상위 N개 아티클을 스크래핑한다."""
    resp = requests.get(
        f"{GEEKNEWS_BASE}/",
        headers=_HEADERS,
        timeout=_TIMEOUT,
    )
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "html.parser")
    rows = soup.select("div.topic_row")

    articles = []
    for row in rows[:top_n]:
        title_tag = row.select_one("div.topictitle h1")
        link_tag = row.select_one("div.topictitle > a")
        desc_tag = row.select_one("div.topicdesc a")
        points_tag = row.select_one("div.topicinfo span[id^='tp']")

        title = title_tag.get_text(strip=True) if title_tag else ""
        description = desc_tag.get_text(strip=True) if desc_tag else ""
        points = int(points_tag.get_text(strip=True)) if points_tag else 0

        # 외부 링크 또는 내부 토픽 링크
        raw_href = link_tag["href"] if link_tag else ""
        if raw_href.startswith("topic?id="):
            link = f"{GEEKNEWS_BASE}/{raw_href}"
        elif raw_href.startswith("http"):
            link = raw_href
        else:
            link = f"{GEEKNEWS_BASE}/{raw_href}"

        # topic_id로 상세 페이지 크롤링
        topic_id = _extract_topic_id(row)
        topic_url = f"{GEEKNEWS_BASE}/topic?id={topic_id}" if topic_id else ""
        content = ""

        if topic_id:
            external_url, summary = _fetch_detail_page(topic_id)
            # 외부 원문이 있으면 본문 크롤링
            if external_url:
                content = _fetch_article_content(external_url)
            # 외부 원문이 없거나 크롤링 실패 시 GeekNews 요약 사용
            if not content and summary:
                content = summary

        articles.append({
            "title": title,
            "description": description,
            "points": points,
            "link": link,
            "topic_url": topic_url,
            "content": content,
        })

    return articles
