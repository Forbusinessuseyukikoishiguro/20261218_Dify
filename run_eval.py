"""評価用質問50問.csv をチャットフローに順に投げ、回答列を埋める。判定(○×)は人が行う。
使い方: DIFY_API_KEY=app-xxxx python3 run_eval.py [改善用|確認用]"""
import csv, json, os, sys, time, urllib.request, urllib.error

BASE = os.environ.get("DIFY_BASE_URL", "http://localhost/v1")
KEY = os.environ["DIFY_API_KEY"]

def ask(q):
    body = json.dumps({"inputs": {}, "query": q, "response_mode": "blocking", "user": "eval"}).encode()
    req = urllib.request.Request(f"{BASE}/chat-messages", body,
        {"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"})
    for i in range(3):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)["answer"]
        except urllib.error.HTTPError as e:
            err = f"ERROR HTTP {e.code}"
            if e.code != 429 and e.code < 500:
                break
        except Exception as e:
            err = f"ERROR {type(e).__name__}"
        if i < 2:
            time.sleep(2 ** i)
    return err

rows = list(csv.DictReader(open("評価用質問50問.csv", encoding="utf-8-sig")))
target = sys.argv[1] if len(sys.argv) > 1 else "改善用"
out = [r for r in rows if r["区分"] == target]
for r in out:
    r["回答"] = ask(r["質問"])
    print(r["No"], r["回答"][:40])
with open(f"評価結果_{target}.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys())
    w.writeheader()
    w.writerows(out)
