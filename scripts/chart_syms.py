"""Stock list for the Chart tab: every NSE equity, BSE-only equities and NSE/BSE indices,
with the Upstox instrument key the browser needs to fetch candles.
Writes OUT/syms.json: {"asof": date, "cols": [...], "rows": [[sym, name, key, ex], ...]}
  ex: "N" NSE stock, "B" BSE-only stock, "I" index
Source: Upstox's public instruments file; falls back to NSE's EQUITY_L list (ISIN) if that fails.
"""
import csv, datetime as dt, gzip, io, json, os, sys, urllib.request

OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36"}
UPSTOX = "https://assets.upstox.com/market-quote/instruments/exchange/complete.json.gz"
NSE_L = "https://nsearchives.nseindia.com/content/equities/EQUITY_L.csv"
NSE_SME = "https://nsearchives.nseindia.com/emerge/corporates/content/SME_EQUITY_L.csv"
EQ_TYPES = {"EQ", "BE", "SM", "ST", "BZ"}


def get(url, timeout=90):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout).read()


def title(s):
    s = (s or "").strip()
    return s.title() if s.isupper() and len(s) > 4 else s


def is_share(isin):
    return len(isin) == 12 and isin.startswith("INE") and isin[7:9] == "01"


def from_upstox():
    data = json.loads(gzip.decompress(get(UPSTOX)))
    nse, bse, idx = {}, {}, []
    for r in data:
        seg, it, key = r.get("segment"), r.get("instrument_type"), r.get("instrument_key")
        sym = (r.get("trading_symbol") or "").strip()
        if not key or not sym:
            continue
        if seg == "NSE_EQ" and it in EQ_TYPES and r.get("isin", "").startswith("INE"):
            if sym not in nse or it == "EQ":
                nse[sym] = [sym, title(r.get("name")), key, "N", r["isin"]]
        elif seg == "BSE_EQ" and is_share(r.get("isin", "")):
            # BSE marks its groups (A, B, T, X, Z...) in instrument_type, so go by
            # the ISIN: INE + issuer + "01" is an equity share.
            bse[r["isin"]] = [sym, title(r.get("name")), key, "B", r["isin"]]
        elif seg in ("NSE_INDEX", "BSE_INDEX") and it == "INDEX":
            nm = (r.get("name") or sym).strip()
            idx.append([nm.upper(), nm, key, "I", seg[:3]])
    have = {v[4] for v in nse.values()}
    rows = list(nse.values()) + [v for i, v in bse.items() if i not in have]
    return rows, idx


def from_nse():
    rows = []
    for url, series_ok in ((NSE_L, True), (NSE_SME, False)):
        try:
            t = get(url).decode("utf-8", "replace")
        except Exception as e:
            print("NSE list failed", url, e, flush=True)
            continue
        rd = csv.DictReader(io.StringIO(t))
        rd.fieldnames = [f.strip() for f in rd.fieldnames]
        for r in rd:
            r = {k.strip(): (v or "").strip() for k, v in r.items() if k}
            sym, isin = r.get("SYMBOL"), r.get("ISIN NUMBER") or r.get("ISIN_NUMBER")
            if series_ok and r.get("SERIES") not in ("EQ", "BE"):
                continue
            if sym and isin:
                rows.append([sym, title(r.get("NAME OF COMPANY") or r.get("NAME_OF_COMPANY")), "NSE_EQ|" + isin, "N", isin])
    # main indices Upstox names them like this; good enough until the instruments file is back
    idx = [["NIFTY 50", "Nifty 50", "NSE_INDEX|Nifty 50", "I", "NSE"], ["NIFTY BANK", "Nifty Bank", "NSE_INDEX|Nifty Bank", "I", "NSE"],
           ["SENSEX", "SENSEX", "BSE_INDEX|SENSEX", "I", "BSE"]]
    return rows, idx


def main():
    os.makedirs(OUT, exist_ok=True)
    try:
        rows, idx = from_upstox()
        src = "upstox"
        if len(rows) < 1000:
            raise ValueError(f"only {len(rows)} stocks")
    except Exception as e:
        print("Upstox instruments failed:", e, flush=True)
        rows, idx = from_nse()
        src = "nse"
    if len(rows) < 500:
        sys.exit(f"too few stocks ({len(rows)}); not publishing")
    rows.sort(key=lambda r: r[0])
    idx.sort(key=lambda r: (r[4] != "NSE", r[0]))
    out = {"asof": dt.date.today().isoformat(), "src": src, "cols": ["sym", "name", "key", "ex"],
           "rows": [r[:4] for r in idx] + [r[:4] for r in rows]}
    with open(os.path.join(OUT, "syms.json"), "w") as f:
        json.dump(out, f, separators=(",", ":"), ensure_ascii=False)
    print(f"syms.json: {len(rows)} stocks, {len(idx)} indices from {src}", flush=True)


if __name__ == "__main__":
    main()
