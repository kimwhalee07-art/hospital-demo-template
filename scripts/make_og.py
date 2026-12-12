# -*- coding: utf-8 -*-
"""OG 이미지(브랜드 카드) 생성 — 사진 대신 타이포그래피 카드"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "public", "img")
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(size, bold=False):
    for p in (
        "/workspace/fonts/Pretendard-Bold.otf" if bold else "/workspace/fonts/Pretendard-Medium.otf",
        "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf",
        FONT,
    ):
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                continue
    return ImageFont.load_default()


def card(name, type_label, sub, color, path):
    W, H = 1200, 630
    im = Image.new("RGB", (W, H), color)
    d = ImageDraw.Draw(im, "RGBA")
    # 대각선 라인 패턴
    for x in range(-H, W, 46):
        d.line([(x, H), (x + H, 0)], fill=(255, 255, 255, 12), width=1)
    # 우상단 글로우 (블러 처리)
    glow = Image.new("L", (W, H), 0)
    gd = ImageDraw.Draw(glow)
    gd.ellipse([W - 620, -460, W - 40, 140], fill=54)
    glow = glow.filter(ImageFilter.GaussianBlur(110))
    im = Image.composite(Image.new("RGB", (W, H), (255, 255, 255)), im, glow)
    im = Image.blend(im, Image.new("RGB", (W, H), color), 0.62)
    d = ImageDraw.Draw(im, "RGBA")
    for x in range(-H, W, 46):
        d.line([(x, H), (x + H, 0)], fill=(255, 255, 255, 8), width=1)
    d.text((80, 92), type_label, font=font(26, True), fill=(255, 255, 255, 170))
    d.text((80, 250), name, font=font(78, True), fill=(255, 255, 255, 255))
    d.text((80, 372), sub, font=font(30), fill=(255, 255, 255, 200))
    d.line([(80, 470), (200, 470)], fill=(255, 255, 255, 90), width=2)
    d.text((80, 500), "홈페이지 제작 시안 · 48시간 미리보기", font=font(24), fill=(255, 255, 255, 150))
    im.save(path, "JPEG", quality=86, optimize=True)
    print(os.path.basename(path), os.path.getsize(path) // 1024, "KB")


if __name__ == "__main__":
    card("○○내과의원", "내과 · 가정의학과", "진료시간 · 오시는 길 · 비급여 진료비", (11, 79, 108), os.path.join(OUT, "og-sample-01.jpg"))
    card("○○치과의원", "치과", "진료시간 · 오시는 길 · 비급여 진료비", (29, 111, 184), os.path.join(OUT, "og-sample-02.jpg"))
    card("○○한의원", "한의원", "진료시간 · 오시는 길 · 비급여 진료비", (95, 109, 67), os.path.join(OUT, "og-sample-03.jpg"))
