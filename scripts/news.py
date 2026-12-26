"""Headlines for the India Gann News tab (Dec 26, owner: "Build same news thing for india too. Many parts: Market news, like orders
company getting, results; Macro; Geopolitics india; Economic news").
Reads public RSS feeds (Indian business sites and Google News India searches) and BSE order filings, keeps headlines from the last 7 days, tags each by its
words (ord orders, res results, mkt markets, mac macro, eco economy, geo geopolitics) and writes news.json:
{"asof": ISO time, "feeds": {feed: count}, "items": [{"t": title, "u": link, "s": source, "d": unix time, "k": [topics]}]}.
Usage: python scripts/news.py OUT_DIR [PREVIOUS_news.json]   (a source that fails keeps its headlines from the previous file)."""
import json, os, re, sys, time, html, urllib.request, urllib.parse, urllib.error
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from datetime import datetime, timezone, timedelta

FEEDS = [  # (source, feed, default topic, domain: if the site refuses us, a Google News search of that domain stands in)
    ("Economic Times", "https://economictimes.indiatimes.com/markets/rssfeeds/1977021501.cms", "mkt", "economictimes.indiatimes.com"),
    ("Economic Times", "https://economictimes.indiatimes.com/news/economy/rssfeeds/1373380680.cms", "eco", "economictimes.indiatimes.com"),
    ("Moneycontrol", "https://www.moneycontrol.com/rss/marketreports.xml", "mkt", "moneycontrol.com"),
    ("Moneycontrol", "https://www.moneycontrol.com/rss/results.xml", "res", "moneycontrol.com"),
    ("Moneycontrol", "https://www.moneycontrol.com/rss/economy.xml", "eco", "moneycontrol.com"),
    ("Mint", "https://www.livemint.com/rss/markets", "mkt", "livemint.com"),
    ("Mint", "https://www.livemint.com/rss/economy", "eco", "livemint.com"),
    ("Business Standard", "https://www.business-standard.com/rss/markets-106.rss", "mkt", "business-standard.com"),
    ("Business Standard", "https://www.business-standard.com/rss/economy-102.rss", "eco", "business-standard.com"),
    ("BusinessLine", "https://www.thehindubusinessline.com/markets/feeder/default.rss", "mkt", "thehindubusinessline.com"),
]
GOOGLE = [  # Google News (India edition) searches; kept only from the publishers in MAJOR
    "\"bags order\" OR \"wins order\" OR \"secures order\" OR \"order worth\" OR \"bags contract\" OR \"order inflow\"",
    "crore order OR contract shares surge OR jump",
    "\"Q3 results\" OR \"quarterly results\" OR \"net profit\" India",
    "RBI OR inflation OR GDP OR rupee OR \"repo rate\" OR \"fiscal deficit\" India",
    "India China OR India Pakistan OR India tariff OR India geopolitics OR \"trade deal\" India",
]
def gurl(q, days=7): return "https://news.google.com/rss/search?" + urllib.parse.urlencode({"q": f"{q} when:{days}d", "hl": "en-IN", "gl": "IN", "ceid": "IN:en"})
MAJOR = {s.lower() for s in """Reuters|Bloomberg|Bloomberg.com|The Economic Times|Economic Times|ET Now|ETMarkets|Moneycontrol|Moneycontrol.com|Mint|Livemint|
Business Standard|The Hindu BusinessLine|BusinessLine|The Hindu|Hindustan Times|The Indian Express|Indian Express|Financial Express|The Financial Express|
NDTV Profit|NDTV|CNBC TV18|CNBCTV18|cnbctv18.com|Business Today|India Today|The Times of India|Times of India|Zee Business|Fortune India|Forbes India|
Outlook Business|BusinessWorld|Deccan Herald|The Print|ThePrint|Firstpost|WION|Press Trust of India|PTI|Reuters India|Bloomberg Quint|BQ Prime|
Financial Times|The Wall Street Journal|WSJ|CNBC|Al Jazeera|BBC|South China Morning Post|Nikkei Asia|The Economist|Associated Press|AP News""".replace("\n", "").split("|")}

ALIAS = {"the economic times": "Economic Times", "etmarkets": "Economic Times", "livemint": "Mint", "moneycontrol.com": "Moneycontrol",
         "the hindu businessline": "BusinessLine", "cnbctv18": "CNBC TV18", "cnbctv18.com": "CNBC TV18", "the financial express": "Financial Express",
         "bloomberg.com": "Bloomberg", "the times of india": "Times of India", "the indian express": "Indian Express", "theprint": "The Print"}

TAGS = {  # a headline can carry several topics
    "ord": r"\b(?:receives?|received|gets|got|bags?|bagged|wins?|won|secures?|secured|clinches|clinched|lands|landed|grabs|bagging|winning|securing)\b[^.;]{0,45}?\b(?:orders?|contracts?|projects?|tenders?|LoAs?)\b|crore (?:order|contract)|orders? (?:worth|inflow|book|win|from|valued)|letter of (?:award|intent)|\bl1 bidder|lowest bidder|work order|purchase order|\border wins?\b",
    "res": r"\bq[1-4]\b|quarterly|\bresults?\b|net profit|profit (?:rises|falls|jumps|surges|drops|declines|grows|up|down)|\bpat\b|\bebitda\b|earnings|revenue (?:rises|falls|grows|up|down)|\byoy\b|year-on-year|beats estimates|misses estimates",
    "mkt": r"sensex|nifty|\bstocks?\b|\bshares?\b|\bipo\b|\bsebi\b|\bfiis?\b|\bdiis?\b|\bfpis?\b|block deal|smallcap|midcap|largecap|target price|brokerage|\bnse\b|\bbse\b|dalal street|market cap|\brally\b|sell-off|f&o|mutual funds?",
    "mac": r"\brbi\b|repo rate|inflation|\bcpi\b|\bwpi\b|\bgdp\b|rupee|bond yields?|fiscal deficit|current account|forex reserves?|interest rates?|monetary policy|\biip\b|\bpmi\b|the fed\b|fed rate|crude oil|liquidity|\bmpc\b",
    "eco": r"econom|budget|\bgst\b|\btax(?:es)?\b|exports?|imports?|trade deficit|manufacturing|ministry|finance minister|sitharaman|niti aayog|\bpli\b|infrastructure|\bjobs\b|employment|unemployment|\bcapex\b|disinvestment|industrial output|core sector|e-way bill",
    "geo": r"china|pakistan|tariffs?|trump|\bwar\b|border|sanctions?|russia|ukraine|middle east|israel|\biran\b|gaza|geopolit|trade deal|trade talks|bilateral|\bg20\b|brics|\bquad\b|diplomat|\bus-india|india-us|bangladesh|nepal|sri lanka|maldives|red sea|strait of hormuz|opec",
}
TAGRE = {k: re.compile(v, re.I) for k, v in TAGS.items()}
# daily price lists and buy tips are not headlines
JUNK = re.compile(r"(?:gold|silver|petrol|diesel|lpg)(?: and \w+)? (?:rate|price)s? today|today.s (?:gold|silver|petrol|diesel) (?:rate|price)|stocks? to buy|shares? to buy|stock recommendations?|buy or sell|stocks? picks?|horoscope|lottery|\bquiz\b|word of the day", re.I)
UA = "Mozilla/5.0 (compatible; IndiaGannNews/1.0)"

def fetch(url, tries=3):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/rss+xml, application/xml, text/xml, */*"})
    for n in range(tries):
        if "news.google.com" in url: time.sleep(1.5)  # Google News refuses quick bursts now and then
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (401, 403, 404, 410) or n == tries - 1: raise
            time.sleep(4 * (n + 1))
        except OSError:
            if n == tries - 1: raise
            time.sleep(4 * (n + 1))

def text(el, *names):
    for n in names:
        x = el.find(n)
        if x is not None:
            v = (x.text or x.get("href") or "").strip()
            if v: return v
    return ""

def when(s):
    if not s: return None
    try: return int(parsedate_to_datetime(s).timestamp())
    except Exception: pass
    try: return int(datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp())
    except Exception: return None

def clean(t):
    t = html.unescape(re.sub(r"<[^>]+>", "", t or "")).strip()
    return re.sub(r"\s+", " ", t)

def parse(raw, source, google=False):
    try: root = ET.fromstring(raw)
    except ET.ParseError:  # some feeds now and then carry a bare "&" or control characters: tidy and try once more
        t = raw.decode("utf-8", "replace")
        t = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", t)
        t = re.sub(r"&(?!(?:[a-zA-Z]+|#\d+|#x[0-9a-fA-F]+);)", "&amp;", t)
        root = ET.fromstring(t.encode("utf-8"))
    A = "{http://www.w3.org/2005/Atom}"
    items = root.findall(".//item") or root.findall(f".//{A}entry")
    out = []
    for it in items:
        t = clean(text(it, "title", f"{A}title"))
        u = text(it, "link", f"{A}link")
        if not u:
            l = it.find(f"{A}link"); u = l.get("href", "") if l is not None else ""
        d = when(text(it, "pubDate", f"{A}published", f"{A}updated", "{http://purl.org/dc/elements/1.1/}date"))
        s = source
        if google:
            src = it.find("source")
            if src is not None and (src.text or "").strip(): s = src.text.strip()
            t = re.sub(r"\s*-\s+" + re.escape(s) + r"$", "", t)
        t = t.strip(" -|")
        if len(t) < 15 or not u.startswith(("https://", "http://")) or not d: continue
        out.append({"t": t[:220], "u": u, "s": s[:40], "d": d})
    return out

def tag(it, default=None):
    k = [n for n, r in TAGRE.items() if r.search(it["t"])]
    if default and not k: k.append(default)
    return k

# ---- BSE company filings: orders (Dec 26, owner said "Yes" to adding exchange filings to the Orders chip) ----
BSE_API = "https://api.bseindia.com/BseIndiaAPI/api/AnnSubCategoryGetData/w"
BSE_HDR = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
           "Accept": "application/json, text/plain, */*", "Referer": "https://www.bseindia.com/", "Origin": "https://www.bseindia.com"}
ORDER_SUB = re.compile(r"award of order|receipt of order|bagging|order win|letter of award", re.I)
IST = timezone(timedelta(hours=5, minutes=30))

def bse_get(params):
    req = urllib.request.Request(BSE_API + "?" + urllib.parse.urlencode(params), headers=BSE_HDR)
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode("utf-8", "replace"))

def bse_item(r):
    sub = (r.get("SUBCATNAME") or "") + " " + (r.get("NEWSSUB") or "")
    if not ORDER_SUB.search(sub): return None
    name = clean(r.get("SLONGNAME") or "").replace(" Ltd.", " Ltd").replace(" Limited", " Ltd")
    head = clean(r.get("HEADLINE") or r.get("NEWSSUB") or "")
    head = re.sub(r"^(?:intimation|disclosure|announcement)\s+(?:under|of|regarding)\s+regulation\s*30[^-:]*[-:]\s*", "", head, flags=re.I)
    if not name or len(head) < 8: return None
    t = f"{name}: {head}"
    if len(t) > 200: t = t[:197].rsplit(" ", 1)[0] + "…"
    att = (r.get("ATTACHMENTNAME") or "").strip()
    u = ("https://www.bseindia.com/xml-data/corpfiling/AttachLive/" + urllib.parse.quote(att)) if att else "https://www.bseindia.com/corporates/ann.html"
    try: d = int(datetime.fromisoformat((r.get("NEWS_DT") or r.get("DT_TM") or "")[:19]).replace(tzinfo=IST).timestamp())
    except Exception: return None
    return {"t": t, "u": u, "s": "BSE filing", "d": d, "k": ["ord"]}

def bse_orders(days=7, pages=8):
    """Order filings of the last few days. First asks BSE for the order sub-category only; if that gives nothing, reads the
    "Company Update" category and keeps the order ones."""
    today = datetime.now(IST); frm = (today - timedelta(days=days)).strftime("%Y%m%d"); to = today.strftime("%Y%m%d")
    base = {"strPrevDate": frm, "strScrip": "", "strSearch": "P", "strToDate": to, "strType": "C"}
    out, seen_sub = [], {}
    for cat, sub in (("Company Update", "Award of Order / Receipt of Order"), ("Company Update", "-1")):
        for pg in range(1, pages + 1):
            data = bse_get(dict(base, pageno=pg, strCat=cat, subcategory=sub))
            rows = data.get("Table") or []
            for r in rows:
                n = r.get("SUBCATNAME") or "?"; seen_sub[n] = seen_sub.get(n, 0) + 1
                it = bse_item(r)
                if it: out.append(it)
            if len(rows) < 50: break
            time.sleep(0.5)
        if out: break
    print("BSE sub-categories seen:", json.dumps(dict(sorted(seen_sub.items(), key=lambda x: -x[1])[:12])))
    return out

def norm(t): return re.sub(r"[^a-z0-9]+", " ", t.lower()).strip()[:90]

def main(out_dir, prev_path=None):
    prev = []
    if prev_path and os.path.exists(prev_path):
        try: prev = json.load(open(prev_path)).get("items", [])
        except Exception: prev = []
    now = int(time.time()); cutoff = now - 7 * 86400
    got, feeds, failed = [], {}, []
    jobs = [(n, u, False, d, dom) for n, u, d, dom in FEEDS] + [("Google News", gurl(q), True, None, None) for q in GOOGLE]
    via = set()
    for name, url, google, default, dom in jobs:
        label = f"{name} ({default})"
        if google: label = "Google News: " + urllib.parse.unquote_plus(url.split("q=")[1].split("&")[0]).replace(" when:7d", "")[:60]
        try:
            items = parse(fetch(url), name, google)
            if google: items = [dict(i, s=ALIAS.get(i["s"].lower(), i["s"])) for i in items if i["s"].lower() in MAJOR]
        except Exception as e:
            items = []
            if dom and dom not in via:  # the site refused us: read its headlines through Google News instead, once per site
                via.add(dom)
                try:
                    items = [dict(i, s=name) for i in parse(fetch(gurl("site:" + dom, 3)), name, True)]
                    label += " (via Google News)"; default = None
                except Exception: items = []
            if not items: failed.append(f"{name}: {type(e).__name__}")
        for it in items: it["k"] = tag(it, default)
        got += items; feeds[label] = feeds.get(label, 0) + len(items)
    try:
        b = bse_orders(); got += b; feeds["BSE order filings"] = len(b)
    except Exception as e:
        feeds["BSE order filings"] = 0; failed.append(f"BSE filing: {type(e).__name__}")
        if isinstance(e, urllib.error.HTTPError):
            try: body = e.read()[:300]
            except Exception: body = b""
            print("BSE refused:", e.code, e.reason, e.headers.get("Server"), body)
    if failed:  # keep what a failed feed had last time
        names = {f.split(":")[0] for f in failed}
        got += [p for p in prev if p.get("s") in names]
    seen, items = set(), []
    for it in sorted(got, key=lambda x: -x["d"]):
        if it["d"] < cutoff or it["d"] > now + 3600: continue
        if not it.get("k"): continue  # Google results that match none of the topics
        if JUNK.search(it["t"]): continue
        n = norm(it["t"])
        if n in seen: continue
        seen.add(n); items.append(it)
    items = items[:400]
    os.makedirs(out_dir, exist_ok=True)
    doc = {"asof": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "feeds": feeds, "items": items}
    json.dump(doc, open(os.path.join(out_dir, "news.json"), "w"), ensure_ascii=False, separators=(",", ":"))
    print(json.dumps(feeds, indent=1)); print("kept", len(items), "failed", failed)
    if not items: sys.exit("no headlines at all")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
