#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第一卷批量流水线公共模块：提示词拼装、气泡表生成、离线排版模拟与自动槽位修复。

路径约定（都可以用环境变量覆盖）：
  COMIC_VOLUME_DIR   默认 <repo>/volume1        卷目录：catalog.json、story/、各章页面产物
  COMIC_STORY_DIR    默认 <VOL>/story           分镜 JSON 目录（chNN.json）
  COMIC_CATALOG      默认 <VOL>/catalog.json    章节清单
  COMIC_SKILLS_DIR   默认 <repo>/skills         存放 yemo-comic-generator 的目录
  COMIC_RUN_DIR      默认 <repo>/build/run      队列状态 / 日志 / .built / STOP
  COMIC_FONT         默认 macOS 系统字体 Hiragino Sans GB
  COMIC_SONGTI       默认 macOS 系统字体 Songti
"""
from __future__ import annotations

import copy
import importlib.util
import json
import os
import pathlib
import re
import tempfile
from PIL import Image

REPO = pathlib.Path(__file__).resolve().parent.parent
PIPELINE = pathlib.Path(__file__).resolve().parent
VOL = pathlib.Path(os.environ.get('COMIC_VOLUME_DIR', str(REPO / 'volume1'))).resolve()
STORY = pathlib.Path(os.environ.get('COMIC_STORY_DIR', str(VOL / 'story'))).resolve()
CATALOG_PATH = pathlib.Path(os.environ.get('COMIC_CATALOG', str(VOL / 'catalog.json'))).resolve()
SKILLS = pathlib.Path(os.environ.get('COMIC_SKILLS_DIR', str(REPO / 'skills'))).resolve()
RUN_DIR = pathlib.Path(os.environ.get('COMIC_RUN_DIR', str(REPO / 'build' / 'run'))).resolve()
# 兼容旧脚本里的名字：strata_image.py / add_footer.py / ensure_tunnel.sh 均在 pipeline/ 下
TOOLS = PIPELINE
VOL1 = PIPELINE
FONT = os.environ.get('COMIC_FONT', '/System/Library/Fonts/Hiragino Sans GB.ttc')
HIRA = FONT
SONGTI = os.environ.get('COMIC_SONGTI', '/System/Library/Fonts/Supplemental/Songti.ttc')
W, H = 1088, 1536
DEFAULTS = {"size": 26, "min_size": 20, "line_gap": 1.36, "padding": 0.78,
            "max_text_width": 230, "width": 3}


def load_lettering():
    p = SKILLS / 'yemo-comic-generator' / 'scripts' / 'lettering.py'
    if not p.exists():
        # 向后兼容：技能装在 ~/.agents/skills 时也能直接跑
        p = pathlib.Path.home() / '.agents/skills/yemo-comic-generator/scripts/lettering.py'
    if not p.exists():
        raise FileNotFoundError(
            f'找不到 lettering.py：{p}（可设置 COMIC_SKILLS_DIR 指向技能父目录）')
    spec = importlib.util.spec_from_file_location("yemo_lettering", str(p))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


L = load_lettering()

STYLE = ("Chinese historical manhua comic, new-Guofeng ink-line style: fine black ink linework with brush-like varied "
         "lineweight, muted cel shading with painterly texture, realistic 6.5-head proportions, cinematic composition. "
         "Color palette: cold desaturated blue-grey and slate winter tones, with warm amber firelight and torchlight "
         "accents; restrained red accents only for banners, seals and blood. Textured paper-grain feel. High detail, "
         "no chibi.")

TEXT_RULE = ("TEXT RULE: Absolutely no text or glyphs anywhere in the artwork: no letters, no writing, no Chinese "
             "characters, no inscriptions or engravings on the sword blade or scabbard, no calligraphy on banners or "
             "flags (every banner and flag is plain solid cloth), no speech balloons, no captions, no sound effects, "
             "no watermark, no signature, no page border. Leave clean low-detail empty areas where captions and "
             "speech balloons will be placed later: {leave}. Keep faces and key actions unobstructed.")

CATALOG = json.loads(CATALOG_PATH.read_text(encoding='utf-8'))
CAT_BY_NO = {c['no']: c for c in CATALOG}

# 保护词：自动折行时不拆开这些词
PROTECT_WORDS = [
    "王不悔", "金蓉", "阿哈玛", "李怀信", "李尚贞", "乌云驹", "洪泰猷", "范文程", "洪台吉", "多铎", "阿济格",
    "阿巴泰", "刘大龙", "孙德彪", "赵怀玉", "祖可法", "孙元化", "周延儒", "田尔耕", "吴鸿文", "吴子玉",
    "毛文龙", "毛帅", "李倧", "崔鸣吉", "朴彦信", "朴正洙", "钱龙锡", "刘同章", "严纯一", "赵端方",
    "饮血匕", "狼牙棒", "红衣炮", "红衣火炮", "东江镇", "皮岛", "旅顺", "獐子岛", "义州", "王京",
    "盛京", "京师", "东林", "朝鲜", "宁军", "金军", "水师", "战船", "亲卫", "总兵", "参将", "千总",
    "辽东", "大人", "将军", "兄弟", "弟兄", "大人，", "不悔",
]
_PROTECT_RE = re.compile("|".join(sorted((re.escape(w) for w in PROTECT_WORDS), key=len, reverse=True)))

SLOT_ROWS = {"top": 18, "upper": 300, "mid": 600, "lower": 900}


def slot_xy(slot, w, h):
    slot = slot or 'top-left'
    parts = slot.split('-')
    if len(parts) == 2:
        row, side = parts
    elif slot in SLOT_ROWS or slot == 'bottom':
        row, side = slot, 'left'
    else:
        row, side = 'top', 'left'
    if row == 'bottom':
        y = H - 22 - h
    else:
        y = SLOT_ROWS.get(row, 18)
    x = 24 if side == 'left' else W - 24 - w
    return int(x), int(y)


def tokenize_cn(line):
    out = []
    i = 0
    while i < len(line):
        m = _PROTECT_RE.match(line, i)
        if m:
            out.append(m.group(0))
            i = m.end()
        else:
            out.append(line[i])
            i += 1
    return out


def wrap_cn(line, font, avail):
    tokens = tokenize_cn(line)
    lines, cur = [], ""
    for tok in tokens:
        trial = cur + tok
        if not cur or L.char_width(font, trial) <= avail:
            cur = trial
            continue
        # 避头点：行首不放标点
        if tok[0] in L.NO_LINE_START and L.char_width(font, trial) <= avail * 1.18:
            cur = trial
            continue
        # 避尾点
        if cur and cur[-1] in L.NO_LINE_END:
            moved = cur[-1]
            cur = cur[:-1]
            lines.append(cur)
            cur = moved + tok
        else:
            lines.append(cur)
            cur = tok
    if cur:
        lines.append(cur)
    return lines or [""]


def normalize_text(text, size, max_w):
    pad = int(size * 0.78)
    avail = max(1, max_w - 2 * pad)
    font = L.load_font(FONT, size)
    out = []
    for raw in str(text).replace('\\n', '\n').split('\n'):
        raw = raw.strip()
        if not raw:
            continue
        out.extend(wrap_cn(raw, font, avail))
    return '\n'.join(out)


def bubble_style_defaults(style):
    if style == 'caption':
        return 21, 260
    if style == 'shout':
        return 30, 180
    return 26, 170


def make_spec(chapter, page):
    spec = {"page": {"w": W, "h": H}, "font": FONT, "defaults": dict(DEFAULTS),
            "keepout": [], "bubbles": []}
    for b in page.get('bubbles', []):
        # bare_box：模型已画出气泡实体，只用 bare（裸字）把台词排进该气泡框
        if b.get('bare_box'):
            fx, fy, fw, fh = [float(v) for v in b['bare_box']]
            bx, by = int(round(fx * W)), int(round(fy * H))
            bw, bh = int(round(fw * W)), int(round(fh * H))
            raw = str(b['text']).replace('\\n', '\n').strip()
            size0 = int(b.get('size') or 26)
            fit = None
            for sz in range(size0, 19, -1):
                font = L.load_font(FONT, sz)
                lines_fit = []
                for raw_ln in raw.split('\n'):
                    lines_fit.extend(wrap_cn(raw_ln, font, int(bw * 0.84)))
                widest = max((L.char_width(font, ln) for ln in lines_fit), default=0)
                lh = int(sz * DEFAULTS['line_gap'])
                if widest <= bw * 0.86 and len(lines_fit) * lh <= bh * 0.80:
                    fit = (sz, lines_fit, lh)
                    break
            if fit is None:
                sz = DEFAULTS['min_size']
                font = L.load_font(FONT, sz)
                lines_fit = []
                for raw_ln in raw.split('\n'):
                    lines_fit.extend(wrap_cn(raw_ln, font, int(bw * 0.84)))
                fit = (sz, lines_fit, int(sz * DEFAULTS['line_gap']))
            sz, lines_fit, lh = fit
            entry = {"speaker": b.get('speaker', ''), "text": "\n".join(lines_fit), "style": "bare",
                     "size": sz, "max_w": int(bw * 0.86), "x": bx, "y": by, "w": bw, "h": bh,
                     "align": "center"}
            entry['_slot'] = 'bare-box'
            entry['_bw'], entry['_bh'] = bw, bh
            spec['bubbles'].append(entry)
            continue
        style = b.get('style', 'round')
        d_size, d_maxw = bubble_style_defaults(style)
        size = int(b.get('size') or d_size)
        max_w = int(b.get('max_w') or d_maxw)
        text = normalize_text(b['text'], size, max_w)
        bw, bh, font, lines, line_h, used = L.measure_box(
            text, FONT, DEFAULTS['padding'], size, DEFAULTS['min_size'],
            DEFAULTS['line_gap'], max_w, style)
        slot = b.get('slot', 'top-left')
        x, y = slot_xy(slot, bw, bh)
        entry = {"speaker": b.get('speaker', ''), "text": text, "style": style,
                 "size": size, "max_w": max_w, "x": x, "y": y}
        if style in ('caption', 'bare'):
            entry['align'] = b.get('align', 'left')
        if b.get('face'):
            fx, fy, fw, fh = [float(v) for v in b['face']]
            entry['face'] = [int(fx * W), int(fy * H), int(fw * W), int(fh * H)]
        tail_to = b.get('tail_to')
        if (not tail_to) and entry.get('face'):
            f = entry['face']
            tail_to = [(f[0] + f[2] / 2) / W, (f[1] + f[3] / 2) / H]
        if tail_to and style not in ('caption', 'bare'):
            entry['tail'] = {"to": [int(float(tail_to[0]) * W), int(float(tail_to[1]) * H)]}
        entry['_slot'] = slot
        entry['_bw'], entry['_bh'] = bw, bh
        # 保留 set_max_length 供特殊需要：不覆盖默认
        if b.get('tail_max_length'):
            entry.setdefault('tail', {})['max_length'] = b['tail_max_length']
        spec['bubbles'].append(entry)
    for k in page.get('keepout') or []:
        fx, fy, fw, fh = [float(v) for v in k]
        spec['keepout'].append([int(fx * W), int(fy * H), int(fw * W), int(fh * H)])
    return spec


def strip_internal(spec):
    s = copy.deepcopy(spec)
    for b in s['bubbles']:
        for k in [k for k in b if k.startswith('_')]:
            b.pop(k, None)
    return s


def build_prompt(chapter, page):
    parts = [page['layout_en'].strip(), "", "STYLE: " + STYLE, "",
             "SETTING: " + page['setting_en'].strip(), ""]
    for i, p in enumerate(page['panels'], 1):
        parts.append(f"PANEL {i} ({p['pos'].strip()}): {p['desc'].strip()}")
        parts.append("")
    parts.append(TEXT_RULE.format(leave=page['leave'].strip()))
    return "\n".join(parts).strip() + "\n"


def _simulate_paths(tag):
    tmp = pathlib.Path(tempfile.gettempdir()) / 'vol1_sim'
    tmp.mkdir(exist_ok=True)
    return tmp, tmp / 'blank.png', tmp / f'{tag}.json', tmp / f'{tag}.png'


def simulate(spec, tag="sim", quiet=True):
    tmp, blank, spec_path, out = _simulate_paths(tag)
    if not blank.exists():
        Image.new('RGB', (W, H), (255, 255, 255)).save(blank)
    spec_path.write_text(json.dumps(strip_internal(spec), ensure_ascii=False), encoding='utf-8')
    rep = L.process(str(blank), str(spec_path), str(out))
    warns = list(rep.get('warnings') or [])
    # 额外校验：气泡之间互不重叠
    boxes = [b['box'] for b in rep['bubbles']]
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            if L.overlap(boxes[i], boxes[j], pad=4):
                warns.append(f"[{i}↔{j}] 气泡互相重叠 {boxes[i]} / {boxes[j]}")
    return warns, rep


ALT_SLOTS = ["top-left", "top-right", "upper-left", "upper-right",
             "mid-left", "mid-right", "lower-left", "lower-right",
             "bottom-left", "bottom-right"]


def optimize_spec(spec, tag, max_passes=2):
    """若模拟有警告，逐气泡尝试换槽位以消除警告；返回 (spec, warnings)。"""
    warns, rep = simulate(spec, tag)
    if not warns:
        return spec, []
    for _ in range(max_passes):
        improved = False
        for i in range(len(spec['bubbles'])):
            if spec['bubbles'][i].get('w') and spec['bubbles'][i].get('h'):
                continue  # bare_box 固定框，不参与换槽位
            cur_slot = spec['bubbles'][i].get('_slot')
            best_warns = warns
            best_spec = None
            for s in ALT_SLOTS:
                if s == cur_slot:
                    continue
                trial = copy.deepcopy(spec)
                b = trial['bubbles'][i]
                x, y = slot_xy(s, b['_bw'], b['_bh'])
                b['x'], b['y'], b['_slot'] = x, y, s
                w, _ = simulate(trial, tag + '_o')
                if len(w) < len(best_warns):
                    best_warns, best_spec = w, trial
            if best_spec is not None:
                spec, warns = best_spec, best_warns
                improved = True
                if not warns:
                    return spec, []
        if not improved:
            break
    return spec, warns


# ---------------- 结构校验 ----------------

CN_RE = re.compile(r'[\u4e00-\u9fff]')

ANCHORS = {
    "Wang Buhui": "Wang Buhui, a handsome Chinese warrior in his late twenties with a sharp square jawline, sword-shaped eyebrows, narrow sharp eyes with slightly upturned outer corners, high nose bridge, black hair in a topknot with loose strands",
    "Jin Rong": "Jin Rong, a beautiful smart Chinese woman in her twenties, oval face, bright almond eyes, straight slender eyebrows with a slightly raised peak, black hair in a high ponytail",
    "Ahama": "Ahama, a huge rugged Jin general in his late thirties, thick eyebrows rising at the outer ends, deep-set narrow eyes, broad square jaw with short stubble",
}


def validate_story(data, simulate_geometry=True, optimize=False):
    """返回 (errors, warnings)。errors 非空即不合规。"""
    errors, warnings = [], []
    if not isinstance(data, dict):
        return ["顶层必须是 JSON 对象"], []
    for k in ("no", "folder", "title", "pages"):
        if k not in data:
            errors.append(f"缺少顶层字段 {k}")
    pages = data.get("pages") or []
    if len(pages) != 3:
        errors.append(f"pages 必须 3 页（P01-P03），当前 {len(pages)}")
    expected_pages = ["P01", "P02", "P03"]
    for idx, page in enumerate(pages):
        tag = f"P{idx+1:02d}"
        if page.get("page") != expected_pages[idx] if idx < 3 else False:
            warnings.append(f"{tag}: page 字段建议为 {expected_pages[idx]}")
        for k in ("layout_en", "setting_en", "panels", "leave", "bubbles"):
            if not page.get(k):
                errors.append(f"{tag}: 缺少 {k}")
        for k in ("layout_en", "setting_en", "leave"):
            val = str(page.get(k, ""))
            if CN_RE.search(val):
                errors.append(f"{tag}: {k} 含中文字符（提示词必须全英文）")
            if len(val) < 12:
                errors.append(f"{tag}: {k} 太短")
        panels = page.get("panels") or []
        if len(panels) not in (3, 4):
            errors.append(f"{tag}: panels 必须 3 或 4 格，当前 {len(panels)}")
        full_desc = ""
        for pi, p in enumerate(panels, 1):
            pos, desc = str(p.get("pos", "")), str(p.get("desc", ""))
            if not pos or not desc:
                errors.append(f"{tag}: 第 {pi} 格缺 pos/desc")
                continue
            if CN_RE.search(pos) or CN_RE.search(desc):
                errors.append(f"{tag}: 第 {pi} 格含中文字符")
            if len(desc) < 160:
                errors.append(f"{tag}: 第 {pi} 格 desc 太短（{len(desc)} 字符，需 ≥160）")
            if len(desc) > 1600:
                warnings.append(f"{tag}: 第 {pi} 格 desc 偏长（{len(desc)} 字符）")
            full_desc += " " + desc
        for name, anchor in ANCHORS.items():
            if name in full_desc and anchor not in full_desc:
                errors.append(f"{tag}: 出现 {name} 但未逐字复制英文锚定句：{anchor[:60]}…")
        low = full_desc.lower()
        if ("banner" in low or "flag" in low) and ("plain solid" not in low and "empty cloth" not in low and "no characters" not in low and "no writing" not in low):
            warnings.append(f"{tag}: 提到旗帜但未写“纯色无字”")
        bubbles = page.get("bubbles") or []
        if not (1 <= len(bubbles) <= 5):
            errors.append(f"{tag}: bubbles 数量应为 1-5，当前 {len(bubbles)}")
        for bi, b in enumerate(bubbles, 1):
            style = b.get("style", "round")
            if style not in ("caption", "round", "oval", "thought", "shout", "bare"):
                errors.append(f"{tag}: 气泡 {bi} style 非法 {style}")
            if not str(b.get("speaker", "")).strip():
                errors.append(f"{tag}: 气泡 {bi} 缺 speaker")
            text = str(b.get("text", "")).strip()
            if not text:
                errors.append(f"{tag}: 气泡 {bi} 缺 text")
            plain = text.replace("\\n", "").replace("\n", "")
            if style == "caption":
                if len(plain) > 48:
                    errors.append(f"{tag}: 气泡 {bi} 旁白过长（{len(plain)} 字，≤48）")
                if len(plain) < 6:
                    warnings.append(f"{tag}: 气泡 {bi} 旁白过短")
                if b.get("slot") not in ALT_SLOTS:
                    warnings.append(f"{tag}: 气泡 {bi} caption 建议给 slot（如 top-left）")
                if b.get("face"):
                    errors.append(f"{tag}: 气泡 {bi} caption 不应有 face")
            else:
                if len(plain) > 34:
                    errors.append(f"{tag}: 气泡 {bi} 对白过长（{len(plain)} 字，≤34）")
                if b.get("bare_box"):
                    bb = b["bare_box"]
                    if not (isinstance(bb, list) and len(bb) == 4 and all(0 <= float(v) <= 1 for v in bb)):
                        errors.append(f"{tag}: 气泡 {bi} bare_box 必须是 4 个 0-1 数")
                else:
                    if b.get("slot") not in ALT_SLOTS:
                        errors.append(f"{tag}: 气泡 {bi} 缺合法 slot（{ALT_SLOTS}）")
                    if not b.get("face"):
                        warnings.append(f"{tag}: 气泡 {bi} 缺 face 分数框（[fx,fy,fw,fh]，0-1）")
                    else:
                        face = b["face"]
                        if not (isinstance(face, list) and len(face) == 4 and all(0 <= float(v) <= 1 for v in face)):
                            errors.append(f"{tag}: 气泡 {bi} face 必须是 4 个 0-1 数")
                    if b.get("tail_to"):
                        t = b["tail_to"]
                        if not (isinstance(t, list) and len(t) == 2 and all(0 <= float(v) <= 1 for v in t)):
                            errors.append(f"{tag}: 气泡 {bi} tail_to 必须是 2 个 0-1 数")
            # 显式断行提示（按实际字体宽度与 max_w 判断；bare_box 由框内自适应字号，不检查）
            if not b.get("bare_box"):
                d_size, d_maxw = bubble_style_defaults(style)
                b_size = int(b.get("size") or d_size)
                b_maxw = int(b.get("max_w") or d_maxw)
                b_avail = max(1, b_maxw - 2 * int(b_size * DEFAULTS["padding"]))
                fnt = L.load_font(FONT, b_size)
                for ln in text.replace("\\n", "\n").split("\n"):
                    if L.char_width(fnt, ln) > b_avail + 1:
                        warnings.append(f"{tag}: 气泡 {bi} 单行「{ln}」超宽（{round(L.char_width(fnt, ln))}>{b_avail}px），将被自动折行")
    # 几何模拟
    if not errors and simulate_geometry:
        for page in pages:
            tag = f"ch{data.get('no')}_{page.get('page')}"
            spec = make_spec(data, page)
            if optimize:
                spec, warns = optimize_spec(spec, tag)
            else:
                warns, _ = simulate(spec, tag)
            for w in warns:
                warnings.append(f"{tag}: {w}")
    prompt_lens = []
    if not errors:
        for page in pages:
            prompt_lens.append(len(build_prompt(data, page)))
    return errors, warnings, prompt_lens
