"""An import job that fails after its first chunk: whose cards were already added has to be in its warnings."""
import json, os, pathlib, subprocess, sys, time, urllib.request, urllib.error
binary, data = sys.argv[1], pathlib.Path(sys.argv[2]).resolve(); port = 18795
work = pathlib.Path("errorpath").resolve(); (work / "cfg").mkdir(parents=True); (work / "ui").mkdir(); (work / "ui/index.html").write_text("<html></html>")
db = work / "demo.pddb"
def call(method, path, body=None):
    r = urllib.request.Request(f"http://localhost:{port}/api{path}", method=method, data=None if body is None else json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(r, timeout=600) as resp: return json.load(resp)
    except urllib.error.HTTPError as e: return {"HTTP": e.code, "body": e.read().decode()[:300]}
p = subprocess.Popen([binary, "serve", str(db), "--port", str(port), "--ui-dir", str(work / "ui"), "--config-dir", str(work / "cfg")], stdout=open(work / "log", "w"), stderr=subprocess.STDOUT)
try:
    for _ in range(200):
        try: call("GET", "/health"); break
        except Exception: time.sleep(0.1)
    first = call("POST", "/import", {"path": str(data / "gg_a"), "store_raw_text": True, "rename_hero_to": "NickA"})
    print("first import:", {k: first.get(k) for k in ("hands_inserted", "warnings", "HTTP", "body")})
    # Duplicates first, then new hands: only new hands need a segment, which cannot be written then.
    mixed = data / "mixed"; mixed.mkdir(); (data / "gg_b").rename(mixed / "a"); (data / "ps").rename(mixed / "b")
    job = call("POST", "/import/start", {"path": str(mixed), "store_raw_text": True, "rename_hero_to": "NickB"})
    locked = False; state = {}
    while True:
        state = call("GET", f"/import/jobs/{job['job_id']}")
        if not locked and state["cards_merged"] > 0:
            os.chmod(db / "segments", 0o555); locked = True
            print("first chunk is saved, segments/ is read-only now:", {k: state[k] for k in ("hands_deduped", "cards_merged")})
        if state["status"] != "running": break
        time.sleep(0.02)
    os.chmod(db / "segments", 0o755)
    print("job:", {k: state.get(k) for k in ("status", "error", "hands_deduped", "cards_merged")})
    warnings = state["warnings"]
    print("warnings:", len(warnings), [w[:230] for w in warnings[:2]])
    ok = state["status"] == "error" and state["cards_merged"] > 0 and any("«NickB»" in w and f"раздач: {state['cards_merged']}" in w for w in warnings)
    print("RESULT:", "the failed import names NickB and the right number of hands" if ok else "NOT as expected")
    sys.exit(0 if ok else 1)
finally:
    p.terminate(); p.wait(20)
