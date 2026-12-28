"""Verify physical folios, method order, cover and chapter headings."""
from pathlib import Path
import fitz, zipfile, re

def folios(d,cover=False):
    for i,p in enumerate(d):
        nums=[w[4] for w in p.get_text('words') if w[1]>812 and abs((w[0]+w[2])/2-p.rect.width/2)<8]
        assert nums==([] if cover and not i else [str(i+1)]),(d.name,i,nums)
for f in ('DSP-openbook.pdf','study/DSP-print.pdf','study/DSP-fixed.pdf','study/DSP-rates.pdf','study/DSP-exam.pdf','study/methods.pdf','study/guide.pdf','study/DSP-summary.pdf','DSP-review.pdf'):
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
    b=min([b]+[n-1 for l,t,n in d.get_toc() if n-1>a])
    s=''.join(d[n].get_text() for n in range(a,b))
    assert not any(d[i].get_text().lstrip().startswith('变式') and not d[i].get_image_info()
                   for i in range(a+1,b)), ('isolated variant',a+1)
    assert len(re.findall(r'变式\s*\d+[‑-]\d+',s))==1,a+1
    main,tail=re.split(r'变式\s*\d+[‑-]\d+',s,1)
    assert '法三' not in tail and '法二' not in tail,a+1
    if '法三' in main:
        assert main.index('法一：快解')<main.index('法二')<main.index('法三'),a+1
        thirds+=1
assert thirds>0,thirds
for level,t,n in d.get_toc():
    if level==1 and t[:2].isdigit():
        assert max(s['size'] for b in d[n-1].get_text('dict',flags=0)['blocks'] for line in b['lines'] for s in line['spans'] if s['bbox'][1]<75)>20
print('All folios, chapter titles and method sequences OK',thirds)

# Test the final folios. Ignore invisible text outside the cropped question
# by checking the method's own PDF line and the next visible body line.
hints = methods = 0
for pg in d:
    lines = [line for block in pg.get_text('dict', flags=0)['blocks']
             for line in block['lines'] if line['bbox'][1] < 810]
    for line in lines:
        spans = [s for s in line['spans'] if s['text'].strip()]
        if not spans:
            continue
        title = spans[0]['text'].strip()
        if title.startswith('提示') and spans[0]['color'] == 0x409BCB:
            hints += 1
        if title not in {'解','法一','法一：快解','法二','法三'}:
            continue
        assert len(spans) == 1 and spans[0]['color'] == 0x006A62, (pg.number+1, title)
        assert any(l['bbox'][1] > line['bbox'][3] for l in lines), (pg.number+1, title)
        methods += 1
assert hints == 135, hints
print('Standalone headings and hints:', methods, hints)

# A pivot may span several glyphs or lines. Check its location in the PDF
# without imposing a fixed number of reasoning steps on every exercise.
blue, red = 0x409BCB, 0xBE2026
def spans_on(page):
    return [s for block in page.get_text('dict',flags=0)['blocks']
            for line in block['lines'] for s in line['spans']
            if s['text'].strip() and s['bbox'][1] < 810]

for i,(a,b) in enumerate(zip(starts, starts[1:]), 1):
    assert r'\pivot{' in Path(f'edition/{i}.tex').read_text()
    spans = [s for n in range(a,b) for s in spans_on(d[n])]
    hint = next(j for j,s in enumerate(spans) if s['text'].startswith('提示') and s['color']==blue)
    end = next(j for j in range(hint,len(spans)) if spans[j]['color']!=blue)
    variant = next(j for j in range(end,len(spans)) if spans[j]['text'].startswith('变式') and spans[j]['color']==0)
    assert all(s['color']!=blue for s in spans[:hint]+spans[end:]), a+1
    assert any(s['color']==red for s in spans[end:variant]), a+1
    assert all(s['color']!=red for s in spans[:end]+spans[variant:]), a+1

book = fitz.open('study/DSP-print.pdf')
for pg in book:
    if pg.number not in starts[:-1]:
        assert all(s['color']!=blue for s in spans_on(pg)), pg.number+1
print('Blue hints, red reasoning steps and black variant headings verified for 135 exercises')
