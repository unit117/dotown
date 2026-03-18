#!/usr/bin/env python3
"""
Download all DOTOWN pixel art (~1000+ images), organized by category.

Run on your Mac (not in Docker):
    cd /path/to/sonos-now-playing
    python3 download_dotown.py

Requires: Python 3.7+  (uses only stdlib — no pip installs needed)
Images are saved to: ./dotown/<category>/<filename>.png
"""

import os
import re
import sys
import time
import json
import urllib.request
from html.parser import HTMLParser
from concurrent.futures import ThreadPoolExecutor, as_completed

BASE = "https://dotown.maeda-design-room.net"
OUT_DIR = os.path.dirname(os.path.abspath(__file__))

CATEGORIES = [
    "chargespot", "giveandgiven", "guest", "maebon3", "maeda",
    "event", "sports", "character", "food", "creatures",
    "plant", "vehicle", "town", "interesting", "other",
]

HEADERS = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"}


class ItemParser(HTMLParser):
    """Extract (page_url, thumb_url) pairs from category listing pages."""
    def __init__(self):
        super().__init__()
        self._link = None
        self.items = []

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if tag == "a":
            href = d.get("href", "")
            if re.match(r"https?://dotown\.maeda-design-room\.net/\d+/?$", href):
                self._link = href
            else:
                self._link = None
        elif tag == "img" and self._link:
            src = d.get("src", "")
            if "wp-content/uploads" in src:
                self.items.append((self._link, src))

    def handle_endtag(self, tag):
        if tag == "a":
            self._link = None


class DownloadBtnParser(HTMLParser):
    """Extract the download button href from an individual item page."""
    def __init__(self):
        super().__init__()
        self.url = None

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if tag == "a" and "download" in d and d.get("href", "").endswith(".png"):
            self.url = d["href"]


def fetch(url, retries=3, binary=False):
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.read() if binary else r.read().decode("utf-8", errors="replace")
        except Exception as e:
            if attempt == retries - 1:
                return None
            time.sleep(0.5 * (attempt + 1))


def discover_items():
    """Scrape every category (with pagination) to find all item URLs."""
    all_items = {}  # img_url -> category
    for cat in CATEGORIES:
        page = 1
        cat_count = 0
        while True:
            url = f"{BASE}/category/{cat}/" if page == 1 else f"{BASE}/category/{cat}/page/{page}/"
            html = fetch(url)
            if not html:
                break
            p = ItemParser()
            p.feed(html)
            if not p.items:
                break
            for _, img in p.items:
                if img not in all_items:
                    all_items[img] = cat
                    cat_count += 1
            page += 1
        print(f"  {cat}: {cat_count} images")
    return all_items


def download_one(img_url, cat):
    """Download a single image. Returns (success, filepath, size)."""
    cat_dir = os.path.join(OUT_DIR, cat)
    os.makedirs(cat_dir, exist_ok=True)
    fname = img_url.split("/")[-1]
    fpath = os.path.join(cat_dir, fname)

    if os.path.exists(fpath) and os.path.getsize(fpath) > 100:
        return True, fpath, os.path.getsize(fpath)  # already downloaded

    data = fetch(img_url, binary=True)
    if data and len(data) > 100:
        with open(fpath, "wb") as f:
            f.write(data)
        return True, fpath, len(data)
    return False, fpath, 0


def main():
    print("=" * 60)
    print("DOTOWN Pixel Art Downloader")
    print(f"Saving to: {OUT_DIR}")
    print("=" * 60)

    # Phase 1: Discover
    print("\nPhase 1: Discovering items across all categories...")
    items = discover_items()
    print(f"\nFound {len(items)} unique images\n")

    # Phase 2: Download (parallel, 4 threads, polite)
    print("Phase 2: Downloading...")
    ok = 0
    fail = 0
    skip = 0
    total = len(items)

    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = {}
        for img_url, cat in items.items():
            f = pool.submit(download_one, img_url, cat)
            futures[f] = img_url
            time.sleep(0.05)  # stagger submissions to be polite

        for i, f in enumerate(as_completed(futures), 1):
            success, fpath, size = f.result()
            if success and size > 0:
                if "already" not in str(size):
                    ok += 1
                else:
                    skip += 1
            else:
                fail += 1
                print(f"  FAIL: {futures[f]}")
            if i % 100 == 0 or i == total:
                print(f"  [{i}/{total}] downloaded={ok} failed={fail}")

    print(f"\nDone! {ok} downloaded, {fail} failed")
    print(f"Saved to: {OUT_DIR}\n")

    # Phase 3: Stats
    print("Phase 3: Size analysis...")
    try:
        from PIL import Image
        sizes = {}
        pix_counts = {}
        count = 0
        for cat in os.listdir(OUT_DIR):
            cdir = os.path.join(OUT_DIR, cat)
            if not os.path.isdir(cdir):
                continue
            for fname in os.listdir(cdir):
                try:
                    with Image.open(os.path.join(cdir, fname)) as im:
                        w, h = im.size
                        key = f"{w}x{h}"
                        sizes[key] = sizes.get(key, 0) + 1
                        # Estimate "true" pixel art resolution by finding unique-color grid
                        pix = im.convert("RGBA").load()
                        # sample: check pixel (0,0) vs (1,0) — if same, the art is upscaled
                        count += 1
                except:
                    pass
        print(f"  Total images: {count}")
        print(f"  Top canvas sizes:")
        for sz, n in sorted(sizes.items(), key=lambda x: -x[1])[:15]:
            print(f"    {sz}: {n}")

        # Estimate true pixel art res by downsampling one image
        sample_path = None
        for cat in os.listdir(OUT_DIR):
            cdir = os.path.join(OUT_DIR, cat)
            if os.path.isdir(cdir):
                for f in os.listdir(cdir):
                    if f.endswith(".png"):
                        sample_path = os.path.join(cdir, f)
                        break
            if sample_path:
                break
        if sample_path:
            with Image.open(sample_path) as im:
                im = im.convert("RGBA")
                w, h = im.size
                pix = im.load()
                # Find the "block size" — smallest repeated unit
                block = 1
                for bs in range(2, min(w, 100)):
                    if w % bs != 0:
                        continue
                    match = True
                    for y in range(min(h, 20)):
                        for x in range(min(w, 20)):
                            bx, by = (x // bs) * bs, (y // bs) * bs
                            if pix[x, y] != pix[bx, by]:
                                match = False
                                break
                        if not match:
                            break
                    if match:
                        block = bs
                        break
                true_w = w // block
                true_h = h // block
                print(f"\n  Sample: {os.path.basename(sample_path)}")
                print(f"    Canvas: {w}x{h}, block size: {block}px, true pixel art: ~{true_w}x{true_h}")
    except ImportError:
        print("  (Install Pillow for size analysis: pip3 install Pillow)")

    print("\nAll done!")


if __name__ == "__main__":
    main()
