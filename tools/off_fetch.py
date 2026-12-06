#!/usr/bin/env python3
"""Open Food Facts product photos (CC BY-SA). usage: off_fetch.py <out_dir> <queries.json>"""
import json, os, subprocess, sys, time, urllib.parse
UA = "AustraliaTripGuide/1.0 (personal trip planner)"
OUT, Q = sys.argv[1], json.load(open(sys.argv[2]))
os.makedirs(OUT, exist_ok=True)
mp = os.path.join(OUT, "meta.json")
meta = json.load(open(mp)) if os.path.exists(mp) else {}
def get(url):
    r = subprocess.run(["curl", "-sS", "-f", "-L", "-m", "40", "-A", UA, url], capture_output=True)
    if r.returncode: raise RuntimeError(r.stderr.decode()[:100])
    return r.stdout
for pid, q in Q.items():
    if any(k.startswith(pid + "_") for k in meta): continue
    try:
        d = json.loads(get("https://search.openfoodfacts.org/search?" + urllib.parse.urlencode(
            {"q": q, "page_size": 12, "fields": "code,product_name,brands,image_front_url,countries_tags"})))
    except Exception as e:
        print(pid, "FAIL", e, flush=True); time.sleep(5); continue
    hits = [h for h in d.get("hits", []) if h.get("image_front_url")]
    hits.sort(key=lambda h: 0 if any("australia" in c for c in (h.get("countries_tags") or [])) else 1)
    k = 0
    for h in hits[:4]:
        url = h["image_front_url"].replace(".400.jpg", ".full.jpg")
        try: data = get(url)
        except Exception:
            try: data = get(h["image_front_url"])
            except Exception: continue
        fn = f"{pid}_{k}.jpg"; open(os.path.join(OUT, fn), "wb").write(data)
        meta[fn] = {"title": (h.get("product_name") or q) + " (" + h["code"] + ")", "license": "CC BY-SA 3.0",
                    "artist": "Open Food Facts contributors", "page": "https://world.openfoodfacts.org/product/" + h["code"]}
        k += 1
    print(pid, k, flush=True)
    json.dump(meta, open(mp, "w"), ensure_ascii=False, indent=1)
    time.sleep(1.5)
