import json
from pathlib import Path

import feedparser

from atlas.priority import prioritise, score_text

FIXTURES = Path(__file__).resolve().parent / "fixtures"
TERMS = (
    "ai", "artificial intelligence", "quoting", "scheduling",
    "enquiry", "enquiries", "property management",
)


def test_score_text_word_boundaries():
    assert score_text("Retail awards", TERMS) == 0
    assert score_text("An AI quoting tool", TERMS) == 2
    assert score_text("artificial intelligence for property management", TERMS) == 2
    assert score_text("AI voice notes for property-management inspections", TERMS) == 2
    assert score_text("email all files", TERMS) == 0
    # "ai" must not match inside "email", "retail", or "said".
    assert score_text("The retailer said email arrived", TERMS) == 0


def test_prioritise_orders_by_score_then_date():
    items = [
        {"title": "Awards night", "summary": "", "link": "https://news.example/awards",
         "published": "Fri, 21 Nov 2026 12:00:00 GMT"},
        {"title": "Scheduling app", "summary": "", "link": "https://news.example/scheduling",
         "published": "Thu, 20 Nov 2026 12:00:00 GMT"},
        {"title": "AI for quoting", "summary": "property management",
         "link": "https://news.example/ai-quoting",
         "published": "Wed, 19 Nov 2026 12:00:00 GMT"},
        {"title": "Older AI note", "summary": "", "link": "https://news.example/old-ai",
         "published": "Mon, 01 Jan 2026 12:00:00 GMT"},
    ]
    top = prioritise(items, TERMS, 3)
    assert [item["link"] for item in top] == [
        "https://news.example/ai-quoting",
        "https://news.example/scheduling",
        "https://news.example/old-ai",
    ]


def test_recorded_samples_parse_and_rank_ai_above_awards():
    items = []
    for name in (
        "feed_architectureau.xml", "feed_sourceable.xml", "feed_api.xml",
        "feed_masterbuilders.xml", "feed_thefifthestate.xml", "feed_eliteagent.xml",
    ):
        parsed = feedparser.parse((FIXTURES / name).read_bytes())
        assert not parsed.bozo and parsed.entries
        for entry in parsed.entries:
            items.append({
                "title": entry.get("title", ""),
                "summary": entry.get("summary", ""),
                "link": entry.get("link", ""),
                "published": entry.get("published", ""),
            })
    top = prioritise(items, TERMS, 3)
    titles = [item["title"] for item in top]
    assert any("AI" in title or "Artificial Intelligence" in item["summary"]
               or "artificial intelligence" in item["summary"].lower()
               for item, title in zip(top, titles, strict=True))
    assert all("Architeam Awards" not in title for title in titles)
    # Combined unique links, serialisable, no credential-looking fields.
    payload = json.dumps(top)
    assert "api_key" not in payload.lower() and "token" not in payload.lower()
