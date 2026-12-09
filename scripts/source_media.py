#!/usr/bin/env python3
"""网络素材工具：两个 awesome 仓库（GIF / image-video）共用。

  python3 scripts/source_media.py x <帖子链接>          打印 X 帖子的作者、正文、媒体地址（JSON）
  python3 scripts/source_media.py fetch <地址> <输出文件>   下载

作为模块使用时提供：x_post / download / to_gif / to_webp_image / to_mp4 / video_preview / media_info

X 帖子走公开的 syndication 接口（不需要登录）。其它网站（Reddit、博客、Civitai…）
由调用方自己给出媒体地址和作者信息。
"""
import json, math, os, re, shutil, subprocess, sys, tempfile, urllib.request
from pathlib import Path

UA = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36'}


def _get(url, timeout=60):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout)


def x_post(url):
    """返回 {platform, url, author{name,handle,profile_url}, text, date, media[{type,url,poster,width,height}]}"""
    m = re.search(r'(?:x|twitter)\.com/([^/]+)/status/(\d+)', url)
    if not m:
        raise ValueError(f'not an X post url: {url}')
    tid = m.group(2)
    token = format((int(tid) / 1e15) * math.pi, '.10f').replace('0', '').replace('.', '')[:12] or 'a'
    j = json.load(_get(f'https://cdn.syndication.twimg.com/tweet-result?id={tid}&lang=en&token={token}'))
    if not j.get('user'):
        raise RuntimeError(f'post unavailable (deleted/protected?): {url}')
    u = j['user']
    media = []
    for md in j.get('mediaDetails', []):
        item = {'type': md['type'], 'poster': md.get('media_url_https')}
        if md['type'] == 'photo':
            item['url'] = md['media_url_https'] + '?name=large'
        else:
            mp4 = [v for v in md.get('video_info', {}).get('variants', []) if v.get('content_type') == 'video/mp4']
            # 取不超过 720p 的最高码率
            def height(v):
                r = re.search(r'/(\d+)x(\d+)/', v['url'])
                return int(r.group(2)) if r else 0
            ok = [v for v in mp4 if height(v) <= 1280] or mp4
            item['url'] = max(ok, key=lambda v: v.get('bitrate', 0))['url'] if ok else None
        if md.get('original_info'):
            item['width'], item['height'] = md['original_info'].get('width'), md['original_info'].get('height')
        media.append(item)
    text = j.get('text', '')
    for e in j.get('entities', {}).get('urls', []):
        text = text.replace(e.get('url', ''), e.get('expanded_url', ''))
    text = re.sub(r'\s*https://t\.co/\w+$', '', text).strip()
    return {
        'platform': 'X',
        'url': f'https://x.com/{u["screen_name"]}/status/{tid}',
        'author': {'name': u.get('name', u['screen_name']), 'handle': u['screen_name'], 'profile_url': f'https://x.com/{u["screen_name"]}'},
        'text': text,
        'date': (j.get('created_at') or '')[:10],
        'media': media,
    }


def download(url, out):
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    if re.match(r'^https?://', str(url)):
        with _get(url, timeout=180) as r, open(out, 'wb') as f:
            shutil.copyfileobj(r, f)
    else:
        shutil.copyfile(url, out)
    return out


def _run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(f'{cmd[0]} failed: {p.stderr[-600:]}')
    return p.stdout


def media_info(path):
    """{width,height,duration,frames?}；视频用 ffprobe，图片用 PIL"""
    path = str(path)
    if re.search(r'\.(mp4|mov|webm|m4v)$', path, re.I):
        j = json.loads(_run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height:format=duration', '-of', 'json', path]))
        s = j['streams'][0]
        return {'width': s['width'], 'height': s['height'], 'duration': round(float(j['format'].get('duration', 0)), 1)}
    from PIL import Image
    im = Image.open(path)
    info = {'width': im.width, 'height': im.height, 'frames': getattr(im, 'n_frames', 1)}
    if info['frames'] > 1:
        total = 0
        for k in range(info['frames']):
            im.seek(k)
            total += im.info.get('duration', 100)
        info['durationMs'] = total
    return info


def to_gif(src, out, max_w=480, fps=12, max_s=8, lossy=60):
    """视频或动图 → 循环 GIF（调色板 + gifsicle 压缩）"""
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    if str(src).lower().endswith('.gif'):
        shutil.copyfile(src, out)
    else:
        vf = f'fps={fps},scale=\'min({max_w},iw)\':-2:flags=lanczos,split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4'
        _run(['ffmpeg', '-y', '-v', 'error', '-t', str(max_s), '-i', str(src), '-vf', vf, '-loop', '0', str(out)])
    if shutil.which('gifsicle'):
        _run(['gifsicle', '-O3', f'--lossy={lossy}', '-b', str(out)])
    return out


def to_webp_image(src, out, max_side=1024, quality=80):
    """静态图 → webp（长边不超过 max_side）"""
    from PIL import Image
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    im = Image.open(src)
    im = im.convert('RGBA' if im.mode in ('RGBA', 'LA', 'P') else 'RGB')
    if max(im.size) > max_side:
        im.thumbnail((max_side, max_side), Image.LANCZOS)
    im.save(out, 'WEBP', quality=quality, method=6)
    return out


def to_mp4(src, out, max_h=720, crf=28):
    """视频 → H.264 mp4（高不超过 720，保留音轨，faststart 便于网页播放）"""
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    _run(['ffmpeg', '-y', '-v', 'error', '-i', str(src), '-vf', f"scale=-2:'min({max_h},ih)'", '-c:v', 'libx264', '-preset', 'slow',
          '-crf', str(crf), '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '96k', '-movflags', '+faststart', str(out)])
    return out


def video_preview(src, out, width=480, fps=10, max_s=5, quality=60):
    """视频 → 循环播放的动图 webp 预览（README 卡片里直接动起来）"""
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    _run(['ffmpeg', '-y', '-v', 'error', '-t', str(max_s), '-i', str(src), '-vf', f"fps={fps},scale='min({width},iw)':-2:flags=lanczos",
          '-c:v', 'libwebp_anim', '-loop', '0', '-quality', str(quality), '-compression_level', '6', '-an', str(out)])
    return out


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'x':
        print(json.dumps(x_post(sys.argv[2]), ensure_ascii=False, indent=1))
    elif cmd == 'fetch':
        print(download(sys.argv[2], sys.argv[3]))
    else:
        print(__doc__)
