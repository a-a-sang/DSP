"""Verify physical folios, method order, cover and chapter headings."""
from pathlib import Path
import fitz, zipfile, re

def folios(d,cover=False):
    for i,p in enumerate(d):
        nums=[w[4] for w in p.get_text('words') if w[1]>812 and abs((w[0]+w[2])/2-p.rect.width/2)<8]
        assert nums==([] if cover and not i else [str(i+1)]),(d.name,i,nums)
for f in ('DSP-openbook.pdf','study/DSP-print.pdf','study/DSP-fixed.pdf','study/DSP-rates.pdf','study/DSP-exam.pdf','study/methods.pdf','study/guide.pdf','DSP-review.pdf'):
    doc=fitz.open(f)
    folios(doc,f in ('DSP-openbook.pdf','study/DSP-print.pdf'))
with zipfile.ZipFile('DSP-chapters.zip') as z:
    for name in z.namelist():
        folios(fitz.open(stream=z.read(name),filetype='pdf'))
d=fitz.open('DSP-openbook.pdf')
assert d[0].get_text().split()==['数字信号处理','考题分类整理']
starts=[n-1 for l,t,n in d.get_toc() if l==2 and re.match(r'^\d+-\d+　',t)]+[len(d)]
assert len(starts)==136
thirds=0
for a,b in zip(starts,starts[1:]):
    b=min([b]+[n-1 for l,t,n in d.get_toc() if l==1 and n-1>a])
    s=''.join(d[n].get_text() for n in range(a,b))
    main,tail=s.split('进一步讨论',1)
    assert '法三' not in tail and '法二' not in tail,a+1
    if '法三' in main:
        assert main.index('法一：快解')<main.index('法二')<main.index('法三'),a+1
        thirds+=1
assert thirds>=20,thirds
for level,t,n in d.get_toc():
    if level==1 and t[:2].isdigit():
        assert max(s['size'] for b in d[n-1].get_text('dict',flags=0)['blocks'] for line in b['lines'] for s in line['spans'] if s['bbox'][1]<75)>20
print('All folios, chapter titles and method sequences OK',thirds)
