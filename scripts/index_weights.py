"""Company weights for the Sectors page (Markets › Sectors): Nifty Bank, Nifty 500, Nifty Midcap 150 and Nifty Smallcap 250.
Dec 27, the user chose "Use the filings": each company's free float is the shares outside its promoter holding, as in its latest
quarterly shareholding filing (read here through Yahoo Finance: heldPercentInsiders, which for Indian companies is the promoter and
promoter group share; floatShares when that is missing), times its last close. Weight = that free-float value / the index's total.
Nifty Bank also gets NSE's caps since the SEBI change of Dec 2025 (largest 19%, second 14%, every other bank 10%). It is an estimate: NSE also leaves out some other
locked-in holdings and rounds its factors, so it won't match NSE to the decimal.
Constituents come from NSE's official lists (niftyindices.com). Writes OUT/weights.json. Never fails the run: if too little data
comes back, nothing is written and the page keeps the last good file.
"""
import csv, datetime as dt, io, json, os, sys, time, urllib.request

OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36"}
IDX = {  # key: (name, NSE constituent files)
    "bank": ("Nifty Bank", ["ind_niftybanklist"]),
    "n500": ("Nifty 500", ["ind_nifty500list"]),
    "mid150": ("Nifty Midcap 150", ["ind_niftymidcap150list"]),
    "sml250": ("Nifty Smallcap 250", ["ind_niftysmallcap250list"]),
}
MIN_COVER = 0.9  # publish an index only when at least 90% of its companies have data


def get(url, timeout=40):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout).read()


def constituents(files):
    for f in files:
        for base in ("https://www.niftyindices.com/IndexConstituent/", "https://nsearchives.nseindia.com/content/indices/"):
            try:
                t = get(base + f + ".csv").decode("utf-8-sig", "replace")
                rd = csv.DictReader(io.StringIO(t))
                rd.fieldnames = [x.strip() for x in rd.fieldnames]
                rows = []
                for r in rd:
                    r = {k.strip(): (v or "").strip() for k, v in r.items() if k}
                    if r.get("Symbol"):
                        rows.append({"sym": r["Symbol"], "name": r.get("Company Name", r["Symbol"]), "ind": r.get("Industry", "")})
                if len(rows) >= 5:
                    print("list", f, len(rows), "from", base, flush=True)
                    return rows
            except Exception as e:
                print("list failed", base + f, e, flush=True)
    return []


def cap_rank(w, caps, rest):
    """Nifty Bank caps by rank (largest `caps[0]`, second `caps[1]`, ...; the others `rest`); what is cut goes to the uncapped
    stocks in proportion, again and again until none is over its cap."""
    order = sorted(w, key=w.get, reverse=True)
    lim = {k: (caps[i] if i < len(caps) else rest) for i, k in enumerate(order)}
    fixed = {}
    for _ in range(100):
        free = [k for k in order if k not in fixed]
        tot = sum(w[k] for k in free)
        spare = 1 - sum(fixed.values())
        out = {**fixed, **{k: w[k] / tot * spare for k in free}}
        over = [k for k in free if out[k] > lim[k] + 1e-12]
        if not over:
            return out
        for k in over:
            fixed[k] = lim[k]
    return out


def cap(w, one=None, top3=None):
    """NSE-style caps: no stock above `one`, the top three together not above `top3`; the cut is spread over the rest."""
    w = dict(w)
    for _ in range(50):
        changed = False
        s = sorted(w, key=w.get, reverse=True)
        if one and w[s[0]] > one + 1e-9:
            fixed = {k: v for k, v in w.items() if v >= one}
            rest = {k: v for k, v in w.items() if v < one}
            spare = 1 - one * len(fixed)
            tot = sum(rest.values())
            w = {**{k: one for k in fixed}, **{k: v / tot * spare for k, v in rest.items()}}
            changed = True
        s = sorted(w, key=w.get, reverse=True)
        if top3 and sum(w[k] for k in s[:3]) > top3 + 1e-9:
            t = sum(w[k] for k in s[:3])
            top = {k: w[k] / t * top3 for k in s[:3]}
            rest = {k: w[k] for k in s[3:]}
            tot = sum(rest.values())
            w = {**top, **{k: v / tot * (1 - top3) for k, v in rest.items()}}
            changed = True
        if not changed:
            break
    return w


def yahoo(symbols):
    """For each NSE symbol: shares, promoter share, float shares, last close and its date."""
    import yfinance as yf
    tick = {s: s + ".NS" for s in symbols}
    close = {}
    try:  # last closes in a few bulk calls
        lst = list(tick.values())
        for i in range(0, len(lst), 100):
            d = yf.download(lst[i:i + 100], period="10d", interval="1d", group_by="ticker", auto_adjust=False, progress=False, threads=True)
            for t in lst[i:i + 100]:
                try:
                    c = d[t]["Close"].dropna() if len(lst[i:i + 100]) > 1 else d["Close"].dropna()
                    if len(c):
                        close[t] = (float(c.iloc[-1]), str(c.index[-1].date()))
                except Exception:
                    pass
    except Exception as e:
        print("bulk closes failed:", e, flush=True)
    out = {}
    for n, (s, t) in enumerate(tick.items()):
        info = None
        for k in range(3):
            try:
                info = yf.Ticker(t).get_info()
                if info:
                    break
            except Exception as e:
                time.sleep(2 * (k + 1))
        time.sleep(0.25)
        if not info:
            continue
        sh = info.get("sharesOutstanding") or info.get("impliedSharesOutstanding")
        ins = info.get("heldPercentInsiders")
        fl = info.get("floatShares")
        px, day = close.get(t, (None, None))
        if px is None:
            px = info.get("previousClose") or info.get("regularMarketPrice") or info.get("currentPrice")
        out[s] = {"sh": sh, "ins": ins, "fl": fl, "px": px, "day": day}
        if n % 50 == 0:
            print("yahoo", n, "of", len(tick), flush=True)
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    lists = {k: constituents(f) for k, (_, f) in IDX.items()}
    syms = sorted({r["sym"] for L in lists.values() for r in L})
    print("companies", len(syms), flush=True)
    if not syms:
        print("no constituent lists; nothing written", flush=True)
        return
    y = yahoo(syms)
    days = sorted(v["day"] for v in y.values() if v.get("day"))
    asof = days[len(days) // 2] if days else dt.date.today().isoformat()
    res = {"asof": asof, "made": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
           "how": "free float = shares outside the promoter holding (latest shareholding filing, via Yahoo Finance) x last close", "idx": {}}
    for k, (name, _) in IDX.items():
        L = lists[k]
        if not L:
            continue
        val, prom = {}, {}
        for r in L:
            d = y.get(r["sym"]) or {}
            sh, ins, fl, px = d.get("sh"), d.get("ins"), d.get("fl"), d.get("px")
            if not px:
                continue
            if sh and ins is not None and 0 <= ins < 1:
                ff = sh * (1 - ins)
                prom[r["sym"]] = ins
                if fl and 0 < fl < ff:  # Yahoo's float also leaves out shares still locked in after a listing
                    ff = fl
            elif fl:
                ff = fl
            else:
                continue
            if ff > 0:
                val[r["sym"]] = ff * px
        cover = len(val) / len(L)
        print(name, "data for", len(val), "of", len(L), flush=True)
        if cover < MIN_COVER:
            print(name, "too little data; left out", flush=True)
            continue
        tot = sum(val.values())
        w = {s: v / tot for s, v in val.items()}
        if k == "bank":
            w = cap_rank(w, [0.19, 0.14], 0.10)
        by = {r["sym"]: r for r in L}
        rows = sorted(([s, by[s]["name"], by[s]["ind"], round(w[s] * 100, 3),
                        None if s not in prom else round(prom[s] * 100, 1)] for s in w), key=lambda r: -r[3])
        res["idx"][k] = {"name": name, "n": len(L), "have": len(val), "missing": [r["sym"] for r in L if r["sym"] not in val], "rows": rows}
    res["co"] = {s: [d.get("sh"), d.get("ins"), d.get("fl"), d.get("px")] for s, d in y.items()}  # for checking by hand
    if not res["idx"]:
        print("no index had enough data; nothing written", flush=True)
        return
    with open(os.path.join(OUT, "weights.json"), "w") as f:
        json.dump(res, f, separators=(",", ":"), ensure_ascii=False)
    print("weights.json:", {k: len(v["rows"]) for k, v in res["idx"].items()}, "as of", asof, flush=True)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # the page keeps the last good file
        print("index weights failed:", e, flush=True)
