from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math
W,H=1500,500
img=Image.new("RGB",(W,H))
px=img.load()
c1=(10,18,38); c2=(8,60,82)
for x in range(W):
    t=x/W
    col=tuple(int(c1[i]*(1-t)+c2[i]*t) for i in range(3))
    for y in range(H): px[x,y]=col
d=ImageDraw.Draw(img,"RGBA")
# dot grid on right
for gx in range(900,W,28):
    for gy in range(30,H,28):
        a=int(40+60*((gx-900)/600))
        d.ellipse([gx-2,gy-2,gx+2,gy+2],fill=(120,220,230,a))
# wave lines (Gold Coast surf nod)
for k in range(5):
    pts=[(x, 400+k*18+14*math.sin(x/90+k)) for x in range(820,W+10,6)]
    d.line(pts,fill=(80,200,220,70-k*10),width=3)
glow=Image.new("RGBA",(W,H),(0,0,0,0)); gd=ImageDraw.Draw(glow)
gd.ellipse([1050,60,1400,410],fill=(40,200,220,60)); glow=glow.filter(ImageFilter.GaussianBlur(80))
img.paste(glow,(0,0),glow); d=ImageDraw.Draw(img,"RGBA")
big=ImageFont.truetype("/usr/share/fonts/truetype/sand-box/google/Poppins/Poppins-Bold.ttf",64)
sub=ImageFont.truetype("/usr/share/fonts/truetype/sand-box/google/Poppins/Poppins-SemiBold.ttf",34)
tag=ImageFont.truetype("/usr/share/fonts/truetype/sand-box/google/Poppins/Poppins-SemiBold.ttf",24)
x0=90
d.text((x0,50),"THAT AI BLOKE",font=tag,fill=(110,225,235))
d.text((x0,84),"I test the AI tools",font=big,fill=(255,255,255))
d.text((x0,160),"so you don't have to.",font=big,fill=(255,255,255))
d.rectangle([x0,252,x0+70,257],fill=(255,190,60))
d.text((x0,268),"New honest verdict every week.",font=sub,fill=(215,230,240))
img.save("thataibloke-banner-1500x500.png")
