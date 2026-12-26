"""Verify question coverage, link targets, and chapter exports."""
import fitz, zipfile, numpy as np
from revised import questions
doc=fitz.open('DSP-openbook.pdf')
original,boxes=questions()
links=[l['page'] for i in range(3) for l in doc[i].get_links()]
assert len(links)==len(set(links))==135
codes=[t.split()[0] for level,t,n in doc.get_toc() if n-1 in links and level==2 and t.split()[0] in boxes]
assert set(codes)==set(boxes)
text=[p.get_text() for p in doc]
norm=lambda s: ''.join(s.split()).replace('‑','-')
for i,(code,n) in enumerate(zip(codes,links)):
    k,r=boxes[code]
    assert norm(original[k].get_text(clip=r)) in norm(text[n]),code
    assert '知识总结'+code in norm(text[n]),code
    stop=links[i+1] if i<134 else len(doc)
    assert '进一步讨论'+code in norm(''.join(text[n:stop])), code
for p in doc:
    pix=p.get_pixmap(matrix=fitz.Matrix(.6,.6),colorspace=fitz.csGRAY)
    ys,xs=np.where(np.frombuffer(pix.samples,np.uint8).reshape(pix.height,-1)<200)
    assert len(ys) and min(ys)>4 and min(xs)>4 and max(xs)<pix.width-4 and max(ys)<pix.height-4,p.number
with zipfile.ZipFile('DSP-chapters.zip') as z:
    assert len(z.namelist())==12 and not z.testzip()
    assert sum(len(fitz.open(stream=z.read(n),filetype='pdf')) for n in z.namelist())==len(doc)-3
print(len(doc),len(links),'OK')
