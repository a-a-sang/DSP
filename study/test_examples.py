"""Independent checks for the supplementary worked examples."""
import numpy as np
from scipy.signal import freqz
from numpy.testing import assert_allclose
rng=np.random.default_rng(135)
x=rng.normal(size=136)
k=np.arange(128)
v=np.fft.fft(x[:128])
for i in range(8):
    v=(v-x[i]+x[128+i])*np.exp(2j*np.pi*k/128)
assert_allclose(v,np.fft.fft(x[8:]),atol=1e-11)
for L in (2,4):
    h=rng.normal(size=23)
    u=np.zeros(len(x)*L)
    u[::L]=x
    y=np.convolve(u,h)[::3]
    for n in range(len(y)):
        q,r=divmod(3*n,L)
        assert_allclose(y[n],sum(v*x[q-i] for i,v in enumerate(h[r::L]) if 0<=q-i<len(x)),atol=1e-12)
for m,p,s in [(145,1.0239,.9856),(146,1.0583,.9704),(168,.9510,.9931),(169,.9665,.9343)]:
    t=np.arange(m+1)-m/2
    h=np.sinc(t/3)/3*np.kaiser(m+1,5.65326)
    w,H=freqz(h,worN=240001,include_nyquist=True,fs=2)
    errors=[max(abs(abs(H[:74001])-1)),max(abs(H[86000:]))]
    assert_allclose(np.array(errors)*1000,[p,s],atol=.00006)
print('Sliding DFT, polyphase outputs and four Kaiser designs passed')
# New cases in 7-11 to 7-14 and 9-12. Edges included on the grid.
for m,fc,stop,beta,peak in [
 (74,.45,.50,5.65326,.001083),(76,.45,.50,5.65326,.000978),
 (104,.30,.325,3.97543,.005330),(168,.50,.525,5.65326,.000972),
 (75,.25,.30,5.76346,.000842),(57,.75,.71,3.39532,.010049),(59,.75,.71,3.39532,.009252)]:
    t=np.arange(m+1)-m/2
    h=fc*np.sinc(fc*t) if fc<stop else (np.cos(fc*np.pi*t)-np.cos(np.pi*t))/(np.pi*t)
    w,H=freqz(h*np.kaiser(m+1,beta),worN=240001,include_nyquist=True,fs=2)
    b=round(stop*240000)
    value=max(abs(H[b:] if fc<stop else H[:b+1]))
    print(m,value)
    assert_allclose(value,peak,atol=6e-7)
    if m==76:assert_allclose(max(abs(abs(H[:96001])-1)),.001032,atol=6e-7)
