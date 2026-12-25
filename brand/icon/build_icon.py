#!/usr/bin/env python3
"""Original Friheim server icon: free home (roof) + gold diamond rune."""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import math, shutil
OUT=Path(__file__).parent
NAVY=(11,18,32); NAVY2=(23,50,79); TEAL=(23,140,140); TEAL_L=(94,200,192); GOLD=(212,160,32); GOLD_L=(253,230,138); WHITE=(234,241,250)

def lerp(a,b,t): return tuple(round(a[i]+(b[i]-a[i])*t) for i in range(3))
def bg(size=2048, radius_ratio=.22):
    im=Image.new('RGBA',(size,size),(0,0,0,0)); px=im.load()
    for y in range(size):
        for x in range(0,size,4):
            c=lerp(NAVY,NAVY2,(x+y)/(2*size))+(255,)
            for dx in range(4): px[x+dx,y]=c
    mask=Image.new('L',(size,size),0); ImageDraw.Draw(mask).rounded_rectangle([0,0,size-1,size-1],radius=int(size*radius_ratio),fill=255)
    im.putalpha(mask); return im

def draw_a(size=512, mono=None, favicon=False):
    S=2048; im=bg(S) if not mono else Image.new('RGBA',(S,S),(0,0,0,0)); d=ImageDraw.Draw(im); u=S/512
    roof=mono or TEAL_L; pillar=mono or TEAL; gem=mono or GOLD; inner=mono or NAVY
    w=(58 if favicon else 46)*u
    d.line([(92*u,246*u),(256*u,104*u),(420*u,246*u)],fill=roof,width=int(w),joint='curve')
    for x in (132,380): d.line([(x*u,252*u),(x*u,398*u)],fill=pillar,width=int(40*u))
    d.line([(104*u,420*u),(408*u,420*u)],fill=mono or GOLD,width=int(34*u))
    # gold diamond doorway / rune
    d.polygon([(256*u,218*u),(326*u,310*u),(256*u,402*u),(186*u,310*u)],fill=gem)
    if not mono: d.polygon([(256*u,268*u),(288*u,310*u),(256*u,352*u),(224*u,310*u)],fill=inner)
    return im.resize((size,size),Image.Resampling.LANCZOS)

def draw_b(size=512):
    S=2048; im=bg(S); d=ImageDraw.Draw(im); u=S/512
    d.arc([104*u,72*u,408*u,440*u],start=180,end=0,fill=TEAL_L,width=int(46*u))
    d.line([(104*u,256*u),(104*u,420*u)],fill=TEAL,width=int(46*u)); d.line([(408*u,256*u),(408*u,420*u)],fill=TEAL,width=int(46*u))
    d.polygon([(256*u,150*u),(348*u,292*u),(256*u,434*u),(164*u,292*u)],fill=GOLD)
    d.polygon([(256*u,224*u),(300*u,292*u),(256*u,360*u),(212*u,292*u)],fill=NAVY)
    return im.resize((size,size),Image.Resampling.LANCZOS)

def draw_c(size=512):
    S=2048; im=bg(S); d=ImageDraw.Draw(im); u=S/512
    d.line([(168*u,104*u),(168*u,408*u)],fill=WHITE,width=int(58*u)); d.line([(168*u,118*u),(372*u,118*u)],fill=TEAL_L,width=int(58*u)); d.line([(168*u,256*u),(326*u,256*u)],fill=TEAL,width=int(52*u))
    d.polygon([(386*u,318*u),(438*u,386*u),(386*u,454*u),(334*u,386*u)],fill=GOLD)
    return im.resize((size,size),Image.Resampling.LANCZOS)

SVG='''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" role="img" aria-label="Friheim">
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0B1220"/><stop offset="1" stop-color="#17324F"/></linearGradient></defs>
<rect width="512" height="512" rx="112" fill="url(#bg)"/>
<path d="M92 246 L256 104 L420 246" fill="none" stroke="#5EC8C0" stroke-width="46" stroke-linecap="round" stroke-linejoin="round"/>
<path d="M132 252 V398 M380 252 V398" stroke="#178C8C" stroke-width="40" stroke-linecap="round"/>
<path d="M104 420 H408" stroke="#D4A020" stroke-width="34" stroke-linecap="round"/>
<path d="M256 218 L326 310 L256 402 L186 310 Z" fill="#D4A020"/>
<path d="M256 268 L288 310 L256 352 L224 310 Z" fill="#0B1220"/>
</svg>\n'''
MONO='''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" role="img" aria-label="Friheim">
<path d="M92 246 L256 104 L420 246" fill="none" stroke="currentColor" stroke-width="46" stroke-linecap="round" stroke-linejoin="round"/>
<path d="M132 252 V398 M380 252 V398" stroke="currentColor" stroke-width="40" stroke-linecap="round"/>
<path d="M104 420 H408" stroke="currentColor" stroke-width="34" stroke-linecap="round"/>
<path d="M256 218 L326 310 L256 402 L186 310 Z" fill="currentColor"/>
</svg>\n'''
(OUT/'friheim-icon.svg').write_text(SVG); (OUT/'friheim-icon-mono.svg').write_text(MONO); (OUT/'favicon.svg').write_text(SVG)
for s in (16,24,32,48,64,128,180,192,256,512): draw_a(s).save(OUT/f'friheim-icon-{s}.png')
draw_a(32,favicon=True).save(OUT/'favicon-32.png'); draw_a(16,favicon=True).save(OUT/'favicon-16.png')
draw_a(512,mono=WHITE).save(OUT/'friheim-icon-mono-white.png'); draw_a(512,mono=NAVY).save(OUT/'friheim-icon-mono-navy.png')
# ICO with common sizes
draw_a(256).save(OUT/'friheim.ico',sizes=[(16,16),(24,24),(32,32),(48,48),(64,64),(128,128),(256,256)])
# Preview sheet: options + actual sizes + contexts
W,H=1600,1220; sheet=Image.new('RGB',(W,H),(244,247,251)); d=ImageDraw.Draw(sheet)
try: font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',30); small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',22)
except: font=small=ImageFont.load_default()
d.text((48,36),'Friheim server icon — recommended A',fill=NAVY,font=font)
for i,(name,im) in enumerate([('A  Home + diamond',draw_a(256)),('B  Portal diamond',draw_b(256)),('C  F rune',draw_c(256))]):
    x=48+i*300; sheet.paste(im,(x,100),im); d.text((x,372),name,fill=NAVY,font=small)
# dark context
d.rounded_rectangle([980,100,1552,356],radius=24,fill=NAVY); im=draw_a(192); sheet.paste(im,(1170,128),im); d.text((1190,372),'Dark UI',fill=NAVY,font=small)
d.text((48,450),'Actual sizes',fill=NAVY,font=font); x=48
for s in (16,24,32,48,64,128,256):
    im=draw_a(s); sheet.paste(im,(x,710-s),im); d.text((x,725),str(s),fill=NAVY,font=small); x+=s+42
# browser tab + launcher-ish row
d.rounded_rectangle([48,790,760,870],radius=18,fill=(226,232,240)); im=draw_a(32,favicon=True); sheet.paste(im,(72,814),im); d.text((120,814),'Friheim — Midgard Pure',fill=NAVY,font=small)
d.rounded_rectangle([800,780,1552,920],radius=24,fill=NAVY); im=draw_a(96); sheet.paste(im,(832,802),im); d.text((956,822),'Friheim',fill=WHITE,font=font); d.text((956,864),'Midgard Pure',fill=(169,188,212),font=small)
d.text((48,960),'Mono variants',fill=NAVY,font=font)
for i,im in enumerate([draw_a(128,mono=NAVY),draw_a(128,mono=TEAL)]): sheet.paste(im,(48+i*170,1010),im)
d.rounded_rectangle([430,1000,620,1150],radius=18,fill=NAVY); im=draw_a(128,mono=WHITE); sheet.paste(im,(462,1010),im)
sheet.save(OUT/'preview.png')
print('generated',OUT)
