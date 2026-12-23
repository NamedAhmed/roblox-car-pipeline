"""python tools/car_dials.py   draws art/dials.png, eight instrument faces in a 4 x 2 grid. A car's settings put them on its dash: speed, revs, fuel, heat, oil, clock, volts, switch panel."""
from PIL import Image,ImageDraw,ImageFont
import math,os
A=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/art/'; Z=4; C=256*Z; im=Image.new('RGB',(C*4,C*2),(9,9,10)); d=ImageDraw.Draw(im)
F=lambda s: ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf',int(s*Z))
def dial(n,marks,small,label,at,red=None,a0=135,a1=405,size=30):
    x,y=(n%4+.5)*C,(n//4+.5)*C; r=C*.485; P=lambda a,q:(x+math.cos(math.radians(a))*r*q,y+math.sin(math.radians(a))*r*q); W=(226,224,214); k=len(marks)-1
    d.ellipse((x-r,y-r,x+r,y+r),fill=(13,13,14)); 
    if red: d.arc((x-r*.93,y-r*.93,x+r*.93,y+r*.93),a0+(a1-a0)*red,a1,fill=(190,34,24),width=int(r*.07))
    for i in range(k*small+1): a=a0+(a1-a0)*i/(k*small); big=i%small==0; d.line((*P(a,.93),*P(a,.76 if big else .85)),fill=W,width=int((3.2 if big else 1.5)*Z))
    for i,m in enumerate(marks): d.text(P(a0+(a1-a0)*i/k,.58),m,font=F(size),fill=W,anchor='mm')
    d.text((x,y+r*(.42 if a1-a0>200 else .34)),label,font=F(17),fill=(170,168,160),anchor='mm')
    a=a0+(a1-a0)*at; d.line((*P(a+180,.16),*P(a,.8)),fill=(222,70,30),width=int(4*Z)); d.ellipse((x-r*.11,y-r*.11,x+r*.11,y+r*.11),fill=(24,24,25))
dial(0,[str(i) for i in range(0,201,20)],4,'km/h',0,size=25); dial(1,[str(i) for i in range(9)],5,'x1000',0,.79)
dial(2,['E','½','F'],4,'FUEL',.7,a0=215,a1=325,size=36); dial(3,['C','','H'],4,'TEMP',.45,.88,a0=215,a1=325,size=36)
dial(4,['0','50','100'],5,'OIL',.55,a0=180,a1=360,size=32); dial(5,['9','12','3','6'],3,'',.4,a0=180,a1=450,size=34); dial(6,['8','12','16'],4,'VOLT',.6,a0=180,a1=360,size=34)
x,y=3*C,C
for i,t in enumerate(('LIGHTS','HEAT','WIPE','FOG')): d.rounded_rectangle((x+C*(.06+.235*i),y+C*.3,x+C*(.24+.235*i),y+C*.62),C*.02,fill=(30,30,31),outline=(70,70,70),width=Z*2); d.text((x+C*(.15+.235*i),y+C*.72),t,font=F(13),fill=(200,198,190),anchor='mm')
im.resize((2048,1024),Image.LANCZOS).save(A+'dials.png')
