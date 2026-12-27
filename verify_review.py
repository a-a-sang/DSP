"""运行 python verify_review.py，核验章首审阅稿的版面与重点数例。"""
import fitz
import numpy as np
from numpy.fft import fft, ifft
from numpy.testing import assert_allclose

doc = fitz.open('DSP-review.pdf')
assert len(doc) == 24 and [t[2] for t in doc.get_toc()] == list(range(1, 25))
for p in doc:
    assert p.get_text().strip() and p.get_pixmap().width > 580
    assert all(40 < b[0] < b[2] < 555 and 35 < b[1] < b[3] < 808
               for b in p.get_text('blocks') if not (812 < b[1] and b[4].strip() == str(p.number+1) and abs((b[0]+b[2]-p.rect.width)/2)<8)), p.number
log = 'cache/chapters/chapters.log'
from pathlib import Path
if Path(log).exists():
    assert not any(x in Path(log).read_text() for x in ('Missing character:', 'Overfull'))

def check(x, y):
    assert_allclose(x, y, atol=1e-10, rtol=1e-10)

x = np.arange(1., 9.)
k = np.arange(8)
X = fft(x)
check(X[1:], -4+4j/np.tan(np.pi*k[1:]/8))
check(ifft(X*(k % 2)), [-2]*4+[2]*4)
check(ifft(X*(-1)**k), np.roll(x, 4))
check(ifft(X[1::2]), (x[:4]-x[4:])*np.exp(-1j*np.pi*k[:4]/4))
for a in np.eye(8, dtype=complex):
    b = a.copy()
    for m in [8, 4, 2]:
        u, v = b.reshape(-1, 2, m//2).transpose(1, 0, 2).copy()
        w = np.exp(-2j*np.pi*np.arange(m//2)/m)
        b = np.stack([u+v, (u-v)*w], axis=1).ravel()
    check(b, fft(a)[[0,4,2,6,1,5,3,7]])

for m, n in [(8,8), (8,16), (16,16)]:
    t = 3*np.pi*np.arange(m)/8
    check(fft(np.cos(t), n), (fft(np.exp(1j*t), n)+fft(np.exp(-1j*t), n))/2)
    if n == 16:
        check(abs(fft(np.exp(1j*t), n)[3]), m)

rng = np.random.default_rng(2026)
for p, m, n in [(10,3,6), (2000,49,128), (2010,49,128), (5000,97,256), (9,6,8)]:
    x, h = (np.arange(1.,11.), [1,2,1]) if p == 10 else (rng.normal(size=p), rng.normal(size=m))
    y = np.convolve(x,h)
    step = n-m+1
    add = np.zeros(len(y)+n)
    history = np.pad(x, (m-1,n+m))
    save = []
    H = fft(h,n)
    for start in range(0,p,step):
        add[start:start+n] += ifft(fft(x[start:start+step],n)*H).real
    for start in range(0,len(y),step):
        save.extend(ifft(fft(history[start:start+n])*H).real[m-1:])
    check(add[:len(y)],y)
    check(save[:len(y)],y)
    if p == 10:
        check(y,[1,4,8,12,16,20,24,28,32,36,29,10])
        check(ifft(fft(x[:4])*fft(h,4)),[12,8,8,12])

g = np.zeros(200)
g[:2] = [1,-1]
for i in range(2,len(g)):
    g[i] = .64*g[i-2]
check(g@g, 1250/369)
snr = 24*abs(g@np.exp(-1j*np.pi*np.arange(len(g))/6))**2/(g@g)
assert abs(10*np.log10(snr)-3.92115) < 0.00001
print('24 pages rendered. DFT, DIF, spectra, convolution and noise checks passed.')
