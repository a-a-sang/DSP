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

def build():
    from revised import questions
    original,boxes=questions()
    energy=typeset('energy',Path('energy.tex').read_text().split(r'\newpage'),height=780)
    charts={}
    for f in sorted(Path('.').glob('diagrams*.json')):
        charts.update(json.loads(f.read_text()))
    from layout import render
    body,offsets=render(chapters,tmp,boxes,charts)
    out=fitz.open()
    cover=typeset('cover',[Path('cover.tex').read_text()],W,H)
    out.insert_pdf(cover)
    for _ in range(3):out.new_page(width=W,height=H)
    toc=[[1,'逐题速查',2]]
    opening=fitz.open('study/DSP-transforms.pdf')
    from study.folios import unnumber
    unnumber(opening)
    toc.append([1,'四种变换的性质与典型变换对',5])
    toc.extend([level+1,t,n+4] for level,t,n in opening.get_toc())
    out.insert_pdf(opening)
    entries=[]
    for c,d in enumerate(chapters,1):
        first=len(out)
        nearby = {}
        for _,title,n in review.get_toc():
            if c == 4 and 7 <= n <= 15:
                # Group illustrations with the questions they explain.
                target = '4-12' if n<=12 else '4-19'
                nearby.setdefault(target,[]).append((title,n))
                continue
            if int(title[:2])!=c: continue
            toc.append([1 if len(out)==first else 2,title,len(out)+1])
            out.insert_pdf(review,from_page=n-1,to_page=n-1,final=int(n==len(review)))
        if c==11:
            for i,heading in enumerate(['一阶与二阶能量','三阶能量']):
                toc.append([2,heading,len(out)+1])
                out.new_page(width=W,height=H).show_pdf_page(fitz.Rect(42.64,31,552.64,811),energy,i)
        for _,title,_ in d.get_toc():
            code=title.split()[0]
            for heading,n in nearby.get(code,[]):
                toc.append([2,heading,len(out)+1])
                out.insert_pdf(review,from_page=n-1,to_page=n-1)
            if code=='7-4':
                title='7-4　反对称 FIR 的零点与纯延迟'
            idx=len(entries)
            entries.append((title,len(out)+1))
            toc.append([2,title,len(out)+1])
            k,box=boxes[code]
            out.insert_pdf(body,from_page=offsets[idx],to_page=offsets[idx+1]-1,final=int(idx==134))
            page=out[entries[-1][1]-1]
            page.show_pdf_page(fitz.Rect(51.14,39,544.14,39+493*box.height/box.width),original,k,clip=box,overlay=False)

    outline_index(out,entries)
    for i in range(1,4):
        page=out[i]
        page.insert_text((243,39),'四种变换  5',fontname='china-s',fontsize=10,color=(.02,.38,.36))
        page.insert_link(dict(kind=fitz.LINK_GOTO,page=4,**{'from':fitz.Rect(240,24,312,44)}))
    out.set_toc(toc,collapse=1)
    out.set_metadata({'title':'数字信号处理 · 开卷速查与逐题详解'})
    from study.folios import number
    import zipfile
    boundaries=[n-1 for level,title,n in toc if level==1 and title[:2].isdigit()]+[len(out)]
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
    build()
