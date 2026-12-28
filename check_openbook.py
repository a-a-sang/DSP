"""Verify question coverage, link targets, and chapter exports."""
import fitz, zipfile, numpy as np
from revised import questions
doc=fitz.open('DSP-openbook.pdf')
original,boxes=questions()
front=len(fitz.open('study/DSP-transforms.pdf'))
assert all(any(l['page']==4 for l in doc[i].get_links()) for i in range(1,4))
links=[l['page'] for i in range(1,4) for l in doc[i].get_links() if l['page']>=4+front]
assert len(links)==len(set(links))==135
codes=[t.split()[0] for level,t,n in doc.get_toc() if n-1 in links and level==2 and t.split()[0] in boxes]
assert set(codes)==set(boxes)
text=[p.get_text() for p in doc]
norm=lambda s: ''.join(s.split()).replace('‑','-')
for i,(code,n) in enumerate(zip(codes,links)):
    k,r=boxes[code]
    assert norm(original[k].get_text(clip=r)) in norm(text[n]),code
    assert '提示'+code in norm(text[n]),code
    stop=links[i+1] if i<134 else len(doc)
    assert '进一步讨论' not in text[n], code
    assert "变式"+code in norm("".join(text[n:stop])),code
for p in doc:
    pix=p.get_pixmap(matrix=fitz.Matrix(.6,.6),colorspace=fitz.csGRAY)
    ys,xs=np.where(np.frombuffer(pix.samples,np.uint8).reshape(pix.height,-1)<200)
    assert len(ys) and min(ys)>4 and min(xs)>4 and max(xs)<pix.width-4 and max(ys)<pix.height-4,p.number
with zipfile.ZipFile('DSP-chapters.zip') as z:
    assert len(z.namelist())==12 and not z.testzip()
    assert sum(len(fitz.open(stream=z.read(n),filetype='pdf')) for n in z.namelist())==len(doc)-4-front
print(len(doc),len(links),'OK')

# Compare against the full source width, independently of the crop under test.
assert codes==sorted(boxes,key=lambda k:tuple(map(int,k.split("-"))))
for code,n in zip(codes,links):
    k,r=boxes[code]
    page=original[k]
    full=fitz.Rect(0,r.y0,page.rect.width,r.y1)
    assert norm(page.get_text(clip=full))==norm(text[n].split('提示')[0]),code
    px=page.get_pixmap(clip=full,matrix=fitz.Matrix(2,2),colorspace=fitz.csGRAY)
    ys,xs=np.where(np.frombuffer(px.samples,np.uint8).reshape(px.height,-1)<230)
    assert xs.min()>2*r.x0 and xs.max()<2*r.x1-1 and ys.min()>0 and ys.max()<px.height-1,code
for phrase in ['另解','解题入口','代入与检查','怎么想']:
    assert phrase not in ''.join(text),phrase
print('Full-width questions and layout checks passed')

# Spot-check 4-19 from the sampled cosines and 11-1/2 from impulse responses.
from scipy.signal import lfilter, freqz
from fractions import Fraction
n=np.arange(64)
terms=np.cos(2*np.pi*np.outer([120,160,210,360],n)/500)
assert np.allclose(terms[-1],np.cos(2*np.pi*140*n/500))
for x,values in [(terms[1],[7.18,21.48,19.26,6.41]),(terms.sum(axis=0),[5.59,19.90,20.51,7.35])]:
    np.testing.assert_allclose(abs(np.fft.fft(x))[19:23],values,atol=.005)
for b,a,e in [([1,1],[1,-.9,.18],2500/287),([1,-1],[1,0,-.64],1250/369),([1,-1],[1,-.9,.18],625/533)]:
    h=lfilter(b,a,np.r_[1.,np.zeros(512)])
    assert np.isclose(h@h,e,rtol=1e-12)
ps=abs(freqz([1,1],[1,-.9,.18],worN=[np.pi/3])[1][0])**2/18
assert np.isclose(ps,1250/4503)
assert Fraction(1250,4503)*12*2**16/(2*Fraction(2500,287))==Fraction(18808832,1501)
ps=2*abs(freqz([1,-1],[1,0,-.64],worN=[np.pi/6])[1][0])**2
assert np.isclose(ps*12*369/1250,4428*(2-np.sqrt(3))/481)
print('4-19, 11-1, 11-2 numerical checks passed')
