#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Compose 6 generated panels into a Chinese manhua page for 江山坤舆复 第一章."""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC = sys.argv[1] if len(sys.argv) > 1 else "/tmp/comic"
OUT = sys.argv[2] if len(sys.argv) > 2 else "/tmp/jiangshan-ch1-comic.png"

W, M, G = 1200, 36, 14
HEADER_H = 158
P1_H = 484
PAIR_W = (W - 2 * M - G) // 2   # 557
PAIR_H = 663
P6_H = 484
FOOTER_H = 58
H = M + HEADER_H + P1_H + G + PAIR_H + G + PAIR_H + G + P6_H + FOOTER_H + 30

PAPER = (242, 237, 226)
INK = (24, 22, 20)
RED = (176, 40, 32)

F_TITLE = "/System/Library/Fonts/Supplemental/Songti.ttc"
F_HEI = "/System/Library/Fonts/Hiragino Sans GB.ttc"

def font(path, size, index=0):
    return ImageFont.truetype(path, size, index=index)

f_title = font(F_TITLE, 78, 0)      # Songti SC Black
f_chapter = font(F_TITLE, 38, 1)    # Songti SC Bold
f_tag = font(F_HEI, 21, 2)          # W6
f_page = font(F_TITLE, 64, 3)       # Songti Light
f_narr = font(F_HEI, 23, 2)         # W6
f_bubble = font(F_HEI, 26, 2)
f_bubble_big = font(F_HEI, 34, 2)
f_speaker = font(F_HEI, 17, 2)
f_footer = font(F_HEI, 16, 0)

page = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(page, "RGBA")

def wrap(draw, text, fnt, max_w):
    lines, cur = [], ""
    for ch in text:
        if ch == "\n":
            lines.append(cur); cur = ""; continue
        t = cur + ch
        if draw.textlength(t, font=fnt) <= max_w:
            cur = t
        elif ch in "，。、；：！？”’）》…—":
            cur = t
        else:
            if cur == "":
                cur = ch
            else:
                lines.append(cur); cur = ch
    if cur:
        lines.append(cur)
    return lines

def text_block(draw, x, y, text, fnt, max_w, fill, line_gap=8):
    lines = wrap(draw, text, fnt, max_w)
    asc, desc = fnt.getmetrics()
    lh = asc + desc + line_gap
    for i, ln in enumerate(lines):
        draw.text((x, y + i * lh), ln, font=fnt, fill=fill)
    return len(lines) * lh - line_gap

# ---------------- header ----------------
x0 = M
d.rectangle([x0, 26, W - M, 26 + 2], fill=INK)
# title
title = "江山坤舆复"
d.text((x0, 44), title, font=f_title, fill=INK)
tw = d.textlength(title, font=f_title)
# red seal
seal_x = x0 + tw + 22
seal_y = 58
d.rounded_rectangle([seal_x, seal_y, seal_x + 62, seal_y + 62], radius=6, fill=RED)
d.text((seal_x + 31, seal_y + 31), "卷壹", font=font(F_TITLE, 24, 1), fill=(255, 245, 235), anchor="mm")
# chapter
d.text((seal_x + 84, 50), "第一卷 · 皮岛起家", font=f_chapter, fill=INK)
d.text((seal_x + 84, 98), "第一章　风起云涌", font=font(F_TITLE, 40, 1), fill=INK)
# page number
d.text((W - M, 62), "01", font=f_page, fill=(120, 112, 100), anchor="ra")
d.text((W - M, 140), "漫画 · COMIC", font=f_tag, fill=(120, 112, 100), anchor="ra")
d.rectangle([x0, 26 + HEADER_H - 12, W - M, 26 + HEADER_H - 10], fill=(190, 182, 168))

# ---------------- layout ----------------
y = 26 + HEADER_H
boxes = {
    "p1": (M, y, W - M, y + P1_H),
}
y2 = y + P1_H + G
boxes["p2"] = (M, y2, M + PAIR_W, y2 + PAIR_H)
boxes["p3"] = (M + PAIR_W + G, y2, W - M, y2 + PAIR_H)
y3 = y2 + PAIR_H + G
boxes["p4"] = (M, y3, M + PAIR_W, y3 + PAIR_H)
boxes["p5"] = (M + PAIR_W + G, y3, W - M, y3 + PAIR_H)
y4 = y3 + PAIR_H + G
boxes["p6"] = (M, y4, W - M, y4 + P6_H)

def fit_panel(name):
    x1, y1, x2, y2 = boxes[name]
    w, h = x2 - x1, y2 - y1
    img = Image.open(os.path.join(SRC, name + ".png")).convert("RGB")
    # center-crop to slot aspect
    src_ar = img.width / img.height
    dst_ar = w / h
    if abs(src_ar - dst_ar) > 0.01:
        if src_ar > dst_ar:
            nw = int(img.height * dst_ar)
            left = (img.width - nw) // 2
            img = img.crop((left, 0, left + nw, img.height))
        else:
            nh = int(img.width / dst_ar)
            top = (img.height - nh) // 2
            img = img.crop((0, top, img.width, top + nh))
    img = img.resize((w, h), Image.LANCZOS)
    page.paste(img, (x1, y1))
    d.rectangle([x1, y1, x2, y2], outline=INK, width=4)

for name in ("p1", "p2", "p3", "p4", "p5", "p6"):
    fit_panel(name)

# ---------------- overlays ----------------
def narration(name, fx, fy, fw, text, align="left"):
    x1, y1, x2, y2 = boxes[name]
    w, h = x2 - x1, y2 - y1
    bx, by, bw = x1 + int(w * fx), y1 + int(h * fy), int(w * fw)
    pad = 13
    lines = wrap(d, text, f_narr, bw - 2 * pad)
    asc, desc = f_narr.getmetrics()
    lh = asc + desc + 8
    th = len(lines) * lh - 8 + 2 * pad
    d.rounded_rectangle([bx, by, bx + bw, by + th], radius=4, fill=(12, 12, 14, 195))
    for i, ln in enumerate(lines):
        d.text((bx + pad, by + pad + i * lh), ln, font=f_narr, fill=(246, 242, 232))

def bubble(name, fx, fy, bw, text, fnt=f_bubble, tail="br", speaker=None):
    x1, y1, x2, y2 = boxes[name]
    w, h = x2 - x1, y2 - y1
    bx, by = x1 + int(w * fx), y1 + int(h * fy)
    pad_x, pad_y = 18, 12
    lines = wrap(d, text, fnt, bw - 2 * pad_x)
    asc, desc = fnt.getmetrics()
    lh = asc + desc + 6
    inner_h = len(lines) * lh - 6
    bh = inner_h + 2 * pad_y
    # draw tail first (under bubble)
    tw_, th_ = 22, 34
    if tail == "br":
        pts = [(bx + bw - 54, by + bh - 2), (bx + bw - 34, by + bh - 2), (bx + bw - 22, by + bh + th_)]
    elif tail == "bl":
        pts = [(bx + 34, by + bh - 2), (bx + 54, by + bh - 2), (bx + 22, by + bh + th_)]
    elif tail == "right":
        pts = [(bx + bw - 2, by + bh * 0.45), (bx + bw - 2, by + bh * 0.75), (bx + bw + 28, by + bh * 0.85)]
    else:  # left
        pts = [(bx + 2, by + bh * 0.45), (bx + 2, by + bh * 0.75), (bx - 28, by + bh * 0.85)]
    d.polygon(pts, fill=(255, 255, 253), outline=INK)
    d.rounded_rectangle([bx - 3, by - 3, bx + bw + 3, by + bh + 3], radius=20, fill=INK)
    d.rounded_rectangle([bx + 2, by + 2, bx + bw - 2, by + bh - 2], radius=17, fill=(255, 255, 253))
    for i, ln in enumerate(lines):
        d.text((bx + pad_x, by + pad_y + i * lh), ln, font=fnt, fill=INK)
    if speaker:
        d.rounded_rectangle([bx + 8, by - 26, bx + 8 + d.textlength(speaker, font=f_speaker) + 18, by - 2], radius=10, fill=RED)
        d.text((bx + 17, by - 24), speaker, font=f_speaker, fill=(255, 248, 240))

# P1
narration("p1", 0.018, 0.05, 0.52,
          "大宁永和十年，初冬。辽东与朝鲜之间的皮岛，海面浮着薄冰。金军船队压境，桅杆如林。")

# P2
narration("p2", 0.03, 0.025, 0.70,
          "王不悔站在高地上远眺。粗布战袍破旧，却遮不住棱角分明的面容。")
bubble("p2", 0.27, 0.60, 336, "大人，敌军来得好快！", tail="right", speaker="士兵")
bubble("p2", 0.04, 0.80, 360, "通知兄弟们，准备迎战！", tail="br", speaker="王不悔")

# P3
narration("p3", 0.03, 0.025, 0.72,
          "话音未落，金军红衣火炮已铺天盖地砸向营帐，木屋掀翻，火舌四溅。")

# P4
narration("p4", 0.03, 0.025, 0.88,
          "王不悔抽出腰间佩刀，刀身刻着“忠义”二字，在火光中泛着冷冽的光。")
bubble("p4", 0.10, 0.84, 360, "弟兄们，随我来！", tail="bl", speaker="王不悔")

# P5
narration("p5", 0.03, 0.025, 0.72,
          "金军精锐步步推进，主将阿哈玛身披重甲，狼牙棒长逾寻常。")

# P6
narration("p6", 0.015, 0.05, 0.46,
          "硝烟弥漫，王不悔握紧刀柄，挺身而立，目光如猎鹰般锐利。")
bubble("p6", 0.52, 0.28, 400, "弟兄们！守住阵地！", fnt=f_bubble_big, tail="bl", speaker="王不悔")

# ---------------- footer ----------------
fy = y4 + P6_H + 20
d.rectangle([M, fy - 8, W - M, fy - 7], fill=(190, 182, 168))
d.text((M, fy + 4), "原作《江山坤舆复》 · 第一卷 皮岛起家 · 第一章 风起云涌", font=f_footer, fill=(90, 84, 74))
d.text((W - M, fy + 4), "漫画页 01 · 2026-12-18 · 图像生成 Qwen-Image-2.1-Turbo", font=f_footer, fill=(90, 84, 74), anchor="ra")

page.save(OUT, optimize=True)
print("saved", OUT, page.size)
