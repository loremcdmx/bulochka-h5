#!/usr/bin/env python3
"""Synthetic hands of four rooms; import speed and stored bytes of two PokerDesk versions.

bench.py gen <dir> <hands per room>
bench.py run <dir> <base binary> <pr binary> <rounds>
"""
import hashlib, os, pathlib, random, re, resource, shutil, sqlite3, statistics, subprocess, sys
from datetime import datetime, timedelta

T0 = datetime(2026, 1, 5, 12, 0, 0)
HERO = ["As Kd", "Jc Td", "8h 8s", "Qs Jd", "5c 5h", "Kh Qc", "9s 8d", "Ac Jh"]
OTHER = ["Qh Qd", "Ts 9h", "6c 6s", "Kc Jc", "4h 4s", "Ad 5s", "7h 6h", "Td 9d"]
BOARD = "[Ah 7c 2d]"
hidden = lambda n: hashlib.sha256(str(n).encode()).hexdigest()[:8]

def gg(i, view):
    t = (T0 + timedelta(seconds=37 * i)).strftime("%Y/%m/%d %H:%M:%S")
    r = random.Random(i); tid = 900000000 + i // 200
    ids = [hidden(r.randrange(k * 5000, (k + 1) * 5000)) for k in range(4)]
    a, b, c, d = ("Hero", ids[1], ids[2], ids[3]) if view == "a" else (ids[0], ids[1], "Hero", ids[3])
    dealt = [f"Dealt to {n} " for n in (a, b, c, d)]
    dealt[0 if view == "a" else 2] = f"Dealt to Hero [{(HERO if view == 'a' else OTHER)[i % 8]}]"
    return f"""Poker Hand #TM{9000000000 + i}: Tournament #{tid}, Example Daily $10 Hold'em No Limit - Level1(50/100(10)) - {t}
Table '{i % 40 + 1}' 6-max Seat #1 is the button
Seat 1: {a} (10,000 in chips)
Seat 2: {b} (10,000 in chips)
Seat 3: {c} (10,000 in chips)
Seat 4: {d} (10,000 in chips)
{a}: posts the ante 10
{b}: posts the ante 10
{c}: posts the ante 10
{d}: posts the ante 10
{b}: posts small blind 50
{c}: posts big blind 100
*** HOLE CARDS ***
""" + "\n".join(dealt) + f"""
{d}: folds
{a}: raises 150 to 250
{b}: folds
{c}: calls 150
*** FLOP *** {BOARD}
{c}: checks
{a}: bets 300
{c}: folds
Uncalled bet (300) returned to {a}
*** SHOWDOWN ***
{a} collected 590 from pot
*** SUMMARY ***
Total pot 590 | Rake 0 | Jackpot 0 | Bingo 0 | Fortune 0 | Tax 0
Board {BOARD}
Seat 1: {a} (button) won (590)
Seat 2: {b} (small blind) folded before Flop
Seat 3: {c} (big blind) folded on the Flop
Seat 4: {d} folded before Flop

"""

def ps(i):
    t = (T0 + timedelta(seconds=41 * i)).strftime("%Y/%m/%d %H:%M:%S")
    r = random.Random(i); n = [f"Player{r.randrange(k * 5000, (k + 1) * 5000)}" for k in range(2)]
    return f"""PokerStars Hand #{900000000000 + i}: Tournament #{910000000 + i // 200}, €13.50+€13.50+€3.00 EUR Hold'em No Limit - Level VII (200/400) - {t} ET
Table '{910000000 + i // 200} {i % 40 + 1}' 7-max Seat #1 is the button
Seat 1: NickA (10000 in chips, €13.50 bounty)
Seat 2: {n[0]} (10000 in chips, €20.25 bounty)
Seat 3: {n[1]} (10000 in chips, €39.79 bounty)
{n[0]}: posts small blind 200
{n[1]}: posts big blind 400
*** HOLE CARDS ***
Dealt to NickA [{HERO[i % 8]}]
NickA: folds
{n[0]}: calls 200
{n[1]}: checks
*** FLOP *** {BOARD}
{n[0]}: checks
{n[1]}: bets 400
{n[0]}: folds
Uncalled bet (400) returned to {n[1]}
{n[1]} collected 800 from pot
*** SUMMARY ***
Total pot 800 | Rake 0
Board {BOARD}
Seat 1: NickA (button) folded before Flop (didn't bet)
Seat 2: {n[0]} (small blind) folded on the Flop
Seat 3: {n[1]} (big blind) collected (800)


"""

def winamax(i):
    t = (T0 + timedelta(seconds=43 * i)).strftime("%Y/%m/%d %H:%M:%S")
    r = random.Random(i); n = [f"Joueur{r.randrange(k * 5000, (k + 1) * 5000)}" for k in range(2)]
    tid = 920000000 + i // 200; table = i % 40
    return f"""Winamax Poker - Tournament "EXAMPLE DAILY" buyIn: 9€ + 1€ level: 1 - HandId: #{(tid << 32) + table + 1}-{i + 1}-{1767614490 + i} - Holdem no limit (10/50/100) - {t} UTC
Table: 'EXAMPLE DAILY({tid})#{table:03}' 6-max (real money) Seat #2 is the button
Seat 1: NickA (10320)
Seat 2: {n[0]} (9940)
Seat 3: {n[1]} (9740)
*** ANTE/BLINDS ***
NickA posts ante 10
{n[0]} posts ante 10
{n[1]} posts ante 10
{n[1]} posts small blind 50
NickA posts big blind 100
Dealt to NickA [{HERO[i % 8]}]
*** PRE-FLOP ***
{n[0]} folds
{n[1]} raises 150 to 250
NickA folds
{n[1]} collected 380 from pot
*** SUMMARY ***
Total pot 380 | No rake
Seat 3: {n[1]} (small blind) won 380

"""

def ipoker(first, count):
    tid = 930000000 + first // 25; r = random.Random(first)
    head = f"""<?xml version="1.0" encoding="utf-8"?>
<session sessioncode="{tid}">
 <general>
  <client_version>26.7.1.14</client_version>
  <mode>real</mode>
  <gametype>Holdem NL</gametype>
  <tablename>Example Tournament, {tid}</tablename>
  <tournamentcurrency>EUR</tournamentcurrency>
  <gamecount>{count}</gamecount>
  <startdate>2026-01-05 12:00:00</startdate>
  <currency>EUR</currency>
  <nickname>NickA</nickname>
  <tablesize>6</tablesize>
  <tournamentcode>{tid}</tournamentcode>
  <tournamentname>Example Tournament</tournamentname>
  <place>N/A</place>
  <buyin>€9 + €1</buyin>
  <totalbuyin>€10</totalbuyin>
  <win>N/A</win>
 </general>
"""
    games = []
    for i in range(first, first + count):
        b, c = (f"Spieler{r.randrange(k * 5000, (k + 1) * 5000)}" for k in range(2))
        t = (T0 + timedelta(seconds=47 * i)).strftime("%Y-%m-%d %H:%M:%S")
        s = HERO[i % 8].split(); cards = " ".join((x[1].upper() + x[0]).replace("T", "10") for x in s)
        games.append(f""" <game gamecode="{9100000000 + i}">
  <general>
   <startdate>{t}</startdate>
   <smallblind>50</smallblind>
   <bigblind>100</bigblind>
   <ante>0</ante>
   <players>
    <player addon="0" bet="0" chips="10,000" dealer="1" name="{b}" rebuy="0" reg_code="" seat="1" win="0"/>
    <player addon="0" bet="100" chips="10,000" dealer="0" name="{c}" rebuy="0" reg_code="" seat="2" win="0"/>
    <player addon="0" bet="200" chips="10,000" dealer="0" name="NickA" rebuy="0" reg_code="1234567890" seat="3" win="200"/>
   </players>
  </general>
  <round no="0">
   <action no="1" player="{c}" sum="50" type="1"/>
   <action no="2" player="NickA" sum="100" type="2"/>
  </round>
  <round no="1">
   <cards player="{b}" type="Pocket">X X</cards>
   <cards player="{c}" type="Pocket">X X</cards>
   <cards player="NickA" type="Pocket">{cards}</cards>
   <action no="3" player="{b}" sum="0" type="0"/>
   <action no="4" player="{c}" sum="50" type="3"/>
   <action no="5" player="NickA" sum="0" type="4"/>
  </round>
  <round no="2">
   <action no="6" player="{c}" sum="0" type="4"/>
   <action no="7" player="NickA" sum="100" type="5"/>
   <action no="8" player="{c}" sum="0" type="0"/>
   <cards type="Flop">H9 C4 D2</cards>
  </round>
 </game>
""")
    return head + "".join(games) + "</session>\n"

SETS = ["ps", "gg_a", "gg_b", "ipoker", "winamax"]

def gen(out, n):
    out = pathlib.Path(out); shutil.rmtree(out, ignore_errors=True)
    for s in SETS: (out / s).mkdir(parents=True)
    for k in range(0, n, 5): (out / "ps" / f"HH{k:07}.txt").write_text("".join(map(ps, range(k, min(k + 5, n)))))
    for k in range(0, n, 1000):
        ids = range(k, min(k + 1000, n))
        for v in "ab": (out / f"gg_{v}" / f"GG{k:07}.txt").write_text("".join(gg(i, v) for i in ids))
        (out / "winamax" / f"WX{k:07}_real_holdem_no-limit.txt").write_text("".join(map(winamax, ids)))
    for k in range(0, n, 25): (out / "ipoker" / f"{930000000 + k // 25}.xml").write_text(ipoker(k, min(25, n - k)))

LINE = re.compile(r"parsed=(\d+) inserted=(\d+) deduped=(\d+) cards_merged=(\d+) quarantined=(\d+) \| ([\d.]+)s")
VOLATILE = re.compile(r"(_at|_ts|time|uuid|duration|elapsed|path|bytes|version)$", re.I)

def contents(db):
    files = {str(f.relative_to(db)): hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(db.rglob("*")) if f.is_file() and f.name not in ("meta.sqlite", "manifest.json", ".write.lock")}
    con = sqlite3.connect(f"file:{db / 'meta.sqlite'}?immutable=1", uri=True)
    for (name,) in con.execute("select name from sqlite_master where type='table'").fetchall():
        cols = [c[1] for c in con.execute(f'pragma table_info("{name}")') if not VOLATILE.search(c[1])]
        if cols and not name.startswith("sqlite_"):
            rows = con.execute("select " + ",".join(f'"{c}"' for c in cols) + f' from "{name}"').fetchall()
            files["table " + name] = hashlib.sha256("\n".join(sorted(map(repr, rows))).encode()).hexdigest()
    con.close()
    return files

def run(data, base, pr, rounds):
    data = pathlib.Path(data); times = {}; cpu = {}; counts = {}
    bins = {"v5.0.119": base, "PR": pr}
    for r in range(rounds):
        for v in (list(bins) if r % 2 == 0 else list(bins)[::-1]):
            db = data / f"{v}.pddb"; shutil.rmtree(db, ignore_errors=True)
            for s in SETS:
                before = resource.getrusage(resource.RUSAGE_CHILDREN)
                out = subprocess.run([bins[v], "import", str(db), str(data / s), "--threads", "4"], capture_output=True, text=True)
                after = resource.getrusage(resource.RUSAGE_CHILDREN)
                m = LINE.search(out.stdout + out.stderr)
                if not m: raise SystemExit(f"{v} {s}: {out.stdout[-500:]} {out.stderr[-500:]}")
                times.setdefault((s, v), []).append(float(m[6]))
                cpu.setdefault((s, v), []).append(after.ru_utime + after.ru_stime - before.ru_utime - before.ru_stime)
                counts.setdefault((s, v), set()).add(tuple(map(int, m.groups()[:5])))
            shutil.rmtree(db)
    print(f"{'set':9}{'version':10}{'parsed/inserted/deduped/cards/quarantined':44}{'median s':>9}{'min s':>8}{'median CPU s':>14}")
    for s in SETS:
        for v in bins:
            print(f"{s:9}{v:10}{str(sorted(counts[s, v]))[2:-2]:44}{statistics.median(times[s, v]):9.2f}{min(times[s, v]):8.2f}{statistics.median(cpu[s, v]):14.2f}")
    # One thread keeps the order of the hands, so equal input has to give equal bytes.
    def once(v):
        db = data / "one-thread.pddb"; shutil.rmtree(db, ignore_errors=True)
        for s in SETS: subprocess.run([bins[v], "import", str(db), str(data / s), "--threads", "1"], capture_output=True, check=True)
        out = contents(db); shutil.rmtree(db); return out
    a, a2, b = once("v5.0.119"), once("v5.0.119"), once("PR")
    stable = {k for k in a if a2.get(k) == a[k]}
    print(f"stored: {len(stable)} of {len(a)} files and tables are the same in two runs of v5.0.119 (the rest: {sorted(set(a) - stable)[:8]})")
    print("PR differs in:", sorted(k for k in stable if b.get(k) != a[k]), "| only in one version:", sorted(set(a) ^ set(b)))

if sys.argv[1] == "gen": gen(sys.argv[2], int(sys.argv[3]))
else: run(sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]))
