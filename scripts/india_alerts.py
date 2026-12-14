"""India Gann primary-cube alerts during NSE market hours.

Every POLL_S seconds it reads Yahoo quotes (price, day high, day low) for every stock in the nightly
meta.json (all NSE + BSE-only + indices with a Yahoo ticker) and sends an ntfy alert when the price
range since the last poll comes within 0.2% of a primary cube line (n³; n³/10 for stocks under Rs 100).
After alerting, a stock-line stays quiet until price moves 1% away and returns. Stocks >= Rs 2,000 cr and >= Rs 20, plus indices.
It also sends the price alerts you set on the chart (scripts/chart_alerts.py)."""
import datetime as dt, json, math, os, sys, time, urllib.parse, urllib.request, http.cookiejar
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chart_alerts import ChartAlerts   # your own price alerts from the chart (the + and the bell)

TOPIC = os.environ.get("NTFY_TOPIC", "").strip()
RUN_MIN = int(os.environ.get("RUN_MIN", "330"))
COOLDOWN_MIN, POLL_S, CHEAP = 10, 60, 100
REARM = 0.01             # after alerting, a stock-line stays quiet until price moves 1% away and comes back
MIN_MCAP_CR = 2000       # only stocks worth Rs 2,000 crore or more (indices always included)
MIN_PRICE = 20           # skip penny stocks under Rs 20
NEAR = 0.002             # alert when price comes within 0.2% of a primary cube line
# Indices that also get secondary (n³/10) and tertiary (n³/100) cube alerts, each with its own band
FULL_TIERS = {"^NSEI": "NIFTY 50"}
TIER_NEAR = [("Primary cube", 1, 0.0025), ("Secondary cube", 10, 0.0011), ("Tertiary cube", 100, 0.0005)]
BUNDLE_OVER = 5          # 5 or fewer touches in the same minute arrive as separate alerts
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
OPEN, CLOSE = dt.time(9, 15), dt.time(15, 30)
DATA = "https://raw.githubusercontent.com/UnboxingBitcoin/indian-stocks/data/"
STATE = "state.json"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36"
SITE = "https://unboxingbitcoin.github.io/indian-stocks/"

jar = http.cookiejar.CookieJar()
web = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
crumb = None
LIVE = {}            # ticker -> [price, change, mcap Rs cr, P/E, market time]; published for the web page
LIVE_EVERY = 180     # seconds between pushes of live.json


def fetch(url, timeout=30):
    return web.open(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=timeout).read()


def get_crumb():
    global crumb
    try:
        fetch("https://fc.yahoo.com", 15)
    except Exception:
        pass  # this page answers 404 but still sets the cookie
    crumb = fetch("https://query2.finance.yahoo.com/v1/test/getcrumb").decode().strip()


def quotes(tickers):
    """{ticker: (price, dayLow, dayHigh, marketTime)} from Yahoo's batch quote endpoint."""
    out = {}
    if crumb is None:
        get_crumb()
    for i in range(0, len(tickers), 150):
        part = tickers[i:i + 150]
        url = ("https://query2.finance.yahoo.com/v7/finance/quote?fields=regularMarketPrice,regularMarketDayHigh,"
               "regularMarketDayLow,regularMarketTime,marketCap,trailingPE,regularMarketChangePercent&symbols=" + urllib.parse.quote(",".join(part)) + "&crumb=" + urllib.parse.quote(crumb))
        for attempt in range(2):
            try:
                res = json.loads(fetch(url))["quoteResponse"]["result"]
                for q in res:
                    p, lo, hi = q.get("regularMarketPrice"), q.get("regularMarketDayLow"), q.get("regularMarketDayHigh")
                    if p and lo and hi:
                        out[q["symbol"]] = (float(p), float(lo), float(hi), int(q.get("regularMarketTime") or 0),
                                            float(q.get("marketCap") or 0))
                        LIVE[q["symbol"]] = [round(float(p), 2), round((q.get("regularMarketChangePercent") or 0) / 100, 5),
                                             round((q.get("marketCap") or 0) / 1e7) or None,
                                             round(q["trailingPE"], 1) if q.get("trailingPE") else None, int(q.get("regularMarketTime") or 0)]
                break
            except Exception as e:
                if attempt == 0:
                    get_crumb()
                else:
                    print("quote error", e, flush=True)
        time.sleep(0.3)
    return out


def universe():
    m = json.loads(urllib.request.urlopen(DATA + "meta.json", timeout=60).read())
    u = {}
    for r in m["rows"]:
        sym, name = r[0], r[1]
        u[sym + (".BO" if name.endswith("(BSE)") else ".NS")] = (sym, name)
    for r in m.get("idx", []):
        if r[7] not in ("NSE", "EQW"):
            u[r[7]] = (r[1], "Index " + r[1])
    return u


def primary_between(lo, hi, price):
    d = 10 if price < CHEAP else 1
    out, n = [], max(1, math.ceil((lo * d) ** (1 / 3) - 1e-9))
    while n ** 3 / d <= hi:
        if n ** 3 / d >= lo:
            out.append((n, d, n ** 3 / d))
        n += 1
    return out


def push(title, body, prio="default", tags="cube"):
    req = urllib.request.Request(f"https://ntfy.sh/{TOPIC}", data=body.encode(),
                                 headers={"Title": title, "Priority": prio, "Tags": tags, "Click": SITE})
    urllib.request.urlopen(req, timeout=20).read()


def publish_live(u):
    """Push current prices, market cap and P/E for every stock to the 'live' branch (read by the web page)."""
    import subprocess
    tok, repo = os.environ.get("GH_TOKEN"), os.environ.get("GITHUB_REPOSITORY")
    if not tok or not repo or not LIVE:
        return
    d = "/tmp/live"
    os.makedirs(d, exist_ok=True)
    data = {"ts": int(time.time()), "q": {u[tk][0]: v for tk, v in LIVE.items() if tk in u}}
    json.dump(data, open(os.path.join(d, "live.json"), "w"), separators=(",", ":"))
    cmd = (f"cd {d} && rm -rf .git && git init -q -b live && git add live.json && "
           f"git -c user.name=gann-bot -c user.email=gann-bot@users.noreply.github.com commit -qm live && "
           f"git push -fq https://x-access-token:{tok}@github.com/{repo}.git live")
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if r.returncode:
        print("live push failed", r.stderr[-200:], flush=True)


def main():
    if not TOPIC:
        print("NTFY_TOPIC secret not set yet; nothing to do")
        return
    st = json.load(open(STATE)) if os.path.exists(STATE) else {}
    today = dt.datetime.now(IST).date().isoformat()
    if st.get("day") != today or any(isinstance(v, list) for v in st.get("sent", {}).values()):
        st = {"day": today, "seen": {}, "sent": {}}
    seen, sent = st["seen"], st["sent"]  # seen: ticker -> [price, low, high]
    u = universe()
    tickers = sorted(u)
    print("watching", len(tickers), flush=True)
    end = time.time() + RUN_MIN * 60
    chart = ChartAlerts(TOPIC)
    chart_th = chart.start(end)
    closed_today = None
    last_live = 0
    while time.time() < end:
        if dt.datetime.now(IST).date().isoformat() != today:  # new day: reset per-day state
            today = dt.datetime.now(IST).date().isoformat()
            seen, sent = {}, {}
        now = dt.datetime.now(IST)
        if now.weekday() >= 5 or now.time() > CLOSE or now.time() < OPEN or closed_today == now.date():
            # market shut: keep this watcher alive (sleeping) so the chain never depends on GitHub's schedule
            time.sleep(60)
            continue
        t0 = time.time()
        q = quotes(tickers)
        fresh = sum(1 for v in q.values() if dt.datetime.fromtimestamp(v[3], IST).date() == now.date())
        if fresh < 50 and now.time() > dt.time(9, 40):
            print("no trading today (holiday?)", flush=True)
            closed_today = now.date()
            continue
        try:
            chart.yahoo(q, now)
        except Exception as e:
            print("chart alert yahoo error", e, flush=True)
        hits = []
        for tk, (p, lo, hi, mt, mc) in q.items():
            if dt.datetime.fromtimestamp(mt, IST).date() != now.date():
                continue
            is_index = u[tk][1].startswith("Index ")
            if not is_index and (p < MIN_PRICE or mc < MIN_MCAP_CR * 1e7):
                continue
            prev = seen.get(tk)
            if prev is None:  # first look today: just record, no catch-up alerts for earlier touches
                seen[tk] = [p, lo, hi]
                continue
            else:
                pp, plo, phi = prev
                ranges = [(min(pp, p), max(pp, p))]
                if hi > phi:
                    ranges.append((phi, hi))
                if lo < plo:
                    ranges.append((lo, plo))
            seen[tk] = [p, lo, hi]
            for a, b in ranges:
                if tk in FULL_TIERS:
                    found = []
                    for tname, td, band in TIER_NEAR:
                        n = max(1, math.ceil((a / (1 + band) * td) ** (1 / 3) - 1e-9))
                        while n ** 3 / td <= b / (1 - band):
                            lvl = n ** 3 / td
                            if lvl * (1 - band) <= b and lvl * (1 + band) >= a:
                                found.append((n, td, lvl, tname, band))
                            n += 1
                else:
                    found = [(n, d, lvl, "Primary cube", NEAR) for n, d, lvl in primary_between(a / (1 + NEAR), b / (1 - NEAR), p)]
                for n, d, lvl, tname, band in found:
                    key = f"{tk}|{n}|{d}"
                    if key not in sent:
                        sent[key] = lvl
                        hits.append((FULL_TIERS.get(tk, u[tk][0]), u[tk][1], n, d, lvl, p, 1, tname, band))
            # re-arm lines this stock has moved 1% away from (after this poll's hits, so a fast swing
            # through a line doesn't alert twice)
            hit_now = {f"{tk}|{h[2]}|{h[3]}" for h in hits}
            for key in [k for k, lv in sent.items() if k.startswith(tk + "|") and abs(p / lv - 1) > REARM and k not in hit_now]:
                del sent[key]
        if hits:
            try:
                if len(hits) <= BUNDLE_OVER:
                    for sym, name, n, d, lvl, p, k, tname, band in hits:
                        lab = f"{n}³" + (f"/{d}" if d > 1 else "")
                        push(f"{sym} near {tname.lower()} {lvl:,.2f}",
                             f"{name}: price {p:,.2f} is within {band:.2%} of {lab} = {lvl:,.2f} ({p / lvl - 1:+.2%}) at {now:%H:%M} IST.",
                             "high" if tname.startswith("Primary") else "default", "rotating_light" if tname.startswith("Primary") else "large_blue_diamond")
                else:
                    lines = [f"{s} {lvl:,.2f} ({n}³{'/' + str(d) if d > 1 else ''}) · now {p:,.2f}" for s, _, n, d, lvl, p, k, tname, band in hits]
                    push(f"{len(hits)} stocks near primary cubes", "\n".join(lines[:40]) + (f"\n+{len(lines) - 40} more" if len(lines) > 40 else ""),
                         "high", "rotating_light")
                print(now.strftime("%H:%M"), "alerts", [(h[0], round(h[4], 2)) for h in hits], flush=True)
            except Exception as e:
                print("push error", e, flush=True)
        json.dump({"day": today, "seen": seen, "sent": sent}, open(STATE, "w"))  # saved each poll
        if time.time() - last_live >= LIVE_EVERY:
            publish_live(u)
            last_live = time.time()
        print(now.strftime("%H:%M:%S"), "quotes", len(q), "fresh", fresh, "took", round(time.time() - t0, 1), flush=True)
        time.sleep(max(5, POLL_S - (time.time() - t0)))
    chart_th.join(timeout=60)


if __name__ == "__main__":
    main()
