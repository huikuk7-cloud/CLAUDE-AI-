#!/usr/bin/env python3
"""Free CC0 assets from Poly Haven (HDRIs, textures, 3D models) - no key needed.
Search:   polyhaven.py search hdris|textures|models [keyword]
Download: polyhaven.py get <asset_id> [--res 2k|4k] [--fmt hdr|exr|blend|gltf] [--out dir]"""
import argparse, json, os, urllib.request
API = "https://api.polyhaven.com"
UA = {"User-Agent": "video-toolkit"}
def get(url): return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA)))
p = argparse.ArgumentParser(); p.add_argument("cmd", choices=["search", "get"]); p.add_argument("arg")
p.add_argument("kw", nargs="?", default=""); p.add_argument("--res", default="2k")
p.add_argument("--fmt", default=None); p.add_argument("--out", default="polyhaven"); a = p.parse_args()
if a.cmd == "search":
    items = get(f"{API}/assets?t={a.arg}")
    hits = [(k, v["name"]) for k, v in items.items() if a.kw.lower() in (k + v["name"] + " ".join(v.get("tags", []))).lower()]
    for k, n in hits[:30]: print(k, "|", n)
    print(len(hits), "matches")
else:
    files = get(f"{API}/files/{a.arg}"); os.makedirs(a.out, exist_ok=True)
    if "hdri" in files:
        fmt = a.fmt or "hdr"; f = files["hdri"][a.res][fmt]; todo = [(f["url"], {})]
    elif "gltf" in files or "blend" in files:
        fmt = a.fmt or "gltf"; f = files[fmt][a.res][fmt]; todo = [(f["url"], f.get("include", {}))]
    else:  # texture set: download each map as jpg/png
        todo = [(v[a.res].get("jpg", v[a.res].get("png"))["url"], {}) for k, v in files.items() if a.res in v and k not in ("blend", "gltf", "mtlx")]
    for url, inc in todo:
        for rel, meta in [(os.path.basename(url), {"url": url})] + list(inc.items()):
            dst = os.path.join(a.out, rel); os.makedirs(os.path.dirname(dst), exist_ok=True)
            urllib.request.urlretrieve(meta["url"], dst); print("Saved", dst)
