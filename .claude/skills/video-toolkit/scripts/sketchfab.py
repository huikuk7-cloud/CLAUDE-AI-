#!/usr/bin/env python3
"""Sketchfab 3D models. Search needs no key. Download uses the token the network proxy injects for api.sketchfab.com.
Search:   sketchfab.py search "keyword" [--commercial]
Download: sketchfab.py get <uid> [--out dir]   -> model.glb
Always check the licence: for ads use CC Attribution / CC0 and credit the author."""
import argparse, json, os, urllib.parse, urllib.request
API = "https://api.sketchfab.com/v3"
def get(url): return json.load(urllib.request.urlopen(url))
p = argparse.ArgumentParser(); p.add_argument("cmd", choices=["search", "get"]); p.add_argument("arg")
p.add_argument("--commercial", action="store_true"); p.add_argument("--out", default="sketchfab"); a = p.parse_args()
if a.cmd == "search":
    q = {"type": "models", "downloadable": "true", "q": a.arg, "count": 24}
    if a.commercial: q["license"] = "by"
    for r in get(f"{API}/search?{urllib.parse.urlencode(q)}")["results"]:
        print(r["uid"], "|", r["name"], "|", (r.get("license") or {}).get("label", "?"), "| by", r["user"]["username"])
else:
    os.makedirs(a.out, exist_ok=True)
    meta = get(f"{API}/models/{a.arg}")
    d = get(f"{API}/models/{a.arg}/download")
    dst = os.path.join(a.out, f"{a.arg}.glb"); urllib.request.urlretrieve(d["glb"]["url"], dst)
    print("Saved", dst, "|", meta["name"], "|", (meta.get("license") or {}).get("label"), "| credit:", meta["user"]["displayName"])
