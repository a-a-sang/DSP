from nav import dest,goto
"""Run after building the main volume from the repository root."""
import fitz, re
from pathlib import Path
from collections import Counter
d=fitz.open('DSP-openbook.pdf')
tips={k:('提示',s) for path in Path('worked').glob('core*.tex')
      for k,s,_ in (row.split('|',2) for row in path.read_text().splitlines())}
rows=['# 135 题检索','','[开篇四种变换](DSP-transforms.pdf)　合订本第 5–9 页 DTFT，第 10–14 页 DFT，第 15–19 页 Z 变换，第 20–24 页 Hilbert 变换。','', '页码为当前合订本的 PDF 页码。提示栏列出各题的主要条件或计算方法，仅适用于所列条件。点击合订本中的提示即可跳到相应专题。','']
entries=[]
for level,t,n in d.get_toc():
    if level==1 and t[:2].isdigit():
        rows+=['','## '+t,'','题号 | 页 | 专题页 | 题目 | 提示','---|---:|---:|---|---']
    if level!=2 or not re.match(r'^\d+-\d+　',t):continue
    k,title=t.split('　',1)
    entries.append((k,n))
    v='—'
    if k in tips:
        method,tip=tips[k]
        assert '提示' in d[n-1].get_text(),k
        v=tip.replace('|',r'\|')
    rows.append(f'{k} | {n} | {len(d)+dest(k)} | {title} | {v}')
assert len(entries)==135 and set(tips)<=dict(entries).keys()
for j,(key,start) in enumerate(entries):
    stop=entries[j+1][1] if j+1<len(entries) else len(d)+1
    body=''.join(d[n-1].get_text() for n in range(start,stop)).split('变式')[0]
    single = r'\two' not in Path(f'edition/{j+1}.tex').read_text()
    assert body.count('法一：快解')==int(not single) and '快解·' not in body,key
    if not single:assert body.index('法二')>body.index('法一：快解'),key
print(len(d),len(entries),Counter(m for m,s in tips.values()))
Path('study/INDEX.md').write_text('\n'.join(rows)+'\n')

# Keep the printed answer page numbers unchanged by appending the guide.
guide=fitz.open('study/methods.pdf')
from folios import unnumber
unnumber(guide)
assert len(guide)==len(guide.get_toc())==39
base=len(d)
toc=d.get_toc()
d.insert_pdf(guide)
toc.append([1,'按题型查解法',base+1])
toc.extend([2,t,base+n] for _,t,n in guide.get_toc())
summary=fitz.open('study/DSP-summary.pdf')
assert len(summary)==6 and len(summary.get_toc())==12
unnumber(summary)
summary_start=len(d)
d.insert_pdf(summary)
toc.append([1,'十二专题公式与判据',summary_start+1])
toc.extend([2,t,summary_start+n] for _,t,n in summary.get_toc())
exam=fitz.open('study/DSP-exam.pdf')
unnumber(exam)
exam_start=len(d)
d.insert_pdf(exam)
toc.append([1,'从题干反查原题与推导',exam_start+1])
toc.extend([2,t,exam_start+n] for _,t,n in exam.get_toc())
d.set_toc(toc,collapse=1)
# A distinct navigation strip on each directory page. The first three exam pages
# each cover a different section of the reverse index.
for page in range(1,4):
    p=d[page]
    r=p.search_for('开卷速查')[0]
    goto(p,r,exam_start+page)
    region=fitz.Rect(315,17,546,44)
    p.insert_text((322,39),'从题干找方法',fontname='china-s',fontsize=10,color=(.02,.38,.36))
    p.insert_text((387,39),str(exam_start+page),fontsize=10,color=(.02,.38,.36))
    goto(p,fitz.Rect(320,25,407,44),exam_start+page)
assert len(d[base].get_links())==19
for k,n in entries:
    p=d[n-1]
    goto(p,p.search_for('提示')[0],base+dest(k))
positions=dict(entries)
for i in range(base+1,len(d)):
    p=d[i]
    for block in p.get_text('rawdict',flags=0)['blocks']:
        for line in block['lines']:
            chars=[c for span in line['spans'] for c in span['chars']]
            raw=''.join(c['c'] for c in chars)
            for match in re.finditer(r'(?<!\d)\d{1,2}[‑-]\d{1,2}(?!\d)',raw):
                k=match[0].replace('‑','-')
                if k in positions:
                    goto(p,fitz.Rect(chars[match.start()]['bbox'])|fitz.Rect(chars[match.end()-1]['bbox']),positions[k])
from folios import number
number(d,base)
d.save('study/DSP-print.pdf',garbage=3,deflate=True)
final=fitz.open('study/DSP-print.pdf')
assert len(final)==base+len(guide)+len(summary)+len(exam)
assert len({link['page'] for p in range(1,4) for link in final[p].get_links() if 4<link["page"]<base})==135

assert all(any(l.get("page")==base+dest(k)-1 for l in final[n-1].get_links()) for k,n in entries)
for j in range(3):
    assert any(l['page']==exam_start+j for l in final[j+1].get_links())
    assert len(final[exam_start+j].get_links())>=17
print(len(final),sum(len(final[i].get_links()) for i in range(base+1,len(final))))

assert sum(len(final[i].get_links()) for i in range(base+1,len(final)))>80
assert {n-1 for k,n in entries} == {l['page'] for i in range(base+1,len(final)) for l in final[i].get_links()}

# Topic booklets use the same original questions and their own physical folios.
import zipfile
def booklet(chapter,name,sections):
    with zipfile.ZipFile('DSP-chapters.zip') as z:
        book=fitz.open(stream=z.read(f'DSP-{chapter}.pdf'),filetype='pdf')
    original=len(book)
    bookmarks=book.get_toc()
    for src,a,b in sections:
        offset=len(book)+1-a
        book.insert_pdf(src,from_page=a-1,to_page=b-1)
        bookmarks.extend([2,t,n+offset] for _,t,n in src.get_toc() if a<=n<=b)
    number(book,original)
    book.set_toc(bookmarks)
    book.save(f'study/DSP-{name}.pdf',garbage=4,deflate=True)
    print(name,len(book))
assert len(exam)==34
booklet(11,'fixed',[(guide,20,23),(guide,31,33),(summary,6,6),(exam,27,30)])
booklet(12,'rates',[(guide,24,27),(guide,37,37),(summary,6,6),(exam,31,34)])
