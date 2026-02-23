# Image Generation Guide

## Supported APIs

Any image generation API that supports:
1. Text-to-image generation
2. Reference image input (for face consistency)
3. Configurable output size
4. Watermark control

### API Setup Pattern

```python
import requests, base64

API_URL = "YOUR_IMAGE_API_ENDPOINT"
API_KEY = "YOUR_API_KEY"
MODEL = "your-model-name"

def generate_image(prompt, size="1920x1920", refs=None):
    payload = {
        "model": MODEL,
        "prompt": prompt,
        "size": size,
        "response_format": "b64_json",
        "guidance_scale": 2.5,
        "watermark": False,
    }
    if refs:
        payload["image"] = refs  # List of reference image URLs
    
    resp = requests.post(API_URL,
        headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"},
        json=payload, timeout=120)
    
    data = resp.json()
    if "data" in data and data["data"]:
        return base64.b64decode(data["data"][0]["b64_json"])
    return None
```

## Prompt Engineering for Travel Photos

### Style Prefix
Choose one consistent style and prepend to ALL prompts:

```
# Film photography style
"Film photography, Kodak Portra 400 aesthetic, natural lighting, candid travel photography, "

# Modern digital style  
"Professional travel photography, natural lighting, vibrant colors, high detail, "

# Vintage style
"Vintage film photography, slightly faded colors, warm tones, grain texture, "
```

### Prompt Patterns by Content Type

**Food close-up:**
```
{STYLE} [dish name] served in [vessel], [restaurant setting], warm lighting,
close-up food photography, appetizing, steam visible
```

**Scenery/landscape:**
```
{STYLE} [landmark/location], [weather/lighting condition], [time of day],
wide angle landscape, [atmosphere adjective], dramatic sky
```

**Street photography:**
```
{STYLE} [location] street scene, [specific details like cobblestones/neon/markets],
[time of day], candid, atmospheric, [mood]
```

**Person (with reference):**
```
{STYLE} young [ethnicity] woman/man with [hair description] [action/pose],
[location/background], [angle: side profile/back view/looking away],
candid natural moment
```

### Face Consistency Rules

1. **Use 4-6 reference images** from different angles
2. Reference images must be publicly accessible URLs
3. **Angles that work best:** side profile, 3/4 view, looking over shoulder, glancing back
4. **Avoid:** direct front-facing shots (often look stiff/artificial)
5. **Two-person scenes:** Do NOT use reference images (causes both faces to look identical).
   Instead show: hand closeups, back views, shared objects, over-shoulder perspectives.

### Size Requirements

- Check your API's minimum pixel count (e.g., Seedream requires ≥3,686,400 pixels)
- Common sizes: 1920×1920 (square), 1920×2560 (3:4 portrait), 2560×1920 (3:4 landscape)
- Generate at native resolution, then crop/resize for target platform

## Post-Processing Pipeline

```python
from PIL import Image

def process_for_platform(input_path, output_path, platform="xhs"):
    img = Image.open(input_path)
    w, h = img.size
    
    # Step 1: Crop watermark (bottom + right edges)
    crop_margin = max(w, h) // 20  # ~5% margin
    img = img.crop((0, 0, w - crop_margin, h - crop_margin))
    w, h = img.size
    
    # Step 2: Crop to target ratio
    ratios = {"xhs": 3/4, "instagram": 4/5, "square": 1/1}
    target = ratios.get(platform, 3/4)
    
    current = w / h
    if current > target:  # too wide
        new_w = int(h * target)
        left = (w - new_w) // 2
        img = img.crop((left, 0, left + new_w, h))
    elif current < target:  # too tall
        new_h = int(w / target)
        top = (h - new_h) // 2
        img = img.crop((0, top, w, top + new_h))
    
    # Step 3: Resize to platform dimensions
    sizes = {"xhs": (1080, 1440), "instagram": (1080, 1350), "square": (1080, 1080)}
    img = img.resize(sizes.get(platform, (1080, 1440)), Image.LANCZOS)
    
    img.save(output_path, quality=92)
```
