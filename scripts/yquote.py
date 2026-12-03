"""Yahoo Finance batch quotes (needs a cookie + crumb). Shared by the nightly build and the alert watcher."""
import http.cookiejar, json, time, urllib.parse, urllib.request

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36"
_jar = http.cookiejar.CookieJar()
_web = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(_jar))
_crumb = None
FIELDS = "regularMarketPrice,regularMarketChangePercent,regularMarketDayHigh,regularMarketDayLow,regularMarketTime,marketCap,trailingPE"


def _get(url, timeout=30):
    return _web.open(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=timeout).read()


def _new_crumb():
    global _crumb
    try:
        _get("https://fc.yahoo.com", 15)
    except Exception:
        pass  # answers 404 but sets the cookie
    _crumb = _get("https://query2.finance.yahoo.com/v1/test/getcrumb").decode().strip()


def quotes(tickers, fields=FIELDS, chunk=150, pause=0.3):
    """{ticker: raw Yahoo quote dict}"""
    out = {}
    if _crumb is None:
        _new_crumb()
    for i in range(0, len(tickers), chunk):
        part = tickers[i:i + chunk]
        for attempt in range(2):
            try:
                url = ("https://query2.finance.yahoo.com/v7/finance/quote?fields=" + fields + "&symbols="
                       + urllib.parse.quote(",".join(part)) + "&crumb=" + urllib.parse.quote(_crumb))
                for q in json.loads(_get(url))["quoteResponse"]["result"]:
                    out[q["symbol"]] = q
                break
            except Exception as e:
                if attempt == 0:
                    try:
                        _new_crumb()
                    except Exception:
                        pass
                else:
                    print("quote error", e, flush=True)
        time.sleep(pause)
    return out
