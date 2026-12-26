from gather import *
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',size=9)
plt.rcParams.update({'font.size':8.5,'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.6,'pdf.fonttype':42})
blue='#175683';brown='#a54118'
def axis(ax,title):
 ax.set_title(title,fontproperties=font,loc='left',pad=5)
 ax.tick_params(length=2,pad=3)
def output(name):
 plt.savefig(name+'.png',dpi=400,bbox_inches='tight',pad_inches=.05);plt.close()
fig,ax=plt.subplots(2,1,figsize=(6.5,2.34))
fig.subplots_adjust(hspace=1.19)
for j,(v,w) in enumerate([([120,160,210],360),([120,160,210],140)]):
 t=ax[j];axis(t,['模拟频率（Hz）','采样后主值区间（Hz）'][j]);t.set(xlim=(-385,385) if j==0 else (-260,260),ylim=(0,1.15),yticks=[])
 t.set_xticks(sorted([0]+[s*f for f in v+[w] for s in [-1,1]]))
 for f in v+[w]:
  for s in [-1,1]:
   c=blue if f!=w else brown
   t.annotate('',(s*f,1.05),(s*f,0),arrowprops=dict(arrowstyle='-|>',lw=1,color=c,shrinkA=0,shrinkB=0))
 if j==0:
  for l in t.get_xticklabels():
   if '160' in l.get_text():l.set_y(-.32)
  for x in [-250,250]:t.axvline(x,ls=':',lw=.8,color='gray')
 else:
  for l in t.get_xticklabels():
   if '140' in l.get_text():l.set_y(-.32);l.set_color(brown)
output('fold')
n=np.arange(64);f=np.array([120,160,210,360])
u=np.cos(2*np.pi*f[:,None]*n/500);x=u.sum(axis=0)
fig,ax=plt.subplots(2,1,figsize=(6.45,2.85));fig.subplots_adjust(hspace=.73)
for j,t in enumerate(ax):
 axis(t,['截取 64 点后的连续频谱幅度','在整数格取样所得的 DFT 幅度'][j])
 t.set(xlim=(0,32),ylim=(0,37),yticks=[0,16,32],xticks=[0,4,8,12,15,18,20,22,24,27,32],xlabel='')
 t.text(32.65,-1,'$k$' if j else r'$64f/500$',fontsize=8)
 if not j:
  v=np.linspace(0,32,2401);t.plot(v,abs(np.exp(-2j*np.pi*v[:,None]*n/64)@x),color=blue,lw=1)
  for g in [15.36,17.92,20.48,26.88]:t.axvline(g,ls=':',color=brown,lw=.75)
 else:
  y=abs(np.fft.fft(x))[:33];t.vlines(np.arange(33),0,y,color=blue,lw=1);t.scatter(np.arange(33),y,color=blue,s=8)
output('window')
fig,axs=plt.subplots(1,2,figsize=(6.5,1.32))
for t,z,title in zip(axs,[u[1],x],['仅保留 160 Hz','四个余弦叠加']):
 axis(t,title);y=abs(np.fft.fft(z));print(y[20:22]);t.set(xlim=(18.5,22.5),ylim=(0,27),xticks=range(19,23),yticks=[0,10,20])
 for k in range(19,23):
  t.vlines(k,0,y[k],lw=1.25,color=blue);t.scatter([k],[y[k]],s=9,color=blue);t.text(k,y[k]+1.5,'%.2f'%y[k],ha='center')
output('near')
f=fitz.open(source('有限*框*pdf'));f[0].get_pixmap(matrix=fitz.Matrix(3,3),clip=fitz.Rect(42,371,553,502)).save('no2.png')
