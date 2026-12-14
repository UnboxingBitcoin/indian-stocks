"""Your own price alerts, set on the India Gann chart (the + on the price column, or the bell).

The chart keeps the list on Nostr relays, encrypted (NIP-44) to a key only this watcher can make, from your ntfy topic.
Every 30 seconds the list is read again; in NSE market hours every stock or index with an alert is read from Upstox's
1-minute candles about every 10 seconds, and each alert sends one ntfy notification when the price reaches it.
If Upstox can't be reached, the Yahoo quotes the cube watcher already reads are used instead (NSE and BSE stocks).
The ids of alerts that went off go to fired.json on the 'india-alerts' branch, so the chart can move them to History."""
import asyncio, concurrent.futures as cf, datetime as dt, hashlib, json, os, subprocess, sys, threading, time, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nip44

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
OPEN, CLOSE = dt.time(9, 15), dt.time(15, 30)
RELAYS = ["wss://relay.damus.io", "wss://nos.lol", "wss://relay.primal.net", "wss://nostr.mom"]
ALERT_TAG = "india-gann-alerts"
CHECK_S = 30          # how often the alert list is read again from the relays
POLL_S = 10           # how often alerted stocks are read from Upstox in market hours
STATE, FIRED = "chart_state.json", "fired.json"
SITE = "https://unboxingbitcoin.github.io/indian-stocks/"
UPX = "https://api.upstox.com/v3/historical-candle/intraday/"
UA = {"User-Agent": "india-gann-alerts", "Accept": "application/json"}
# Yahoo tickers for the main indices, for the back-up when Upstox can't be reached (others wait for Upstox)
YIDX = {"NSE_INDEX|Nifty 50": "^NSEI", "BSE_INDEX|SENSEX": "^BSESN", "NSE_INDEX|Nifty Bank": "^NSEBANK",
        "NSE_INDEX|Nifty IT": "^CNXIT", "NSE_INDEX|Nifty 100": "^CNX100", "NSE_INDEX|Nifty 200": "^CNX200",
        "NSE_INDEX|Nifty 500": "^CRSLDX", "NSE_INDEX|Nifty Auto": "^CNXAUTO", "NSE_INDEX|Nifty Pharma": "^CNXPHARMA",
        "NSE_INDEX|Nifty FMCG": "^CNXFMCG", "NSE_INDEX|Nifty Metal": "^CNXMETAL", "NSE_INDEX|Nifty Realty": "^CNXREALTY",
        "NSE_INDEX|Nifty Energy": "^CNXENERGY", "NSE_INDEX|Nifty PSU Bank": "^CNXPSUBANK", "NSE_INDEX|Nifty Infra": "^CNXINFRA"}


def money(p):
    return "₹" + (f"{p:,.0f}" if p >= 1000 and p == int(p) else f"{p:,.2f}")


def clean(a):
    try:
        out = {"id": str(a["id"])[:40], "sym": str(a.get("sym") or "")[:40], "name": str(a.get("name") or "")[:80],
               "key": str(a["key"])[:80], "ex": str(a.get("ex") or "")[:2], "p": float(a["p"]), "dir": a["dir"],
               "at": int(a.get("at", 0))}
        return out if out["p"] > 0 and out["dir"] in ("up", "down") and out["id"] and "|" in out["key"] else None
    except Exception:
        return None


class ChartAlerts:
    def __init__(self, topic, push_files=("state.json",)):
        self.topic = topic
        self.ck = hashlib.sha256(("india-gann-alerts:" + topic).encode()).digest()
        self.cpk = nip44.pubkey(self.ck)
        self.auth = hashlib.sha256(("ig-alert-auth:" + topic).encode()).hexdigest()
        self.alerts, self.convkeys, self.prev = [], {}, {}
        self.lock = threading.Lock()
        self.st = json.load(open(STATE)) if os.path.exists(STATE) else {}
        self.st.setdefault("fired", {})
        self.dirty = False
        self.upx_ok = 0          # time of the last good Upstox read
        self.push_files = push_files

    # ---------- the list, from the relays ----------
    def read_events(self, events):
        best = {}
        for ev in events:
            try:
                d = next((t[1] for t in ev.get("tags", []) if t[0] == "d"), "")
                k = (ev["pubkey"], d)
                if k not in best or ev["created_at"] > best[k]["created_at"]:
                    best[k] = ev
            except Exception:
                pass
        out = {}
        for ev in best.values():
            try:
                ck = self.convkeys.get(ev["pubkey"]) or self.convkeys.setdefault(ev["pubkey"], nip44.conversation_key(self.ck, ev["pubkey"]))
                obj = json.loads(nip44.decrypt(ev["content"], ck))
                if obj.get("auth") != self.auth:
                    continue
                for a in obj.get("list", [])[:300]:
                    a = clean(a)
                    if a:
                        out[a["id"]] = a
            except Exception as e:
                print("chart alert list unreadable:", e, flush=True)
        return list(out.values())

    async def _relay(self, url, flt):
        import websockets
        got = []
        async with websockets.connect(url, open_timeout=10, max_size=2**22) as ws:
            await ws.send(json.dumps(["REQ", "iga", flt]))
            while True:
                m = json.loads(await asyncio.wait_for(ws.recv(), timeout=10))
                if m[0] == "EVENT":
                    got.append(m[2])
                elif m[0] in ("EOSE", "CLOSED"):
                    return got

    async def _fetch(self):
        flt = {"kinds": [30078], "#p": [self.cpk], "#t": [ALERT_TAG], "limit": 50}
        res = await asyncio.gather(*[self._relay(u, flt) for u in RELAYS], return_exceptions=True)
        return [r for r in res if isinstance(r, list)]

    def refresh(self):
        ok = asyncio.run(self._fetch())
        if not ok:
            print("no relay answered for the chart alert list", flush=True)
            return
        lst = self.read_events([e for r in ok for e in r])
        with self.lock:
            self.alerts = lst
            live = [a for a in lst if a["id"] not in self.st["fired"]]
        if live and not self.st.get("hello"):
            try:
                n = len(live)
                self.post("India chart alerts are connected",
                          f"Watching {n} price alert{'s' if n > 1 else ''} from your chart. You'll get one notification "
                          "when each one is reached, in market hours.", ["bell"], 3)
                self.st["hello"] = 1
                self.dirty = True
            except Exception as e:
                print("hello failed", e, flush=True)

    # ---------- notifications ----------
    def post(self, title, body, tags, prio):
        data = json.dumps({"topic": self.topic, "title": title, "message": body, "tags": tags, "priority": prio,
                           "click": SITE}).encode()
        urllib.request.urlopen(urllib.request.Request("https://ntfy.sh/", data=data,
                                                      headers={"Content-Type": "application/json"}), timeout=20).read()

    def check(self, key, lo, hi, price, t, src):
        """Any alert on this instrument that the range [lo, hi] at time t reaches goes off, once."""
        with self.lock:
            todo = [a for a in self.alerts if a["key"] == key and a["id"] not in self.st["fired"]]
        for a in todo:
            if t + 60 < a["at"] / 1000:
                continue      # this price came before the alert was set
            if (a["dir"] == "up" and hi >= a["p"]) or (a["dir"] == "down" and lo <= a["p"]):
                when = dt.datetime.fromtimestamp(t, IST).strftime("%d %b %H:%M IST")
                name = a["sym"] or a["key"].split("|")[-1]
                try:
                    self.post(f"{name} {'rose to' if a['dir'] == 'up' else 'fell to'} {money(a['p'])}",
                              f"Your alert at {money(a['p'])} went off. {name} {money(price)} at {when}.",
                              ["chart_with_upwards_trend" if a["dir"] == "up" else "chart_with_downwards_trend"], 4)
                    with self.lock:
                        self.st["fired"][a["id"]] = [int(t), price]
                    self.dirty = True
                    print("chart alert", name, a["p"], "price", price, "via", src, flush=True)
                except Exception as e:
                    print("notify error", e, flush=True)

    # ---------- prices ----------
    def upstox(self, key):
        url = UPX + urllib.parse.quote(key, safe="") + "/minutes/1"
        j = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=15).read())
        rows = []
        for c in j.get("data", {}).get("candles", []):
            t = int(dt.datetime.fromisoformat(c[0]).timestamp())
            rows.append((t, float(c[3]), float(c[2]), float(c[4])))   # time, low, high, close
        return sorted(rows)

    def poll(self):
        with self.lock:
            keys = sorted({a["key"] for a in self.alerts if a["id"] not in self.st["fired"]})
        if not keys:
            return
        today = dt.datetime.now(IST).date()

        def one(k):
            try:
                rows = self.upstox(k)
                self.upx_ok = time.time()
                for t, lo, hi, cl in rows:
                    if dt.datetime.fromtimestamp(t, IST).date() == today:
                        self.check(k, lo, hi, rows[-1][3], t, "upstox")
            except Exception as e:
                print("upstox", k, "error", str(e)[:120], flush=True)
        with cf.ThreadPoolExecutor(6) as ex:
            list(ex.map(one, keys[:120]))

    def yahoo(self, quotes, now):
        """Back-up when Upstox hasn't answered for 2 minutes: the cube watcher's Yahoo quotes (stocks and the main indices)."""
        if time.time() - self.upx_ok < 120:
            return
        with self.lock:
            live = [a for a in self.alerts if a["id"] not in self.st["fired"]]
        for a in live:
            tk = YIDX.get(a["key"]) if a["ex"] == "I" else a["sym"] + (".NS" if a["ex"] == "N" else ".BO")
            q = quotes.get(tk)
            if not q or dt.datetime.fromtimestamp(q[3], IST).date() != now.date():
                continue
            p, lo, hi = q[0], q[1], q[2]
            pp = self.prev.get(tk)
            self.prev[tk] = (p, lo, hi)
            if pp is None:
                continue      # first look: the day's range may come from before the alert was set
            rl, rh = min(pp[0], p), max(pp[0], p)
            if hi > pp[2]:
                rh = max(rh, hi)
            if lo < pp[1]:
                rl = min(rl, lo)
            self.check(a["key"], rl, rh, p, q[3] or int(time.time()), "yahoo")

    # ---------- saving ----------
    def save(self):
        old = time.time() - 30 * 86400
        with self.lock:
            self.st["fired"] = {k: v for k, v in self.st["fired"].items() if v[0] > old}
            json.dump(self.st, open(STATE, "w"))
            json.dump({"ids": self.st["fired"]}, open(FIRED, "w"))

    def push(self):
        """Save the state files to the 'india-alerts' branch now, so the chart sees fired alerts within minutes."""
        tok, repo = os.environ.get("GH_TOKEN"), os.environ.get("GITHUB_REPOSITORY")
        if not tok or not repo:
            return
        env = dict(os.environ, GIT_AUTHOR_NAME="gann-bot", GIT_AUTHOR_EMAIL="gann-bot@users.noreply.github.com",
                   GIT_COMMITTER_NAME="gann-bot", GIT_COMMITTER_EMAIL="gann-bot@users.noreply.github.com")
        run = lambda *a: subprocess.run(a, check=True, capture_output=True, text=True, env=env, timeout=60).stdout.strip()
        try:
            files = [f for f in (*self.push_files, STATE, FIRED) if os.path.exists(f)]
            run("git", "add", *files)
            c = run("git", "commit-tree", run("git", "write-tree"), "-m", "fired " + dt.datetime.utcnow().strftime("%FT%TZ"))
            run("git", "push", "-fq", f"https://x-access-token:{tok}@github.com/{repo}.git", c + ":refs/heads/india-alerts")
            print("chart alert state pushed", flush=True)
        except Exception as e:
            print("push failed", str(getattr(e, "stderr", e))[-200:], flush=True)

    # ---------- the loop, in its own thread ----------
    def run(self, end):
        last_list = 0
        self.save()
        while time.time() < end:
            if time.time() - last_list >= CHECK_S:
                last_list = time.time()
                try:
                    self.refresh()
                except Exception as e:
                    print("chart alert list error", e, flush=True)
            now = dt.datetime.now(IST)
            if now.weekday() < 5 and OPEN <= now.time() <= dt.time(15, 31):
                try:
                    self.poll()
                except Exception as e:
                    print("poll error", e, flush=True)
            if self.dirty:
                self.dirty = False
                self.save()
                self.push()
            time.sleep(POLL_S)
        self.save()

    def start(self, end):
        th = threading.Thread(target=self.run, args=(end,), daemon=True)
        th.start()
        return th
