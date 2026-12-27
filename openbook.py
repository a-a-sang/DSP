"""Build from the tracked vector editions without the original desktop attachments."""
from pathlib import Path
import json, os, re, subprocess
import fitz

tmp = Path('cache/openbook').resolve()
tmp.mkdir(exist_ok=True, parents=True)
os.environ['XDG_CACHE_HOME'] = str(tmp)
chapters = [fitz.open(f'edition/DSP-{i:02}.pdf') for i in range(1,13)]
review = fitz.open('DSP-review.pdf')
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
        page=out[i]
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
        if key=="4-5": data[str(idx)]=""  # The expanded pairing derivation covers the short recap.
        data[str(idx)]+=r'\par '+detail
    fast={}
    for line in Path('shortcuts.txt').read_text().splitlines():
        key,method,tip=line.split('|',2)
        assert key not in fast
        fast[key]=(method,tip)
    assert fast.keys() == {t.split()[0] for t in titles}
    knowledge=[]
    for i,t in enumerate(titles,1):
        key=t.split()[0]
        if key=='7-4':
            data[str(i)]+=r'以下八根解沿用支撑为 $0$ 至 $8$ 且首尾非零的约定。若允许前面存在纯延迟，还应考虑七阶反对称核再延迟一拍，见题后变式。'
        label=r'{\color{a}\textbf{知识总结　'+key+r'}}\quad '
        if key in fast:
            method,tip=fast[key]
            label+=r'{\color{b}\textbf{快解·'+method+r'}}\quad '+tip+r'\par '
        knowledge.append(label+data[str(i)])
    snippets=typeset('knowledge',knowledge)
    from revised import questions
    original,boxes=questions()
    correction=typeset('answer53',[Path('edition/53.tex').read_text()],height=1050)
    extra={}
    for name in ('angles3','angles4','focus','patterns','shortblocks','tails','energy','views'):
        pages=Path(name+'.tex').read_text().split(r'\newpage')
        pdf=typeset(name,pages,height=780)
        for i,src in enumerate(pages):
            if name=='patterns': key,title='4','分块卷积与运算量'
            elif name=='shortblocks':key,title='4',['重叠相加逐点计算','重叠保留逐点计算'][i]
            elif name=='tails':key,title='4','4-13 与 4-17 的末块对照'
            elif name=='views':key,title='3','DFT 多视角解题 '+str(i+1)
            elif name=='energy': key,title='11',['一阶与二阶能量','三阶能量'][i]
            else:
                title=re.search(r'textbf\{([^}]+)',src)[1]
                key=title.split()[0]
            extra.setdefault(key,[]).append((pdf,i,title))
    deep={k:v for f in Path('.').glob('deep*.json') for k,v in json.loads(f.read_text()).items()}
    for part in re.split(r'\n(?=\d+-\d+\|)',Path('depth.txt').read_text()):
        key,v=part.split('|',1)
        deep[key]=v
    assert set(deep)=={t.split()[0] for t in titles}
    variants=dict(row.split('|',1) for row in Path('variants.txt').read_text().splitlines() if row)
    assert set(variants)==set(deep)
    for k in deep:
        deep[k]+=r'\par\smallskip{\color{a}\textbf{变式　'+k+r'}}\quad '+variants[k]
    discussions=typeset('discussions',[r'{\color{b}\textbf{进一步讨论　'+key+r'}}\quad '+v for key,v in deep.items()],height=700)
    def add(key,level):
        if key in deep:
            i=list(deep).index(key)
            page=out[-1]
            pix=page.get_pixmap(colorspace=fitz.csGRAY)
            end=np.where(np.frombuffer(pix.samples,np.uint8).reshape(pix.height,-1).min(axis=1)<245)[0][-1]+12
            bottom=max(b[3] for b in discussions[i].get_text('blocks'))+6
            if end+bottom>812:
                page=out.new_page(width=W,height=H)
                end=36
            page.show_pdf_page(fitz.Rect(42.64,end,552.64,end+bottom),discussions,i,clip=fitz.Rect(0,0,510,bottom))

        for pdf,i,title in extra.get(key,[]):
            toc.append([level,title,len(out)+1])
            page=out.new_page(width=W,height=H)
            page.show_pdf_page(fitz.Rect(42.64,31,552.64,811),pdf,i)
    import numpy as np
    charts={}
    for f in sorted(Path('.').glob('diagrams*.json')):
        charts.update(json.loads(f.read_text()))
    if charts:
        images=typeset('charts',list(charts.values()),height=390)
        for i,key in enumerate(charts):
            pix=images[i].get_pixmap(colorspace=fitz.csGRAY)
            ys=np.where(np.frombuffer(pix.samples,np.uint8).reshape(pix.height,-1).min(axis=1)<250)[0]
            charts[key]=(images,i,fitz.Rect(0,max(0,ys[0]-4),510,ys[-1]+5))
    out=fitz.open()
    for _ in range(3):out.new_page(width=W,height=H)
    toc=[[1,'逐题速查',1]]
    entries=[]
    for c,d in enumerate(chapters,1):
        first=len(out)
        for _,title,n in review.get_toc():
            if int(title[:2])!=c: continue
            toc.append([1 if len(out)==first else 2,title,len(out)+1])
            out.insert_pdf(review,from_page=n-1,to_page=n-1,final=int(n==len(review)))
        add(str(c),2)
        starts={n-1:title for _,title,n in d.get_toc()}
        for j,p in enumerate(d):
            if j in starts and j>0:add(code,3)
            if j not in starts:
                out.insert_pdf(d,from_page=j,to_page=j,final=0)
                continue
            code=starts[j].split()[0]
            idx=len(entries)
            entries.append((starts[j],len(out)+1))
            toc.append([2,*entries[-1]])
            q,a=[fitz.Rect(x[3])*p.transformation_matrix for x in p.get_xobjects() if not x[2]]
            s=snippets[idx]
            clip=fitz.Rect(0,4,510,max(r[3] for r in s.get_text('blocks'))+3)
            k,box=boxes[starts[j].split()[0]]
            last=(d,j,a)
            if idx==52:
                last=(correction,0,fitz.Rect(0,4,510,max(b[3] for b in correction[0].get_text('blocks'))+3))
            parts=[(original,k,box),(snippets,idx,clip),last]
            def factor(doc):
                return 493/box.width if doc is original else 1
            height=sum(r.height*factor(doc) for doc,_,r in parts)+18
            if code in charts:
                chart=charts[code]
                if height+chart[2].height+9<859:
                    parts.insert(2,chart)
                    height+=chart[2].height+9
                else:
                    parts=[*parts[:2],chart]
                    height=height-last[2].height+chart[2].height
            if height>855 and parts[-1] is last:
                parts.pop()
                height-=last[2].height+9
            scale=min(1,795/height)
            assert scale>.91,(idx,scale)
            page=out.new_page(width=W,height=H)
            y=min(39,(H-height*scale)/2)
            for doc,k,r in parts:
                z=scale*factor(doc)
                x=(W-r.width*z)/2
                page.show_pdf_page(fitz.Rect(x,y,W-x,y+r.height*z),doc,k,clip=r)
                y+=r.height*z+9*scale
            if parts[-1] is not last:
                doc,k,r=last
                page=out.new_page(width=W,height=H)
                page.show_pdf_page(fitz.Rect(42.64,39,552.64,39+r.height),doc,k,clip=r)
        add(code,3)
    outline_index(out,entries)
    out.set_toc(toc,collapse=1)
    out.set_metadata({'title':'数字信号处理 · 开卷速查与逐题详解'})
    out.save('DSP-openbook.pdf',garbage=4,deflate=True)
    import zipfile
    boundaries=[n-1 for level,title,n in toc if level==1][1:]+[len(out)]
    with zipfile.ZipFile('DSP-chapters.zip','w') as archive:
        for c,(a,b) in enumerate(zip(boundaries,boundaries[1:]),1):
            part=fitz.open()
            part.insert_pdf(out,from_page=a,to_page=b-1)
            part.set_toc([[level,title,n-a] for level,title,n in toc if a<n<=b])
            archive.writestr(f'DSP-{c:02}.pdf',part.tobytes(garbage=4,deflate=True))
    print(len(out),len(entries))

if __name__=='__main__':
    build({k:v for i in range(1,4) for k,v in json.loads(Path(f'recap{i}.json').read_text()).items()})
