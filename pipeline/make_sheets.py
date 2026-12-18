#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成联页缩略图（每张 2 章 8 页，4 列 × 2 行），用于全卷目检。

用法：/usr/bin/python3 make_sheets.py --chapters 1-33 --out /tmp/vol1_sheets
"""
import argparse
import pathlib
import sys
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common  # noqa: E402

CELL_W = 286
PAGE_H = 404
LABEL_H = 26
COLS, ROWS = 4, 2
SONGTI = common.SONGTI
HIRA = common.HIRA


def chapter_images(no):
    c = common.CAT_BY_NO[no]
    ch = common.VOL / c['folder']
    imgs = []
    t = ch / '页-00-扉页' / '扉页.png'
    if t.exists():
        imgs.append((f'第{c["cn"]}章 {c["title"]} · 扉页', t))
    for i in (1, 2, 3):
        p = None
        for sub in ('页-%02d' % i, '页-%d' % i):
            if (ch / sub / '成品页.png').exists():
                p = ch / sub / '成品页.png'
                break
        if p:
            imgs.append((f'ch{no:02d} P{i:02d}', p))
    return imgs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--chapters', default='1-33')
    ap.add_argument('--out', default='/tmp/vol1_sheets')
    ap.add_argument('--per-sheet', type=int, default=2)
    a = ap.parse_args()
    nums = []
    for part in a.chapters.split(','):
        if '-' in part:
            x, y = part.split('-')
            nums.extend(range(int(x), int(y) + 1))
        else:
            nums.append(int(part))
    outdir = pathlib.Path(a.out)
    outdir.mkdir(parents=True, exist_ok=True)
    label_font = ImageFont.truetype(HIRA, 16)
    sheets = []
    step = a.per_sheet
    for si in range(0, len(nums), step):
        group = nums[si:si + step]
        items = []
        for no in group:
            items.extend(chapter_images(no))
        if not items:
            continue
        sheet = Image.new('RGB', (COLS * CELL_W, ROWS * (PAGE_H + LABEL_H)), (250, 248, 242))
        d = ImageDraw.Draw(sheet)
        for idx, (label, path) in enumerate(items[:COLS * ROWS]):
            try:
                im = Image.open(path).convert('RGB')
            except Exception:
                continue
            im.thumbnail((CELL_W - 8, PAGE_H), Image.LANCZOS)
            cx = (idx % COLS) * CELL_W + (CELL_W - im.width) // 2
            cy = (idx // COLS) * (PAGE_H + LABEL_H) + (PAGE_H - im.height) // 2
            sheet.paste(im, (cx, cy))
            lx = (idx % COLS) * CELL_W + 4
            ly = (idx // COLS) * (PAGE_H + LABEL_H) + PAGE_H + 4
            d.text((lx, ly), label, font=label_font, fill=(60, 52, 44))
        name = f'sheet-{group[0]:02d}-{group[-1]:02d}.jpg'
        outp = outdir / name
        sheet.save(outp, quality=82)
        sheets.append(str(outp))
        print(outp)
    print(f'TOTAL {len(sheets)} sheets')


if __name__ == '__main__':
    main()
