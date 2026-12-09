#!/usr/bin/env python3
"""Build optimized images and web videos for dynamandala-site from the salvaged WordPress uploads.
Usage: python3 tools/assets.py <salvaged-uploads-dir> <raw-salvage-dir-with-resized-variants>
Writes img/ and video/ under the site root. Idempotent: skips outputs that already exist."""
import sys, os, json, re, subprocess, hashlib
from PIL import Image, ImageOps
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC=sys.argv[1]; RAW=sys.argv[2] if len(sys.argv)>2 else SRC
if os.path.exists(f'{ROOT}/content/assets.json'):
    _a=json.load(open(f'{ROOT}/content/assets.json')); G,P,manifest=_a['galleries'],_a['pages'],{k:v for k,v in _a['manifest'].items() if v is not None}
else:
    G=json.load(open(f'{ROOT}/content/galleries.json')); P=json.load(open(f'{ROOT}/content/pages.json')); manifest={}
os.makedirs(f'{ROOT}/img',exist_ok=True); os.makedirs(f'{ROOT}/video',exist_ok=True)
def slugname(rel):
    base=os.path.splitext(os.path.basename(rel))[0]
    base=re.sub(r'[^A-Za-z0-9]+','-',base).strip('-').lower()
    h=hashlib.md5(rel.encode()).hexdigest()[:6]
    return f'{base}-{h}'
def find_src(rel):
    p=os.path.join(SRC,rel)
    if os.path.exists(p): return p
    # fall back to the largest resized variant in the raw salvage
    d=os.path.dirname(rel); stem,ext=os.path.splitext(os.path.basename(rel))
    cands=[]
    rd=os.path.join(RAW,d)
    if os.path.isdir(rd):
        for f in os.listdir(rd):
            m=re.match(re.escape(stem)+r'-(\d+)x(\d+)'+re.escape(ext)+'$',f)
            if m: cands.append((int(m.group(1))*int(m.group(2)),os.path.join(rd,f)))
    return max(cands)[1] if cands else None
def image(rel, kinds=('full','thumb')):
    if not rel: return None
    key=slugname(rel)
    if key in manifest and (manifest[key] is None or all(k in manifest[key] for k in kinds)): return manifest[key]
    src=find_src(rel)
    if not src: manifest[key]=None; return None
    out=manifest.get(key) or {'key':key}
    im=Image.open(src); im=ImageOps.exif_transpose(im)
    if im.mode not in('RGB','L'): im=im.convert('RGB')
    w,h=im.size; out['w'],out['h']=w,h
    for kind,maxpx,q in (('full',1800,82),('thumb',640,78)):
        if kind not in kinds: continue
        o=f'{ROOT}/img/{key}-{kind}.jpg'
        if not os.path.exists(o):
            im2=im.copy(); im2.thumbnail((maxpx,maxpx),Image.LANCZOS); im2.save(o,'JPEG',quality=q,optimize=True,progressive=True)
        out[kind]=f'img/{key}-{kind}.jpg'
    manifest[key]=out; return out
def video(rel, poster_rel=None):
    if not rel: return None
    key=slugname(rel)
    if key in manifest: return manifest[key]
    src=os.path.join(SRC,rel)
    if not os.path.exists(src): manifest[key]=None; return None
    o=f'{ROOT}/video/{key}.mp4'
    def valid(path):
        return os.path.exists(path) and subprocess.run(['ffprobe','-v','error',path],capture_output=True).returncode==0
    if not valid(o):
        import tempfile, shutil
        tmp=os.path.join(tempfile.gettempdir(),key+'.mp4')
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',src,'-vf',"scale='min(1280,iw)':-2",'-c:v','libx264','-preset','veryfast','-crf','27','-pix_fmt','yuv420p','-movflags','+faststart','-c:a','aac','-b:a','96k',tmp],check=True)
        shutil.copyfile(tmp,o); os.remove(tmp)
    poster=image(poster_rel,('thumb',)) if poster_rel else None
    po=f'{ROOT}/img/{key}-poster.jpg'
    if not os.path.exists(po):
        subprocess.run(['ffmpeg','-y','-loglevel','error','-ss','1','-i',o,'-frames:v','1','-vf',"scale='min(640,iw)':-2",po],check=True)
    manifest[key]={'key':key,'video':f'video/{key}.mp4','poster':(poster or {}).get('thumb') or f'img/{key}-poster.jpg'}
    return manifest[key]
def U(url): return url.split('/wp-content/uploads/')[1] if url and '/wp-content/uploads/' in url else None
only=sys.argv[3] if len(sys.argv)>3 else 'all'
if only in('all','images'):
    for gid,g in G['galleries'].items():
        for it in g['items']:
            if it['mime']=='image/foogallery': it['asset']=image(it['file'],('thumb',))  # poster only; video handled below
            else: it['asset']=image(it['file'])
    for slug,p in P.items():
        for m in p['mods']:
            if m['t']=='image': m['asset']=image(U(m['src']))
            if m['t']=='blurb': m['asset']=image(U(m['image']),('thumb',))
            if m['t']=='wpgallery': m['assets']=[image(G['att'].get(i)) for i in m['ids']]
    for extra in ['2025/01/DM-Logo-greyArtboard-1-copy.png','2025/01/cropped-DM-Logo-Favicon-Bl.png','2024/01/tc-dy-headshot-700x700-1.png']:
        image(extra)
if only in('all','videos'):
    for gid,g in G['galleries'].items():
        for it in g['items']:
            if it['mime']=='image/foogallery' and it.get('video'): it['vasset']=video(it['video'], it['file'])
    for slug,p in P.items():
        if p.get('bg_video'): p['bg_asset']=video(U(p['bg_video']))
json.dump({'galleries':G,'pages':P,'manifest':manifest},open(f'{ROOT}/content/assets.json','w'),indent=1)
print('manifest entries',len(manifest),'missing',sum(1 for v in manifest.values() if v is None))
