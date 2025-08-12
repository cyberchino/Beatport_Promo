import hashlib, json, os, re, time
from datetime import datetime, timezone
from pathlib import Path

import requests
from bs4 import BeautifulSoup
from twilio.rest import Client
from email.message import EmailMessage
import smtplib

CACHE_FILE = Path("seen_promos.json")
URLS_FILE = Path("urls_seed.txt")

KEYWORDS = re.compile(
    r"(?:\b\d{1,2}%\s*off\b|\bdiscount\b|\bsale\b|\bpromo(?:\s*code)?\b|\bcoupon\b|\bblack\s*friday\b|\bcyber\s*week(?:end)?\b)",
    re.IGNORECASE,
)

HEADERS = {"User-Agent": "beatport-promo-watch/1.0 (+repo)"}
TIMEOUT = 20

def load_urls():
    with open(URLS_FILE, "r", encoding="utf-8") as f:
        return [u.strip() for u in f if u.strip() and not u.strip().startswith("#")]

def load_cache():
    if CACHE_FILE.exists():
        return json.loads(CACHE_FILE.read_text())
    return {}

def save_cache(cache):
    CACHE_FILE.write_text(json.dumps(cache, indent=2, ensure_ascii=False))

def fetch(url):
    r = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
    r.raise_for_status()
    return r.text

def extract_text(html):
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    text = " ".join(soup.get_text(separator=" ").split())
    title = soup.title.get_text(strip=True) if soup.title else ""
    return title, text[:500000]

def hash_hit(url, snippet):
    h = hashlib.sha256((url + "|" + snippet).encode("utf-8")).hexdigest()
    return h[:16]

def find_hits(text):
    hits = []
    for m in KEYWORDS.finditer(text):
        start = max(0, m.start() - 80)
        end = min(len(text), m.end() + 120)
        snippet = text[start:end]
        hits.append(snippet)
    return hits

def send_email(subject, body):
    email_to = os.environ["EMAIL_TO"]
    email_from = os.environ["GMAIL_USER"]
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = email_from
    msg["To"] = email_to
    msg.set_content(body)

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as s:
        s.login(os.environ["GMAIL_USER"], os.environ["GMAIL_APP_PASSWORD"])
        s.send_message(msg)

def send_sms(body):
    sid = os.environ["TWILIO_ACCOUNT_SID"]
    token = os.environ["TWILIO_AUTH_TOKEN"]
    client = Client(sid, token)
    client.messages.create(
        body=body,
        from_=os.environ["TWILIO_FROM"],
        to=os.environ["SMS_TO"],
    )

def notify(title, url, snippet):
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    subject = f"[Beatport Promo?] {title or url}"
    body = f"{subject}\nTime: {ts}\nURL: {url}\n\nSnippet:\n...{snippet}..."
    try:
        send_email(subject, body)
    except Exception as e:
        print("Email error:", e)
    sms = f"Beatport promo? {title or ''} {url}"
    try:
        send_sms(sms[:1500])
    except Exception as e:
        print("SMS error:", e)

def main():
    urls = load_urls()
    cache = load_cache()

    any_new = False
    for url in urls:
        try:
            html = fetch(url)
            title, text = extract_text(html)
            hits = find_hits(text)
            for snippet in hits:
                h = hash_hit(url, snippet)
                if h not in cache:
                    cache[h] = {
                        "url": url,
                        "title": title,
                        "snippet": snippet[:280],
                        "first_seen": datetime.now(timezone.utc).isoformat(),
                    }
                    notify(title, url, snippet)
                    any_new = True
            time.sleep(2)  # politeness
        except Exception as e:
            print("Fetch/parsing error for", url, "->", e)

    if any_new:
        save_cache(cache)
    else:
        print("No new promos found.")

if __name__ == "__main__":
    main()
