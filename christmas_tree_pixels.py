"""Christmas tree from pixels — procedural 3D-style particle animation.
Requirements: Python 3, numpy, Pillow, and FFmpeg on PATH.
Run: python christmas_tree_pixels.py
Preview still: python christmas_tree_pixels.py --still
"""
import math, subprocess, argparse
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 720, 1280
FPS, SECONDS = 24, 14
N = 15500
rng = np.random.default_rng(2412)
OUT = Path(__file__).resolve().parent

def font(size, serif=False, bold=False):
    path = ('/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf' if serif else
            '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if bold else
            '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
    try: return ImageFont.truetype(path, size)
    except OSError: return ImageFont.load_default()

F_TITLE=font(49,True); F_SUB=font(20,bold=True); F_SMALL=font(17); F_NUM=font(32,bold=True)
def centered(d,y,s,f,c):
    d.text((W/2,y),s,font=f,fill=c,anchor='mt')
def smooth(q):
    q=np.clip(q,0,1); return q*q*(3-2*q)

# Depth-aware conifer: thirteen overlapping tapered skirts of branches.
# Each tiny square is the projection of one sample of that 3-D surface.
h=rng.beta(1.65,1.17,N) # fraction from the tip to the base
tier=np.floor(h*12)
phase=(h*12)%1
a=rng.uniform(-np.pi,np.pi,N)
radius=(14+265*h**.89)*(0.51+0.49*phase**.65)
radius*=1+0.12*np.cos(9*a+tier*1.65)+0.06*np.sin(17*a+2*tier)
radius*=rng.uniform(.48,1.08,N)**.32
x=360+radius*np.sin(a)
z=radius*np.cos(a)
y=314+660*h+0.14*z+rng.normal(0,3,N)
# Depth lighting, chilly needles and gold reflections.
light=np.clip(.45+.32*np.cos(a)+.2*np.sin(a)+rng.normal(0,.16,N),0,1)
green=np.column_stack((10+42*light,39+115*light,28+82*light))
bright=rng.random(N)<.055
green[bright]=np.column_stack((62+46*light[bright],122+75*light[bright],58+46*light[bright]))
gold=rng.random(N)<.013
green[gold]=[184,161,77]
colors=np.clip(green,0,255).astype('uint8')
size=rng.choice([1,2,3,4],N,p=[.08,.43,.39,.10])
size += (z>110).astype(int)
order=np.argsort(z)
x,y,z,h,colors,size=[v[order] for v in (x,y,z,h,colors,size)]
# The base forms first, then the boughs above it.
start=0.45+4.1*(1-h)+rng.uniform(0,2.5,N)
duration=rng.uniform(1.1,2.45,N)
side=rng.choice([-1,1],N)
sx=360+side*rng.uniform(290,700,N)
sy=rng.uniform(140,1160,N)
arc=rng.uniform(-175,175,N)
color_tuples=[tuple(map(int,c)) for c in colors]

# Cinematic midnight background and a softly lit snow-covered stage.
yy,xx=np.mgrid[0:H,0:W]
v=np.exp(-(((xx-360)/340)**2+((yy-640)/450)**2))
floor=np.exp(-(((xx-360)/300)**2+((yy-1050)/75)**2))
bg=np.stack([5+10*v+20*floor,12+26*v+31*floor,22+25*v+45*floor],axis=2)
noise=rng.normal(0,.9,(H,W,1))
bg=Image.fromarray(np.uint8(np.clip(bg+noise,0,255)))
d=ImageDraw.Draw(bg)
for i in range(90):
    px,py=rng.uniform(18,702),rng.uniform(180,1030)
    r=rng.choice([1,1,2]); c=rng.choice([43,61,85])
    d.ellipse((px-r,py-r,px+r,py+r),fill=(c//2,c,c+15))
# Subtle horizontal stage/grid geometry.
for i in range(9):
    fy=1040+i*i*1.7
    d.line((35,fy,685,fy),fill=(19,36,49),width=1)
for i in range(-5,6):
    d.line((360+i*30,1020,360+i*103,1170),fill=(20,35,46),width=1)
centered(d,58,'THE ART OF PIXELS',F_SUB,(220,181,112))
centered(d,103,'A Christmas Tree',F_TITLE,(248,244,226))
centered(d,169,'FROM LIGHT TO LIFE',F_SMALL,(129,176,178))
d.line((280,207,440,207),fill=(137,108,64),width=1)
# Low-opacity shadow gives the tree a solid presence.
shadow=Image.new('RGBA',(W,H)); ds=ImageDraw.Draw(shadow)
ds.ellipse((89,998,631,1070),fill=(0,0,0,173))
bg=Image.alpha_composite(bg.convert('RGBA'),shadow.filter(ImageFilter.GaussianBlur(16))).convert('RGB')

# Ornament positions follow the tree surface, with uneven but deliberate spacing.
orn=[]
palette=[(224,43,51),(245,185,66),(31,181,209),(226,88,146)]
for j in range(7):
    hh=.22+j*.111
    count=3+j//2
    for k in range(count):
        theta=-1.13+2.26*(k+.5)/count+rng.uniform(-.14,.14)
        rr=(14+265*hh**.89)*.85
        ox=360+rr*math.sin(theta)
        oy=314+660*hh+.14*rr*math.cos(theta)+rng.uniform(-13,13)
        orn.append((ox,oy,rr, palette[(j+2*k)%4],rng.uniform(7,13),rng.uniform(0,6.28)))
lights=[]
for i in range(220):
    hh=rng.uniform(.1,.99); ang=rng.uniform(-1.5,1.5)
    rr=(14+265*hh**.89)*(0.56+0.44*((hh*12)%1)**.65)
    lights.append((360+rr*np.sin(ang),314+660*hh+.14*rr*np.cos(ang),rng.uniform(0,6.28),rng.integers(0,4)))
snow_x=rng.uniform(0,W,110); snow_y=rng.uniform(0,H,110)
snow_speed=rng.uniform(12,42,110); snow_r=rng.uniform(.6,2.4,110)
bulbs=[(255,214,111),(255,99,89),(104,231,255),(248,245,199)]

def star_points(cx,cy,r):
    return [(cx+math.cos(-math.pi/2+k*math.pi/5)*r*(1 if k%2==0 else .43),
             cy+math.sin(-math.pi/2+k*math.pi/5)*r*(1 if k%2==0 else .43)) for k in range(10)]

def frame(t):
    im=bg.copy()
    d=ImageDraw.Draw(im)
    # Bark made from tiny copper-colored blocks, before the leaves.
    trunk=smooth((t-.25)/2)
    if trunk>0:
        for iy in range(999,int(999-118*trunk),-5):
            for ix in range(338,383,5):
                col=(75+(ix%17)*2,43+(iy%12),29)
                d.rectangle((ix,iy,ix+4,iy+4),fill=col)
    # Particles interpolate from the edges in gracefully curving flight paths.
    p=np.clip((t-start)/duration,0,1)
    ease=smooth(p)
    active=(t>=start)
    px=sx+(x-sx)*ease+arc*np.sin(np.pi*p)
    py=sy+(y-sy)*ease-75*np.sin(np.pi*p)
    moving=active&(p<1)
    settled=active&(p>=1)
    for i in np.flatnonzero(settled):
        xi,yi=int(x[i]),int(y[i]); r=int(size[i])
        d.rectangle((xi,yi,xi+r,yi+r),fill=color_tuples[i])
    for i in np.flatnonzero(moving):
        xi,yi=int(px[i]),int(py[i]); r=max(1,int(size[i]))
        if not (-10<xi<W+10 and 215<yi<1080): continue
        c=colors[i]
        warm=(np.array([247,200,88])*(1-ease[i])+c*ease[i]).astype(int)
        d.rectangle((xi,yi,xi+r+1,yi+r+1),fill=tuple(warm))
        if i%18==0:
            d.line((xi,yi,xi-int(side[i]*-9),yi+3),fill=(106,111,72),width=1)
    # Glowing decorations bloom after the branches have formed.
    deco=smooth((t-6.7)/2.7)
    if deco>0:
        glow=Image.new('RGB',(W,H)); g=ImageDraw.Draw(glow)
        for j,(lx,ly,ph,cid) in enumerate(lights):
            if j/len(lights)>deco: continue
            c=bulbs[cid]; wave=.62+.38*(.5+.5*math.sin(t*3.4+ph))
            cr=tuple(int(v*wave) for v in c)
            r=4 if j%5==0 else 2
            g.ellipse((lx-8,ly-8,lx+8,ly+8),fill=tuple(int(v*.48) for v in cr))
            d.rectangle((lx-r,ly-r,lx+r,ly+r),fill=cr)
            d.point((round(lx),round(ly)),fill=(255,255,230))
        for j,(ox,oy,rr,c,r,ph) in enumerate(orn):
            if j/len(orn)>deco:continue
            g.ellipse((ox-17,oy-17,ox+17,oy+17),fill=tuple(int(v*.36) for v in c))
            d.ellipse((ox-r,oy-r,ox+r,oy+r),fill=tuple(int(v*.44) for v in c),outline=(114,96,54),width=1)
            d.ellipse((ox-r+1,oy-r,ox+r-2,oy+r-3),fill=c)
            d.ellipse((ox-r*.59,oy-r*.65,ox-r*.07,oy-r*.13),fill=tuple(min(255,int(v*.5+130)) for v in c))
            d.rectangle((ox-2,oy-r-3,ox+2,oy-r),fill=(225,196,116))
        # Pixel-built golden star, assembling outward from its center.
        star=smooth((t-8.0)/1.6)
        if star>0:
            r=47*star; cy=280
            g.ellipse((360-r*1.5,cy-r*1.5,360+r*1.5,cy+r*1.5),fill=(160,104,23))
            d.polygon(star_points(360,cy,r),fill=(225,159,48),outline=(255,235,154))
            for k in range(5):
                angle=-math.pi/2+2*math.pi*k/5
                tip=(360+math.cos(angle)*r,cy+math.sin(angle)*r)
                a1=(360+math.cos(angle-.63)*r*.43,cy+math.sin(angle-.63)*r*.43)
                d.polygon([(360,cy),tip,a1],fill=(255,231,137))
            d.ellipse((356,276,364,284),fill=(255,253,214))
        from PIL import ImageChops
        im=ImageChops.add(im,glow.filter(ImageFilter.GaussianBlur(9)),scale=1.0)
        d=ImageDraw.Draw(im)
    # Snow drifts in the foreground.
    for i in range(len(snow_x)):
        xx=snow_x[i]+12*math.sin(t*.48+i)
        yy=(snow_y[i]+snow_speed[i]*t)%H
        if yy<220 or yy>1100:continue
        rr=snow_r[i]; c=int(92+rr*42)
        d.ellipse((xx-rr,yy-rr,xx+rr,yy+rr),fill=(c,c,min(255,c+14)))
    # Clean, large educational counter, readable on an Instagram phone screen.
    count=int(np.sum(settled)); progress=count/N
    d.rounded_rectangle((44,1127,676,1235),radius=18,fill=(10,24,31),outline=(40,68,68),width=1)
    d.text((65,1146),'PIXELS ASSEMBLED',font=F_SMALL,fill=(148,184,183))
    d.text((655,1142),f'{count:,} / {N:,}',font=F_NUM,fill=(253,222,151),anchor='ra')
    d.rounded_rectangle((65,1198,655,1206),radius=4,fill=(34,55,59))
    if progress>0: d.rounded_rectangle((65,1198,65+590*progress,1206),radius=4,fill=(237,190,93))
    return im

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--still',action='store_true'); args=ap.parse_args()
    if args.still:
        frame(12).save(OUT/'christmas_tree_preview.png'); return
    target=OUT/'christmas_tree_pixels.mp4'
    cmd=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=1080:1920:flags=lanczos','-c:v','libx264','-threads','4','-preset','fast','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart','-an',str(target)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for k in range(FPS*SECONDS):
            proc.stdin.write(frame(k/FPS).tobytes())
            if k%48==0: print(f'{k/FPS:.0f}s / {SECONDS}s',flush=True)
    finally:
        proc.stdin.close()
    if proc.wait()!=0: raise RuntimeError('FFmpeg encoding failed')
    print(target)
if __name__=='__main__': main()
