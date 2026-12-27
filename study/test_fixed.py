"""Independent checks of the word-length chapter, including all signed codes."""
import numpy as np
from numpy.testing import assert_allclose
from scipy.signal import lfilter
from pathlib import Path
import fitz, re, zipfile

for bits,width,shift in [(12,16,3),(12,16,2),(6,8,1),(6,8,2)]:
    for code in range(1<<bits):
        sign=code>>(bits-1)
        offset=width-bits-shift
        out=sum(((code>>i)&1)<<(i+offset) for i in range(bits-1))
        out+=sign*sum(1<<i for i in range(bits-1+offset,width))
        assert out-(sign<<width)==(code-(sign<<bits))*(1<<offset)
print('All 8320 wiring cases passed')
x=np.zeros(600)
x[0]=1
E=lambda v:v@v
def delay(v,n):
    return np.r_[np.zeros(n),v[:-n]]
w=lfilter([1],[1,-.75],x)
for k,energy,peak in [(1,8,8),(.5,32/7,6),(-1,8/7,2)]:
    y=w+k*delay(w,1)
    assert_allclose([E(w),E(y),sum(abs(w)),sum(abs(y))],[16/7,energy,4,peak])
for num,u,v,b,c,ew,ey,critical in [
 (7,.75,-.125,1,0,64/35,64/35,64/35),
 (8,-.75,-.125,7,2.75,64/35,5932/105,448/5),
 (8,-.75,-.125,1,1.25,64/35,172/105,20/7),
 (9,.75,-.125,1,0,64/35,64/35,64/35),
 (10,.5,-.04,1,.5,8125/6237,3125/1386,3125/1386),
 (12,.7,-.12,1,1,5000/3003,1250/231,1250/231),
 (13,-.75,-.125,1,-.5,64/35,368/105,368/105)]:
    w=lfilter([1],[1,-u,-v],x)
    f1=u*delay(w,1)
    f2=v*delay(w,2)
    p=b*w
    r=c*delay(w,1)
    y=p+r
    energies=list(map(E,[w,f1,f2,f1+f2,p,r,y]))
    assert_allclose(energies,[ew,u*u*ew,v*v*ew,ew-1,b*b*ew,c*c*ew,ey])
    assert_allclose(max(energies),critical)
    print(num, 'beta',np.sqrt(critical)*(1 if num==9 else 5))
    if num in (12,13):
        # Each noise impulse enters immediately after the respective multiply.
        gain=5*np.sqrt(E(w))
        restore=5*np.sqrt(E(y))
        scaled=lfilter([b*gain/restore,c*gain/restore],[1,-u,-v],x)
        K=3*E(restore*scaled)+2*E(restore*x)+1
        assert_allclose(K,947.293966 if num==12 else 656.891156)
        Kc=3*E(restore*y)+(num==13)*restore**2+1
        assert_allclose(Kc,2197.126384 if num==12 else 1009.870748)
        if num==13:assert_allclose(K*2**-20/12,5.22050e-5,rtol=1e-6)
a=lfilter([1],[1,-.9],x)
b=lfilter([1],[1,-.8],x)
assert_allclose([E(a),E(b),E(.36*a-.32*b)],[100/19,25/9,.143693],rtol=5e-6)
w=lfilter([1],[1,-.3,-.4],x)
assert_allclose([E(w),E(w-delay(w,1))],[100/63]*2)
for r in [.3,.8,.95]:
    for theta in [.3,1.3,2.4]:
        c=2*r*np.cos(theta)
        assert_allclose(E(lfilter([r*r,-c,1],[1,-c,r*r],x)),1)
        assert_allclose(E(lfilter([1],[1,-c,r*r],x)),(1+r*r)/((1-r*r)*((1+r*r)**2-c*c)))
print('Independent node energies, allpass and noise gains passed')
