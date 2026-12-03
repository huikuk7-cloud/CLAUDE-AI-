#!/usr/bin/env python3
"""Remove image background (rembg). Usage: rmbg.py in.jpg out.png [--model isnet-general-use|u2net_human_seg|birefnet-portrait]"""
import argparse
from rembg import remove, new_session
from PIL import Image
p = argparse.ArgumentParser(); p.add_argument("inp"); p.add_argument("out")
p.add_argument("--model", default="isnet-general-use"); a = p.parse_args()
remove(Image.open(a.inp), session=new_session(a.model)).save(a.out)
print("Saved", a.out)
