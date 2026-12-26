from source import *
from windows import results
from math import pi
import subprocess
import numpy as np
from fractions import Fraction
preamble=r"""
\documentclass[12pt]{article}
\usepackage[paperwidth=518bp,paperheight=900bp,left=7bp,right=7bp,top=7bp,bottom=6bp]{geometry}
\usepackage{fontspec,amsmath,amssymb,xcolor,graphicx}
\setmainfont{Noto Serif CJK SC}
\setsansfont{Noto Sans CJK SC}
\XeTeXlinebreaklocale "zh"
\XeTeXlinebreakskip=0pt plus 2pt
\emergencystretch=45pt
\pagestyle{empty}
\setlength{\parindent}{0pt}
\linespread{1.42}
\definecolor{ink}{HTML}{132C45}
\definecolor{seagreen}{HTML}{00776F}
\newcommand{\st}[1]{\par\medskip{\sffamily\bfseries\color{seagreen}#1}\par\smallskip}
\newsavebox{\tempbox}
\newcommand{\eq}[1]{\par\smallskip\begingroup\setbox\tempbox=\hbox{\large$\displaystyle #1$}\centering
\ifdim\wd\tempbox>497bp\resizebox{497bp}{!}{\usebox{\tempbox}}\else\usebox{\tempbox}\fi\par\endgroup\smallskip}
\begin{document}\color{ink}
"""
def tx(s):
 dic={'π':r'\pi','ω':r'\omega','β':r'\beta','±':r'\pm','−':'-','ₚ':'{}_p','₂':'{}_2','₀':'{}_0','²':'{}^2','³':'{}^3','₈':'{}_8'}
 return ''.join('$'+dic[c]+'$' if c in dic else '\\'+c if c in '%&#_$' else c for c in s)
def eq(s):
 return '\\eq{'+s+'}\n'
def dec(x):
 if abs(x-round(x,4))<1e-8:return f'{x:g}'
 q=Fraction(float(x)).limit_denominator(240)
 return f'{q.numerator}/{q.denominator}'
def arg(x):
 if x==1:return r'\pi t'
 if abs(x-round(x,4))<1e-8:return f'{x:g}'+r'\pi t'
 q=Fraction(float(x)).limit_denominator(240)
 return (str(q.numerator) if q.numerator>1 else '')+r'\pi t/'+str(q.denominator)
def band(x):return (dec(x) if x!=1 else '')+r'\pi'
def wt(r):
 i,t,a,b,A,d,beta,m,u,v,k,p,s=r
 tex=r'\st{一　从带边求窗参数}\noindent '
 typ={'LP':'I 型' if k%2==0 else 'II 型','BP':'I 型','IQ':'复系数解析带通','REV':'III 型','HT':'III 型' if k%2==0 else 'IV 型'}[t]
 bound=10**(-A/20)
 wo='，以通带增益 '+('3' if i==135 else '2')+' 归一化' if i==135 or t=='IQ' else ''
 tex+=tx(f'选用{typ}{wo}。按课件 09 第 35 至 37 页计算。以 π 为单位，验算的正频通带为 [{dec(a+d/2 if a else 0)}, {dec(b-d/2 if b<1 else 1)}]，'+('负频全阻。' if t=='IQ' else '负频对称。'))
 tex+=eq(r'\alpha_2='+str(A)+r'\ \mathrm{dB},\quad\delta=10^{-'+str(A)+r'/20}\simeq '+f'{bound:.8f}'+r',\quad\Delta\omega='+f'{d:g}'+r'\pi')
 tex+=eq(r'\beta='+('0.1102('+str(A)+'-8.7)' if A>50 else r'0.5842('+str(A)+r'-21)^{0.4}+0.07886('+str(A)+'-21)')+r'\simeq '+f'{beta:.6f}')
 tex+=eq(r'M\simeq{'+str(A)+r'-8\over2.285\times '+str(d)+r'\pi}='+f'{(A-8)/(2.285*d*pi):.3f}'+r'\quad\Longrightarrow\quad M_{\rm initial}='+str(m))
 tex+=r'\st{二　取整后代回频率响应}'
 tex+=tx('先向上取整，并满足所选类型的奇偶性。用 262144 个等间距频点和准确带边计算频响。两列分别列通带幅度相对 1 的最大偏差及阻带幅度峰值。')
 tex+=r'\par\medskip{\centering\renewcommand{\arraystretch}{1.15}\begin{tabular*}{0.93\linewidth}{@{\extracolsep{\fill}}cccc}\hline 阶数 & 长度 & 通带误差 & 阻带误差 \\\hline '
 for M,P,S in [(m,u,v)]+([(k,p,s)] if k!=m else []):
  tex+=str(M)+' & '+str(M+1)+' & '+f'{P:.8f} & {S:.8f}'+r'\\'
 tex+=r'\hline\end{tabular*}\par}\medskip '
 why={80:'146 阶的通带误差超过千分之一。每次增两阶，分别查两边，到 168 阶两边均合格。',81:'只要求 61 dB 的阻带衰减，74 阶的阻带峰值已经低于上限，故直接采用。',99:'题目限制阻带误差，45 阶时阻带峰值小于 0.01，已满足要求。',100:'52 阶的阻带峰值超限。依次查 54、56、58、60 阶，最后取 60 阶。',103:'45 阶的阻带峰值低于 0.01。题目未另给通带误差上限，故保留此阶数。',104:'两种实现均按各自通带增益计算相对阻带衰减。共用 46 阶的窗，同延迟 23 拍。'}
 tex+=tx(why.get(i,'按题目给定的阻带限制，初估设计通过验算。' if i in (79,101,102) else '初估设计已通过数值验算。')+' 这里给出一组可行解，未要求证明全局最短。')
 tex+=r'\st{三　平移理想响应并加窗}'
 tex+=eq(r'M='+str(k)+r',\quad N='+str(k+1)+r',\quad t=n-'+f'{k/2:g}'+r',\quad w[n]=\frac{I_0\!\left(\beta\sqrt{1-(t/'+f'{k/2:g}'+r')^2}\right)}{I_0(\beta)}')
 A0=arg(a);B0=arg(b)
 num={'LP':('3' if i==135 else '')+r'\sin('+B0+')','BP':r'\sin('+B0+r')-\sin('+A0+')','HT':r'\cos('+A0+r')-\cos('+B0+')','REV':r'\cos('+B0+r')-\cos('+A0+')','IQ':'e^{j'+B0+'}-e^{j'+A0+'}'}[t]
 tex+=eq(r'h[n]=w[n]\,{'+num+r'\over '+('j' if t=='IQ' else '')+r'\pi t},\quad 0\le n\le '+str(k)+r',\quad t\ne0')
 tex+=tx('其余区间取零。'+('延迟为半整数，不会取到零分母。' if k%2 else '在中心处用极限补上 '))+('' if k%2 else '$h['+str(k//2)+']='+dec(0 if t in ['HT','REV'] else (b-a)*(3 if i==135 else 1))+'$。')
 return tex
def render():
 pages=[]
 def add(key,tex):
  pages.append((str(key),tex))
 for q in qs:
  i=q['no']
  add(f'r{i}',tx(q['why']))
  add(f'e{i}',eq(q['eq']))
  add(f'c{i}',tx(q['end']))
 for row in results():add('w'+str(row[0])+row[1],wt(row))
 extra=Path('extra.txt')
 if extra.exists():
  for l in extra.read_text().splitlines():
   if l.strip():
    n,t=l.split(' ',1)
    add('x'+n,''.join(eq(s[1:]) if s.startswith('@') else tx(s)+r'\par ' for s in t.split('~')))
 src=preamble+'\n\\newpage\n'.join(t for n,t in pages)+'\n\\end{document}\n'
 Path('math.tex').write_text(src)
 r=subprocess.run(['xelatex','-interaction=nonstopmode','-halt-on-error','math.tex'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 if r.returncode:print(r.stdout.decode(errors='replace')[-1500:]);raise SystemExit(1)
 doc=fitz.open('math.pdf')
 print(len(doc),len(pages))
 assert len(doc)==len(pages)
 data={}
 for a,(key,tex) in zip(doc,pages):
  boxes=a.get_text('blocks')
  y0=min(b[1] for b in boxes);y1=max(b[3] for b in boxes)
  data[key]=(a.number,max(y0-4,0),y1+5)
 Path('math.json').write_text(json.dumps(data))
if __name__=='__main__':render()
