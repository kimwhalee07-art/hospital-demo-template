#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""정적 지도 생성 (OpenStreetMap 타일) + 보조 이미지 도구

사진은 병원에서 받은 실제 사진만 씁니다. 이 스크립트는 지도 이미지만 만듭니다.
  python3 scripts/prepare_assets.py
"""
import json
import math
import os
import urllib.request

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "public", "img")
CFG = os.path.join(ROOT, "config", "hospitals")
UA = "ClinicDemoTemplate/1.0 (contact: kimwhalee07@gmail.com)"


def crop_to(im, ratio, focus_x=0.5, focus_y=0.5):
    w, h = im.size
    if w / h > ratio:
        nw = int(h * ratio)
        left = int((w - nw) * focus_x)
        box = (left, 0, left + nw, h)
    else:
        nh = int(w / ratio)
        top = int((h - nh) * focus_y)
        box = (0, top, w, top + nh)
    return im.crop(box)


def save(im, name, width, quality=78):
    h = int(im.size[1] * width / im.size[0])
    im = im.resize((width, h), Image.LANCZOS)
    path = os.path.join(SRC, name)
    im.convert("RGB").save(path, "JPEG", quality=quality, optimize=True, progressive=True)
    print("%-30s %4dx%-4d %6.1fKB" % (name, im.size[0], im.size[1], os.path.getsize(path) / 1024))


def tile_xy(lat, lon, z):
    n = 2 ** z
    x = int((lon + 180.0) / 360.0 * n)
    lat_r = math.radians(lat)
    y = int((1.0 - math.log(math.tan(lat_r) + 1 / math.cos(lat_r)) / math.pi) / 2.0 * n)
    return x, y


def fetch_tile(z, x, y):
    url = "https://tile.openstreetmap.org/%d/%d/%d.png" % (z, x, y)
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "image/png"})
    with urllib.request.urlopen(req, timeout=20) as r:
        data = r.read()
    tmp = os.path.join("/tmp", "tile-%d-%d-%d.png" % (z, x, y))
    with open(tmp, "wb") as f:
        f.write(data)
    return Image.open(tmp).convert("RGB")


def build_map(slug, lat, lon, zoom):
    x, y = tile_xy(lat, lon, zoom)
    cols, rows = 4, 3
    sheet = Image.new("RGB", (256 * cols, 256 * rows), "#eef1f0")
    for dx in range(cols):
        for dy in range(rows):
            try:
                sheet.paste(fetch_tile(zoom, x - 1 + dx, y - 1 + dy), (dx * 256, dy * 256))
            except Exception as e:  # noqa
                print("tile fail", slug, dx, dy, e)
    sheet = crop_to(sheet, 16 / 10)
    save(sheet, "map-%s.jpg" % slug, 960, 82)


def main():
    for fn in sorted(os.listdir(CFG)):
        if not fn.endswith(".json"):
            continue
        with open(os.path.join(CFG, fn), encoding="utf-8") as f:
            doc = json.load(f)
        build_map(doc["slug"], doc["geo"]["lat"], doc["geo"]["lng"], doc.get("mapZoom", 16))


if __name__ == "__main__":
    main()
