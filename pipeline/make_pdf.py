#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把第一卷页图合成为 A4 竖版 PDF（JPEG 重编码，体积可控）。

用法：
  python3 pipeline/make_pdf.py --out "江山坤舆复-第一卷-皮岛起家.pdf" --quality 86
  可选：--quality 86  --chapters 1-33  --no-cover  --test N
  （页面取 volume1/00-卷首/ 与 volume1/<章>/页-*/成品页.png；可用 COMIC_VOLUME_DIR 覆盖卷目录）
"""
import argparse
import io
import json
import pathlib
import sys
import time
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common  # noqa: E402


def collect_pages(nums, include_cover=True):
    pages = []
    vol = common.VOL
    front = vol / '00-卷首'
    if include_cover:
        for name, kind in [('封面.png', 'cover'), ('目录-1.png', 'toc'), ('目录-2.png', 'toc')]:
            p = front / name
            if p.exists():
                pages.append((kind, p))
    for no in nums:
        c = common.CAT_BY_NO[no]
        ch = vol / c['folder']
        title_img = ch / '页-00-扉页' / '扉页.png'
        if title_img.exists():
            pages.append(('title', title_img))
        for i in (1, 2, 3):
            p = None
            for sub in ('页-%02d' % i, '页-%d' % i):
                if (ch / sub / '成品页.png').exists():
                    p = ch / sub / '成品页.png'
                    break
            if p:
                pages.append(('page', p))
    return pages


def jpeg_bytes(path, quality, max_side=None):
    im = Image.open(path).convert('RGB')
    if max_side and max(im.size) > max_side:
        im.thumbnail((max_side, max_side), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, 'JPEG', quality=quality, optimize=True, subsampling=1)
    return buf.getvalue(), im.size


class PdfWriter:
    def __init__(self):
        self.objs = [None]  # 1-based

    def add(self, data):
        self.objs.append(data)
        return len(self.objs) - 1

    def set(self, idx, data):
        self.objs[idx] = data

    def write(self, path, info):
        out = io.BytesIO()
        out.write(b'%PDF-1.5\n%\xe2\xe3\xcf\xd3\n')
        offsets = [0] * len(self.objs)
        for i in range(1, len(self.objs)):
            offsets[i] = out.tell()
            out.write(f'{i} 0 obj\n'.encode())
            out.write(self.objs[i])
            out.write(b'\nendobj\n')
        xref = out.tell()
        out.write(f'xref\n0 {len(self.objs)}\n'.encode())
        out.write(b'0000000000 65535 f \n')
        for i in range(1, len(self.objs)):
            out.write(f'{offsets[i]:010d} 00000 n \n'.encode())
        info_id = self.add(f'<< /Title ({info["title"]}) /Author ({info["author"]}) /Producer (vol1-make-pdf) /CreationDate (D:{time.strftime("%Y%m%d%H%M%S")}) >>'.encode())
        # info 对象要在 xref 后追加不合法，改为在写 xref 前加入；这里用简化：重写 info
        out.write(f'trailer\n<< /Size {len(self.objs)} /Root 1 0 R /Info {info_id} 0 R >>\nstartxref\n{xref}\n%%EOF\n'.encode())
        pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
        pathlib.Path(path).write_bytes(out.getvalue())


def build_pdf(pages, out_path, quality=86):
    PW, PH = 595.0, 842.0  # A4 pt
    w = PdfWriter()
    catalog_id = w.add(None)  # 1
    pages_id = w.add(None)     # 2
    page_ids = []
    jpg_sizes = []
    for kind, img_path in pages:
        data, (iw, ih) = jpeg_bytes(img_path, quality)
        jpg_sizes.append(len(data))
        img_id = w.add(
            (f'<< /Type /XObject /Subtype /Image /Width {iw} /Height {ih} /ColorSpace /DeviceRGB '
             f'/BitsPerComponent 8 /Filter /DCTDecode /Length {len(data)} >>\nstream\n').encode()
            + data + b'\nendstream')
        # fit into A4
        scale = min(PW / iw, PH / ih)
        dw, dh = iw * scale, ih * scale
        ox, oy = (PW - dw) / 2, (PH - dh) / 2
        content = f'q {dw:.3f} 0 0 {dh:.3f} {ox:.3f} {oy:.3f} cm /Im0 Do Q\n'.encode()
        content_id = w.add(f'<< /Length {len(content)} >>\nstream\n'.encode() + content + b'endstream')
        page_id = w.add(
            (f'<< /Type /Page /Parent {pages_id} 0 R /MediaBox [0 0 {PW} {PH}] '
             f'/Resources << /XObject << /Im0 {img_id} 0 R >> >> /Contents {content_id} 0 R >>').encode())
        page_ids.append(page_id)
    kids = ' '.join(f'{p} 0 R' for p in page_ids)
    w.set(pages_id, f'<< /Type /Pages /Count {len(page_ids)} /Kids [{kids}] >>'.encode())
    w.set(catalog_id, f'<< /Type /Catalog /Pages {pages_id} 0 R >>'.encode())
    # 修正 write：先写 info 对象再 xref
    out = io.BytesIO()
    out.write(b'%PDF-1.5\n%\xe2\xe3\xcf\xd3\n')
    n_before_info = len(w.objs)
    title_hex = 'FEFF' + info_title.encode('utf-16-be').hex().upper()
    info_id = w.add(f'<< /Title <{title_hex}> /Author (WH) /Producer (vol1-make-pdf) '
                    f'/CreationDate (D:{time.strftime("%Y%m%d%H%M%S")}) >>'.encode())
    offsets = [0] * len(w.objs)
    for i in range(1, len(w.objs)):
        offsets[i] = out.tell()
        out.write(f'{i} 0 obj\n'.encode())
        out.write(w.objs[i])
        out.write(b'\nendobj\n')
    xref = out.tell()
    out.write(f'xref\n0 {len(w.objs)}\n'.encode())
    out.write(b'0000000000 65535 f \n')
    for i in range(1, len(w.objs)):
        out.write(f'{offsets[i]:010d} 00000 n \n'.encode())
    out.write(f'trailer\n<< /Size {len(w.objs)} /Root {catalog_id} 0 R /Info {info_id} 0 R >>\nstartxref\n{xref}\n%%EOF\n'.encode())
    pathlib.Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(out_path).write_bytes(out.getvalue())
    return len(jpg_sizes), sum(jpg_sizes)


info_title = '江山坤舆复 第一卷 皮岛起家'


def main():
    global info_title
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--quality', type=int, default=86)
    ap.add_argument('--chapters', default='1-33')
    ap.add_argument('--no-cover', action='store_true')
    ap.add_argument('--test', type=int, default=0)
    a = ap.parse_args()
    nums = []
    for part in a.chapters.split(','):
        if '-' in part:
            x, y = part.split('-')
            nums.extend(range(int(x), int(y) + 1))
        else:
            nums.append(int(part))
    pages = collect_pages(nums, include_cover=not a.no_cover)
    if a.test:
        # 头部若干页用于体积预估
        pages = pages[:a.test]
    n, total = build_pdf(pages, a.out, a.quality)
    print(f'✓ PDF {a.out}: {n} 页, JPEG 合计 {total/1e6:.1f} MB, 质量 q={a.quality}')


if __name__ == '__main__':
    main()
