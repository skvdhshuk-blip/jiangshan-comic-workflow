#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第一卷批量生图 + 叠字 + 页脚队列（可断点续跑）。

用法：
  /usr/bin/python3 run_batch.py --chapters 2-33
  /usr/bin/python3 run_batch.py --all
  /usr/bin/python3 run_batch.py --chapters 2 --only-missing
"""
import argparse
import json
import pathlib
import subprocess
import sys
import time
import traceback

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common  # noqa: E402

sys.path.insert(0, str(common.TOOLS))
import strata_image  # noqa: E402
import add_footer  # noqa: E402

STATE_PATH = common.RUN_DIR / 'queue_state.json'
LOG_PATH = common.RUN_DIR / 'queue.log'
RIGHT = '第一卷 · 皮岛起家'


def log(msg):
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True)
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(LOG_PATH, 'a', encoding='utf-8') as fh:
        fh.write(line + '\n')


def load_state():
    if STATE_PATH.exists():
        try:
            return json.loads(STATE_PATH.read_text(encoding='utf-8'))
        except Exception:
            return {}
    return {}


def save_state(state):
    STATE_PATH.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding='utf-8')


def check_tunnel():
    try:
        import urllib.request
        cfg = strata_image.load_cfg()
        url = cfg['base_url'].rstrip('/') + '/models'
        req = urllib.request.Request(url, headers={'Authorization': f"Bearer {cfg.get('api_key','')}"})
        with urllib.request.urlopen(req, timeout=8) as r:
            r.read(50)
        return True
    except Exception as e:
        log(f"tunnel check failed: {e}")
        return False


def ensure_tunnel():
    if check_tunnel():
        return True
    log("tunnel down, running ensure_tunnel.sh")
    try:
        subprocess.run(['bash', str(common.TOOLS / 'ensure_tunnel.sh')], timeout=60)
    except Exception as e:
        log(f"ensure_tunnel error: {e}")
    for _ in range(6):
        time.sleep(5)
        if check_tunnel():
            return True
    return check_tunnel()


def gen_image(pdir, seed, prompt_len):
    out = pdir / '无字页.png'
    prompt = (pdir / 'prompt.txt').read_text(encoding='utf-8').strip()
    for attempt in range(1, 5):
        t0 = time.time()
        try:
            strata_image.generate(prompt, '1088x1536', seed, out, timeout=1800)
            elapsed = round(time.time() - t0, 1)
            meta = {'seed': seed, 'elapsed_s': elapsed, 'prompt_chars': prompt_len,
                    'generated_at': time.strftime('%Y-%m-%d %H:%M:%S')}
            (pdir / '无字页.meta.json').write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding='utf-8')
            return elapsed
        except SystemExit as e:
            log(f"  生成失败 attempt {attempt}: SystemExit {e}")
            ensure_tunnel()
            time.sleep(5)
        except Exception as e:
            log(f"  生成失败 attempt {attempt}: {e}")
            ensure_tunnel()
            time.sleep(5)
    raise RuntimeError(f"生成失败 4 次: {pdir}")


def letter_page(pdir, chapter_title):
    wuzi = pdir / '无字页.png'
    spec = pdir / '气泡表.json'
    final = pdir / '成品页.png'
    if not wuzi.exists() or not spec.exists():
        return None
    # 是否已是最新
    need = False
    if not final.exists():
        need = True
    else:
        fm = final.stat().st_mtime
        if spec.stat().st_mtime > fm or wuzi.stat().st_mtime > fm:
            need = True
        rep_path = pdir / '成品页.report.json'
        if not rep_path.exists():
            need = True
        else:
            try:
                rep = json.loads(rep_path.read_text(encoding='utf-8'))
                if rep.get('warnings'):
                    need = True
            except Exception:
                need = True
    if need:
        rep = common.L.process(str(wuzi), str(spec), str(final))
        add_footer.add_footer(str(final), str(final), book='江山坤舆复',
                              chapter=chapter_title, right=RIGHT)
        return rep
    return json.loads((pdir / '成品页.report.json').read_text(encoding='utf-8'))


def parse_chapters(spec, all_flag):
    if all_flag:
        return [c['no'] for c in common.CATALOG if c['no'] != 1]
    out = []
    for part in spec.split(','):
        part = part.strip()
        if not part:
            continue
        if '-' in part:
            a, b = part.split('-')
            out.extend(range(int(a), int(b) + 1))
        else:
            out.append(int(part))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--chapters', default='')
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--only-missing', action='store_true')
    a = ap.parse_args()
    nums = parse_chapters(a.chapters, a.all)
    if not nums:
        sys.exit('需要 --chapters 或 --all')
    state = load_state()
    ensure_tunnel()
    total_ok = 0
    total_fail = 0
    total_pending = 0
    for no in nums:
        c = common.CAT_BY_NO[no]
        ch_dir = common.VOL / c['folder']
        chapter_title = c['folder'].replace('-', ' ')
        for i in (1, 2, 3):
            pdir = None
            for sub in ('页-%02d' % i, '页-%d' % i):
                cand = ch_dir / sub
                if cand.exists():
                    pdir = cand
                    break
            key = f"ch{no:02d}_P{i:02d}"
            if pdir is None or not (pdir / 'prompt.txt').exists() or not (pdir / '气泡表.json').exists():
                total_pending += 1
                continue
            wuzi = pdir / '无字页.png'
            seed = no * 100 + i
            try:
                # 1) 生图
                if not wuzi.exists() or wuzi.stat().st_size < 10000:
                    log(f"gen {key} seed={seed} ...")
                    el = gen_image(pdir, seed, len((pdir / 'prompt.txt').read_text(encoding='utf-8')))
                    log(f"gen {key} done in {el}s ({wuzi.stat().st_size} B)")
                # 2) 叠字 + 页脚
                rep = letter_page(pdir, chapter_title)
                ok = bool(rep and rep.get('ok'))
                warns = rep.get('warnings') if rep else None
                state[key] = {'status': 'ok' if ok else 'lettering_warn', 'bubbles': len(rep['bubbles']) if rep else 0,
                              'warnings': warns or [], 'updated_at': time.strftime('%Y-%m-%d %H:%M:%S')}
                save_state(state)
                log(f"done {key}: lettering={'ok' if ok else 'warn'} bubbles={state[key]['bubbles']}")
                total_ok += 1
            except Exception as e:
                state[key] = {'status': 'failed', 'error': str(e), 'updated_at': time.strftime('%Y-%m-%d %H:%M:%S')}
                save_state(state)
                log(f"FAILED {key}: {e}\n{traceback.format_exc()[-500:]}")
                total_fail += 1
                ensure_tunnel()
                time.sleep(5)
    log(f"QUEUE DONE ok={total_ok} pending={total_pending} fail={total_fail}")


if __name__ == '__main__':
    main()
