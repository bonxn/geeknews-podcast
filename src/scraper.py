import requests
from bs4 import BeautifulSoup


def scrape_geeknews(top_n: int = 5) -> list[dict]:
    """GeekNews 프론트 페이지에서 상위 N개 아티클을 스크래핑한다."""
    resp = requests.get(
        "https://news.hada.io/",
        headers={"User-Agent": "GeekNews-Podcast-Bot/1.0"},
        timeout=10,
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
            link = f"https://news.hada.io/{raw_href}"
        elif raw_href.startswith("http"):
            link = raw_href
        else:
            link = f"https://news.hada.io/{raw_href}"

        articles.append({
            "title": title,
            "description": description,
            "points": points,
            "link": link,
        })

    return articles
