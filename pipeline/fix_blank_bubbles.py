#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""修补无字页里模型自绘的空白气泡：以背景 inpaint 抹除，再重新叠字加页脚。

已确认的空泡位置（成品页像素坐标 x,y,w,h）：
  ch04 P02: (900,36,168,148)
  ch06 P01: (0,704,144,136)
  ch06 P02: (924,28,164,140), (924,704,156,136)
  ch07 P02: (940,16,148,236), (0,1328,128,192)
  ch10 P02: (892,12,192,156)
  ch11 P02: (892,40,180,120), (912,1360,156,128)
  ch14 P02: (40,1308,144,132)
  ch14 P03: (20,32,180,204)
  ch15 P02: (820,28,228,172)
  ch16 P01: (4,700,184,124)
  ch16 P03: (28,28,164,140)
  ch17 P01: (4,664,136,144)
  ch19 P02: (904,32,176,144)

用法：
  /usr/bin/python3 fix_blank_bubbles.py --trial 15-2 --out /tmp/fix_trial.jpg
  /usr/bin/python3 fix_blank_bubbles.py --apply
"""
import argparse
import json
import pathlib
import shutil
import sys

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common  # noqa: E402
import run_batch  # noqa: E402

sys.path.insert(0, str(common.TOOLS))
import add_footer  # noqa: E402

TARGETS = {
    (4, 2): [(900, 36, 168, 148)],
    (6, 1): [(0, 704, 144, 136)],
    (6, 2): [(924, 28, 164, 140), (924, 704, 156, 136)],
    (7, 2): [(940, 16, 148, 236), (0, 1328, 128, 192)],
    (10, 2): [(892, 12, 192, 156)],
    (11, 2): [(892, 40, 180, 120), (912, 1360, 156, 128)],
    (14, 2): [(40, 1308, 144, 132)],
    (14, 3): [(20, 32, 180, 204)],
    (15, 2): [(820, 28, 228, 172)],
    (16, 1): [(4, 700, 184, 124)],
    (16, 3): [(28, 28, 164, 140)],
    (17, 1): [(4, 664, 136, 144)],
    (19, 2): [(904, 32, 176, 144)],
}


def page_dir(no, i):
    c = common.CAT_BY_NO[no]
    ch = common.VOL / c['folder']
    for sub in ('页-%02d' % i, '页-%d' % i):
        if (ch / sub).exists():
            return ch / sub, c['folder'].replace('-', ' ')
    raise SystemExit(f'找不到 ch{no} P{i}')


def build_mask(img, boxes, dilate=14):
    """在无字页上构造 mask：每个 bbox 内与白色区域相连的大块白 + 外扩描边。"""
    H, W = img.shape[:2]
    hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV)
    # 高亮低饱和 → 白
    white = ((hsv[:, :, 2] > 222) & (hsv[:, :, 1] < 52)).astype(np.uint8)
    mask = np.zeros((H, W), np.uint8)
    n, labels, stats, _ = cv2.connectedComponentsWithStats(white, connectivity=8)
    for (x, y, w, h) in boxes:
        x0, y0 = max(0, x - 8), max(0, y - 8)
        x1, y1 = min(W, x + w + 8), min(H, y + h + 8)
        # 找在 bbox 内像素数最多的白色连通域
        sub_labels = labels[y0:y1, x0:x1]
        best, best_area = -1, 0
        for i in range(1, n):
            if stats[i][4] < 800:
                continue
            cnt = int((sub_labels == i).sum())
            if cnt > best_area:
                best, best_area = i, cnt
        if best < 0:
            # 兜底：直接用 bbox 内白色
            sub = white[y0:y1, x0:x1]
            mask[y0:y1, x0:x1] |= sub
            continue
        comp = (labels == best).astype(np.uint8)
        # 限制在 bbox 外扩一点的范围（避免误连到画面其它白区）
        clip = np.zeros_like(comp)
        clip[max(0, y - 40):min(H, y + h + 40), max(0, x - 40):min(W, x + w + 40)] = 1
        comp &= clip
        mask |= comp
    if mask.any():
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (dilate * 2 + 1, dilate * 2 + 1))
        mask = cv2.dilate(mask, kernel)
    return mask


def repair(no, i, preview_only=False, trial_out=None):
    pdir, title = page_dir(no, i)
    boxes = TARGETS[(no, i)]
    wuzi = pdir / '无字页.png'
    img = cv2.imread(str(wuzi), cv2.IMREAD_COLOR)
    rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    mask = build_mask(rgb, boxes)
    fixed = cv2.inpaint(img, mask, 7, cv2.INPAINT_TELEA)
    if preview_only:
        # 对比裁图：原图 | 修复后
        strips = []
        for (x, y, w, h) in boxes:
            pad = 60
            x0, y0 = max(0, x - pad), max(0, y - pad)
            x1, y1 = min(img.shape[1], x + w + pad), min(img.shape[0], y + h + pad)
            before = img[y0:y1, x0:x1]
            after = fixed[y0:y1, x0:x1]
            pair = np.hstack([before, np.full((before.shape[0], 6, 3), 255, np.uint8), after])
            strips.append(pair)
        maxw = max(s.shape[1] for s in strips)
        canvas = np.vstack([np.pad(s, ((0, 6), (0, maxw - s.shape[1]), (0, 0)), constant_values=255) for s in strips])
        cv2.imwrite(trial_out or '/tmp/fix_trial.jpg', canvas, [cv2.IMWRITE_JPEG_QUALITY, 90])
        print('trial saved', trial_out or '/tmp/fix_trial.jpg', canvas.shape)
        return
    # 正式修补
    bak = pdir / '旧版-空泡修补前'
    bak.mkdir(exist_ok=True)
    for name in ('无字页.png', '成品页.png', '成品页.report.json'):
        src = pdir / name
        if src.exists():
            shutil.copy2(src, bak / name)
    cv2.imwrite(str(wuzi), fixed)
    wuzi.unlink() if False else None
    # 强制重新叠字
    final = pdir / '成品页.png'
    if final.exists():
        final.unlink()
    rep = common.L.process(str(wuzi), str(pdir / '气泡表.json'), str(final))
    add_footer.add_footer(str(final), str(final), book='江山坤舆复', chapter=title, right=run_batch.RIGHT)
    ok = bool(rep and rep.get('ok'))
    run_batch.log(f"fix_blank_bubbles ch{no:02d}_P{i:02d}: lettering={'ok' if ok else 'warn'} warnings={rep.get('warnings')}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--trial', default='')
    ap.add_argument('--out', default='/tmp/fix_trial.jpg')
    a = ap.parse_args()
    if a.trial:
        no, i = [int(x) for x in a.trial.split('-')]
        repair(no, i, preview_only=True, trial_out=a.out)
        return
    if a.apply:
        for (no, i) in sorted(TARGETS):
            repair(no, i)
        return
    ap.print_help()


if __name__ == '__main__':
    main()
