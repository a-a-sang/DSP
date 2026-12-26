"""检查排版、索引、课件页数与几类可独立重算的结果。"""
from source import *
from references import refs_for
from windows import results
import numpy as np
from scipy.signal import freqz
from itertools import chain
D=fitz.open('DSP-135.pdf')
book=json.loads(Path('book.json').read_text())
plan=json.loads(Path('plan.json').read_text())
toc=D.get_toc()
titles=[(x.split()[0],p) for lvl,x,p in toc if lvl==2]
assert len(book)==len(titles)==135
assert titles==[(q['code'],q['pg']) for q in book]
assert [r[0] for r in plan]==list(range(9,len(D)+1))
assert max(r[2] for r in plan)<785
assert len(set(q['src'] for q in book))==135
assert all(book[j]['src']<book[j+1]['src'] and book[j]['to']+1==book[j+1]['pg'] for j in range(134))
mathids=set(json.loads(Path('math.json').read_text()))
items=Counter(chain.from_iterable(r[3] for r in plan))
assert all(items[k]==1 for k in mathids)
pages={p.stem[:2]:len(fitz.open(p)) for p in ATT.rglob('??-*）*.pdf')}
links=0
targets=[]
for p in D:
 for a in p.get_links():
  assert a['kind']==fitz.LINK_GOTO and 0<=a['page']<len(D)
  links+=1
  if 2<=p.number<=7 and a['from'].width>500:targets.append(a['page']+1)
 pix=p.get_pixmap(matrix=fitz.Matrix(.67,.67),colorspace=fitz.csGRAY)
 assert np.count_nonzero(np.frombuffer(pix.samples,dtype=np.uint8)<170)>850,p.number+1
assert targets==[q['pg'] for q in book]
d=Path('DISCUSSION.md').read_text()
check=Path('PPT-CHECK.md').read_text()
for q in book:
 i=q['no']
 assert items['p'+str(q['parts'][0])]==1
 for t in ['r','e','c']:assert items[t+str(i)]==1
 assert d.count('<a id="q'+q['code']+'"></a>')==1
 assert (f"(DISCUSSION.md#q{q['code']})") in check
 assert all(k in idx for k in q['refs'])
 assert all(r[1]==q['code'] for r in plan[q['pg']-9:q['to']-8])
 for p in refs_for(q):
  num,ps=p.split('.')
  assert num in pages and all(0<int(n)<=pages[num] for n in ps.split('-'))
 assert q['code'] in D[q['pg']-1].get_text()[:180]
assert len(d.split('$$'))%2==1
print(f'{len(D)} pages, {len(titles)} questions, {len(toc)} bookmarks, {links} links, {len(mathids)} math and commentary blocks. All pages rendered.')
for i,t,a,b,A,delta,beta,m,u,v,k,P,S in results():
 assert S<=10**(-A/20) and k>=m and k%2==m%2
 if i in (78,80,135):assert P<=10**(-A/20)
 if i==135:
  n=np.arange(k+1)-k/2
  h=3*b*np.sinc(b*n)*np.kaiser(k+1,beta)
  assert abs(freqz(h,worN=[np.pi/3])[1][0])/3>=.99
n=np.arange(-120,121)
h=np.sinc(n/3)*np.blackman(241)/3
w=np.r_[np.arange(262144)/262144,1/3-.025,1/3+.025,1]
H=np.r_[freqz(h,worN=262144)[1],freqz(h,worN=w[-3:]*np.pi)[1]]
assert max(abs(abs(H[w<=1/3-.025])-1))<.001 and max(abs(H[w>=1/3+.025]))<.001
rng=np.random.default_rng(135)
x=rng.normal(size=5000)
h=rng.normal(size=97)
y=np.zeros(31*160+256)
for i in range(0,len(x),160):
 y[i:i+256]+=np.fft.ifft(np.fft.fft(x[i:i+160],256)*np.fft.fft(h,256)).real
assert np.allclose(y[:5096],np.convolve(x,h))
x=x[:2000]; h=h[:49]
v=np.pad(x,(48,80))
y=np.concatenate([np.fft.ifft(np.fft.fft(v[i:i+128])*np.fft.fft(h,128)).real[48:] for i in range(0,2048,80)])
assert np.allclose(y[:2048],np.convolve(x,h))
r=np.exp(-1j*np.linspace(-np.pi,np.pi,1025))
ap=(1-4*r)/(r-4)
assert np.allclose(abs(ap),1) and np.allclose(ap*(r-4)*(1+r/2)/(1-r*r/9),(1-4*r)*(1+r/2)/(1-r*r/9))
N,M=128,8
k=np.arange(N)
X=np.fft.fft(x[:N])
update=np.exp(2j*np.pi*k*M/N)*(X+np.fft.fft(x[N:N+M]-x[:M],N))
assert np.allclose(update,np.fft.fft(x[M:M+N]))
for M in (2,3,4,5):
 a=np.zeros(M*(len(h)-1)+1)
 a[::M]=h
 assert np.allclose(np.convolve(x,a)[::M],np.convolve(x[::M],h))
print('Numerical checks passed for 12 Kaiser designs, Blackman, overlap-add/save, sliding DFT, all-pass and decimation identities.')
