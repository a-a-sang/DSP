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
from window_details import tx, eq, dec, arg, band, wt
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
