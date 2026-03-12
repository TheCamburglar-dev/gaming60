import re
import time
import requests
import feedparser
import trafilatura
import email.utils
from datetime import datetime, timezone, timedelta
from bs4 import BeautifulSoup

RSS_FEEDS = [
    "https://www.gamespot.com/feeds/news/",
    "https://www.polygon.com/rss/index.xml",
    "https://kotaku.com/rss",
    "https://www.rockpapershotgun.com/feed",
]

BANNED_WORDS = [
    "review", "reviews",
    "guide", "guides",
    "walkthrough",
    "deal", "deals",
    "sale", "sales",
    "best settings",
    "tier list",
]

FALLBACK_WINDOWS_HOURS = [12, 24, 48]
KEYWORDS = [
    "announced", "launch", "released", "delay", "lawsuit", "record",
    "shutdown", "trailer", "update", "surprise", "leak", "acquisition"
]

def score_article(article):
    score = 0
    title = article["title"].lower()
    text = article["article_text"].lower()

    for kw in KEYWORDS:
        if kw in title:
            score += 3
        if kw in text:
            score += 1

    if article["published_dt"] is not None:
        score += 2

    return score

def clean_text(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def strip_html(html: str) -> str:
    if not html:
        return ""
    return clean_text(BeautifulSoup(html, "html.parser").get_text(" "))


def looks_like_news(title: str) -> bool:
    lower = (title or "").lower()
    return not any(word in lower for word in BANNED_WORDS)


def parse_rss_time(time_str: str):
    if not time_str:
        return None
    try:
        dt = email.utils.parsedate_to_datetime(time_str)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt
    except Exception:
        return None

def normalize_title(title: str) -> str:
    title = (title or "").lower()
    title = re.sub(r"[^a-z0-9\s]", "", title)
    words = [w for w in title.split() if w not in {
        "the", "a", "an", "and", "or", "to", "of", "in", "for", "on", "with"
    }]
    return " ".join(words[:10])

def fetch_article_text(url: str) -> str:
    try:
        downloaded = trafilatura.fetch_url(url)
        if not downloaded:
            return ""
        text = trafilatura.extract(
            downloaded,
            include_comments=False,
            include_tables=False,
            no_fallback=False,
        )
        return clean_text(text)
    except Exception:
        return ""


def title_signature(title: str) -> str:
    title = (title or "").lower()
    title = re.sub(r"[^a-z0-9\s]", "", title)
    words = [w for w in title.split() if len(w) > 2]
    return " ".join(words[:8])


def fetch_all_articles(max_per_feed: int = 10, max_total: int = 30):
    articles = []
    seen_links = set()
    seen_title_sigs = set()

    session = requests.Session()
    session.headers.update({"User-Agent": "Mozilla/5.0"})

    for feed_url in RSS_FEEDS:
        print(f"Checking feed: {feed_url}")
        try:
            response = session.get(feed_url, timeout=15)
            response.raise_for_status()
            feed = feedparser.parse(response.content)

            for entry in feed.entries[:max_per_feed]:
                title = clean_text(entry.get("title", ""))
                link = clean_text(entry.get("link", ""))
                published = clean_text(entry.get("published", ""))

                if not title or not link:
                    continue
                if link in seen_links:
                    continue
                if not looks_like_news(title):
                    continue

                sig = title_signature(title)
                if sig in seen_title_sigs:
                    continue

                norm_title = normalize_title(title)

                if norm_title in seen_title_sigs:
                    continue

                seen_title_sigs.add(norm_title)
                feed_summary = strip_html(entry.get("summary", ""))
                published_dt = parse_rss_time(published)

                article_text = fetch_article_text(link)
                combined_text = article_text if article_text else feed_summary
                combined_text = clean_text(combined_text)[:3000]

                if len(combined_text) < 120:
                    continue

                seen_links.add(link)
                seen_title_sigs.add(sig)

                articles.append({
                    "title": title,
                    "link": link,
                    "published": published,
                    "published_dt": published_dt,
                    "source_feed": feed.feed.get("title", ""),
                    "summary_text": feed_summary[:1000],
                    "article_text": combined_text,
                })

                time.sleep(0.3)

        except Exception as e:
            print(f"  Feed error: {e}")

    articles.sort(
        key=lambda x: x["published_dt"] if x["published_dt"] else datetime.min.replace(tzinfo=timezone.utc),
        reverse=True
    )
    articles.sort(key=score_article, reverse=True)

    return articles[:max_total]


def apply_fallback_window(articles, min_articles: int = 6):
    now = datetime.now(timezone.utc)

    for hours in FALLBACK_WINDOWS_HOURS:
        cutoff = now - timedelta(hours=hours)

        filtered = [
            a for a in articles
            if a["published_dt"] is not None and a["published_dt"] >= cutoff
        ]

        print(f"Window {hours}h -> {len(filtered)} articles")

        if len(filtered) >= min_articles:
            return filtered, hours

    # fallback: if still too few, keep articles with dates, newest first
    filtered = [a for a in articles if a["published_dt"] is not None]
    return filtered, FALLBACK_WINDOWS_HOURS[-1]

def fetch_articles():
    all_articles = fetch_all_articles()
    filtered_articles, chosen_window = apply_fallback_window(all_articles)

    print(f"Using fallback window: last {chosen_window} hours")
    return filtered_articles[:12]