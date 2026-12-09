#!/usr/bin/env python3
"""把一批社区案例加进仓库：取原帖作者和图片，转成 webp，写进 data/prompts.json。

用法：python3 scripts/add.py <spec.json> [--dry-run]

spec.json 是数组，每条：
  {"source": "https://x.com/<作者>/status/<id>",   # X 帖子：作者、图片自动取
   "title": "...", "title_zh": "...", "category": "<见 CATS>",
   "prompt": "原帖里的完整提示词（只去掉话题标签/链接/闲聊，不改写）",
   "media_index": [0, 1],          # 可选，默认全部图片（最多 4 张）
   "needs_input": false,           # 是否需要上传参考图（改图类）
   "tags": ["poster", "typography"], "likes": 1234}
其它网站：
  "source": {"platform": "Reddit", "url": "...", "author": {"name": "...", "handle": "...", "profile_url": "..."}},
  "media": ["<图片 URL>", ...]
"""
import json, re, sys, tempfile
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import source_media as sm  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'data' / 'prompts.json'
CATS = ['Posters & Typography', 'Photography & Portraits', 'Illustration & 3D', 'Products & Brand',
        'Layers & Object Editing', 'Transparent PNG & Cutouts', 'Infographics & Knowledge', 'Characters & Consistency']
norm = lambda s: re.sub(r'\W+', ' ', (s or '').lower()).strip()


def main():
    spec = json.loads(Path(sys.argv[1]).read_text())
    dry = '--dry-run' in sys.argv
    data = json.loads(DATA.read_text()) if DATA.exists() else {'items': []}
    items = data['items']
    seen_urls = {i['source']['url'] for i in items}
    seen_prompts = {norm(i['prompt']) for i in items}
    n = max([int(i['id'].split('-')[1]) for i in items] or [0])
    added, skipped = [], []
    for e in spec:
        src = e['source']
        try:
            if isinstance(src, str):
                post = sm.x_post(src)
                source = {k: post[k] for k in ('platform', 'url', 'author')}
                photos = [m['url'] for m in post['media'] if m['type'] == 'photo']
                idx = e.get('media_index') or list(range(len(photos)))
                media = [photos[i] for i in idx if i < len(photos)][:4]
                posted = post['date']
            else:
                source, media, posted = src, e.get('media', [])[:4], e.get('posted', '')
        except Exception as ex:  # noqa: BLE001
            skipped.append({'source': str(src), 'reason': str(ex)[:120]}); continue
        if e['category'] not in CATS:
            skipped.append({'source': source['url'], 'reason': f'bad category {e["category"]}'}); continue
        if source['url'] in seen_urls or norm(e['prompt']) in seen_prompts:
            skipped.append({'source': source['url'], 'reason': 'duplicate'}); continue
        if not media or len(e['prompt'].strip()) < 20:
            skipped.append({'source': source['url'], 'reason': 'no media or prompt'}); continue
        n += 1
        iid = f'nb3-{n:04d}'
        files = []
        if not dry:
            (ROOT / 'images').mkdir(exist_ok=True)
            with tempfile.TemporaryDirectory() as td:
                for k, url in enumerate(media, 1):
                    raw = sm.download(url, Path(td) / f'{k}.img')
                    out = ROOT / 'images' / f'{iid}-{k}.webp'
                    sm.to_webp_image(raw, out, max_side=1024, quality=80)
                    files.append(f'images/{out.name}')
        item = {'id': iid, 'title': e['title'], 'title_zh': e.get('title_zh', e['title']), 'category': e['category'],
                'prompt': e['prompt'].strip(), 'needs_input': bool(e.get('needs_input')), 'images': files,
                'source': source, 'likes': e.get('likes'), 'posted': posted, 'added': date.today().isoformat(),
                'tags': e.get('tags', [])}
        items.append(item); seen_urls.add(source['url']); seen_prompts.add(norm(e['prompt']))
        added.append(iid)
    if not dry:
        DATA.parent.mkdir(exist_ok=True)
        DATA.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'added': len(added), 'ids': added, 'skipped': skipped}, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
