#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""扫描 story/ch*.json：校验通过且未构建（或更新）的章自动 build_pages。由 auto_build.sh 循环调用。"""
import json
import pathlib
import subprocess
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
MARK = common.RUN_DIR / '.built'
LOG = common.RUN_DIR / 'auto_build.log'


def log(msg):
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with open(LOG, 'a', encoding='utf-8') as fh:
        fh.write(f"[{time.strftime('%H:%M:%S')}] {msg}\n")


def main():
    MARK.mkdir(parents=True, exist_ok=True)
    for sp in sorted(common.STORY.glob('ch*.json')):
        try:
            no = int(sp.stem[2:])
        except Exception:
            continue
        if no == 1:
            continue
        mark = MARK / f'ch{no:02d}.ok'
        if mark.exists() and mark.stat().st_mtime >= sp.stat().st_mtime:
            continue
        try:
            data = json.loads(sp.read_text(encoding='utf-8'))
        except Exception as e:
            log(f"ch{no:02d}: JSON 未完成 {e}")
            continue
        errors, warnings, lens = common.validate_story(data, simulate_geometry=True)
        if errors:
            log(f"ch{no:02d}: 校验未过，{len(errors)} errors: {errors[:2]}")
            continue
        r = subprocess.run(['/usr/bin/python3', str(HERE / 'build_pages.py'), '--chapters', str(no)],
                           capture_output=True, text=True)
        if r.returncode == 0:
            mark.write_text(time.strftime('%Y-%m-%d %H:%M:%S'), encoding='utf-8')
            sim_lines = [ln for ln in r.stdout.splitlines() if 'sim=' in ln]
            log(f"ch{no:02d}: BUILT  warnings={len(warnings)}  {' | '.join(sim_lines)}")
        else:
            log(f"ch{no:02d}: build 失败 {r.stdout[-300:]} {r.stderr[-300:]}")


if __name__ == '__main__':
    main()
