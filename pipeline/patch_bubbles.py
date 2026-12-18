#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 13 页里模型自绘的空白气泡「就地利用」：将相邻同侧台词改为 bare_box 排进该气泡。

映射规则：每页把同侧、最近的台词移入空泡（保留原说话人、文案与读序），
删除原 slot/face/tail_to，改为 bare_box（0-1 分数框，指向模型气泡头部）。
用法：
  /usr/bin/python3 patch_bubbles.py --apply
  /usr/bin/python3 patch_bubbles.py --check
"""
import argparse
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common  # noqa: E402

sys.path.insert(0, str(common.TOOLS))
import strata_image  # noqa: E402
import cv2  # noqa: E402
import numpy as np  # noqa: E402

# 页 → [(bubble 索引, 空泡检测框 x,y,w,h), ...]
MAP = {
    (4, 2): [(1, (900, 36, 168, 148))],
    (6, 1): [(1, (0, 704, 144, 136))],
    (6, 2): [(1, (924, 28, 164, 140)), (2, (924, 704, 156, 136))],
    (7, 2): [(1, (940, 16, 148, 236)), (2, (0, 1328, 128, 192))],
    (10, 2): [(1, (892, 12, 192, 156))],
    (11, 2): [(1, (892, 40, 180, 120)), (2, (912, 1360, 156, 128))],
    (14, 2): [(2, (40, 1308, 144, 132))],
    (14, 3): [(0, (20, 32, 180, 204))],
    (15, 2): [(1, (820, 28, 228, 172))],
    (16, 1): [(1, (4, 700, 184, 124))],
    (16, 3): [(0, (28, 28, 164, 140))],
    (17, 1): [(1, (4, 664, 136, 144))],
    (19, 2): [(1, (904, 32, 176, 144))],
    # 二轮（ch20-21 新页 + ch7 P02 被旁白框压住一半的空泡）
    (7, 2): [(0, (0, 11, 162, 213)), (1, (940, 16, 148, 236)), (2, (0, 1328, 128, 192))],
    (20, 2): [(1, (952, 20, 128, 168)), (2, (4, 1348, 140, 180))],
    (21, 2): [(1, (936, 12, 148, 140)), (2, (4, 1352, 128, 172))],
    (21, 3): [(1, (912, 4, 176, 84))],
    # 三轮（全卷成品页白块复扫发现的空泡，覆盖在叠字框后/旁边）
    (4, 1): [(1, (6, 752, 252, 162))],
    (7, 1): [(0, (1, 8, 173, 277))],
    (10, 1): [(1, (6, 750, 158, 150))],
    (15, 2): [(0, (17, 88, 199, 161))],
    (15, 3): [(3, (7, 767, 196, 151))],
    (16, 2): [(2, (931, 641, 151, 157))],
    (16, 3): [(2, (34, 793, 175, 121)), (3, (913, 1340, 159, 150))],
    (17, 2): [(0, (5, 12, 186, 308))],
    (17, 3): [(2, (931, 675, 160, 173))],
    (18, 1): [(2, (8, 783, 187, 162))],
    (18, 3): [(2, (912, 493, 166, 118))],
    (19, 2): [(2, (870, 791, 217, 155))],
    (23, 2): [(2, (932, 453, 144, 166))],
    (23, 3): [(3, (899, 1368, 188, 162))],
    (24, 1): [(1, (7, 1303, 173, 225))],
    (25, 1): [(1, (6, 1362, 190, 161))],
}

# 直接指定分数框的条目（key=(章, 页, 气泡索引)），不走 head_box 自动贴合
FRAC = {
    (7, 2, 0): [0.0, 0.0072, 0.1489, 0.1387],  # 椭圆空泡整框，21px 旁白 4 行居中
    (4, 1, 1): [0.0055, 0.4896, 0.2316, 0.1055],
    (7, 1, 0): [0.0009, 0.0052, 0.1590, 0.1803],
    (10, 1, 1): [0.0055, 0.4883, 0.1452, 0.0977],
    (15, 2, 0): [0.0156, 0.0573, 0.1829, 0.1048],
    (15, 3, 3): [0.0064, 0.4993, 0.1801, 0.0983],
    (16, 2, 2): [0.8557, 0.4173, 0.1388, 0.1022],
    (16, 3, 2): [0.0312, 0.5163, 0.1608, 0.0788],
    (16, 3, 3): [0.8392, 0.8724, 0.1461, 0.0977],
    (17, 2, 0): [0.0046, 0.0078, 0.1710, 0.1771],
    (17, 3, 2): [0.8511, 0.4395, 0.1452, 0.1126],
    (18, 1, 2): [0.0074, 0.5098, 0.1719, 0.1055],
    (18, 3, 2): [0.8382, 0.3210, 0.1526, 0.0768],
    (19, 2, 2): [0.7996, 0.5150, 0.1994, 0.1009],
    (23, 2, 2): [0.8566, 0.2949, 0.1324, 0.1081],
    (23, 3, 3): [0.8263, 0.8906, 0.1728, 0.1055],
    (24, 1, 1): [0.0064, 0.8483, 0.1590, 0.1465],
    (25, 1, 1): [0.0055, 0.8867, 0.1746, 0.1048],
}


def page_dir(no, i):
    c = common.CAT_BY_NO[no]
    ch = common.VOL / c['folder']
    for sub in ('页-%02d' % i, '页-%d' % i):
        if (ch / sub).exists():
            return ch / sub
    raise SystemExit(f'找不到 ch{no} P{i}')


def head_box(img_path, box):
    img = cv2.imread(str(img_path))
    rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    white = ((hsv[:, :, 2] > 222) & (hsv[:, :, 1] < 52)).astype(np.uint8)
    n, labels, stats, _ = cv2.connectedComponentsWithStats(white, 8)
    H, W = white.shape
    x, y, w, h = box
    x0, y0, x1, y1 = max(0, x - 8), max(0, y - 8), min(W, x + w + 8), min(H, y + h + 8)
    sub = labels[y0:y1, x0:x1]
    best, cnt = -1, 0
    for i in range(1, n):
        if stats[i][4] < 800:
            continue
        c = int((sub == i).sum())
        if c > cnt:
            best, cnt = i, c
    comp = (labels == best)
    ys, xs = np.where(comp)
    rows = []
    for yy in np.unique(ys):
        xrow = xs[ys == yy]
        rows.append((int(yy), int(xrow.min()), int(xrow.max()), len(xrow)))
    maxw = max(r[3] for r in rows)
    head = [r for r in rows if r[3] >= 0.5 * maxw]
    cx = float(np.mean([0.5 * (r[1] + r[2]) for r in head]))
    cy = float(np.mean([r[0] for r in head]))
    w_head = max(r[2] - r[1] + 1 for r in head)
    h_head = head[-1][0] - head[0][0] + 1
    bw, bh = w_head + 10, h_head + 10
    bx, by = cx - bw / 2, cy - bh / 2
    # 夹在页面内
    bx = max(0.0, bx)
    by = max(0.0, by)
    bw = min(W - bx, bw)
    bh = min(H - by, bh)
    return bx, by, bw, bh


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--check', action='store_true')
    a = ap.parse_args()
    chapters = sorted({no for (no, _) in MAP})
    data_cache = {}
    for (no, i), items in sorted(MAP.items()):
        if no not in data_cache:
            p = common.STORY / f'ch{no:02d}.json'
            data_cache[no] = json.loads(p.read_text(encoding='utf-8'))
        page = data_cache[no]['pages'][i - 1]
        pdir = page_dir(no, i)
        for bi, det in items:
            b = page['bubbles'][bi]
            if (no, i, bi) in FRAC:
                frac = FRAC[(no, i, bi)]
            else:
                bx, by, bw, bh = head_box(pdir / '无字页.png', det)
                frac = [round(bx / common.W, 4), round(by / common.H, 4),
                        round(bw / common.W, 4), round(bh / common.H, 4)]
            print(f"ch{no:02d} P{i} bubble[{bi}] {b.get('speaker')} -> bare_box {frac}  ({b['text'][:16]!r})")
            if a.apply:
                b['bare_box'] = frac
                for k in ('slot', 'face', 'tail_to', 'tail_max_length'):
                    b.pop(k, None)
                if b.get('style') == 'caption':
                    b['style'] = 'bare'  # 旁白改裸字入画，避免 caption 校验要求 slot
                    b['size'] = b.get('size') or 21
                if not b.get('size'):
                    b['size'] = 26
    if a.apply:
        for no, data in data_cache.items():
            p = common.STORY / f'ch{no:02d}.json'
            p.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
            print('patched', p.name)
    if a.check:
        for no in chapters:
            p = common.STORY / f'ch{no:02d}.json'
            data = json.loads(p.read_text(encoding='utf-8'))
            errs, warns, _ = common.validate_story(data)
            print(f"ch{no:02d}: errors={len(errs)} warnings={len(warns)}")
            for e in errs[:4]:
                print('   E', e)
            for w in warns[:6]:
                print('   W', w)


if __name__ == '__main__':
    main()
