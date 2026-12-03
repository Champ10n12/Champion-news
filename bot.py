import os, re, json, requests, feedparser

TOKEN = os.environ["BOT_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]

FEEDS = {
    "Economic Times": "https://economictimes.indiatimes.com/markets/rssfeeds/1977021501.cms",
    "Moneycontrol": "https://www.moneycontrol.com/rss/business.xml",
    "Livemint": "https://www.livemint.com/rss/markets",
    "Business Standard": "https://www.business-standard.com/rss/markets-106.rss",
}

KEYWORDS = ["merger", "demerger", "amalgamation", "bonus", "split",
            "sub-division", "dividend", "buyback", "record date", "acquisition"]

SENT_FILE = "sent.json"
MAX_PER_RUN = 15

def load_sent():
    try:
        with open(SENT_FILE) as f:
            return json.load(f)
    except Exception:
        return []

def send(text):
    r = requests.post(
        f"https://api.telegram.org/bot{TOKEN}/sendMessage",
        data={"chat_id": CHAT_ID, "text": text, "disable_web_page_preview": True},
        timeout=20,
    )
    print("Telegram:", r.status_code)
    return r.ok

sent_list = load_sent()
sent = set(sent_list)
count = 0

for source, url in FEEDS.items():
    try:
        feed = feedparser.parse(url, agent="Mozilla/5.0")
    except Exception as e:
        print(source, "failed:", e)
        continue
    for item in feed.entries:
        if count >= MAX_PER_RUN:
            break
        link = item.get("link", "")
        title = item.get("title", "")
        text = title + " " + item.get("summary", "")
        if not link or link in sent:
            continue
        hits = [k for k in KEYWORDS
                if re.search(r"\b" + re.escape(k) + r"\b", text, re.I)]
        if not hits:
            continue
        msg = f"ALERT: {', '.join(hits).upper()}\n\n{title}\n\nSource: {source}\n{link}"
        if send(msg):
            sent_list.append(link)
            sent.add(link)
            count += 1

with open(SENT_FILE, "w") as f:
    json.dump(sent_list[-2000:], f)

print("Alerts sent:", count)
