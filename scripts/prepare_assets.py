#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""원본 사진 → 웹용 크롭/압축 + 정적 지도 생성 (OpenStreetMap 타일)"""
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
    target = ratio
    if w / h > target:
        nw = int(h * target)
        left = int((w - nw) * focus_x)
        box = (left, 0, left + nw, h)
    else:
        nh = int(w / target)
        top = int((h - nh) * focus_y)
        box = (0, top, w, top + nh)
    return im.crop(box)


def save(im, name, width, quality=78):
    h = int(im.size[1] * width / im.size[0])
    im = im.resize((width, h), Image.LANCZOS)
    path = os.path.join(SRC, name)
    im.convert("RGB").save(path, "JPEG", quality=quality, optimize=True, progressive=True)
    print("%-34s %4dx%-4d %6.1fKB" % (name, im.size[0], im.size[1], os.path.getsize(path) / 1024))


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


def build_map(slug, lat, lon, zoom, name):
    x, y = tile_xy(lat, lon, zoom)
    sheet = Image.new("RGB", (512 * 2, 512 * 2), "#eef1f0")
    for dx in (0, 1):
        for dy in (0, 1):
            try:
                t = fetch_tile(zoom, x + dx, y + dy)
                sheet.paste(t, (dx * 512, dy * 512))
            except Exception as e:  # noqa
                print("tile fail", slug, dx, dy, e)
    # 중심에 맞춰 크롭 (핀은 CSS로 올림)
    sheet = crop_to(sheet, 16 / 10, 0.5, 0.5)
    save(sheet, "map-%s.jpg" % slug, 960, 82)


def main():
    with open(os.path.join(CFG, "sample-01.json"), encoding="utf-8") as f:
        d1 = json.load(f)
    with open(os.path.join(CFG, "sample-02.json"), encoding="utf-8") as f:
        d2 = json.load(f)
    with open(os.path.join(CFG, "sample-03.json"), encoding="utf-8") as f:
        d3 = json.load(f)

    for theme in ("internal", "dental", "hanbang"):
        im = Image.open(os.path.join(SRC, "hero-%s.jpg" % theme))
        tall = crop_to(im, 4 / 4.7)
        save(tall, "hero-%s-tall.jpg" % theme, 880, 74)
        wide = crop_to(im, 16 / 8.4)
        save(wide, "hero-%s-wide.jpg" % theme, 1440, 74)
        og = crop_to(im, 1200 / 630)
        save(og, "og-sample-%s.jpg" % {"internal": "01", "dental": "02", "hanbang": "03"}[theme], 1200, 75)

    for theme, fn in (("internal", "doctor-internal"), ("dental", "doctor-dental"), ("hanbang", "doctor-hanbang")):
        im = Image.open(os.path.join(SRC, fn + ".jpg"))
        save(crop_to(im, 4 / 5, 0.5, 0.34), fn + ".jpg", 320, 80)

    for fn in ("facility-exam", "facility-wait", "facility-hanbang", "exterior"):
        im = Image.open(os.path.join(SRC, fn + ".jpg"))
        save(crop_to(im, 4 / 3), fn + ".jpg", 720, 76)
    # 내과 시설 사진 하나는 히어로 재사용 → 별도 크롭
    im = Image.open(os.path.join(SRC, "hero-internal.jpg"))
    save(crop_to(im, 4 / 3), "facility-room.jpg", 720, 76)

    for doc in (d1, d2, d3):
        build_map(doc["slug"], doc["geo"]["lat"], doc["geo"]["lng"], doc.get("mapZoom", 16), doc["name"])


if __name__ == "__main__":
    main()
