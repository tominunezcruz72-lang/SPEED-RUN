# -*- coding: utf-8 -*-
from pathlib import Path
from PIL import Image
import re
BASE=Path(__file__).resolve().parent
REC=BASE/'recursos'
PNG=REC/'iconos'/'png_64'
ICO=REC/'iconos'/'ico'
EXT={'.png','.jpg','.jpeg','.webp','.avif','.bmp'}
def clean(stem):
    s=stem.lower()
    for a,b in {'á':'a','é':'e','í':'i','ó':'o','ú':'u','ñ':'n','ü':'u'}.items(): s=s.replace(a,b)
    return re.sub(r'[^a-z0-9_]+','_',s).strip('_') or 'icono'
def convert(p):
    im=Image.open(p).convert('RGBA')
    bbox=im.getbbox()
    if bbox: im=im.crop(bbox)
    size=max(im.width,im.height)
    can=Image.new('RGBA',(size,size),(0,0,0,0))
    can.paste(im,((size-im.width)//2,(size-im.height)//2),im)
    PNG.mkdir(parents=True,exist_ok=True); ICO.mkdir(parents=True,exist_ok=True)
    icon=can.resize((64,64),Image.Resampling.LANCZOS)
    if p.suffix.lower()=='.png': icon.save(PNG/p.name)
    icon.save(PNG/(clean(p.stem)+'.png'))
    can.save(ICO/(clean(p.stem)+'.ico'),format='ICO',sizes=[(16,16),(24,24),(32,32),(48,48),(64,64),(128,128),(256,256)])
for p in REC.rglob('*'):
    if p.is_file() and p.suffix.lower() in EXT and 'iconos' not in p.parts:
        try:
            convert(p); print('Convertido', p.relative_to(BASE))
        except Exception as e:
            print('Error', p, e)
