#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate responsive WebP variants for direct-rendered JPG plans/maps and update photo-sizes.json."""
import json
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'concepts' / 'assets'
SIZES_FILE = ASSETS / 'photo-sizes.json'

TARGET_STEMS = [
    'location',
    'block-a7',
    'block-a8',
    'official-community-a7',
    'official-community-a8',
    'unit-84a',
    'unit-84b',
    'unit-117a',
    'unit-117b',
    'unit-135',
]


def main():
    sizes = json.loads(SIZES_FILE.read_text(encoding='utf-8')) if SIZES_FILE.exists() else {}
    for stem in TARGET_STEMS:
        src = ASSETS / f'{stem}.jpg'
        if not src.exists():
            raise FileNotFoundError(f'Missing asset: {src}')
        with Image.open(src) as raw:
            im = ImageOps.exif_transpose(raw).convert('RGB')
            orig_w, orig_h = im.size
            max_w = min(orig_w, 1440)
            max_h = round(orig_h * max_w / orig_w)

            # 960w variant (or original width if smaller than 960)
            w960 = min(orig_w, 960)
            h960 = round(orig_h * w960 / orig_w)
            im960 = im if w960 == orig_w else im.resize((w960, h960), Image.Resampling.LANCZOS)
            out960 = ASSETS / f'{stem}-960.webp'
            im960.save(out960, 'WEBP', quality=82, method=6)

            # max_w variant
            im_max = im if max_w == orig_w else im.resize((max_w, max_h), Image.Resampling.LANCZOS)
            out_max = ASSETS / f'{stem}-{max_w}.webp'
            im_max.save(out_max, 'WEBP', quality=82, method=6)

            sizes[stem] = {
                'width': max_w,
                'height': max_h,
                'orig_width': orig_w,
                'orig_height': orig_h,
                'small_w': w960,
                'max_w': max_w,
            }
            print(
                f'{stem}: {src.stat().st_size//1024}KB jpg -> '
                f'{out960.name} ({out960.stat().st_size//1024}KB), '
                f'{out_max.name} ({out_max.stat().st_size//1024}KB) [{max_w}x{max_h}]'
            )

    SIZES_FILE.write_text(json.dumps(sizes, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'Updated {SIZES_FILE}')


if __name__ == '__main__':
    main()
