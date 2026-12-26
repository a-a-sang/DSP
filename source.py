from pathlib import Path
import json, os, re
from collections import Counter
import fitz
ATT=Path(os.environ.get('DSP_INPUT','../../attachments'))
OUT=Path(os.environ.get('DSP_OUT','../../output'))
OUT.mkdir(exist_ok=True,parents=True)
os.environ.setdefault('XDG_CACHE_HOME',str(Path('cache').resolve()))
def source(name):return next(ATT.rglob(name))
NAMES=['从连续到离散','离散时间傅里叶变换 DTFT','离散傅里叶变换 DFT','快速傅里叶变换 FFT 及应用','滑动 DFT','LTI 系统分析','线性相位与 FIR 滤波器','IIR 滤波器与系统实现','希尔伯特变换','随机信号与谱因子','有限字长效应','多采样率信号处理']
KINDS=dict(A='完整母题',B='局部展开',C='简略变式',D='独立简答')
qs=json.loads(Path('index.json').read_text())
idx={}
edits={29:'05.52',39:'06.33',42:'06.48',43:'06.42',44:'06.43',45:'06.43',46:'06.43',47:'09.34',49:'06.78',53:'08.7',70:'09.23',79:'09.36',86:'09.50',110:'11.67',114:'11.68',117:'11.70',118:'11.70'}
edits.update({5:'04.14',11:'04.52',13:'04.52',123:'04.26',31:'06.12',33:'06.9',37:'06.17',39:'06.42',48:'06.48',88:'09.50',92:'10.10',93:'10.10',94:'10.10',97:'10.10',120:'12.5',127:'12.17',128:'12.17'})
i=0
for c,F in enumerate(sorted(Path('notes').glob('*.txt')),1):
 for j,line in enumerate(F.read_text().splitlines(),1):
  q=qs[i];i+=1
  fields,r,tail=line.split('|',2)
  eq,last=tail.rsplit('|',1)
  typ,s,rr=fields.split()
  code=f'{c}-{j}'
  q.update(no=i,c=c,j=j,code=code,typ=typ,slide=edits.get(i,s),refs=rr.split(',') if rr!='-' else [],why=r,eq=eq,end=last)
  idx[code]=q
assert i==135 and Counter(q['typ'] for q in qs)==dict(A=76,B=30,C=20,D=9)
for q in qs:
 assert all(r in idx for r in q['refs'])
 q['next']=[z['code'] for z in qs if q['code'] in z['refs'] and z['no']>q['no']]
def slide_text(x):
 a,b=x.split('.'); return f'课件 {a}  ·  第 {b} 页'
def slide_name(x):return source(x.split('.')[0]+'-*.pdf').stem.split('）',1)[-1]
