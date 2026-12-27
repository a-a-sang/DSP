"""Build the reverse index from the actual answer page numbers."""
import fitz, os, re, subprocess
from pathlib import Path
from folios import number
root=Path('exam')
tmp=Path('cache/exam').resolve()
tmp.mkdir(parents=True,exist_ok=True)
os.environ['XDG_CACHE_HOME']=str(tmp)
base=fitz.open('DSP-openbook.pdf')
positions={t.split()[0]:n for l,t,n in base.get_toc() if l==2 and re.match(r'\d+-\d+　',t)}
assert len(positions)==135
pre=Path('study/guide.tex').read_text().split(r'\topic{滑动 DFT')[0].replace('margin=18mm','left=52.64bp,right=52.64bp,top=39bp,bottom=39bp').replace('DSP 考前对照与推导','考题分类整理　从题干找方法').replace('{15}{21}','{16}{22}').replace('{10.5}{16}','{10.5}{16.5}').replace('parskip}{5pt','parskip}{3pt')+r'''
\abovedisplayskip=5pt \belowdisplayskip=5pt \sloppy\emergencystretch=30pt
\definecolor{teal}{HTML}{006A62}
\newcommand{\look}[3]{\par\noindent\begin{minipage}[t]{111bp}{\bfseries\color{a}#1}\end{minipage}\hfill\begin{minipage}[t]{253bp}#2\end{minipage}\hfill\begin{minipage}[t]{110bp}\raggedleft\color{teal}#3\end{minipage}\par}
'''
pages=[]
for line in (root/'find.txt').read_text().splitlines():
    if '|' not in line:
        pages.append(r'\topic{从题干找方法　'+line+r'''}
看到题干中的条件，先按中列写第一步。右列的括号是完整打印本页码，点击题号可在合订本内直接翻到原题。
\par\medskip\look{题干条件}{第一步与适用范围}{题号（页）}\smallskip\hrule\medskip''')
    else:
        label,hint,codes=line.split('|')
        refs=[r'\mbox{'+k+'（'+str(positions[k])+'）}' for k in codes.split()]
        pages[-1]+=r'\look{'+label+'}{'+hint+'}{'+r'\allowbreak '.join(refs)+r'}\vspace{5bp}'+'\n'
mapping={}
for name in ['compare','reverse','other','dft','spectrum','sliding','filters','fixed','rates']:
    p=root/(name+'.tex')
    if p.exists():
        blocks=p.read_text().strip().split(r'\newpage')
        mapping[name]=(len(pages)+1,len(pages)+len(blocks))
        pages.extend(blocks)
body='\n\\newpage\n'.join(pages)
(tmp/'exam.tex').write_text(pre+body+r'\end{document}')
for _ in range(2):
    subprocess.run(['xelatex','-no-shell-escape','-halt-on-error','-interaction=nonstopmode','exam.tex'],cwd=tmp,stdout=subprocess.DEVNULL,check=True)
log=(tmp/'exam.log').read_text()
d=fitz.open(tmp/'exam.pdf')
print(mapping,len(pages),len(d))
for n,p in enumerate(d):
    print(n+1,p.get_text().splitlines()[0][:22],round(max(b[3] for b in p.get_text('blocks'))))
errors=re.findall(r'(?:Overfull|Missing character).*',log)
assert not errors,errors[:14]
assert len(d)==len(d.get_toc())==len(pages)
number(d)
d.save('study/DSP-exam.pdf',deflate=True,garbage=4)
