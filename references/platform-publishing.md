# Platform Publishing Guide

## Xiaohongshu (小红书)

### Publishing via Creator Platform

URL: `https://creator.xiaohongshu.com/publish/publish?source=official`

**Steps:**
1. Switch to "上传图文" tab
2. Upload images via file input injection
3. Set title and body
4. Insert interactive topic tags
5. Click publish

### Image Upload (Anti-Automation Bypass)

Standard Playwright `setInputFiles` is blocked. Use this method:

```javascript
// Fetch images from your hosting
async function uploadImages(imageUrls) {
    const dt = new DataTransfer();
    for (const url of imageUrls) {
        const resp = await fetch(url);
        const blob = await resp.blob();
        const filename = url.split('/').pop();
        dt.items.add(new File([blob], filename, { type: 'image/jpeg' }));
    }
    const input = document.querySelector('input.upload-input');
    input.files = dt.files;
    input.dispatchEvent(new Event('change', { bubbles: true }));
}
```

### Title Injection

```javascript
const titleInput = document.querySelector('input[placeholder*="标题"]');
const setter = Object.getOwnPropertyDescriptor(
    HTMLInputElement.prototype, 'value'
).set;
setter.call(titleInput, 'Your Title Here');
titleInput.dispatchEvent(new Event('input', { bubbles: true }));
```

### Body Text Injection

```javascript
const editor = document.querySelector('.tiptap.ProseMirror');
editor.innerHTML = '<p>Line 1</p><p>Line 2</p><p><br></p><p>Line after blank</p>';
editor.dispatchEvent(new Event('input', { bubbles: true }));
```

### Interactive Topic Tags (Clickable #hashtags)

**Critical:** Plain text `#tags` will NOT become clickable links on XHS.
You must inject the correct HTML structure:

```javascript
// Build topic tag HTML
function buildTopicTag(tagName) {
    const escaped = JSON.stringify({ id: "", link: "", name: tagName });
    return `<a class="tiptap-topic" data-topic='${escaped}' contenteditable="false">`
         + `#${tagName}<span class="content-hide">[话题]#</span></a>&nbsp;`;
}

// Insert tags at end of body
const tags = ['冰岛', '一个人旅行', '极光', 'AI生成', '平行世界'];
const tagHtml = tags.map(buildTopicTag).join('');
editor.innerHTML += `<p>${tagHtml}</p>`;
editor.dispatchEvent(new Event('input', { bubbles: true }));
```

The `data-topic` JSON can have an empty `id` — XHS will still render it as a clickable blue tag.

### XHS Image Requirements
- Aspect ratio: 3:4 preferred (1080×1440), square also works
- 6-9 images per post (more engagement than 1-3)
- No watermarks (XHS may flag or reduce distribution)
- Mix image types per post (food + scenery + street + portrait)

## Instagram

### Image Requirements
- Square (1080×1080) or portrait (1080×1350, 4:5 ratio)
- Up to 10 images per carousel
- Alt text for each image

### Hashtag Strategy
- Up to 30 hashtags
- Place in first comment (not caption) for cleaner look
- Mix: 10 broad + 10 mid-tier + 10 niche

## Scheduling / Automation

### Daily Cron Job Pattern

```
Schedule: 9:30 AM local time daily
Task:
  1. Read story state (current day, location, plot point)
  2. Web search: weather, events, local info for story date + location
  3. Generate 2-4 post texts following writing guide
  4. Generate 6-9 images per post via image API
  5. Post-process images (crop watermarks, resize)
  6. Deploy images to hosting (Cloudflare Pages, S3, etc.)
  7. Publish to social platform(s)
  8. Update story state (advance day, update plot flags)
  9. Log results
```

### Hosting Images for Upload

Images must be accessible via public URL for the upload injection to work.
Options:
- Cloudflare Pages (free, fast deploy)
- S3 + CloudFront
- GitHub Pages
- Vercel

**China accessibility note:** `*.pages.dev` and `*.workers.dev` are blocked in mainland China.
Use a custom domain on Cloudflare (or any unblocked CDN) for China-accessible hosting.
