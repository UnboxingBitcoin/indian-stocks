import json, urllib.request, yfinance as yf
from yfinance import EquityQuery as Q
print("yfinance", yf.__version__)
for ex in ("BSE", "BOM"):
    try:
        q = Q("and", [Q("eq", ["exchange", ex]), Q("gte", ["intradaymarketcap", 1e10])])
        r = yf.screen(q, size=250, offset=0, sortField="intradaymarketcap", sortAsc=False)
        qs = r.get("quotes", [])
        print(ex, "total", r.get("total"), "got", len(qs))
        for x in qs[:8]: print(" ", x.get("symbol"), x.get("longName") or x.get("shortName"), x.get("marketCap"))
    except Exception as e:
        print(ex, "fail", e)
# BSE API with a cookie warm-up
try:
    import http.cookiejar
    cj = http.cookiejar.CookieJar(); op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    ua = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36"}
    op.open(urllib.request.Request("https://www.bseindia.com/", headers=ua), timeout=30).read()
    r = op.open(urllib.request.Request("https://api.bseindia.com/BseIndiaAPI/api/ListofScripData/w?Group=&Scripcode=&industry=&segment=Equity&status=Active", headers={**ua, "Referer": "https://www.bseindia.com/"}), timeout=60).read()
    print("BSE api ok", len(r))
except Exception as e:
    print("BSE api fail", e)
