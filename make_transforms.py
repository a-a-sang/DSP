"""Compile the opening reference and its independently numbered print edition."""
from pathlib import Path
import re, subprocess, fitz
from study.folios import number

def build():
    root=Path('transforms')
    tmp=Path('cache/transforms').resolve()
    tmp.mkdir(exist_ok=True, parents=True)
    tex=(root/'base.tex').read_text()
    toc=[]
    start=1
    for name,label in [('dtft','DTFT'),('dft','DFT'),('z','Z 变换'),('hilbert','Hilbert 变换')]:
        part=(root/(name+'.tex')).read_text()
        titles=re.findall(r'^\\sheet\{([^{}]+)\}',part,re.M)
        assert len(titles)==5,(name,titles)
        toc.append([1,label,start])
        for i,t in enumerate(titles):
            toc.append([2,t,start+i])
        start+=len(titles)
        tex+='\n'+part+'\n'
    (tmp/'opening.tex').write_text(tex+r'\end{document}')
    subprocess.run(['xelatex','-no-shell-escape','-interaction=nonstopmode','-halt-on-error','opening.tex'],cwd=tmp,stdout=subprocess.DEVNULL,check=True)
    log=(tmp/'opening.log').read_text()
    errors=re.findall(r'(?:Missing character|Overfull).*',log)
    assert not errors,errors[:10]
    doc=fitz.open(tmp/'opening.pdf')
    assert len(doc)==20,len(doc)
    for p,(_,title,n) in zip(doc,[row for row in toc if row[0]==2]):
        assert p.number==n-1 and ''.join(title.split()) in ''.join(p.get_text().split()),title
        print(n,title,round(max(b[3] for b in p.get_text('blocks'))))
    for p in doc:
        for j,label in enumerate(('DTFT','DFT','Z','Hilbert')):
            x=336+j*53
            p.insert_text((x,25),label,fontname='hebo',fontsize=9,
                          color=(0,.4,.36) if p.number//5==j else (.24,.32,.38))
            p.insert_link(dict(kind=fitz.LINK_GOTO,page=j*5,**{'from':fitz.Rect(x-3,13,x+41,32)}))
    doc.set_toc(toc,collapse=1)
    doc.set_metadata({'title':'数字信号处理 · 四种变换的性质与典型变换对'})
    number(doc)
    doc.save('study/DSP-transforms.pdf',garbage=4,deflate=True)

if __name__=='__main__':
    build()
