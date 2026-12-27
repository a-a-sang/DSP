from pathlib import Path
import os,subprocess,fitz,re
out=Path('cache/handbook').resolve()
out.mkdir(parents=True,exist_ok=True)
os.environ['XDG_CACHE_HOME']=str(out)
pre,old=Path('study/guide.tex').read_text().split(r'\topic{滑动 DFT')
pre=pre.replace('margin=18mm','left=52.64bp,right=52.64bp,top=39bp,bottom=39bp').replace('155877','175683').replace('A04416','A54118').replace('{15}{21}','{10.5}{16.5}').replace('{10.5}{16}','{10.5}{16.5}').replace('parskip}{5pt','parskip}{3pt')+r'\abovedisplayskip=5pt \belowdisplayskip=5pt \abovedisplayshortskip=4pt \belowdisplayshortskip=4pt\sloppy'
old=(r'\topic{滑动 DFT'+old).split(r'\end{document}')[0]
parts=[Path(f'study/{f}.tex').read_text().strip() for f in 'topics spectra transform systems kaiser hilbert noise rates bridges fixed_examples'.split()]+[old]
body='\n\\newpage\n'.join(parts).replace('：','　').replace('；','，')
(out/'methods.tex').write_text(pre.replace('DSP 考前对照与推导','DSP 题型与变式速查')+body+r'\end{document}')
for _ in range(2):
    subprocess.run(['xelatex','-no-shell-escape','-halt-on-error','-interaction=nonstopmode','methods.tex'],cwd=out,stdout=subprocess.DEVNULL,check=True)
log=(out/'methods.log').read_text()
print(re.findall(r'(?:Overfull|Missing character).*',log)[:12])
d=fitz.open(out/'methods.pdf')
print(len(d),len(d.get_toc()))
for i,p in enumerate(d):
    print(i+1,p.get_text().splitlines()[0][:17])
assert len(d)==len(d.get_toc())==body.count(r'\topic{')
assert not re.search(r'Missing character|Overfull',log)
from nav import groups,goto
p=d[0]
ys=[]
for a,b,num in groups:
    r=next(r for r in p.search_for(f'{a}‑{b}') if r.x0<165 and (not ys or r.y0>ys[-1]+14))
    ys.append(r.y0)
    goto(p,fitz.Rect(52,r.y0-4,543,r.y1+4),num)
short=fitz.open()
short.insert_pdf(d,from_page=len(d)-6)
short.set_toc([[1,t,n-len(d)+6] for _,t,n in d.get_toc()[-6:]])
from folios import number
number(d)
number(short)
d.save('study/methods.pdf',garbage=3,deflate=True)
short.save('study/guide.pdf',garbage=3,deflate=True)
