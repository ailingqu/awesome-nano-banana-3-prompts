#!/usr/bin/env python3
"""由 data/prompts.json 生成 README.md / README.zh-CN.md。用法：python3 scripts/build.py"""
import json, re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
from add import CATS  # noqa: E402

ZH = {'Posters & Typography': '海报与字体排版', 'Photography & Portraits': '摄影与人像', 'Illustration & 3D': '插画与 3D',
      'Products & Brand': '产品与品牌', 'Layers & Object Editing': '图层拆分与局部编辑', 'Transparent PNG & Cutouts': '透明 PNG 与抠图',
      'Infographics & Knowledge': '信息图与知识类', 'Characters & Consistency': '角色与一致性'}
slug = lambda c: re.sub(r'[^\w\- ]', '', c.lower()).replace(' ', '-')  # GitHub 标题锚点规则

T = {
    'en': {
        'title': '# 🍌 Awesome Nano Banana 3 Prompts',
        'intro': ('A curated, daily-updated collection of the most popular **Nano Banana 3** (Google Gemini image model, released 2026-12-08) '
                  'cases from X and the wider web — every entry with its **full prompt, output image and a link to the original creator**.'),
        'lang': '**English** · [简体中文](README.zh-CN.md)',
        'stats': '**{n} prompts** · {c} categories · last update **{d}**',
        'about_h': '## What is Nano Banana 3?',
        'about': [
            'Google\'s newest image generation and editing model, rolled out globally on **December 8, 2026** ([Google blog](https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/)).',
            '**New:** split a flat image into editable layers (background / objects / text), isolate and edit one object by tap, doodle or prompt, recolor by hex code, restyle text by font name, transparent backgrounds, SVG output (API / Flow), multi-reference brand and style control.',
            '**Output:** native 1K and 2K, upscaling to 4K and 8K.',
            '**Where to use it:** Gemini app (18+), Google Search, Flow, Google AI Studio and the Gemini API paid tier ([Gemini app post](https://blog.google/innovation-and-ai/products/gemini-app/nano-banana-3-gemini-app/)).',
        ],
        'hot_h': '## 🔥 Most popular', 'toc_h': '## Contents',
        'by': 'by', 'on': 'on', 'likes': 'likes (when collected)', 'input': '📎 Needs an input image', 'prompt': 'Prompt',
        'how_h': '## How to use these prompts',
        'how': [
            'Copy the prompt into Nano Banana 3 (Gemini app, AI Studio or Flow). Entries marked 📎 edit an image you upload.',
            'Prompts are kept exactly as their creators posted them; results vary between runs.',
            'Replace text in quotes (headlines, brand names, hex codes) with your own.',
        ],
        'contrib_h': '## Contributing',
        'contrib': 'Found a great Nano Banana 3 case with a full prompt? Open an issue or PR with the link to the original post. We only add entries whose prompt and image were published by the creator, and we always credit them.',
        'more_h': '## More prompt collections',
        'more': [
            '[awesome-image-video-prompts-updating](https://github.com/ailingqu/awesome-image-video-prompts-updating) — daily image & video prompts across models',
            '[awesome-ai-gif-prompts](https://github.com/ailingqu/awesome-ai-gif-prompts) — animated GIF prompts',
            '[ViNano AI](https://vinano.ai) — try Nano Banana Pro, Nano Banana 2, GPT Image, Seedream and more in one place',
        ],
        'credit_h': '## Credits & license',
        'credit': 'All prompts and images belong to their original creators, linked under each entry; they are collected here for reference and education. If you are a creator and want an entry removed or changed, open an issue. Repository code and curation: [MIT](LICENSE). Nano Banana and Gemini are trademarks of Google; this list is not affiliated with Google.',
    },
    'zh': {
        'title': '# 🍌 Nano Banana 3 提示词精选',
        'intro': ('每日更新的 **Nano Banana 3**（Google Gemini 图片模型，2026-12-08 发布）热门案例合集，来自 X 和各大社区。'
                  '每条都附**完整提示词、出图效果和原作者链接**。'),
        'lang': '[English](README.md) · **简体中文**',
        'stats': '共 **{n} 条提示词** · {c} 个分类 · 最近更新 **{d}**',
        'about_h': '## Nano Banana 3 是什么？',
        'about': [
            'Google 最新的图片生成与编辑模型，**2026 年 12 月 8 日**全球上线（[Google 官方博客](https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/)）。',
            '**新能力**：把一张图拆成可编辑图层（背景 / 物体 / 文字），点选、涂抹或用文字选中单个物体单独修改，按色号改色，按字体名改字，透明背景，SVG 输出（API / Flow），多张参考图控制品牌和风格。',
            '**分辨率**：原生 1K、2K，可放大到 4K、8K。',
            '**在哪里用**：Gemini App（18 岁以上）、Google 搜索、Flow、Google AI Studio 和 Gemini API 付费版（[Gemini App 介绍](https://blog.google/innovation-and-ai/products/gemini-app/nano-banana-3-gemini-app/)）。',
        ],
        'hot_h': '## 🔥 最热门', 'toc_h': '## 目录',
        'by': '作者', 'on': '来自', 'likes': '赞（收录时）', 'input': '📎 需要上传参考图', 'prompt': '提示词',
        'how_h': '## 怎么用',
        'how': [
            '把提示词复制到 Nano Banana 3（Gemini App、AI Studio 或 Flow）。标了 📎 的是改图类，需要先上传图片。',
            '提示词保留作者原文，没有改写；每次生成的结果会有差异。',
            '引号里的文字（标题、品牌名、色号）换成你自己的即可。',
        ],
        'contrib_h': '## 投稿',
        'contrib': '发现带完整提示词的 Nano Banana 3 好案例？欢迎提 Issue 或 PR，附上原帖链接。我们只收作者本人公开了提示词和图片的案例，并且一律注明作者。',
        'more_h': '## 更多提示词合集',
        'more': [
            '[awesome-image-video-prompts-updating](https://github.com/ailingqu/awesome-image-video-prompts-updating)：每日更新的多模型图片与视频提示词',
            '[awesome-ai-gif-prompts](https://github.com/ailingqu/awesome-ai-gif-prompts)：GIF 动图提示词',
            '[ViNano AI](https://vinano.ai)：在一个网站里用 Nano Banana Pro、Nano Banana 2、GPT Image、Seedream 等模型',
        ],
        'credit_h': '## 版权与许可',
        'credit': '所有提示词和图片归原作者所有（每条下方都有原帖链接），收录在这里仅供参考和学习。作者如希望删除或修改某条，请提 Issue。仓库代码与整理内容采用 [MIT](LICENSE) 许可。Nano Banana 和 Gemini 是 Google 的商标，本仓库与 Google 无关。',
    },
}


def card(it, t, lang):
    title = it['title_zh'] if lang == 'zh' else it['title']
    a = it['source']['author']
    who = f'@{a["handle"]}' if it['source']['platform'] == 'X' else a['name']
    imgs = ' '.join(f'<img src="{p}" width="{300 if len(it["images"]) > 1 else 420}" alt="{title}">' for p in it['images'][:2])
    likes = f' · ❤️ {it["likes"]:,} {t["likes"]}' if it.get('likes') else ''
    lines = [f'### {title}', '', imgs, '',
             f'{t["by"]} [{who}]({it["source"]["url"]}) {t["on"]} {it["source"]["platform"]}{likes}' + (f' · {t["input"]}' if it['needs_input'] else ''),
             '']
    p = it['prompt']
    if len(p) > 700:
        lines += [f'<details><summary>{t["prompt"]}</summary>', '', '```text', p, '```', '', '</details>', '']
    else:
        lines += ['```text', p, '```', '']
    return lines


def build(lang):
    t = T[lang]
    items = json.loads((ROOT / 'data' / 'prompts.json').read_text())['items']
    cats = [c for c in CATS if any(i['category'] == c for i in items)]
    name = (lambda c: ZH[c]) if lang == 'zh' else (lambda c: c)
    last = max(i['added'] for i in items)
    out = [t['title'], '', t['lang'], '',
           '![Updated daily](https://img.shields.io/badge/updated-daily-brightgreen) ' f'![Last update](https://img.shields.io/badge/last%20update-{last.replace("-", "--")}-blue) '
           f'![Prompts](https://img.shields.io/badge/prompts-{len(items)}-orange) '
           '[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)', '',
           t['intro'], '', t['stats'].format(n=len(items), c=len(cats), d=last), '',
           '<p align="center"><img src="assets/cover.webp" width="900" alt="Nano Banana 3 prompts"></p>', '',
           t['about_h'], ''] + [f'- {x}' for x in t['about']] + ['']
    out += [t['toc_h'], '', f'- [{t["hot_h"][3:]}](#{slug(t["hot_h"][3:])})']
    for c in cats:
        n = sum(1 for i in items if i['category'] == c)
        out.append(f'- [{name(c)}](#{slug(name(c))}) ({n})')
    out += [f'- [{t["how_h"][3:]}](#{slug(t["how_h"][3:])})', '']
    hot = sorted([i for i in items if i.get('likes')], key=lambda i: -i['likes'])[:6]
    out += [t['hot_h'], '', '<table>']
    for r in range(0, len(hot), 3):
        out.append('<tr>')
        for it in hot[r:r + 3]:
            title = it['title_zh'] if lang == 'zh' else it['title']
            out.append(f'<td width="33%" valign="top"><a href="#{it["id"]}"><img src="{it["images"][0]}" alt="{title}"></a><br><b>{title}</b><br>❤️ {it["likes"]:,} · @{it["source"]["author"]["handle"]}</td>')
        out.append('</tr>')
    out += ['</table>', '']
    for c in cats:
        out += [f'## {name(c)}', '']
        for it in sorted([i for i in items if i['category'] == c], key=lambda i: -(i.get('likes') or 0)):
            out += [f'<a id="{it["id"]}"></a>', ''] + card(it, t, lang)
    out += [t['how_h'], ''] + [f'- {x}' for x in t['how']] + ['', t['contrib_h'], '', t['contrib'], '',
            t['more_h'], ''] + [f'- {x}' for x in t['more']] + ['', t['credit_h'], '', t['credit'], '']
    f = ROOT / ('README.zh-CN.md' if lang == 'zh' else 'README.md')
    f.write_text('\n'.join(out))
    print(f'wrote {f.name} {f.stat().st_size // 1024} KB')


def cover():
    """最热门 12 张拼成封面图 assets/cover.webp"""
    from PIL import Image
    items = json.loads((ROOT / 'data' / 'prompts.json').read_text())['items']
    pick = sorted(items, key=lambda i: -(i.get('likes') or 0))[:12]
    cols, size = 4, 300
    rows = (len(pick) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * size, rows * size), (250, 247, 235))
    for k, it in enumerate(pick):
        im = Image.open(ROOT / it['images'][0]).convert('RGB')
        s = min(im.size); im = im.crop(((im.width - s) // 2, (im.height - s) // 2, (im.width + s) // 2, (im.height + s) // 2)).resize((size, size))
        sheet.paste(im, ((k % cols) * size, (k // cols) * size))
    (ROOT / 'assets').mkdir(exist_ok=True)
    sheet.save(ROOT / 'assets' / 'cover.webp', 'WEBP', quality=78)


if __name__ == '__main__':
    cover(); build('en'); build('zh')
