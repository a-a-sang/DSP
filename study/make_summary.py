"""Build six facing-reference pages, each containing two named topics."""
from pathlib import Path
import fitz, subprocess, os, re
from folios import number
out=Path('cache/summary').resolve()
out.mkdir(parents=True,exist_ok=True)
os.environ['XDG_CACHE_HOME']=str(out)
pre=Path('study/guide.tex').read_text().split(r'\topic{滑动 DFT')[0]
pre=pre.replace('margin=18mm','left=52.64bp,right=52.64bp,top=39bp,bottom=39bp')
pre=pre.replace('DSP 考前对照与推导','十二专题公式与判据').replace('{15}{21}','{14}{20}')
pre+=r'''\sloppy\fontsize{10.5}{18}\selectfont\setlength{\parskip}{6pt}\abovedisplayskip=4pt\belowdisplayskip=4pt
\renewcommand{\arraystretch}{1.36}'''
(out/'summary.tex').write_text(pre+Path('study/summary.tex').read_text()+r'\end{document}')
for _ in range(2):
    subprocess.run(['xelatex','-no-shell-escape','-halt-on-error','-interaction=nonstopmode','summary.tex'],cwd=out,stdout=subprocess.DEVNULL,check=True)
doc=fitz.open(out/'summary.pdf')
print(len(doc),[n for _,_,n in doc.get_toc()])
print([round(max(b[3] for b in p.get_text('blocks'))) for p in doc])
errors=re.findall(r'(?:Overfull|Missing character).*',(out/'summary.log').read_text())
assert not errors, errors
assert len(doc)==6 and [n for _,_,n in doc.get_toc()]==[i//2+1 for i in range(12)]
number(doc)
doc.save('study/DSP-summary.pdf',garbage=4,deflate=True)
