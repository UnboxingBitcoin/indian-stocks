"""Stock list for the Chart tab: every NSE equity, BSE-only equities and NSE/BSE indices,
with the Upstox instrument key the browser needs to fetch candles.
Writes OUT/syms.json: {"asof": date, "cols": [...], "rows": [[sym, name, key, ex], ...]}
  ex: "N" NSE stock, "B" BSE-only stock, "I" index
Source: Upstox's public instruments file; falls back to NSE's EQUITY_L list (ISIN) if that fails.
Also writes OUT/members.json: {"asof": date, "idx": {index key: [stock key, ...]}}, the stocks of each
main NSE index from NSE's official constituent files, for the built-in index watchlists.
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


# index key -> NSE constituent file names (niftyindices.com, then NSE's archive copy)
MEMBER_FILES = {
    "NSE_INDEX|Nifty 50": ["ind_nifty50list"], "NSE_INDEX|Nifty Bank": ["ind_niftybanklist"],
    "NSE_INDEX|Nifty 100": ["ind_nifty100list"], "NSE_INDEX|Nifty Next 50": ["ind_niftynext50list"],
    "NSE_INDEX|Nifty 500": ["ind_nifty500list"], "NSE_INDEX|Nifty IT": ["ind_niftyitlist"],
    "NSE_INDEX|Nifty Auto": ["ind_niftyautolist"], "NSE_INDEX|Nifty Realty": ["ind_niftyrealtylist"],
    "NSE_INDEX|Nifty 200": ["ind_nifty200list"], "NSE_INDEX|Nifty Fin Service": ["ind_niftyfinancelist"],
    "NSE_INDEX|Nifty FMCG": ["ind_niftyfmcglist"], "NSE_INDEX|Nifty Pharma": ["ind_niftypharmalist"],
    "NSE_INDEX|Nifty Metal": ["ind_niftymetallist"], "NSE_INDEX|Nifty Energy": ["ind_niftyenergylist"],
    "NSE_INDEX|Nifty Media": ["ind_niftymedialist"], "NSE_INDEX|Nifty PSU Bank": ["ind_niftypsubanklist"],
    "NSE_INDEX|Nifty Pvt Bank": ["ind_nifty_privatebanklist", "ind_niftyprivatebanklist"],
    "NSE_INDEX|NIFTY HEALTHCARE": ["ind_niftyhealthcarelist", "ind_niftyhealthcareindexlist"],
    "NSE_INDEX|NIFTY OIL AND GAS": ["ind_niftyoilgaslist", "ind_niftyoil&gaslist"],
    "NSE_INDEX|NIFTY CONSR DURBL": ["ind_niftyconsumerdurableslist"],
    "NSE_INDEX|Nifty Infra": ["ind_niftyinfralist"], "NSE_INDEX|Nifty Commodities": ["ind_niftycommoditieslist"],
    "NSE_INDEX|Nifty CPSE": ["ind_niftycpselist"], "NSE_INDEX|Nifty PSE": ["ind_niftypselist"],
    "NSE_INDEX|Nifty Midcap 50": ["ind_niftymidcap50list"], "NSE_INDEX|NIFTY MIDCAP 100": ["ind_niftymidcap100list"],
    "NSE_INDEX|NIFTY MIDCAP 150": ["ind_niftymidcap150list"], "NSE_INDEX|NIFTY SMLCAP 100": ["ind_niftysmallcap100list"],
    "NSE_INDEX|NIFTY SMLCAP 250": ["ind_niftysmallcap250list"], "NSE_INDEX|NIFTY MIDSML 400": ["ind_niftymidsmallcap400list"],
}
# fallback: symbol lists kept in this repo for the Indices tab (scripts/index_lists.json)
MEMBER_LOCAL = {"NSE_INDEX|Nifty Pvt Bank": "PVTBANK", "NSE_INDEX|NIFTY HEALTHCARE": "HEALTH",
                "NSE_INDEX|NIFTY OIL AND GAS": "OILGAS", "NSE_INDEX|Nifty Media": "MEDIA",
                "NSE_INDEX|NIFTY CONSR DURBL": "CDUR"}


def members(rows):
    by_isin = {r[4]: r[2] for r in rows if r[3] == "N"}
    by_sym = {r[0]: r[2] for r in rows if r[3] == "N"}
    try:
        local = json.load(open(os.path.join(os.path.dirname(__file__), "index_lists.json")))
    except Exception:
        local = {}
    out = {}
    for key, files in MEMBER_FILES.items():
        got = None
        for f in files:
            for base in ("https://www.niftyindices.com/IndexConstituent/", "https://nsearchives.nseindia.com/content/indices/"):
                try:
                    t = get(base + f + ".csv", 30).decode("utf-8-sig", "replace")
                    rd = csv.DictReader(io.StringIO(t))
                    rd.fieldnames = [x.strip() for x in rd.fieldnames]
                    ks = []
                    for r in rd:
                        r = {k.strip(): (v or "").strip() for k, v in r.items() if k}
                        k = by_isin.get(r.get("ISIN Code", "")) or by_sym.get(r.get("Symbol", ""))
                        if k and k not in ks:
                            ks.append(k)
                    if len(ks) >= 5:
                        got = ks
                        print("members", key, len(ks), "from", base + f, flush=True)
                        break
                except Exception as e:
                    print("members failed", base + f, e, flush=True)
            if got:
                break
        if not got and key in MEMBER_LOCAL:
            ks = [by_sym[s] for s in local.get(MEMBER_LOCAL[key], []) if s in by_sym]
            if len(ks) >= 5:
                got = ks
                print("members", key, len(ks), "from index_lists.json", flush=True)
        if got:
            out[key] = got
        else:
            print("members missing", key, flush=True)
    return out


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
    try:
        m = members(rows)
        if m:
            with open(os.path.join(OUT, "members.json"), "w") as f:
                json.dump({"asof": dt.date.today().isoformat(), "idx": m}, f, separators=(",", ":"))
        print(f"members.json: {len(m)} indices", flush=True)
    except Exception as e:  # the stock list still publishes
        print("members failed:", e, flush=True)


if __name__ == "__main__":
    main()
