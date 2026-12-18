#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""给成品漫画页加一条书刊式页脚（纸色条 + 书名 + 原作名）。

用法：
  python3 add_footer.py --in 成品页.png --out 成品页.png --chapter "第一章 风起云涌"
  python3 add_footer.py --in 成品页.png --out 成品页.png --chapter "第一章 风起云涌" --bar 44

说明：
  - 页脚条追加在图片底部（不改动画面），宽度与页面一致，高度默认 46px；
  - 左侧：《江山坤舆复》· <chapter>；右侧：<right>（如：第一卷 · 皮岛起家）；
  - 只为「文字模式 C · 成品页」加；无字页不要加。
"""
import argparse
import os
import pathlib
from PIL import Image, ImageDraw, ImageFont

SONGTI = os.environ.get("COMIC_SONGTI", "/System/Library/Fonts/Supplemental/Songti.ttc")
PAPER = (244, 239, 228)
INK = (58, 51, 42)
ACCENT = (142, 47, 36)


def load_font(size, bold=False):
    try:
        return ImageFont.truetype(SONGTI, size, index=0 if bold else 6)
    except Exception:
        return ImageFont.load_default()


def add_footer(page_path, out_path, book="江山坤舆复", chapter="", right="", bar=46):
    src = Image.open(page_path).convert("RGB")
    W, H = src.size
    canvas = Image.new("RGB", (W, H + bar), PAPER)
    canvas.paste(src, (0, 0))
    d = ImageDraw.Draw(canvas)
    # 顶部一条细红线作为分隔
    d.line([(0, H), (W, H)], fill=ACCENT, width=2)
    margin = max(20, int(W * 0.026))
    fs = max(14, int(bar * 0.42))
    f = load_font(fs)
    fb = load_font(fs, bold=True)
    left = f"《{book}》"
    mid = f" · {chapter}" if chapter else ""
    tw = d.textlength(left, font=fb)
    d.text((margin, H + bar / 2), left, font=fb, fill=INK, anchor="lm")
    if mid:
        d.text((margin + tw, H + bar / 2), mid, font=f, fill=INK, anchor="lm")
    if right:
        d.text((W - margin, H + bar / 2), right, font=f, fill=INK, anchor="rm")
    out = pathlib.Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out)
    print(f"✓ {out} (+{bar}px footer, {W}×{H + bar})")


def main():
    ap = argparse.ArgumentParser(description="成品漫画页加页脚")
    ap.add_argument("--in", dest="inp", required=True, help="输入成品页（已完成叠字）")
    ap.add_argument("--out", required=True, help="输出页（可与输入相同，原地覆盖）")
    ap.add_argument("--book", default="江山坤舆复", help="书名（默认：江山坤舆复）")
    ap.add_argument("--chapter", default="", help="章节名，如：第一章 风起云涌")
    ap.add_argument("--right", default="", help="页脚右侧文字，如：第一卷 · 皮岛起家")
    ap.add_argument("--bar", type=int, default=46, help="页脚条高度 px（默认 46）")
    a = ap.parse_args()
    add_footer(a.inp, a.out, a.book, a.chapter, a.right, a.bar)


if __name__ == "__main__":
    main()
