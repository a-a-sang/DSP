from source import *
from fontTools import subset
from fontTools.ttLib import TTFont
import math, shutil,sys
from functools import lru_cache
from itertools import groupby
from collections import defaultdict
from math import sin,pi
deck=fitz.open('parts.pdf')
ns=fitz.open(source('有限*框图*.pdf'))
mr=fitz.open(source('多*17*.pdf'))
ppt={p.stem[:2]:fitz.open(p) for p in ATT.rglob('??-*）*.pdf')}
noise={1:[(1,170,340)],2:[(1,371,525)],3:[(1,558,757)],4:[(2,48,215)],5:[(2,251,351)],6:[(2,384,484)],7:[(2,518,678),(3,48,269)],8:[(3,301,485)],9:[(3,521,693)],10:[(4,48,214)],11:[(4,244,481)],12:[(4,513,674),(5,46,253)],13:[(5,286,446),(5,464,668)]}
rate={1:[(1,471,620)],2:[(2,388,609),(3,125,371)],4:[(5,405,580)],6:[(7,349,525)],9:[(10,415,702)],10:[(11,384,652)],11:[(12,341,636)],12:[(13,481,788)],15:[(18,439,529)],16:[(19,440,603)],17:[(21,65,454)]}
W,H=595.28,841.89
L,R=41,554.28
BW=R-L
D=fitz.open()
white=(1,1,1)
def rgb(s):return tuple(int(s[k:k+2],16)/255 for k in (0,2,4))
ink,dim,teal,thin,ice,orange,gold,bg=[rgb(s) for s in ['142D46','4E647A','007B71','CEE0E3','ECF7F5','B04D26','F9CD73','F4F7FA']]
cmap=dict(A=teal,B=rgb('265F9C'),C=orange,D=rgb('735C92'))
chars=Path(__file__).read_text()+str(qs)+str(NAMES)+str(KINDS)+''.join(p.stem for p in ATT.rglob('*.pdf'))+' 0123456789·–—→πβΔ⁻²−+'
fonts={}
for n,style in [('N','Regular'),('B','Bold')]:
 fn='font'+n+'.otf'
 f=TTFont('/usr/share/fonts/opentype/noto/NotoSansCJK-'+style+'.ttc',fontNumber=2)
 opt=subset.Options();opt.layout_features=[];opt.hinting=False;opt.retain_gids=True
 su=subset.Subsetter(options=opt)
 su.populate(text=chars)
 su.subset(f);f.save(fn)
 fonts[n]=fitz.Font(fontfile=fn)
print('fonts ready',flush=True)
P=fitz.Point
rect=fitz.Rect
links=[]
titles=[]
lookup={}
def page():return D.new_page(width=W,height=H)
def box(p,x,y,w,h,c,stroke=None):
 p.draw_rect(rect(x,y,x+w,y+h),color=stroke,fill=c,width=.65)
def rule(p,y,x=L,x2=R,cl=thin):p.draw_line(P(x,y),P(x2,y),color=cl,width=.7)
def text(p,x,y,s,z=10,c=ink,b=False,align='left',width=None):
 s=str(s)
 key='B' if b else 'N'
 font=fonts[key]
 w=font.text_length(s,fontsize=z)
 if width and w>width:z*=width/w;w=width
 if align=='right':x-=w
 if align=='center':x-=w/2
 p.insert_font(fontname='Tag'+key,fontfile='font'+key+'.otf')
 p.insert_text((x,y),s,fontsize=z,fontname='Tag'+key,color=c)
def stepspectrum(p,x,y,ww,hh):
 for j,(freq,label,cap) in enumerate([([-.25,.25],'π','输入   x[n]'),([-.75,.75],'π','抽取   x[3n]'),([-11/12,-5/12,-.25,.25,5/12,11/12],'π/3','再插零   y[n]')]):
  v=y+hh*(j+.7)/3
  mid=x+.56*ww
  half=ww*.37
  top=v-hh*.15
  text(p,x+2,v-12,cap,9,ink,True)
  text(p,x+2,v+2,'权重 '+label,8.6,dim)
  p.draw_line((mid-half-6,v),(mid+half+6,v),color=dim,width=.7)
  p.draw_line((mid,v+2),(mid,top-4),color=thin,width=.8)
  for pos,st in [(-1,'−π'),(1,'π'),(0,'0')]:
   text(p,mid+pos*half,v+12,st,8,dim,False,'center')
  for f in freq:
   u=mid+f*half
   p.draw_line((u,v),(u,top),color=teal,width=1.25)
   p.draw_polyline([(u-3,top+6),(u,top),(u+3,top+6)],closePath=True,color=teal,fill=teal,width=.4)
   s=('−' if f<0 else '')+{.25:'π/4',.75:'3π/4',5/12:'5π/12',11/12:'11π/12'}[abs(f)]
   text(p,u,top-4,s,8,teal,True,'center')
def iq_spectrum(p,x,y,ww,hh):
 text(p,x,y+11,'横轴分别为 F/β 与 ω/π，纵轴在采样后除以采样率。虚线标记频带中心。',10,dim,False,width=ww)
 rows=[
  ('模块 2    模拟带通','F/β','0.5',[(-.625,.5,-1),(.625,.5,1)],1.25,[(-1.125,'−9/8'),(-.625,'−5/8'),(-.125,'−1/8'),(.125,'1/8'),(.625,'5/8'),(1.125,'9/8')]),
  ('模块 3    采样','ω/π','0.5',[(-.5,.4,-1),(.5,.4,1)],1,[(-.9,'−0.9'),(-.5,'−0.5'),(-.1,'−0.1'),(.1,'0.1'),(.5,'0.5'),(.9,'0.9')]),
  ('模块 4    右移 π/2','ω/π','0.5',[(-1,.4,1),(0,.4,-1),(1,.4,1)],1,[(-1,'−1'),(-.6,'−0.6'),(-.4,'−0.4'),(0,'0'),(.4,'0.4'),(.6,'0.6'),(1,'1')]),
  ('模块 5    低通','ω/π','0.5',[(0,.4,-1)],1,[(-1,'−1'),(-.4,'−0.4'),(0,'0'),(.4,'0.4'),(1,'1')]),
  ('模块 6    抽二','ω/π','0.25',[(0,.8,-1)],1,[(-1,'−1'),(-.8,'−0.8'),(0,'0'),(.8,'0.8'),(1,'1')])]
 dy=(hh-50)/5
 for j,(label,xname,peak,bands,lim,ticks) in enumerate(rows):
  v=y+25+dy*(j+.76)
  h=dy*.51*(.5 if j==4 else 1)
  mid=x+ww*.565
  def coord(u):return mid+ww*.381*u/lim
  text(p,x,v-19,label,9,ink,True)
  text(p,x,v-3,'峰值  '+peak,9,dim)
  text(p,x+ww,v+3,xname,9,dim,False,'right')
  p.draw_line((coord(-lim)-4,v),(coord(lim)+4,v),color=dim,width=.8)
  p.draw_line((mid,v),(mid,v-h-4),color=thin,width=.9)
  for t,tx in ticks:
   p.draw_line((coord(t),v),(coord(t),v+3),color=dim,width=.6)
   text(p,coord(t),v+14,tx,9,ink,False,'center')
  for center,bw,side in bands:
   u=center+.12*bw*side
   p.draw_line((coord(center),v),(coord(center),v-h-3),color=dim,dashes='[2 2] 0',width=.6)
   for a,b,ya,yb in [(center-bw,u,0,h),(u,center+bw,h,0)]:
    l,r=max(-lim,a),min(lim,b)
    if r<=l:continue
    def fy(t):return v-ya-(yb-ya)*(t-a)/(b-a)
    p.draw_line((coord(l),fy(l)),(coord(r),fy(r)),color=teal if side<0 else orange,width=1.6)
 text(p,x,y+hh-6,'青色为原负带，橙色为原正带。图中峰尖偏移仅示意，题目未指定其精确坐标。',9.4,dim,False,width=ww)
