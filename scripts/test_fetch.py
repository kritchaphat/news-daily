"""Smoke-test for fetch_news.py — verifies RSS + Gemini pipeline without full run."""
import os
import sys
import feedparser
from datetime import datetime, timezone, timedelta

BKK = timezone(timedelta(hours=7))
today = datetime.now(BKK).strftime("%Y-%m-%d")

RSS_FEEDS = {
    "tech": [
        "https://www.theverge.com/rss/index.xml",
        "https://techcrunch.com/feed/",
        "https://feeds.arstechnica.com/arstechnica/index",
    ],
    "crypto": [
        "https://cointelegraph.com/rss",
        "https://decrypt.co/feed",
        "https://www.coindesk.com/arc/outboundfeeds/rss/",
    ],
}


def test_rss():
    print(f"\n=== RSS Feed Test — {today} ===")
    total = 0
    for category, feeds in RSS_FEEDS.items():
        print(f"\n[{category.upper()}]")
        for url in feeds:
            try:
                feed = feedparser.parse(url)
                count = len(feed.entries)
                total += count
                status = feed.get("status", "N/A")
                icon = "✅" if count > 0 else "⚠️ "
                print(f"  {icon} {url.split('/')[2]} → {count} articles (HTTP {status})")
                if count > 0:
                    print(f"     Latest: {feed.entries[0].get('title', '')[:70]}")
            except Exception as e:
                print(f"  ❌ {url} → {e}")
    return total


def test_gemini():
    print("\n=== Gemini API Test ===")
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("  ⚠️  GEMINI_API_KEY not set — skipping (will work in GitHub Actions)")
        return None
    try:
        from google import genai
        from google.genai import types
        client = genai.Client(api_key=api_key)
        res = client.models.generate_content(
            model="gemini-2.0-flash",
            contents="Reply with just: OK",
            config=types.GenerateContentConfig(temperature=0),
        )
        print(f"  ✅ Gemini API → {res.text.strip()}")
        return True
    except Exception as e:
        print(f"  ❌ Gemini API → {e}")
        return False


def test_output_dirs():
    print("\n=== Output Directory Test ===")
    for d in ["tech", "crypto"]:
        os.makedirs(d, exist_ok=True)
        print(f"  ✅ {d}/ ready")


if __name__ == "__main__":
    test_output_dirs()
    total_articles = test_rss()
    gemini_ok = test_gemini()

    print(f"\n=== Summary ===")
    print(f"  RSS articles fetched : {total_articles}")
    print(f"  Gemini API           : {'✅ OK' if gemini_ok else '⚠️  skipped (no key)' if gemini_ok is None else '❌ FAIL'}")
    print(f"  Output dirs          : ✅ OK")

    if total_articles == 0 and gemini_ok is False:
        sys.exit(1)
    print("\nTest complete ✅")
