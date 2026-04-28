#!/usr/bin/env python3
"""
Rassegna Stampa Giornaliera - Portfolio Companies
Fetches news from Google News RSS and sends a daily digest via Gmail.
"""

import csv
import os
import smtplib
import urllib.parse
from datetime import datetime, timedelta
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import feedparser

# ── Config ──────────────────────────────────────────────────────────────────
GMAIL_USER   = os.environ["GMAIL_USER"]       # es. tuo@gmail.com
GMAIL_PASS   = os.environ["GMAIL_APP_PASS"]   # App Password Gmail
RECIPIENT    = os.environ.get("RECIPIENT_EMAIL", GMAIL_USER)
COMPANIES_CSV = "companies.csv"
MAX_ARTICLES_PER_COMPANY = 3
LOOKBACK_HOURS = 24
# ────────────────────────────────────────────────────────────────────────────


def fetch_news(query: str, lang: str = "it") -> list[dict]:
    """Fetch articles from Google News RSS for a given query."""
    encoded = urllib.parse.quote(query)
    url = f"https://news.google.com/rss/search?q={encoded}&hl={lang}&gl=IT&ceid=IT:{lang.upper()}"
    feed = feedparser.parse(url)

    cutoff = datetime.utcnow() - timedelta(hours=LOOKBACK_HOURS)
    articles = []

    for entry in feed.entries[:MAX_ARTICLES_PER_COMPANY * 2]:
        published = datetime(*entry.published_parsed[:6]) if hasattr(entry, "published_parsed") and entry.published_parsed else datetime.utcnow()
        if published < cutoff:
            continue
        articles.append({
            "title":     entry.title,
            "link":      entry.link,
            "source":    entry.get("source", {}).get("title", "—"),
            "published": published.strftime("%d/%m %H:%M"),
        })
        if len(articles) >= MAX_ARTICLES_PER_COMPANY:
            break

    return articles


def load_companies(path: str) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def build_html(companies_news: list[dict]) -> str:
    today = datetime.now().strftime("%A %d %B %Y")

    company_blocks = ""
    for item in companies_news:
        company = item["company"]
        sector  = item["sector"]
        articles = item["articles"]

        if not articles:
            articles_html = '<p style="color:#888;font-size:13px;margin:8px 0 0;">Nessuna notizia nelle ultime 24h.</p>'
        else:
            rows = ""
            for a in articles:
                rows += f"""
                <tr>
                  <td style="padding:10px 0;border-bottom:1px solid #f0f0f0;">
                    <a href="{a['link']}" style="color:#1a1a1a;font-weight:600;font-size:14px;text-decoration:none;line-height:1.4;">{a['title']}</a>
                    <div style="margin-top:4px;font-size:12px;color:#888;">{a['source']} &middot; {a['published']}</div>
                  </td>
                </tr>"""
            articles_html = f'<table width="100%" cellpadding="0" cellspacing="0">{rows}</table>'

        company_blocks += f"""
        <div style="background:#fff;border-radius:10px;padding:20px 24px;margin-bottom:16px;border:1px solid #e8e8e8;">
          <div style="display:flex;align-items:center;margin-bottom:12px;">
            <div>
              <div style="font-size:16px;font-weight:700;color:#111;letter-spacing:-0.3px;">{company}</div>
              <div style="font-size:11px;color:#aaa;text-transform:uppercase;letter-spacing:0.5px;margin-top:2px;">{sector}</div>
            </div>
          </div>
          {articles_html}
        </div>"""

    total_articles = sum(len(i["articles"]) for i in companies_news)
    covered = sum(1 for i in companies_news if i["articles"])

    return f"""<!DOCTYPE html>
<html lang="it">
<head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head>
<body style="margin:0;padding:0;background:#f5f5f5;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;">
  <div style="max-width:640px;margin:0 auto;padding:24px 16px;">

    <!-- Header -->
    <div style="background:#111;border-radius:12px;padding:28px 32px;margin-bottom:20px;">
      <div style="font-size:11px;color:#666;text-transform:uppercase;letter-spacing:1px;">Portfolio Monitor</div>
      <div style="font-size:26px;font-weight:700;color:#fff;margin-top:6px;letter-spacing:-0.5px;">Rassegna Stampa</div>
      <div style="font-size:13px;color:#888;margin-top:4px;">{today}</div>
      <div style="margin-top:16px;display:flex;gap:20px;">
        <div style="background:#222;border-radius:8px;padding:10px 16px;">
          <div style="font-size:20px;font-weight:700;color:#fff;">{total_articles}</div>
          <div style="font-size:11px;color:#888;margin-top:2px;">notizie trovate</div>
        </div>
        <div style="background:#222;border-radius:8px;padding:10px 16px;">
          <div style="font-size:20px;font-weight:700;color:#fff;">{covered}/{len(companies_news)}</div>
          <div style="font-size:11px;color:#888;margin-top:2px;">companies coperte</div>
        </div>
      </div>
    </div>

    <!-- Company blocks -->
    {company_blocks}

    <!-- Footer -->
    <div style="text-align:center;padding:16px;font-size:11px;color:#bbb;">
      Generato automaticamente · {datetime.now().strftime("%d/%m/%Y %H:%M")}
    </div>
  </div>
</body>
</html>"""


def send_email(html: str):
    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"📰 Rassegna Stampa — {datetime.now().strftime('%d/%m/%Y')}"
    msg["From"]    = GMAIL_USER
    msg["To"]      = RECIPIENT
    msg.attach(MIMEText(html, "html"))

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(GMAIL_USER, GMAIL_PASS)
        server.sendmail(GMAIL_USER, RECIPIENT, msg.as_string())
    print(f"✅ Email inviata a {RECIPIENT}")


def main():
    companies = load_companies(COMPANIES_CSV)
    print(f"📋 {len(companies)} companies caricate")

    companies_news = []
    for c in companies:
        name    = c["name"]
        sector  = c.get("sector", "")
        lang    = c.get("lang", "it")
        # Combine company name + optional extra keywords from CSV
        query   = f"{name} {c.get('keywords', '')}".strip()

        print(f"  🔍 {name}...", end=" ", flush=True)
        articles = fetch_news(query, lang=lang)
        print(f"{len(articles)} articoli")

        companies_news.append({"company": name, "sector": sector, "articles": articles})

    html = build_html(companies_news)
    send_email(html)


if __name__ == "__main__":
    main()
