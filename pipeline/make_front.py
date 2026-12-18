#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成卷首目录页（目录-1.png / 目录-2.png，1088×1536）。

页序：1 封面 / 2-3 目录 / 4 起第 1 章扉页，每章 4 页（1 扉页 + 3 正文）。
"""
import pathlib
import sys
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common  # noqa: E402

VOL = common.VOL
FRONT = VOL / '00-卷首'
CAT = common.CATALOG
SONGTI = common.SONGTI
HIRA = common.HIRA
PAPER = (244, 239, 228)
INK = (58, 51, 42)
ACCENT = (142, 47, 36)
W, H = 1088, 1536


def f_song(size, bold=False):
    return ImageFont.truetype(SONGTI, size, index=0 if bold else 6)


def f_hira(size):
    return ImageFont.truetype(HIRA, size)


def dotted_width(draw, x0, x1, y, color, step=12, r=1):
    x = x0
    while x < x1:
        draw.ellipse([x, y - r, x + r * 2, y + r], fill=color)
        x += step


def make_page(entries, page_idx, total_pages):
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)
    # 右上角小字
    d.text((W - 96, 84), f'{page_idx:02d} / {total_pages:02d}', font=f_hira(20), fill=(150, 140, 124), anchor='rt')
    if page_idx == 1:
        d.text((96, 96), '目 录', font=f_song(92, bold=True), fill=INK)
        d.text((100, 214), 'C O N T E N T S', font=f_hira(24), fill=ACCENT)
        d.line([(96, 266), (W - 96, 266)], fill=ACCENT, width=3)
        d.line([(96, 274), (W - 96, 274)], fill=(210, 200, 182), width=1)
    else:
        d.text((96, 96), '目 录', font=f_song(52, bold=True), fill=INK)
        d.text((250, 124), '（续）', font=f_song(28), fill=(120, 110, 96))
        d.line([(96, 190), (W - 96, 190)], fill=ACCENT, width=3)
        d.line([(96, 198), (W - 96, 198)], fill=(210, 200, 182), width=1)

    top = 320 if page_idx == 1 else 250
    row_h = 64 if page_idx == 1 else 68
    for i, (c, page_no) in enumerate(entries):
        y = top + i * row_h
        label = f'第{c["cn"]}章'
        d.text((100, y), label, font=f_song(24, bold=True), fill=ACCENT, anchor='ls')
        num_w = d.textlength(label, font=f_song(24, bold=True))
        tx = 100 + num_w + 26
        title = c['title']
        d.text((tx, y), title, font=f_song(30), fill=INK, anchor='ls')
        tw = d.textlength(title, font=f_song(30))
        pno = str(page_no)
        pw = d.textlength(pno, font=f_hira(24))
        d.text((W - 100, y), pno, font=f_hira(24), fill=INK, anchor='rs')
        x0 = tx + tw + 16
        x1 = W - 100 - pw - 16
        if x1 > x0 + 20:
            dotted_width(d, x0, x1, y - 8, (176, 164, 144))
    # 页脚
    d.line([(96, H - 96), (W - 96, H - 96)], fill=(210, 200, 182), width=1)
    d.text((96, H - 68), '《江山坤舆复》· 第一卷 皮岛起家', font=f_song(20), fill=(120, 110, 96), anchor='ls')
    d.text((W - 96, H - 68), '全卷 33 章 · 132 页', font=f_hira(20), fill=(120, 110, 96), anchor='rs')
    return im


def main():
    FRONT.mkdir(parents=True, exist_ok=True)
    entries = [(c, 4 + (c['no'] - 1) * 4) for c in CAT]
    p1 = entries[:17]
    p2 = entries[17:]
    make_page(p1, 1, 2).save(FRONT / '目录-1.png')
    make_page(p2, 2, 2).save(FRONT / '目录-2.png')
    print('✓ 目录-1.png / 目录-2.png')


if __name__ == '__main__':
    main()
