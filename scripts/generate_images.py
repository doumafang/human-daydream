#!/usr/bin/env python3
"""
Batch image generation for Human Daydream posts.

Usage:
    python generate_images.py --config posts.json --output ./images/
    
Config JSON format:
[
    {
        "name": "iceland-aurora",
        "prompt": "Film photography, spectacular green aurora borealis over Iceland landscape...",
        "refs": ["https://your-host.com/images/ref1.jpg"]  // optional face refs
    }
]

Environment variables:
    IMAGE_API_URL    - Image generation API endpoint
    IMAGE_API_KEY    - API authentication key
    IMAGE_MODEL      - Model identifier
"""

import argparse, json, os, sys, time, base64, requests

def generate_one(api_url, api_key, model, name, prompt, output_dir, 
                 refs=None, size="1920x1920", retries=2):
    """Generate a single image. Returns True on success."""
    outpath = os.path.join(output_dir, f"{name}.jpg")
    if os.path.exists(outpath):
        print(f"  SKIP {name} (exists)")
        return True
    
    payload = {
        "model": model,
        "prompt": prompt,
        "size": size,
        "response_format": "b64_json",
        "seed": -1,
        "guidance_scale": 2.5,
        "watermark": False,
        "logo_info": {"add_watermark": False},
    }
    if refs:
        payload["image"] = refs
    
    for attempt in range(retries + 1):
        try:
            resp = requests.post(api_url,
                headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                json=payload, timeout=120)
            data = resp.json()
            
            if "data" in data and data["data"]:
                b64 = data["data"][0].get("b64_json", "")
                if b64:
                    img_bytes = base64.b64decode(b64)
                    with open(outpath, "wb") as f:
                        f.write(img_bytes)
                    print(f"  OK {name} ({len(img_bytes):,} bytes)")
                    return True
            
            err = data.get("error", data)
            print(f"  ERR {name}: {err}")
        except Exception as e:
            print(f"  ERR {name} attempt {attempt + 1}: {e}")
        
        if attempt < retries:
            time.sleep(5)
    
    return False


def main():
    parser = argparse.ArgumentParser(description="Batch generate images for Human Daydream")
    parser.add_argument("--config", required=True, help="JSON config file with image specs")
    parser.add_argument("--output", default="./images", help="Output directory")
    parser.add_argument("--size", default="1920x1920", help="Image size (default: 1920x1920)")
    parser.add_argument("--delay", type=float, default=2.0, help="Delay between requests (seconds)")
    args = parser.parse_args()
    
    api_url = os.environ.get("IMAGE_API_URL")
    api_key = os.environ.get("IMAGE_API_KEY")
    model = os.environ.get("IMAGE_MODEL")
    
    if not all([api_url, api_key, model]):
        print("Error: Set IMAGE_API_URL, IMAGE_API_KEY, IMAGE_MODEL environment variables")
        sys.exit(1)
    
    os.makedirs(args.output, exist_ok=True)
    
    with open(args.config) as f:
        images = json.load(f)
    
    total = len(images)
    success = 0
    failed = []
    
    print(f"Generating {total} images → {args.output}/")
    for i, img in enumerate(images):
        ok = generate_one(api_url, api_key, model,
                         img["name"], img["prompt"], args.output,
                         refs=img.get("refs"), size=args.size)
        if ok:
            success += 1
        else:
            failed.append(img["name"])
        
        print(f"  Progress: {i + 1}/{total}")
        if i < total - 1:
            time.sleep(args.delay)
    
    print(f"\nDone: {success}/{total} success, {len(failed)} failed")
    if failed:
        print(f"Failed: {', '.join(failed)}")
    
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
