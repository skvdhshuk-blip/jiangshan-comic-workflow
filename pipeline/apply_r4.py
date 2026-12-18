#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第四轮空泡修复：把 ch7 P1、ch26–33 的模型自绘空白气泡/被压气泡就地利用。

与 patch_bubbles.py 相同的 bare_box 机制，但用独立数据表，不动 MAP/FRAC 旧条目。
用法：
  /usr/bin/python3 apply_r4.py --sim     # 只模拟排版，不写文件
  /usr/bin/python3 apply_r4.py --apply   # 写回 story JSON
"""
import argparse
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common  # noqa: E402

W, H = common.W, common.H

# (章, 页, 气泡索引) -> (检测框 x,y,w,h, 覆盖文案 None=沿用原 text)
DATA = {
    # ch07 P1 右下空泡
    (7, 1, 2): ((959, 1327, 129, 203), None),
    # ch26 P1
    (26, 1, 0): ((12, 12, 133, 278), "夜深人静，\n中军帐灯火\n犹明。探子\n急报：金军\n主力撤离\n旅顺。"),
    (26, 1, 2): ((12, 1288, 150, 197), None),
    (26, 1, 3): ((923, 1336, 153, 188), "子时刚过，\n李怀信带将校\n入帐分列，\n王不悔在舆图\n前沉吟。"),
    # ch26 P2
    (26, 2, 0): ((6, 11, 172, 255), "王不悔指着\n舆图：托尔恭\n调走主力，\n旅顺守军\n必然空虚。"),
    (26, 2, 2): ((931, 520, 152, 216), None),
    (26, 2, 3): ((940, 1269, 143, 239), None),
    # ch26 P3
    (26, 3, 0): ((5, 7, 157, 182), "帐外脚步急响\n金廷范文程\n深夜来访，\n盛京内乱，\n愿为内应。"),
    (26, 3, 2): ((944, 584, 140, 182), None),
    (26, 3, 3): ((897, 1285, 175, 191), None),
    # ch27 P1
    (27, 1, 2): ((896, 612, 173, 133), None),
    (27, 1, 3): ((887, 1344, 180, 144), None),
    # ch27 P2
    (27, 2, 0): ((2, 12, 177, 170), "王不悔立军令状\n家眷留岛为质，\n破城团聚；金廷\n易主，可位列\n王侯。"),
    (27, 2, 3): ((912, 1329, 172, 183), None),
    # ch27 P3
    (27, 3, 1): ((904, 577, 181, 185), None),
    (27, 3, 2): ((2, 1276, 174, 214), None),
    (27, 3, 3): ((897, 1329, 187, 200), None),
    # ch28 P2
    (28, 2, 0): ((18, 18, 174, 163), "港内只泊十数\n小船，金军主力\n已撤；新修炮台\n却多了不少。"),
    (28, 2, 2): ((909, 568, 165, 160), "那是科尔沁\n骑兵吗？"),
    (28, 2, 3): ((23, 1300, 153, 152), None),
    # ch28 P3
    (28, 3, 0): ((13, 50, 169, 109), "城中另有一股\n势力，还来了\n不少登州商人。"),
    (28, 3, 1): ((895, 584, 187, 154), None),
    (28, 3, 2): ((11, 1366, 162, 138), "回到皮岛已是\n深夜。王不悔\n传令：明早见\n登州商人。"),
    (28, 3, 3): ((899, 1374, 173, 145), None),
    # ch29 P1
    (29, 1, 2): ((925, 688, 157, 152), None),
    (29, 1, 3): ((886, 1328, 184, 158), "请那位登州\n商人入帐。"),
    # ch29 P2
    (29, 2, 0): ((15, 27, 199, 151), "锦袍老者入帐，\n自称登州商人\n胡全，目光\n炯炯。"),
    (29, 2, 3): ((902, 1335, 178, 164), None),
    # ch29 P3
    (29, 3, 0): ((22, 35, 212, 199), "李怀信来报：\n洪台吉先锋\n已到复州；\n胡全却从容放杯。"),
    (29, 3, 2): ((36, 566, 213, 188), None),
    (29, 3, 3): ((825, 1317, 241, 191), None),
    # ch30 P2
    (30, 2, 0): ((33, 40, 156, 156), "旅顺荒庙，\n王不悔赶来，\n与阿巴泰\n密会。"),
    (30, 2, 2): ((909, 632, 155, 142), None),
    (30, 2, 3): ((912, 1360, 150, 144), None),
    # ch30 P3
    (30, 3, 1): ((30, 240, 169, 133), None),
    (30, 3, 2): ((874, 573, 196, 175), None),
    (30, 3, 3): ((11, 1234, 207, 174), None),
    # ch31 P1
    (31, 1, 0): ((2, 8, 129, 222), "黄昏，皮岛\n军营忙碌。\n中军帐内，\n王不悔伏在\n沙盘前部署\n夜袭。"),
    (31, 1, 1): ((970, 8, 117, 222), "斥候急报：\n复州方向\n大队人马\n扑向旅顺！"),
    (31, 1, 2): ((1, 729, 180, 157), None),
    (31, 1, 3): ((955, 1348, 132, 181), None),
    # ch31 P2
    (31, 2, 0): ((0, 8, 161, 208), "入夜将发，\n王不悔传令：\n先控港口，\n断敌水路，\n照原计划\n行事。"),
    (31, 2, 2): ((924, 492, 164, 235), None),
    (31, 2, 3): ((839, 813, 208, 250), None),
    # ch32 P2
    (32, 2, 0): ((63, 66, 131, 155), None),
    (32, 2, 3): ((935, 1324, 153, 186), None),
    # ch33 P2
    (33, 2, 3): ((6, 1316, 195, 175), None),
}


def frac(box):
    x, y, w, h = box
    return [round(x / W, 4), round(y / H, 4), round(w / W, 4), round(h / H, 4)]


def fit_report(b):
    fx, fy, fw, fh = b['bare_box']
    bw, bh = int(round(fw * W)), int(round(fh * H))
    raw = str(b['text']).replace('\\n', '\n').strip()
    size0 = int(b.get('size') or 26)
    for sz in range(size0, 19, -1):
        font = common.L.load_font(common.FONT, sz)
        lines = []
        for raw_ln in raw.split('\n'):
            lines.extend(common.wrap_cn(raw_ln, font, int(bw * 0.84)))
        widest = max((common.L.char_width(font, ln) for ln in lines), default=0)
        lh = int(sz * common.DEFAULTS['line_gap'])
        ok_w = widest <= bw * 0.86
        ok_h = len(lines) * lh <= bh * 0.80
        if ok_w and ok_h:
            return sz, lines, widest, lh, True
    sz = common.DEFAULTS['min_size']
    font = common.L.load_font(common.FONT, sz)
    lines = []
    for raw_ln in raw.split('\n'):
        lines.extend(common.wrap_cn(raw_ln, font, int(bw * 0.84)))
    widest = max((common.L.char_width(font, ln) for ln in lines), default=0)
    lh = int(sz * common.DEFAULTS['line_gap'])
    return sz, lines, widest, lh, False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--sim', action='store_true')
    a = ap.parse_args()
    chapters = sorted({k[0] for k in DATA})
    cache = {}
    for (no, i, bi), (box, text) in sorted(DATA.items()):
        if no not in cache:
            cache[no] = json.loads((common.STORY / f'ch{no:02d}.json').read_text(encoding='utf-8'))
        page = cache[no]['pages'][i - 1]
        b = page['bubbles'][bi]
        if a.apply:
            b['bare_box'] = frac(box)
            for k in ('slot', 'face', 'tail_to', 'tail_max_length'):
                b.pop(k, None)
            if b.get('style') == 'caption':
                b['style'] = 'bare'
                b['size'] = b.get('size') or 21
            if not b.get('size'):
                b['size'] = 26
            if text is not None:
                b['text'] = text
    # 模拟排版
    for no in chapters:
        data = cache[no]
        for i in (1, 2, 3):
            if not any(k[0] == no and k[1] == i for k in DATA):
                continue
            page = data['pages'][i - 1]
            # 用临时副本走 make_spec
            for bi, b in enumerate(page['bubbles']):
                bb = b
                if a.apply or True:
                    # 构造预览副本（--sim 时也套用 DATA 以便预检）
                    if (no, i, bi) in DATA:
                        box, text = DATA[(no, i, bi)]
                        bb = dict(b)
                        bb['bare_box'] = frac(box)
                        for k in ('slot', 'face', 'tail_to', 'tail_max_length'):
                            bb.pop(k, None)
                        if bb.get('style') == 'caption':
                            bb['style'] = 'bare'
                            bb['size'] = bb.get('size') or 21
                        if not bb.get('size'):
                            bb['size'] = 26
                        if text is not None:
                            bb['text'] = text
                    if not bb.get('bare_box'):
                        continue
                    sz, lines, widest, lh, ok = fit_report(bb)
                    tag = 'OK ' if ok else 'OVERFLOW'
                    print(f"ch{no:02d} P{i} b[{bi}] {tag} sz={sz} {len(lines)}行 widest={widest} lh={lh} "
                          f"box={int(round(bb['bare_box'][2]*W))}x{int(round(bb['bare_box'][3]*H))} "
                          f"style={bb.get('style')} | {'/'.join(lines)}")
            if a.apply:
                spec = common.make_spec(data, page)
                print(f"  -> make_spec ch{no:02d} P{i}: {len(spec['bubbles'])} bubbles")
    if a.apply:
        for no in chapters:
            p = common.STORY / f'ch{no:02d}.json'
            p.write_text(json.dumps(cache[no], ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
            print('patched', p.name)
        for no in chapters:
            data = cache[no]
            errs, warns, _ = common.validate_story(data)
            print(f"ch{no:02d}: errors={len(errs)} warnings={len(warns)}")
            for e in errs[:6]:
                print('   E', e)
            for w in warns[:6]:
                print('   W', w)


if __name__ == '__main__':
    main()
