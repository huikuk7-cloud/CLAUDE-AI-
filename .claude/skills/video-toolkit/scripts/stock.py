#!/usr/bin/env python3
"""Free stock video/photos/music from Pexels and Pixabay (commercial use OK, no credit required).
Search:   stock.py pexels-video "ocean waves" [--orientation portrait]
          stock.py pexels-photo "coffee"      [--orientation portrait]
          stock.py pixabay-video "forest"
          stock.py pixabay-photo "sunset"
Download: add --get N to download the first N results into --out (default stock/).
Keys: Pexels key from the PEXELS_API_KEY env var, or injected by the network proxy for api.pexels.com.
      Pixabay key from the PIXABAY_API_KEY env var (Pixabay takes the key in the URL)."""
import argparse, json, os, sys, urllib.parse, urllib.request
p = argparse.ArgumentParser()
p.add_argument("src", choices=["pexels-video", "pexels-photo", "pixabay-video", "pixabay-photo"]); p.add_argument("query")
p.add_argument("--orientation", default="portrait", choices=["portrait", "landscape", "square", "any"])
p.add_argument("--get", type=int, default=0); p.add_argument("--out", default="stock"); a = p.parse_args()
def fetch(url, headers=None): return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "video-toolkit", **(headers or {})})))
items = []
if a.src.startswith("pexels"):
    h = {"Authorization": os.environ["PEXELS_API_KEY"]} if os.environ.get("PEXELS_API_KEY") else {}
    q = {"query": a.query, "per_page": 15}
    if a.orientation != "any": q["orientation"] = a.orientation
    if a.src == "pexels-video":
        for v in fetch("https://api.pexels.com/videos/search?" + urllib.parse.urlencode(q), h)["videos"]:
            f = max((f for f in v["video_files"] if f.get("width")), key=lambda f: f["width"] * f["height"])
            items.append((f"pexels_{v['id']}.mp4", f["link"], f"{f['width']}x{f['height']} {v['duration']}s by {v['user']['name']}"))
    else:
        for ph in fetch("https://api.pexels.com/v1/search?" + urllib.parse.urlencode(q), h)["photos"]:
            items.append((f"pexels_{ph['id']}.jpg", ph["src"]["original"], f"{ph['width']}x{ph['height']} by {ph['photographer']}"))
else:
    key = os.environ.get("PIXABAY_API_KEY") or sys.exit("Set PIXABAY_API_KEY (environment settings).")
    q = {"key": key, "q": a.query, "per_page": 20, "safesearch": "true"}
    if a.src == "pixabay-video":
        for v in fetch("https://pixabay.com/api/videos/?" + urllib.parse.urlencode(q))["hits"]:
            best = next(v["videos"][k] for k in ("large", "medium", "small") if v["videos"].get(k, {}).get("url"))
            items.append((f"pixabay_{v['id']}.mp4", best["url"], f"{best['width']}x{best['height']} {v['duration']}s by {v['user']}"))
    else:
        if a.orientation in ("portrait", "landscape"): q["orientation"] = {"portrait": "vertical", "landscape": "horizontal"}[a.orientation]
        for ph in fetch("https://pixabay.com/api/?" + urllib.parse.urlencode(q))["hits"]:
            items.append((f"pixabay_{ph['id']}.jpg", ph["largeImageURL"], f"{ph['imageWidth']}x{ph['imageHeight']} by {ph['user']}"))
for i, (name, url, info) in enumerate(items):
    print(f"{i+1:2}. {name} | {info}")
    if i < a.get:
        os.makedirs(a.out, exist_ok=True); dst = os.path.join(a.out, name)
        urllib.request.urlretrieve(url, dst); print("    saved", dst)
