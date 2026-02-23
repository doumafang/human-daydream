#!/usr/bin/env python3
"""
Crop and resize images for target social media platform.

Usage:
    python crop_for_platform.py --input ./raw/ --output ./processed/ --platform xhs
    python crop_for_platform.py --input ./raw/ --output ./processed/ --platform instagram
"""

import argparse, os, sys
from PIL import Image

PLATFORM_CONFIGS = {
    "xhs": {"ratio": 3/4, "size": (1080, 1440), "label": "Xiaohongshu 3:4"},
    "xhs-square": {"ratio": 1/1, "size": (1080, 1080), "label": "Xiaohongshu Square"},
    "instagram": {"ratio": 4/5, "size": (1080, 1350), "label": "Instagram 4:5"},
    "instagram-square": {"ratio": 1/1, "size": (1080, 1080), "label": "Instagram Square"},
    "square": {"ratio": 1/1, "size": (1080, 1080), "label": "Square"},
}


def process_image(input_path, output_path, config, watermark_margin=0.05):
    """Crop watermark, adjust ratio, resize."""
    img = Image.open(input_path)
    w, h = img.size
    
    # Step 1: Crop watermark margins
    margin_px = int(max(w, h) * watermark_margin)
    img = img.crop((0, 0, w - margin_px, h - margin_px))
    w, h = img.size
    
    # Step 2: Crop to target ratio
    target_ratio = config["ratio"]
    current_ratio = w / h
    
    if current_ratio > target_ratio:  # too wide
        new_w = int(h * target_ratio)
        left = (w - new_w) // 2
        img = img.crop((left, 0, left + new_w, h))
    elif current_ratio < target_ratio:  # too tall
        new_h = int(w / target_ratio)
        top = (h - new_h) // 2
        img = img.crop((0, top, w, top + new_h))
    
    # Step 3: Resize
    img = img.resize(config["size"], Image.LANCZOS)
    img.save(output_path, quality=92)
    return True


def main():
    parser = argparse.ArgumentParser(description="Crop and resize images for social platforms")
    parser.add_argument("--input", required=True, help="Input directory with raw images")
    parser.add_argument("--output", required=True, help="Output directory for processed images")
    parser.add_argument("--platform", default="xhs", choices=PLATFORM_CONFIGS.keys())
    parser.add_argument("--margin", type=float, default=0.05, help="Watermark crop margin (fraction)")
    parser.add_argument("--prefix", default="", help="Output filename prefix")
    args = parser.parse_args()
    
    config = PLATFORM_CONFIGS[args.platform]
    print(f"Processing for {config['label']} ({config['size'][0]}×{config['size'][1]})")
    
    os.makedirs(args.output, exist_ok=True)
    
    files = sorted(f for f in os.listdir(args.input) 
                   if f.lower().endswith(('.jpg', '.jpeg', '.png')))
    
    for f in files:
        in_path = os.path.join(args.input, f)
        out_name = f"{args.prefix}{f}" if args.prefix else f
        out_path = os.path.join(args.output, out_name)
        
        try:
            process_image(in_path, out_path, config, args.margin)
            print(f"  OK {f}")
        except Exception as e:
            print(f"  ERR {f}: {e}")
    
    print(f"Done: {len(files)} images processed")


if __name__ == "__main__":
    main()
