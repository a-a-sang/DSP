from source import *
from fontTools import subset
from fontTools.ttLib import TTFont
import math, shutil,sys
from functools import lru_cache
from itertools import groupby
from collections import defaultdict
from math import sin,pi
deck=fitz.open('parts.pdf')
mp=fitz.open('math.pdf')
mm=json.loads(Path('math.json').read_text())
ns=fitz.open(source('有限*框图*.pdf'))
mr=fitz.open(source('多*17*.pdf'))
ppt={p.stem[:2]:fitz.open(p) for p in ATT.rglob('??-*）*.pdf')}
noise={1:[(1,170,340)],2:[(1,371,525)],3:[(1,558,757)],4:[(2,48,215)],5:[(2,251,351)],6:[(2,384,484)],7:[(2,518,678),(3,48,269)],8:[(3,301,485)],9:[(3,521,693)],10:[(4,48,214)],11:[(4,244,481)],12:[(4,513,674),(5,46,253)],13:[(5,286,446),(5,464,668)]}
rate={1:[(1,471,620)],2:[(2,388,609),(3,125,371)],4:[(5,405,580)],6:[(7,349,525)],9:[(10,415,702)],10:[(11,384,652)],11:[(12,341,636)],12:[(13,481,788)],15:[(18,439,529)],16:[(19,440,603)],17:[(21,65,454)]}
window={78:'LP',79:'LP',80:'LP',81:'LP',99:'HT',100:'HT',101:'REV',102:'HT',103:'HT',104:'BP',135:'LP'}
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
 return w
def link(p,xy,dest):links.append((p.number,rect(xy),dest))
def foot(p,slug):
 rule(p,795)
 text(p,L,815,'数字信号处理   /   135 题逐题详解',9,dim)
 text(p,W/2,815,'目录     /     题号索引',9,teal,True,'center')
 link(p,(240,800,292,825),'toc');link(p,(294,800,366,825),slug)
 text(p,R,816,f'{p.number+1:03}',11,ink,True,'right')
def title(p,q,pt,more):
 i=q['no'];t=q['typ'];code=q['code'];cc=cmap[t];c=q['c']
 text(p,L,36,f'DSP    /    {c:02}     {NAMES[c-1]}',10,dim,True)
 text(p,R,36,slide_text(q['slide'])+'    /    合订本第 '+str(q['src'])+' 页',9,dim,False,'right')
 rule(p,47)
 tx=code+'    '+q['title']
 text(p,L,77,tx,18,ink,True,width=414)
 box(p,R-82,57,82,27,cc)
 text(p,R-41,75,t+'   '+KINDS[t],10,white,True,'center')
 text(p,L,98,'全册 '+f'{i:03}'+('    /    题目与思路' if pt==1 and more else '    /    题目与解答' if pt==1 else '    /    计算与核对' if pt==2 else '    /    推导续页 '+str(pt-1)),9,dim)
 if q['refs']:
  x=R
  for code2 in q['refs'][::-1]:
   length=text(p,x,98,code2,9.6,teal,True,'right')
   link(p,(x-length-3,85,x+3,104),code2)
   x-=length+15
  text(p,x+2,98,'关联题',9,dim,False,'right')
 elif pt>1:
  text(p,R,98,'返回本题题面',9,teal,True,'right')
  link(p,(469,85,R,105),code)
 foot(p,'idx'+str((i-1)//23))
def subtitle(p,y,name):
 box(p,L,y+2,3,12,teal)
 text(p,L+10,y+12.2,name,10.4,teal,True,width=BW-14)
def comp(key,doc,num,r,lab='',scale=1,style=''):
 r=rect(r)
 return dict(id=key,doc=doc,num=num,r=r,lab=lab,style=style,h=r.height*BW/r.width*scale)
def mat(key,lab='',style=''):
 n,a,b=mm[key]
 return comp(key,mp,n,[0,a,518,b],lab,1,style)
def tile(k,lab='',ans=False):
 r=deck[k].rect
 return comp('p'+str(k),deck,k,r,lab,1.03 if ans else 1,'native' if ans else 'question')
def portion(k,a=0,b=None,lab=''):
 r=deck[k].rect
 return comp(f'p{k}/{a}',deck,k,(0,a,r.width,b or r.height),lab,1,'native')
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
def ref(q,sc=1):
 a,b=q['slide'].split('.');doc=ppt[a]
 return comp('slide'+q['slide'],doc,int(b)-1,doc[int(b)-1].rect,slide_name(q['slide'])+'    /    '+slide_text(q['slide']),sc,'slide')
def figs(q):
 c=q['c'];j=q['j'];A=[]
 if c==11:dd=ns; source= noise.get(j,[]);label='框图与噪声注入点'
 elif c==12:dd=mr;source=rate.get(j,[]);label='逐步图'
 else:return []
 for t,(n,a,b) in enumerate(source):
  label2={120:['余弦输入','三角谱输入'],112:['缩放前','输入端一次性缩放'],117:['缩放前','输入端一次性缩放'],118:['缩放前','逐节点缩放后']}.get(q['no'],[''])[t]
  A.append(comp(f'fig{c}.{j}.{t}',dd,n-1,(42,a,553,b),label+('   /   '+label2 if label2 else '')+f'      补充资料第 {n} 页',1,'fig'))
 if q['no']==120:
  A[0]['style']='lines';A[0]['lab']='余弦输入   /   三个阶段的冲激位置与权重'
 return A
def total(A):return sum(b['h']+(22 if b['lab'] else 0)+(12 if b['style']=='key' else 0) for b in A)+max(0,len(A)-1)*12
def groups(A):
 if total(A)<=713:return [A]
 # Keep all grouped, reducing only if each section stays legible.
 best=[float('inf'),None]
 def go(parts,rest):
  if not rest:
   k=sum(600+((total(g)-555)/43)**2+(max(0,total(g)-675)/6)**2+ (140 if g[0]['style']=='key' and len(g)==1 else 0) for g in parts)
   if k<best[0]:best[:]=[k,parts]
   return
  for l in range(1,len(rest)+1):
   if total(rest[:l])>770 and l>1:break
   go(parts+[rest[:l]],rest[l:])
 go([],A)
 return best[1]
def arrange(q):
 i=q['no'];s=str(i);j=q['j'];c=q['c'];ty=q['typ']
 head=[tile(q['parts'][0]),mat('r'+s,{'A':'解题入口','B':'本题要重算什么','C':'改动位置','D':'作答要点'}[ty])]
 key=mat('e'+s,'关键等式','key')
 last=mat('c'+s, '代入与检查' if ty!='C' else '变式结论')
 native=[tile(k,'',True) for k in q['parts'][1:]]
 if i in window or i in [3,14,20,22,31,32,33,35,36,37,63,87,88,96,132]:native=[]
 if i in [120,130]:native=native[:1]
 ex=[mat('x'+s,'分步推导' if not native else '再算一步')] if 'x'+s in mm else []
 if i!=108 and 'x'+s+'b' in mm:ex.insert(0,mat('x'+s+'b','按课件计算' if i!=132 else '按课件证明'))
 ff=figs(q)
 if i==106:native=[portion(223),portion(224,0,80),*ex,portion(224,268)];ex=[]
 if i==107:native=[portion(226,0,249),*ex,portion(227,82)];ex=[]
 if i==108:return [head+ff,[portion(229),*ex],[key,mat('x108b','三个位置的信噪比'),last]]
 if i==109:native=[portion(232,0,176),*ex,portion(232,283),portion(233)];ex=[]
 if i==112:native=[portion(239,0,233),*ex,portion(240)];ex=[]
 if i in [113,115]:
  t=242 if i==113 else 249
  return [head+ff,[portion(t),portion(t+1,0,197),*ex],[key,portion(t+1,448),portion(t+2),last]]
 if i==114:native=[portion(246,0,46),*ex,portion(247,152)];ex=[]
 if i==116:native=[portion(253,0,257),portion(254,260)];ex=[]
 if i==117:native=[portion(256,0,60),*ex,portion(256,355),portion(257)];ex=[]
 if i==118:native=[portion(259,0,328),*ex,portion(260,117,293),portion(260,322)];ex=[]
 if i==132:return [head+[ref(q,.86)],[ex[0],key,ex[1],last]]
 if i==129:return [head+[key,last],[*native,*ff]]
 if i==131:
  g=comp('iq',None,0,(0,0,BW,515),'模块 2 到 6    /    保留题图的三角轮廓',1,'iq')
  return [head+[key],[g,last]]
 if i in window:
  head+=[key,last]
  if i==135:
   head=head[:-1]
   return [head,[mat('w135LP','实际插值滤波器')],ex+ff+[last]]
  right=[mat('w'+s+window[i],'Kaiser 窗设计'+('   /   实带通' if i==104 else ''))]
  if total(head)<476:
   b=ref(q);b['h']=min(b['h'],637-total(head));head.append(b)
  tail=[[mat('w104IQ','Kaiser 窗设计   /   复系数解析带通')]] if i==104 else []
  return [head,right]+tail
 if ty=='A' or (ff and total(head+[key,last]+native+ff)>705):
  other=[]
  if ff:
   if total(head+ff)<718:head+=ff
   elif total(head+ff[:1])<720:head+=ff[:1];other=ff[1:]
   else:other=ff
  if not ff:
   space=628-total(head)
   if space>=190:
    ob=ref(q);ob['h']=min(space,ob['h']);head.append(ob)
   elif total(head+[key])<695:head.append(key);key=None
  body=([key] if key is not None else [])+native+ex+other+[last]
  if c==11 and total(body)>706 and total(head+[key])<705 and key:
   head.append(body.pop(0))
  if i in [106,107,108,109,112,113,114,115,116,117,118] and total(body)>850:
   for x in body:
    if x['style']=='native':x['h']/=1.03
  return [head]+groups(body)
 body=head+[key]+native+ex+ff+[last]
 if total(body)<394 and i!=96:
  ob=ref(q);ob['h']=min(ob['h'],622-total(body))
  body+=[ob]
 return groups(body)
def place(p,A,q):
 avail=667
 space=total(A)
 k=min(1,(avail-22*sum(bool(b['lab']) for b in A)-(len(A)-1)*12-12*sum(b['style']=='key' for b in A))/sum(b['h'] for b in A))
 gap=min(24,12+max(0,avail-space)/max(len(A),1))
 y=116
 for ob in A:
  if ob['lab']:subtitle(p,y,ob['lab']);y+=22
  hh=ob['h']*k
  if ob['style']=='key':
   box(p,L,y,BW,hh+12,ice);y+=6
  rr=ob['r']
  ww=min(BW,hh*rr.width/rr.height)
  x=(W-ww)/2
  dest=rect(x,y,x+ww,y+hh)
  if ob['style']=='lines':
   stepspectrum(p,x,y,ww,hh)
  elif ob['style']=='iq':
   iq_spectrum(p,x,y,ww,hh)
  elif ob['style'] in ('slide','fig'):
   key=ob['id']
   if key in pics:p.insert_image(dest,xref=pics[key])
   else:
    pix=ob['doc'][ob['num']].get_pixmap(matrix=fitz.Matrix(2.2,2.2) if ob['style']=='slide' else fitz.Matrix(2.7,2.7),clip=rr,alpha=False)
    pics[key]=p.insert_image(dest,stream=pix.tobytes('png'))
   if ob['style']=='slide':p.draw_rect(dest,color=thin,width=.6)
  else:p.show_pdf_page(dest,ob['doc'],ob['num'],clip=rr)
  if ob['style']=='key':y+=6
  y+=hh+gap
 y-=gap
 assert y<785,(q['code'],y)
 return y
pics={}
def related(p,q,y):
 # Direct links into variants, with each specific change of approach.
 other=list(dict.fromkeys(q['next']+q['refs']))
 if not other or y>681:return
 y+=26
 subtitle(p,y,'关联练习    /    点击题号跳转')
 y+=28
 for code in other[:3]:
  if y>747:break
  t=idx[code]
  text(p,L,y+9,code,10,teal,True)
  text(p,L+48,y+9,t['title'],10.3,ink,True,width=400)
  text(p,R,y+9,KINDS[t['typ']],9,cmap[t['typ']],False,'right')
  st=t['why'].split('。')[0]+'。'
  text(p,L+48,y+26,st,9.3,dim,width=BW-50)
  link(p,(L,y-5,R,y+30),code);y+=43
def cover(p):
 box(p,0,0,W,H,ink)
 box(p,40,49,41,4,gold)
 text(p,L,84,'DSP     /     数字信号处理',14,white,True)
 text(p,L,177,'135 题',55,white,True)
 text(p,L,242,'逐题讨论与详解',38,white,True)
 text(p,L,292,'沿合订本原序编排     ·     课件定位     ·     母题与变式互查',13,rgb('CADBE7'))
 for j in range(17):
  y=482+6*j
  pts=[P(u,y+50*sin((u-42)/51+j*.145)*sin((u-42)/162)+11*sin((u-42)/23+j*.115)) for u in range(42,555,2)]
  p.draw_polyline(pts,color=tuple(x+(z-x)*j/16 for x,z in zip(rgb('147779'),rgb('87ECE3'))),width=1)
 for i in range(25):
  x=42+i*21;y=462+50*sin((x-42)/51)*sin((x-42)/162)+11*sin((x-42)/23)
  p.draw_line(P(x,394),P(x,y),color=rgb('49657A'),width=.55)
  p.draw_circle(P(x,y),2.4,color=gold,fill=gold)
 rule(p,662,cl=rgb('476077'))
 for j,(ch,name) in enumerate(KINDS.items()):
  x=L+131*j
  text(p,x,702,ch+'    '+name,11,white,True)
  text(p,x,741,str(sum(q['typ']==ch for q in qs))+' 题',18,gold,True)
 text(p,L,805,'12 部分     /     '+str(len(D))+' 页',10,white)
 text(p,R,805,'进入目录    →',11,gold,True,'right')
 link(p,(0,0,W,H),'toc')
def toc(p):
 text(p,L,50,'DSP    /    135',11,teal,True)
 text(p,L,96,'全册目录',27,ink,True)
 text(p,R,94,'点击篇目直达首题      /      逐题索引从第 3 页开始',10,dim,False,'right')
 rule(p,116)
 for n,s in enumerate(NAMES,1):
  a=[q for q in qs if q['c']==n]
  y=147+34*(n-1)
  text(p,L+2,y,f'{n:02}',11,teal,True)
  text(p,L+43,y,s,12,ink,True)
  text(p,420,y,str(len(a))+' 题',10,dim,False,'right')
  text(p,R-4,y,str(a[0]['pg'])+' – '+str(a[-1]['to']),10,ink,True,'right')
  rule(p,y+11)
  link(p,(L,y-18,R,y+11),a[0]['code'])
 for y,t,rows in [
 (573,'怎样用这本答案',['A 题先看题面和解题入口，再翻页看推导。B 题只展开变化的步骤，C 题直接替换条件。','D 题可独立作答。题头的关联题、页脚的目录和题号索引均可点击，书签按部分和题目展开。']),
 (661,'资料与计算约定',['题面、部分演算和图形取自《DSP 135 题逐题复习与详解》。补充图取自有限字长和多采样率资料。','课件编号对应文件名前两位，页码从 PDF 首页起算。页首列主要依据，额外推导和验算随题给出。','窗函数设计按课件 09 第 35 至 37 页。经验阶数与数值验算分列，给出的可行长度不保证全局最短。','第 8 部分第 6 题另说明原型前提。第 7 题的稳定性按题设重新推导。'])]:
  subtitle(p,y,t)
  for j,r in enumerate(rows):text(p,L,y+37+j*19,r,10.2,ink,width=BW)
 foot(p,'idx0')
def index(p,k):
 text(p,L,43,'DSP   /   题号索引',11,teal,True)
 text(p,R,43,f'{k+1:02}    /    06',10,dim,False,'right')
 text(p,L,86,'逐题索引',23,ink,True)
 text(p,R,83,'题号按“部分–题序”标记，点击任意一行阅读',10,dim,False,'right')
 box(p,L,108,BW,25,ink)
 for x,t in [(48,'题号'),(105,'题目'),(366,'类型'),(410,'关联题'),(518,'页')]:text(p,x,125,t,9,white,True)
 for j,q in enumerate(qs[23*k:23*k+23]):
  y=152+j*27.5
  if j%2==0:box(p,L,y-16,BW,26,bg)
  text(p,48,y,q['code'],10,ink,True)
  text(p,105,y,q['title'],10,ink,width=246)
  text(p,373,y,q['typ'],10,cmap[q['typ']],True)
  text(p,410,y,'  '.join(q['refs']) or '—',9,dim,width=89)
  text(p,535,y,q['pg'],9.6,ink,True,'right')
  link(p,(L,y-16,R,y+10),q['code'])
 foot(p,'idx'+str((k+1)%6))
for k in ['cover','toc']+['idx'+str(j) for j in range(6)]:lookup[k]=page().number
plan=[]
for q in qs:
 gn=arrange(q)
 lookup[q['code']]=len(D)
 q['pg']=len(D)+1
 for j,blocks in enumerate(gn):
  p=page()
  title(p,q,j+1,len(gn)>1)
  area=place(p,blocks,q)
  if j+1==len(gn):related(p,q,area)
  plan.append((p.number+1,q['code'],round(area),[x['id'] for x in blocks]))
 q['to']=len(D)
Path('plan.json').write_text(json.dumps(plan))
cover(D[0]);toc(D[1])
for i in range(6):index(D[i+2],i)
for n,r,k in links:
 D[n].insert_link(dict(kind=fitz.LINK_GOTO,from_=r,page=lookup[k],to=P(0,0)) | {'from':r})
titles=[[1,'数字信号处理 · 135 题逐题讨论与详解',1],[1,'全册目录',2],[1,'逐题索引',3]]
for q in qs:
 if q['j']==1:titles.append([1,f"{q['c']:02}  "+NAMES[q['c']-1],q['pg']])
 titles.append([2,q['code']+'   '+q['title']+'   /   '+q['typ'],q['pg']])
D.set_toc(titles)
D.set_metadata({'title':'数字信号处理 · 135 题逐题讨论与详解','author':'DSP 复习笔记','subject':'母题推导、变式对照与课件页码'})
D.save('DSP-135.pdf',garbage=4,deflate=True,deflate_fonts=True)
shutil.copy2('DSP-135.pdf',OUT/'DSP-135.pdf')
Path('book.json').write_text(json.dumps(qs,ensure_ascii=False,indent=1))
print('pages',len(D),'links',len(links),'bytes',Path('DSP-135.pdf').stat().st_size,flush=True)
