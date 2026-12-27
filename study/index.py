"""Run after building the main volume from the repository root."""
import fitz, re
from pathlib import Path
from collections import Counter
d=fitz.open('DSP-openbook.pdf')
tips={k:(method,s) for k,method,s in (row.split('|',2) for row in Path('shortcuts.txt').read_text().splitlines())}
rows=['# 135 题检索','', '页码为当前合订本的 PDF 页码。快解栏说明优先看的方法或补充提示，仅适用于所列条件。破折号表示尚未单列快解。','']
entries=[]
for level,t,n in d.get_toc():
    if level==1 and n>1:
        rows+=['','## '+t,'','题号 | 页 | 题目 | 快解','---|---:|---|---']
    if level!=2 or not re.match(r'^\d+-\d+　',t):continue
    k,title=t.split('　',1)
    entries.append((k,n))
    v='—'
    if k in tips:
        method,tip=tips[k]
        assert '快解·'+method in d[n-1].get_text(),k
        v='**'+method+'**　'+tip
    rows.append(f'{k} | {n} | {title} | {v}')
assert len(entries)==135 and set(tips)<=dict(entries).keys()
assert sum(p.get_text().count('快解·') for p in d)==len(tips)
print(len(d),len(entries),Counter(m for m,s in tips.values()))
Path('study/INDEX.md').write_text('\n'.join(rows)+'\n')

# Keep the printed answer page numbers unchanged by appending the guide.
guide=fitz.open('study/guide.pdf')
assert len(guide)==len(guide.get_toc())==6
base=len(d)
toc=d.get_toc()
d.insert_pdf(guide)
toc.append([1,'六页速查与补充解法',base+1])
toc.extend([2,t,base+n] for _,t,n in guide.get_toc())
d.set_toc(toc,collapse=1)
d.save('study/DSP-print.pdf',garbage=3,deflate=True)
final=fitz.open('study/DSP-print.pdf')
assert len(final)==base+6
assert len({link['page'] for p in range(3) for link in final[p].get_links()})==135
