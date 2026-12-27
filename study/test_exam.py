"""Check the exam index, the DIF test vectors and the short-FFT grouping."""
import re,fitz,numpy as np
from pathlib import Path
from numpy.testing import assert_allclose
d=fitz.open('study/DSP-print.pdf')
positions={t.split()[0]:n for l,t,n in d.get_toc() if l==2 and re.match(r'^\d+-\d+　',t)}
assert len(positions)==135
first=next(n for l,t,n in d.get_toc() if t=='从题干反查原题与推导')-1
group=-1
count=0
for row in Path('exam/find.txt').read_text().splitlines():
    if '|' not in row:
        group+=1
        page=d[first+group]
        text=''.join(page.get_text().split()).replace('‑','-')
        links=page.get_links()
        continue
    count+=1
    for code in row.split('|')[2].split():
        n=positions[code]
        assert f'{code}（{n}）' in text,(code,n)
        assert any(l['page']==n-1 for l in links)
assert count==51
print('51 reverse index entries OK')
def taps(x):
    # Two stages of the normalized-index, unscaled DIF butterfly.
    x=x.astype(complex).copy()
    for N in (8,4):
        for offset in range(0,8,N):
            a,b=np.split(x[offset:offset+N],2)
            x[offset:offset+N]=np.r_[a+b,(a-b)*np.exp(-2j*np.pi*np.arange(N//2)/N)]
    return x[[3,6]]
for U,V,ratios in [(np.ones(8),np.arange(1,9),None),
 (np.array([1,1j,-1j,-1j,1,-1j,-1j,1j]),np.array([1,1j,1j,1j,-1j,-1,1,-1]),[1,-1,-1j,1j])]:
    if ratios:
        assert_allclose([taps(U),taps(V)],0,atol=1e-12)
    for g in (0,-2,1j,1.7-2j):
        for i in range(8):
            scale=np.ones(8,complex)
            scale[i]=g
            a,b=[taps(x*scale)-taps(x) for x in (U,V)]
            j=1-i%2
            assert abs(a[1-j])<1e-10
            assert_allclose(b[j]/a[j],i+1 if ratios is None else ratios[i//2],atol=1e-11)
print('64 DIF tests OK')
rng=np.random.default_rng(51)
for N,M in [(8,1),(8,2),(16,4),(128,4),(128,32)]:
    x=rng.normal(size=N+M)+1j*rng.normal(size=N+M)
    Y=np.fft.fft(x[:N])
    for q in range(N//M):
        k=np.arange(q,N,N//M)
        diff=(x[N:]-x[:M])*np.exp(-2j*np.pi*q*np.arange(M)/N)
        Y[k]=(Y[k]+np.fft.fft(diff))*np.exp(2j*np.pi*k*M/N)
    assert_allclose(Y,np.fft.fft(x[M:]),atol=1e-11)
print('Short FFT updates OK')
