import re
import sys
from collections import OrderedDict
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup


SEARCH_URL = "https://search.naver.com/search.naver"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    )
}
IGNORED_HOSTS = {
    "search.naver.com",
    "media.naver.com",
    "search.pstatic.net",
    "keep.naver.com",
}
NAVER_ARTICLE_HOSTS = {"n.news.naver.com", "news.naver.com", "m.entertain.naver.com"}


def is_article_url(url):
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()

    if parsed.scheme not in {"http", "https"} or not host:
        return False
    if host in IGNORED_HOSTS or host.endswith(".pstatic.net"):
        return False
    if host.endswith("naver.com") and host not in NAVER_ARTICLE_HOSTS:
        return False
    if host == "news.naver.com" and parsed.path.startswith("/main/"):
        return False
    return True


def get_news_results(query):
    response = requests.get(
        SEARCH_URL,
        params={"where": "news", "query": query},
        headers=HEADERS,
        timeout=15,
    )
    response.raise_for_status()
    response.encoding = "utf-8"

    soup = BeautifulSoup(response.text, "html.parser")
    results = OrderedDict()

    # 제목과 요약은 같은 기사 링크로 연결되는 경우가 많습니다.
    for link in soup.select("#main_pack a[href]"):
        text = re.sub(r"\s+", " ", link.get_text(" ", strip=True))
        text = text.replace("새 창 열림", "").strip()
        url = urljoin(SEARCH_URL, link["href"])
        parsed_url = urlparse(url)

        if (
            not text
            or text in {"네이버뉴스", "네이버 뉴스"}
            or not is_article_url(url)
            or (parsed_url.path in {"", "/"} and not parsed_url.query)
        ):
            continue

        texts = results.setdefault(url, [])
        if text not in texts:
            texts.append(text)

    return [
        {
            "title": texts[0],
            "summary": texts[1] if len(texts) > 1 else "",
            "url": url,
        }
        for url, texts in results.items()
    ]


def main():
    query = " ".join(sys.argv[1:]).strip() or "반도체"
    articles = get_news_results(query)

    if not articles:
        raise RuntimeError(
            "검색 결과를 찾지 못했습니다. 네이버 페이지 구조가 변경되었거나 "
            "검색 요청이 제한되었을 수 있습니다."
        )

    for index, article in enumerate(articles, start=1):
        print(f"[{index}] {article['title']}")
        if article["summary"]:
            print(f"요약: {article['summary']}")
        print(f"링크: {article['url']}\n")


if __name__ == "__main__":
    main()                              
