#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""重生成指定页（用于修复「模型自绘空白气泡」等页级瑕疵）。

对每个页面：
  1. 备份旧版到 页-XX/旧版-重绘前/（无字页、成品页、meta、report、prompt）
  2. 在 prompt.txt 的 TEXT RULE 末尾追加强化禁用气泡句（一次性）
  3. 用新 seed（原 seed + offset）重跑 生图→叠字→页脚
用法：
  /usr/bin/python3 regen_pages.py --pages 4-2,6-1,6-2 --seed-offset 1000
"""
import argparse
import json
import pathlib
import shutil
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common  # noqa: E402
import run_batch  # noqa: E402

sys.path.insert(0, str(common.TOOLS))
import add_footer  # noqa: E402

STRENGTHEN = ("\n\nSTRICT: Paint no speech balloon, no empty white oval, no bubble outline, "
              "no caption box and no white placeholder shape anywhere on the page. "
              "All balloons and captions are added later by lettering; keep those areas as plain scenery.")


def page_dir(no, i):
    c = common.CAT_BY_NO[no]
    ch = common.VOL / c['folder']
    for sub in ('页-%02d' % i, '页-%d' % i):
        if (ch / sub).exists():
            return ch / sub, c['folder'].replace('-', ' ')
    raise SystemExit(f'找不到 ch{no} P{i}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--pages', required=True, help='如 4-2,6-1,6-2')
    ap.add_argument('--seed-offset', type=int, default=1000)
    a = ap.parse_args()
    run_batch.ensure_tunnel()
    for spec in a.pages.split(','):
        spec = spec.strip()
        if not spec:
            continue
        no, i = [int(x) for x in spec.split('-')]
        pdir, chapter_title = page_dir(no, i)
        seed = no * 100 + i + a.seed_offset
        bak = pdir / '旧版-重绘前'
        bak.mkdir(exist_ok=True)
        for name in ('无字页.png', '成品页.png', '无字页.meta.json', '成品页.report.json', 'prompt.txt'):
            src = pdir / name
            if src.exists():
                shutil.copy2(src, bak / name)
        # 强化提示词（只加一次）
        pt = pdir / 'prompt.txt'
        txt = pt.read_text(encoding='utf-8').rstrip()
        if 'STRICT: Paint no speech balloon' not in txt:
            pt.write_text(txt + STRENGTHEN + '\n', encoding='utf-8')
        # 删除以触发重生成
        for name in ('无字页.png', '成品页.png', '无字页.meta.json', '成品页.report.json'):
            f = pdir / name
            if f.exists():
                f.unlink()
        run_batch.log(f"regen ch{no:02d}_P{i:02d} seed={seed} ...")
        el = run_batch.gen_image(pdir, seed, len(pt.read_text(encoding='utf-8')))
        run_batch.log(f"regen ch{no:02d}_P{i:02d} done in {el}s")
        rep = run_batch.letter_page(pdir, chapter_title)
        rep_path = pdir / '成品页.report.json'
        rep_path.write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding='utf-8')
        ok = bool(rep and rep.get('ok'))
        warns = rep.get('warnings') if rep else None
        run_batch.log(f"regen ch{no:02d}_P{i:02d}: lettering={'ok' if ok else 'warn'} bubbles={len(rep['bubbles']) if rep else 0} warnings={warns}")


if __name__ == '__main__':
    main()
