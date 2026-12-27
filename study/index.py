from nav import dest,goto
"""Run after building the main volume from the repository root."""
import fitz, re
from pathlib import Path
from collections import Counter
d=fitz.open('DSP-openbook.pdf')
tips={k:(method,s) for k,method,s in (row.split('|',2) for row in Path('shortcuts.txt').read_text().splitlines())}
rows=['# 135 题检索','', '页码为当前合订本的 PDF 页码。快解栏说明优先看的方法或补充提示，仅适用于所列条件。点击合订本中的知识总结即可跳到相应专题。','']
entries=[]
for level,t,n in d.get_toc():
    if level==1 and n>2:
        rows+=['','## '+t,'','题号 | 页 | 专题页 | 题目 | 快解','---|---:|---:|---|---']
    if level!=2 or not re.match(r'^\d+-\d+　',t):continue
    k,title=t.split('　',1)
    entries.append((k,n))
    v='—'
    if k in tips:
        method,tip=tips[k]
        assert '知识总结' in d[n-1].get_text(),k
        v='**法一：快解**　'+tip
    rows.append(f'{k} | {n} | {len(d)+dest(k)} | {title} | {v}')
assert len(entries)==135 and set(tips)<=dict(entries).keys()
for j,(key,start) in enumerate(entries):
    stop=entries[j+1][1] if j+1<len(entries) else len(d)+1
    body=''.join(d[n-1].get_text() for n in range(start,stop)).split('进一步讨论')[0]
    assert body.count('法一：快解')==1 and '快解·' not in body,key
    if '法二' in body:assert body.index('法二')>body.index('法一：快解'),key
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
d.set_toc(toc,collapse=1)
assert len(d[base].get_links())==19
for k,n in entries:
    p=d[n-1]
    goto(p,p.search_for('知识总结')[0],base+dest(k))
positions=dict(entries)
for i in range(base+1,len(d)):
    p=d[i]
    for block in p.get_text('rawdict',flags=0)['blocks']:
        for line in block['lines']:
            chars=[c for span in line['spans'] for c in span['chars']]
            raw=''.join(c['c'] for c in chars)
            for match in re.finditer(r'(?<!\d)\d{1,2}‑\d{1,2}(?!\d)',raw):
                k=match[0].replace('‑','-')
                if k in positions:
                    goto(p,fitz.Rect(chars[match.start()]['bbox'])|fitz.Rect(chars[match.end()-1]['bbox']),positions[k])
from folios import number
number(d,base)
d.save('study/DSP-print.pdf',garbage=3,deflate=True)
final=fitz.open('study/DSP-print.pdf')
assert len(final)==base+len(guide)
assert len({link['page'] for p in range(1,4) for link in final[p].get_links()})==135

assert all(any(l.get("page")==base+dest(k)-1 for l in final[n-1].get_links()) for k,n in entries)
print(len(final),sum(len(final[i].get_links()) for i in range(base+1,len(final))))

assert sum(len(final[i].get_links()) for i in range(base+1,len(final)))>80
assert {n-1 for k,n in entries} == {l['page'] for i in range(base+1,len(final)) for l in final[i].get_links()}

# The chapter printout includes the original question pages and seven worked sheets.
import zipfile
with zipfile.ZipFile('DSP-chapters.zip') as z:
    fixed=fitz.open(stream=z.read('DSP-11.pdf'),filetype='pdf')
ftoc=fixed.get_toc()
for a,b in [(20,23),(31,33)]:
    offset=len(fixed)+1-a
    fixed.insert_pdf(guide,from_page=a-1,to_page=b-1)
    ftoc.extend([2,t,n+offset] for _,t,n in guide.get_toc() if a<=n<=b)
number(fixed,len(fixed)-7)
fixed.set_toc(ftoc)
fixed.save('study/DSP-fixed.pdf',garbage=4,deflate=True)
print('fixed',len(fixed))
