import numpy as np
from scipy.signal import freqz
from pathlib import Path
# 题号、核、截止频率/π、衰减、过渡带宽/π、起始阶、最终阶的搜索起点
cases=[(78,'LP',0,.45,40,.1,45,45),(79,'LP',0,.2,45,.05,104,104),
 (80,'LP',0,1/3,60,.05,146,146),(81,'LP',0,.25,61,.1,74,74),
 (99,'HT',2/3,1,40,.1,45,45),(100,'HT',.2,2/3+.05,45,.1,52,52),
 (101,'REV',.25,.75,40,.1,46,46),(102,'HT',.75,1,45,.1,53,53),
 (103,'HT',.75,1,40,.1,45,45),(104,'BP',.2,.425,40,.1,46,46),
 (104,'IQ',.2,.425,40,.1,46,46),(135,'LP',0,1/3+.025,40,.05,90,90)]
def check(i,t,a,b,A,d,m):
 beta=.1102*(A-8.7) if A>50 else .5842*(A-21)**.4+.07886*(A-21)
 n=np.arange(m+1)-m/2
 h=b*np.sinc(b*n)-a*np.sinc(a*n)
 if t in ('HT','REV'):
  h=(np.cos(np.pi*a*n)-np.cos(np.pi*b*n))/(np.pi*np.where(n==0,1,n))*(-1 if t=='REV' else 1)
 if t=='IQ':h=(b-a)*np.sinc((b-a)*n/2)*np.exp(1j*np.pi*(b+a)*n/2)
 h*=np.kaiser(m+1,beta)
 w,H=freqz(h,worN=262144,whole=True)
 edges=np.array([0,a-d/2,a+d/2,b-d/2,b+d/2,1])
 edges=edges[(edges>=0)&(edges<=1)]*np.pi
 we,He=freqz(h,worN=edges)
 f=np.r_[w,we]/np.pi
 y=np.r_[H,He]
 f=np.where(f>1.0000000001,f-2,f)
 if t!='IQ':f=abs(f)
 else:y=y/2
 pas=(f>=(a+d/2 if a else 0)-1e-10)&(f<=(b-d/2 if b<1 else 1)+1e-10)
 stop=(f<=a-d/2+1e-10)|(f>=b+d/2-1e-10)
 return max(abs(abs(y[pas])-1)),max(abs(y[stop])),beta
def results():
 out=[]
 for i,t,a,b,A,d,m,k in cases:
  u,v,beta=check(i,t,a,b,A,d,m)
  while True:
   p,s,_=check(i,t,a,b,A,d,k)
   if (s if i in (79,81,99,100,101,102,103,104) else max(p,s))<=10**(-A/20):break
   k+=2
   assert k<500
  out.append((i,t,a,b,A,d,beta,m,u,v,k,p,s))
 return out
if __name__=='__main__':
 for row in results():print(row[0],row[1],*[round(float(x),8) for x in row[6:]])
