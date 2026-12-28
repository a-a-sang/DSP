"""Independent checks for changed conditions in the reviewed edition."""
import numpy as np
from numpy.testing import assert_allclose
from scipy.signal import lfilter

# 2-1, 2-4: differentiate the finite trigonometric polynomial at uniform angles.
for x,energy in [([1,3,0,-1,1],34),([0,1,3,0,-1,1],78),([1,2,-4,5],293),([0,1,2,-4,5],561)]:
    assert_allclose(np.mean(abs(np.fft.fft(-1j*np.arange(len(x))*x,1024))**2),energy)
# 3-3: the six missing frequency samples leave exactly three real dimensions.
n=np.arange(32)
F=np.fft.fft(np.eye(32))
known=np.delete(F,[2,6,7,16,20,25],axis=0)
A=np.vstack([known.real,known.imag])
assert np.linalg.matrix_rank(A)==29
assert np.linalg.matrix_rank(np.vstack([A,np.eye(32)[[0,16,1]]]))==32
assert_allclose(known@(np.cos(2*np.pi*7*n/32)+(-1.)**n),0,atol=1e-12)
# 3-5: invert the final butterfly, swap the two time streams and recombine.
rng=np.random.default_rng(51)
for m in (1,4,7,16):
    x=rng.normal(size=2*m)+1j*rng.normal(size=2*m)
    y,z=np.split(np.fft.fft(x),2)
    w=np.exp(-1j*np.pi*np.arange(m)/m)
    a,b=(y+z)/2,(y-z)/(2*w)
    assert_allclose(np.r_[b+w*a,b-w*a],np.fft.fft(x.reshape(-1,2)[:,::-1].ravel()))
# 4-12: compare the actual last block and all overlap positions.
x=rng.normal(size=5000)
h=rng.normal(size=97)
y=np.zeros(31*160+256)
H=np.fft.rfft(h,256)
for i in range(0,5000,160):
    y[i:i+256]+=np.fft.irfft(np.fft.rfft(x[i:i+160],256)*H)
assert_allclose(y[:5096],np.convolve(x,h),atol=1e-12)
assert_allclose(y[5096:],np.zeros(120),atol=1e-12)
# 11-10: feed a single impulse through each error path.
impulse=np.eye(1,512)[0]
h=lfilter([1,.5],[1,-.5,.04],impulse)
ps=.8**2/2*abs(h@np.exp(-1j*np.arange(512)*np.pi/3))**2
gains=[2*(h@h)+1,h@h+(h+impulse)@(h+impulse)]
assert_allclose(10*np.log10(ps*12*2**16/np.array(gains)),[50.63,49.28],atol=.01)
# 12-12: compare every frequency bin after interpolation, filtering and decimation.
f=np.fft.fftfreq(6000)
R=18000*np.maximum(1-np.abs(np.fft.fftfreq(3000))*3,0)
v=np.zeros(6000)
v[::2]=np.fft.ifft(R).real
expected=6000*np.maximum(1-2*np.abs(np.fft.fftfreq(2000)),0)
for cut in (1/3,.5,2/3):
    u=np.fft.ifft(np.fft.fft(v)*(2*np.abs(f)<=cut))
    assert_allclose(np.fft.fft(u[::3]),expected,atol=1e-9)
print('Reviewed DTFT, DFT, OLA, shared rounding and three cutoff choices passed')
