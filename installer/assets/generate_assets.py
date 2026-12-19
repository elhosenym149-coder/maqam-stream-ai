from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import math
ROOT = Path(__file__).resolve().parent
ROOT.mkdir(parents=True, exist_ok=True)
W,H=164,314
im=Image.new("RGB",(W,H)); px=im.load()
for y in range(H):
    for x in range(W):
        g=max(0,1-math.sqrt(((x-120)/130)**2+((y-95)/170)**2))
        px[x,y]=(int(13+18*g),int(16+13*g),int(27+32*g))
d=ImageDraw.Draw(im,"RGBA")
for r,a in [(105,20),(82,28),(60,36)]:
    d.ellipse((82-r,80-r,82+r,80+r),outline=(190,157,255,a),width=1)
pts=[]
for x in range(8,157):
    amp=11+16*math.sin(x/23)**2
    pts.append((x,174+math.sin(x*.19)*amp*math.sin(x/164*math.pi)))
d.line(pts,fill=(194,164,255,210),width=2)
for x,y in pts[::9]: d.ellipse((x-2,y-2,x+2,y+2),fill=(222,205,255,230))
d.rounded_rectangle((54,34,110,90),radius=17,fill=(194,164,255,255))
try:
    fb=ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf",38)
    fm=ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf",15)
    fs=ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf",8)
except OSError:
    fb=fm=fs=ImageFont.load_default()
d.text((82,60),"M",font=fb,fill=(25,18,38,255),anchor="mm")
d.text((82,218),"MAQAM",font=fm,fill=(245,241,255,255),anchor="mm")
d.text((82,239),"STREAM",font=fm,fill=(194,164,255,255),anchor="mm")
d.text((82,266),"SOUND LAB  ·  AI",font=fs,fill=(159,166,190,255),anchor="mm")
d.rounded_rectangle((42,288,122,290),radius=1,fill=(194,164,255,170))
im.save(ROOT/"wizard.bmp")
small=Image.new("RGB",(55,55),(22,20,34)); d=ImageDraw.Draw(small)
d.rounded_rectangle((3,3,52,52),radius=14,fill=(194,164,255))
try: f=ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf",35)
except OSError: f=ImageFont.load_default()
d.text((27,28),"M",font=f,fill=(25,18,38),anchor="mm")
small.save(ROOT/"wizard-small.bmp")
icon=Image.new("RGBA",(256,256),(0,0,0,0)); d=ImageDraw.Draw(icon)
d.rounded_rectangle((8,8,248,248),radius=58,fill=(25,22,39,255),outline=(194,164,255,255),width=7)
d.rounded_rectangle((52,48,204,200),radius=42,fill=(194,164,255,255))
try: f=ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf",116)
except OSError: f=ImageFont.load_default()
d.text((128,124),"M",font=f,fill=(25,18,38,255),anchor="mm")
icon.save(ROOT/"maqam.ico",sizes=[(16,16),(24,24),(32,32),(48,48),(64,64),(128,128),(256,256)])
