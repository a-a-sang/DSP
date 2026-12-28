"""Check opening navigation, text and representative transform identities."""
import fitz
import numpy as np
from numpy.testing import assert_allclose

opening=fitz.open('study/DSP-transforms.pdf')
assert len(opening)==20
for name,start in [('study/DSP-transforms.pdf',0),('DSP-openbook.pdf',4),('study/DSP-print.pdf',4)]:
    doc=fitz.open(name)
    for i,src in enumerate(opening):
        p=doc[i+start]
        assert {x['page'] for x in p.get_links()}==set(range(start,start+20,5))
        assert p.get_text().split()[-1]==str(i+start+1)
        assert p.get_text().split()[:-1]==src.get_text().split()[:-1]
    if start:
        for n in (1,2,3):
            assert any(l.get('page')==4 for l in doc[n].get_links())
        assert next(n for level,t,n in doc.get_toc() if level==1 and t.startswith('01'))==25

rng=np.random.default_rng(61)
for N in (7,8,16):
    x,y=rng.normal(size=(2,N))+1j*rng.normal(size=(2,N))
    X,Y=np.fft.fft([x,y])
    n=np.arange(N)
    corr=[x@np.roll(y,r).conj() for r in n]
    assert_allclose(np.fft.ifft(X*Y.conj()),corr,atol=1e-12)
    assert_allclose(np.fft.fft(X),N*x[-n],atol=1e-12)
    assert_allclose(np.fft.ifft(
                                np.fft.fft(x,4*N)[::N]),
                    [sum(x[k::4]) for k in range(4)],atol=1e-12)
    z=np.exp(-2j*np.pi*np.outer(np.arange(128),n)/128)
    assert_allclose(np.mean(abs(z@(n*x))**2),np.sum(abs(n*x)**2))
    assert_allclose(np.mean((z@x)*(z@y)),x[0]*y[0],atol=1e-12)
    theta=2*np.pi*n/N+.3
    h=-1j*np.sign(np.fft.fftfreq(N))
    if N%2==0:
        h[N//2]=0
    assert_allclose(np.fft.ifft(h*np.fft.fft(np.cos(theta))),np.sin(theta),atol=1e-12)
for z in (2+.3j,.25-.1j):
    a=.75
    m=np.arange(100)
    terms=(a/z)**m if abs(z)>a else -(z/a)**(m+1)
    assert_allclose(terms.sum(),1/(1-a/z))
print('Opening links, folios, text and four families of transform checks passed')
