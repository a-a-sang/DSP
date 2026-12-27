"""Build from the tracked vector editions without the original desktop attachments."""
from pathlib import Path
import json, os, re, subprocess
import fitz

tmp = Path('cache/openbook').resolve()
tmp.mkdir(exist_ok=True, parents=True)
os.environ['XDG_CACHE_HOME'] = str(tmp)
chapters = [fitz.open(f'edition/DSP-{i:02}.pdf') for i in range(1,13)]
review = fitz.open('DSP-review.pdf')
from study.folios import unnumber
unnumber(review)
titles = [t for d in chapters for _,t,_ in d.get_toc()]
W,H = 595.28,841.89

def typeset(name, pages, width=510, height=260):
    pre = Path('round.tex').read_text().split('记 $W_{2N}')[0]
    pre = pre.replace('510bp',f'{width}bp').replace('1300bp',f'{height}bp')
    src = pre + r'\sloppy\emergencystretch=55pt ' + '\n\\newpage\n'.join(pages) + r'\end{document}'
    (tmp/f'{name}.tex').write_text(src)
    subprocess.run(['xelatex','-no-shell-escape','-halt-on-error','-interaction=nonstopmode',name+'.tex'],
                   cwd=tmp, stdout=subprocess.DEVNULL, check=True)
    log = (tmp/f'{name}.log').read_text(errors='replace')
    errors = re.findall(r'(?:Missing character|Overfull).*',log)
    assert not errors, errors[:10]
    pdf = fitz.open(tmp/f'{name}.pdf')
    assert len(pdf)==len(pages)
    return pdf

def outline_index(out, entries):
    pages=[]
    for start in range(0,135,45):
        rows=[r'{\color{a}\fontsize{16}{22}\selectfont 数字信号处理　开卷速查}\hfill 题号　／　题名　／　页码\par\vspace{9bp}']
        for title,num in entries[start:start+45]:
            code,label=title.split('　',1)
            rows.append(r'\noindent\makebox[43bp][l]{\color{a}'+code+r'}'+label+r'\hfill '+str(num)+r'\par')
        pages.append(r'\setlength\parskip{0pt}'+'\n'.join(rows))
    pdf=typeset('directory',pages,510,810)
    for i,p in enumerate(pdf):
        page=out[i+1]
        page.show_pdf_page(fitz.Rect(42.64,16,552.64,826),pdf,i)
        lines=[b for b in p.get_text('words') if b[0]<15 and re.fullmatch(r'\d+-\d+',b[4].replace('‑','-'))]
        assert len(lines)==45,len(lines)
        for b,(title,n) in zip(lines,entries[45*i:]):
            assert title.startswith(b[4].replace('‑','-')+'　')
            page.insert_link(dict(kind=fitz.LINK_GOTO,**{'from':fitz.Rect(48,b[1]+16,548,b[3]+16)},page=n-1))

def build(data):
    assert set(data)==set(map(str,range(1,136)))
    for part in re.split(r'\n(?=\d+-\d+\|)',Path('derivations.tex').read_text()):
        key,detail=part.strip().split('|',1)
        idx=next(i for i,t in enumerate(titles,1) if t.split()[0]==key)
        if key in {'3-1','3-9','4-2','4-5'}: data[str(idx)]=''
        data[str(idx)]+=r'\par '+detail
    knowledge=[]
    for i,t in enumerate(titles,1):
        key=t.split()[0]
        if key=='7-4':
            data[str(i)]+=r'以下八根解沿用支撑为 $0$ 至 $8$ 且首尾非零的约定。若允许前面存在纯延迟，还应考虑七阶反对称核再延迟一个采样周期，见题后变式。'
        label=r'{\color{extra}\textbf{知识总结　'+key+r'}}\quad '
        knowledge.append(label+data[str(i)])
    from revised import questions
    original,boxes=questions()
    extra={}
    for name in ('patterns','shortblocks','tails','energy'):
        pages=Path(name+'.tex').read_text().split(r'\newpage')
        pdf=typeset(name,[r'\definecolor{extra}{HTML}{409BCB}\color{extra}'+s for s in pages],height=780)
        for i,src in enumerate(pages):
            if name=='patterns': key,title='4','分块卷积与运算量'
            elif name=='shortblocks':key,title='4',['重叠相加逐点计算','重叠保留逐点计算'][i]
            elif name=='tails':key,title='4','4-13 与 4-17 的末块对照'
            elif name=='energy': key,title='11',['一阶与二阶能量','三阶能量'][i]
            extra.setdefault(key,[]).append((pdf,i,title))
    deep={k:v for f in Path('.').glob('deep*.json') for k,v in json.loads(f.read_text()).items()}
    for part in re.split(r'\n(?=\d+-\d+\|)',Path('depth.txt').read_text()):
        key,v=part.split('|',1)
        deep[key]=v
    assert set(deep)=={t.split()[0] for t in titles}
    variants=dict(row.split('|',1) for row in Path('variants.txt').read_text().splitlines() if row)
    assert set(variants)==set(deep)
    for file in sorted(Path("exam").glob("*.json")):
        for k,detail in json.loads(file.read_text()).items():
            deep[k]+=r'\par '+detail
    for part in re.split(r'\n(?=\d+-\d+\|)',Path('variant_steps.tex').read_text().strip()):
        key,v=part.split('|',1)
        variants[key]+=r'\par '+v
    from worked import load
    _,worked=load()
    assert worked.keys()==deep.keys()
    # These cases expand the same change already present in the short note.
    expanded=set('2-6 3-7 4-17 4-19 4-25 5-1 7-10 7-14 11-1 11-2 11-11 11-12 11-13 12-16'.split())
    for k in deep:
        if k not in expanded:
            deep[k]+=r'\par\Needspace{62bp}{\color{variant}\textbf{条件对照}}\quad '+variants[k]
        deep[k]+=r'\par\Needspace{100bp}{\color{variant}\textbf{变式　'+k+r'}\par}\nobreak '+worked[k]
    def add(key,level):
        for pdf,i,title in extra.get(key,[]):
            toc.append([level,title,len(out)+1])
            page=out.new_page(width=W,height=H)
            page.show_pdf_page(fitz.Rect(42.64,31,552.64,811),pdf,i)
    import numpy as np
    charts={}
    for f in sorted(Path('.').glob('diagrams*.json')):
        charts.update(json.loads(f.read_text()))
    from layout import render
    body,offsets=render(chapters,tmp,boxes,knowledge,charts,deep)
    out=fitz.open()
    cover=typeset('cover',[Path('cover.tex').read_text()],W,H)
    out.insert_pdf(cover)
    for _ in range(3):out.new_page(width=W,height=H)
    toc=[[1,'逐题速查',2]]
    entries=[]
    for c,d in enumerate(chapters,1):
        first=len(out)
        for _,title,n in review.get_toc():
            if int(title[:2])!=c: continue
            toc.append([1 if len(out)==first else 2,title,len(out)+1])
            out.insert_pdf(review,from_page=n-1,to_page=n-1,final=int(n==len(review)))
        add(str(c),2)
        for _,title,_ in d.get_toc():
            code=title.split()[0]
            idx=len(entries)
            entries.append((title,len(out)+1))
            toc.append([2,title,len(out)+1])
            k,box=boxes[code]
            out.insert_pdf(body,from_page=offsets[idx],to_page=offsets[idx+1]-1,final=int(idx==134))
            page=out[entries[-1][1]-1]
            page.show_pdf_page(fitz.Rect(51.14,39,544.14,39+493*box.height/box.width),original,k,clip=box,overlay=False)
            add(code,3)
    outline_index(out,entries)
    out.set_toc(toc,collapse=1)
    out.set_metadata({'title':'数字信号处理 · 开卷速查与逐题详解'})
    from study.folios import number
    import zipfile
    boundaries=[n-1 for level,title,n in toc if level==1][1:]+[len(out)]
    with zipfile.ZipFile('DSP-chapters.zip','w') as archive:
        for c,(a,b) in enumerate(zip(boundaries,boundaries[1:]),1):
            part=fitz.open()
            part.insert_pdf(out,from_page=a,to_page=b-1)
            part.set_toc([[level,title,n-a] for level,title,n in toc if a<n<=b])
            number(part)
            archive.writestr(f'DSP-{c:02}.pdf',part.tobytes(garbage=4,deflate=True))
    number(out,1)
    out.save('DSP-openbook.pdf',garbage=4,deflate=True)
    print(len(out),len(entries))

if __name__=='__main__':
    build({k:v for i in range(1,4) for k,v in json.loads(Path(f'recap{i}.json').read_text()).items()})
