from source import *
import sys,subprocess,shutil,numpy as np
from mathpages import wt,results
from functools import lru_cache
from collections import defaultdict
folder=Path('edition')
round2=Path('round.tex').read_text()
pre=round2.split('记 $W_{2N}')[0].replace('1300bp','4000bp').replace('10.5}{16.5','10.5}{17.3')
pre+=r"\sloppy\emergencystretch=60pt"
pre+=r'''
\newcommand{\X}{X(e^{j\omega})}
\newcommand{\Hh}{H(e^{j\omega})}
\definecolor{ink}{HTML}{121212}
\definecolor{seagreen}{HTML}{175683}
\newcommand{\st}[1]{\par\smallskip}
\newsavebox{\tempbox}
\newcommand{\eq}[1]{\par\smallskip\begingroup\setbox\tempbox=\hbox{$\displaystyle #1$}\centering
\ifdim\wd\tempbox>488bp\resizebox{488bp}{!}{\usebox{\tempbox}}\else\usebox{\tempbox}\fi\par\endgroup\smallskip}
'''
def tidy(s):
 s=s.replace(r"\textbf{复习}\quad","").replace("从$-3$到$3$依次为",r"从$-3$到$3$依次为\par ")
 return re.sub(r'\\citep\{[^}]*\}',r'\\par ',s).replace('按课件 09 第 35 至 37 页计算。','').replace('按课件从','从').replace('课件第 06 讲第 9 页','课堂例题').replace('课件 09 第 35 至 37 页','窗函数公式').replace('另解','法二')
def paras(s):
 return '\n\\par '.join((r'\eq{'+v[1:]+'}') if v.startswith('@') else v for v in s.split('~') if v)
def prepare():
 start=dict((int(k),paras(s)) for k,s in (l.split('|',1) for l in Path('prelim.txt').read_text().splitlines() if l))
 data={}
 for f in Path('.').glob('duo*.txt'):
  for l in f.read_text().splitlines():
   if not l.strip():continue
   i,w,a,u,b,v=l.split('|');i=int(i)
   data[i]=r'\one '+w+r'\par '+paras(u)+'\n'+r'\two '+paras(v)
 old=Path('review.tex').read_text().split(r'\belowdisplayshortskip=4pt')[1].split(r'\newpage')
 for i,j in [(2,0),(4,1),(13,2),(51,4),(120,12)]:
  tx=old[j] if i!=120 else '\n'.join(old[12:])
  tx=re.sub(r'\\refs\{.*','',tx).replace(r'\sol',r'\one').replace(r'\alt',r'\two').replace(r'\end{document}','')
  data[i]=tx
 second=round2.split('\\definecolor{b}{HTML}{A54118}')[1].split(r'\newpage')
 for j,i in enumerate([14,15,16,17,23,24,25,26,38]):
  data[i]=second[j]+(second[9] if i==38 else '')
 for i,tx in data.items():
  if i in start:
   (folder/f'{i}.tex').write_text(tidy(start[i]+'\n\\par '+tx))
prepare()
def loadmap(k):
 import ast
 return ast.literal_eval(next(s for s in Path('build.py').read_text().splitlines() if s.startswith(k+'=')).split('=',1)[1])
parts=fitz.open('parts.pdf')
noise=loadmap('noise');rate=loadmap('rate')
ref11=fitz.open(source('有限*框图*.pdf'));ref12=fitz.open(source('多*17*.pdf'))
charts={28:(56,176),29:(59,178),30:(62,0),67:(138,82),68:(140,99),90:(188,57),91:(190,110),123:(273,49),125:(278,188),127:(283,249),128:(286,128),133:(300,149),134:(303,48)}
def graph(d,k,r,name,w=435):
 dest=folder/(name+'.png')
 d[k].get_pixmap(matrix=fitz.Matrix(2.7,2.7),clip=r).save(dest)
 return r'\par{\centering\includegraphics[width='+str(w)+r'bp]{'+str(dest)+r'}\par}'+'\n'
def draw(i):
 q=qs[i-1];s=''
 if i in charts:
  k,y=charts[i];s+=graph(parts,k,fitz.Rect(0,y,518,parts[k].rect.height),'plot'+str(i),480)
 if q['c']==11 or i in [119,122,129,130,135]:
  for j,(n,a,b) in enumerate((noise if i<119 else rate).get(q['j'],[])):
   s+=graph(ref11 if i<119 else ref12,n-1,fitz.Rect(42,a,553,b),f'ref{i}-{j}')
 if Path(f'edition/g{i}.tex').exists():s+=Path(f'edition/g{i}.tex').read_text()+'\n'
 if i==131:
  from drawings import iq_spectrum
  d=fitz.open();iq_spectrum(d.new_page(width=500,height=448),4,4,492,440)
  s+=graph(d,0,d[0].rect,'iq131',477)
 return s
@lru_cache(None)
def windows():return results()
def content(i):
 tx=tidy((folder/f'{i}.tex').read_text())
 img=draw(i)
 if img:
  if 106<=i<=118:tx=img+tx
  else:
   m=re.search(r'\\two\b',tx)
   k=m.start() if m else len(tx)
   tx=tx[:k]+'\n'+img+tx[k:]
 if i in [78,79,80,81,99,100,101,102,103,104,135]:
  for r in windows():
   if r[0]==i:
    tx+='\n\\par '+tidy(wt(r))
 return tx
def compile_ch(c,ns):
 key=f'chapter{c:02}'
 src=pre+'\n\\newpage\n'.join('\\begingroup\n'+content(i)+'\n\\par\\endgroup' for i in ns)+'\n\\end{document}'
 Path(key+'.tex').write_text(src)
 z=subprocess.run(['xelatex','-interaction=nonstopmode','-halt-on-error',key+'.tex'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 if z.returncode:print(z.stdout.decode(errors='replace')[-1100:]);raise SystemExit(1)
 doc=fitz.open(key+'.pdf');assert len(doc)==len(ns),(len(doc),ns)
 return doc
def cliprows(p):
 pix=p.get_pixmap(matrix=fitz.Matrix(1.5,1.5),colorspace=fitz.csGRAY)
 a=np.frombuffer(pix.samples,dtype='uint8').reshape(pix.height,-1)
 ys=np.where(a.min(axis=1)<246)[0]
 gaps=np.diff(ys);start=ys[0]/1.5-2;end=ys[-1]/1.5+2
 pts=[(start,0)]+[((ys[i]+ys[i+1])/3,gaps[i]/1.5) for i in np.where(gaps>4)[0]]+[(end,0)]
 for img in p.get_image_info():
  y0,y1=img['bbox'][1::2];pts=[t for t in pts if not y0<t[0]<y1]
 return pts
def make(c,ns):
 doc=compile_ch(c,ns);out=fitz.open();toc=[];rows=[]
 for j,i in enumerate(ns):
  q=qs[i-1];k=q['parts'][0];h=parts[k].rect.height*(493/518)+16
  toc.append([1,q['code']+'　'+q['title'],len(out)+1])
  p=doc[j];pts=cliprows(p)
  @lru_cache(None)
  def solve(a):
   if a==len(pts)-1:return 0,[]
   best=(1e8,[])
   for b in range(a+1,len(pts)):
    l=pts[b][0]-pts[a][0]+(h if a==0 else 0)
    if l>765:break
    score,cuts=solve(b)
    score+=2+(1-l/765)**2+(max(0,9-pts[b][1])*.036 if b<len(pts)-1 else 0)
    if score<best[0]:best=(score,[b]+cuts)
   return best
  cuts=solve(0)[1];assert cuts,(i,pts[:2]);a=0
  for b in cuts:
   page=out.new_page(width=595.28,height=841.89);y=39
   if not a:
    page.show_pdf_page(fitz.Rect(51.14,y,544.14,y+h-16),parts,k);y+=h
   r=fitz.Rect(0,pts[a][0],510,pts[b][0])
   page.show_pdf_page(fitz.Rect(42.64,y,552.64,y+r.height),doc,j,clip=r)
   rows.append((i,round(y+r.height),round(pts[b][1],1)))
   a=b
 out.set_toc(toc);out.set_metadata({'title':str(c)+'　'+NAMES[c-1]})
 name=folder/f'DSP-{c:02}.pdf'
 out.save(name,garbage=4,deflate=True)
 print(c,len(ns),len(out),rows,flush=True)
if __name__=='__main__':
 for c in map(int,sys.argv[1:]):
  ns=[q['no'] for q in qs if q['c']==c and (folder/(str(q['no'])+'.tex')).exists()]
  if ns:make(c,ns)
