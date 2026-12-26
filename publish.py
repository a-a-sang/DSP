from source import *
from references import fmt, refs_for
from windows import results
import shutil
book=json.loads(Path('book.json').read_text())
pdf=fitz.open("DSP-135.pdf")
extras=dict(l.split(" ",1) for l in Path('extra.txt').read_text().splitlines() if l.strip())
designs=results()
labels={'LP':'低通','HT':'Hilbert','REV':'反号 Hilbert','BP':'实带通','IQ':'解析带通'}
def write(fn,sections):
 Path(fn).write_text('\n\n'.join(sections).strip()+'\n')
 shutil.copy2(fn,OUT/fn)
def fmtpg(q):
 return str(q['pg'])+('–'+str(q['to']) if q['pg']!=q['to'] else '')
def links(L):return '、'.join('[%s](#q%s)'%(r,r) for r in L)
def formula(s):return '$$\n'+s.strip()+'\n$$'
def designrow(row):
 i,t,a,b,A,d,beta,m,u,v,k,p,s=row
 q=book[i-1]
 return f"|[{q['code']}](DSP-135.pdf#page={q['pg']}) {labels[t]}|{A}|{beta:.5f}|{m}|{u:.7f} / {v:.7f}|{k} / {k+1}|{p:.7f} / {s:.7f}|"
def table(rows):return '\n'.join(["|题号与功能|衰减 dB|β|初估阶数|初估通带 / 阻带|选用阶数 / 长度|选用通带 / 阻带|","|---|---:|---:|---:|---:|---:|---:|"]+[designrow(r) for r in rows])
nav=['|部分|题数|A 完整母题|B 局部展开|C 简略变式|D 独立简答|答案页|','|---|---:|---:|---:|---:|---:|---:|']
for j,name in enumerate(NAMES,1):
 a=[q for q in book if q['c']==j]
 ns=Counter(q['typ'] for q in a)
 nav.append(f'|[{j}　{name}](#c{j})|{len(a)}|'+''.join(f'{ns[t]}|' for t in 'ABCD')+f"[{a[0]['pg']}–{a[-1]['to']}](DSP-135.pdf#page={a[0]['pg']})|")
nav+=['|**合计**|**135**|**76**|**30**|**20**|**9**| |']
D=['# DSP 135 题逐题讨论','[打开完整答案](DSP-135.pdf)　·　[查课件依据与核验结果](PPT-CHECK.md)　·　[阅读项目约定](MEMORY.md)',
'题号采用“部分-题序”。先看下表决定复习顺序，再从每部分的分类行直接跳到题目。A 题先独立推导，B 题只重做改变的环节，C 题可遮住结论后自行代入，D 题要求能用一两句话讲清依据。第 4-10 题可向后参照 4-11 的分裂基推导。','\n'.join(nav)]
for j,name in enumerate(NAMES,1):
 A=[q for q in book if q['c']==j]
 D.extend([f'<a id="c{j}"></a>',f'## {j}　{name}', '\n'.join(f"- **{t} {v}**　"+links([q['code'] for q in A if q['typ']==t]) for t,v in KINDS.items() if any(q['typ']==t for q in A))])
 for q in A:
  code=q['code']; s=str(q['no']); typ=q['typ']
  D+=['<a id="q'+code+'"></a>',f"### {code}　{q['title']}",f"**{typ} {KINDS[typ]}**　·　全册第 {s} 题　·　合订本第 {q['src']} 页　·　[详解第 {fmtpg(q)} 页](DSP-135.pdf#page={q['pg']})",
  '课件依据　'+fmt(q)+('　　关联题　'+links(q['refs']) if q['refs'] else ''),q['why']]
  def more(key):
   if key in extras:
    for t in extras[key].split('~'):
     D.append(formula(t[1:]) if t.startswith('@') else t)
  if s!='108':more(s+'b')
  D.append(formula(q['eq']))
  more(s)
  if s=='108':more('108b')
  own=[r for r in designs if r[0]==int(s)]
  if own:D.append(table(own))
  D.append(q['end'])
  if q['next']:D.append('**还可以练**　'+links(q['next']))
write('DISCUSSION.md',D)
C=['# DSP 课件核对表','[逐题讨论](DISCUSSION.md)　·　[答案合订本](DSP-135.pdf)',
'课件号取文件名前两位。课件页码从 PDF 第一页开始计数。合订本用原书印刷页，详解用新版 PDF 页。页眉列最直接的一处依据，下表给出需要连看的定义和性质。表中的页码定位到方法，题目的代入式及验算值由题设推得。',
'## 定义和解题步骤',
r"""|范围|对照课件|检查时先问什么|
|---|---|---|
|1-1 至 1-3|02 第 4、24、35–36 页|先把频率换成同一单位。冲激采样用 $1/T$，数字角频率用 $\omega=\Omega T$。带通采样从 $m=0$ 开始，零分母情况另列。|
|第 2 部分|04 第 14、29–32 页|先判频移、微分或对称关系。$nx[n]$ 对应 $j\,dX/d\omega$。转回能量时核对积分前的 $1/(2\pi)$。|
|第 3 部分|04 第 52、70、76–82 页|正变换用负指数，逆变换含 $1/N$。先固定循环差方向，再确定取共轭的一方。线性卷积按周期折回。|
|4-1 至 4-11|05 第 19、22、25–26、34、50–53、65–66 页|区分原始样本下标与蝶形端口。按时间抽取拆奇偶输入，按频率抽取拆奇偶频点。题设规定平凡因子不计时再剔除。|
|4-12 至 4-18|06 第 9、11–14、16–18 页|重叠相加法每段新取 $L$，卷积长 $L+M-1$。重叠保留法每块共 $L$，只留 $L-M+1$。预计算和逆变换归一化分别按题意处理。|
|4-19 至 4-31|06 第 32–33、42–43、45–48 页|先定真实记录长度 $M$，再选 DFT 点数 $N$。矩形窗分辨要求用 $f_s/M$，最近频格最坏误差用 $f_s/(2N)$。|
|5-1|04 第 52 页，05 第 19 页，06 第 73–74 页|从两次窗内 DFT 的定义相减得到更新式。先删旧值、加新值，再校正时间原点。|
|第 6 部分|03 第 45 页，08 第 7、17–21、34–39、50–59 页|先判 ROC 和因果稳定性，再反射外零点并补增益。全通分解要乘回原式。|
|第 7 部分|09 第 17–25、34–37 页|先定对称性与阶数奇偶。窗法先求带宽、衰减和形状参数，再将阶数向上取整并核对类型，最后平移并加窗。|
|第 8 部分|09 第 42、44–45、49–55、66–68 页|冲激响应不变法保留 $T_d h_c(nT_d)$。双线性变换用正切预畸变。若题设变换不同，重新代入单位圆并反解极点。|
|第 9 部分|10 第 3–4、9–15 页，09 第 34–37 页|区分因果序列的频谱实虚部关系与时间域 Hilbert 变换。标准变换正频乘 $-j$，负频乘 $+j$。9-10 的题设符号相反。|
|第 10 部分|11 第 28–33 页|白噪声输入先写输出功率谱，取谱因子后回算零延迟与相邻延迟处的自相关。|
|第 11 部分|11 第 33、47、49、53–56、67–74 页|先画图并逐个标注舍入点，再算各通路能量，最后合并独立噪声的方差。缩放后按新的乘法器重算。区分小数位和总位数。|
|第 12 部分|12 第 4–11、17–20、23–24、29–33 页|抽取先列出全部频谱分支，插零后标出镜像。有理变率先插 $L$ 再抽 $M$，理想低通增益 $L$，截止取两个约束中较小者。|""",
'## 需要连同题设一起看的位置',
r"""- **4-14、4-18**　通用复数 FFT 计入平凡旋转。每个块的两次变换和点乘共 $4N(\log_2N+1)$ 次实乘。若另作实输出归一化，整块再计 $N$ 次。
- **4-29**　两频相隔 20 Hz 需要至少 250 个实采样值。要求最近格点的最坏偏差不超过 2 Hz 时取至少 1250 点 DFT。
- **6-12**　课件 08 第 57 页把外零点因子换成 $z^{-1}-c_r^*$，全通因子用原因子除以新因子。本题 $c_r=4$。
- **8-6**　课件 09 第 42 页列出 Butterworth 的最大平坦性质，没有写出完整的幅度平方公式。证明高频渐近斜率时另用常规模拟 Butterworth 低通是全极点原型这一前提。仅有该页的定性描述不足以完成证明。
- **8-7**　题设变换的单位圆对应 $s=-j\cot(\omega/2)$。由 $z=(s+1)/(s-1)$ 知左半平面映到单位圆内，所得高通可作因果稳定实现。
- **11-9**　按题设用纯二范数。11-7、11-8 等题中的五倍系数不移用。11-12、11-13 改变缩放位置后重画误差通路。
- **12-2、12-13**　余弦冲激谱的权重随频率变量伸缩变化。I/Q 原题的三角轮廓要逐级保留，图中用虚线标频带中心，峰尖的具体偏量只作示意。
- **12-14 至 12-17**　等价性证明先保留全部抽取分支。多相图中 $E_r$ 表示课件同下标的子滤波器 $H_r$。整体级联还可利用插入的零省去部分乘法。""",
'## 窗函数验算',
'按课件 09 第 35–37 页估阶并调整奇偶性。对每个滤波器用 262144 个频率点和准确带边检查响应。通带栏列相对目标增益的最大偏差，阻带栏列相对峰值。只给阻带衰减的题目，通带误差作为观察值。7-13 同时限制两带，12-17 另有边缘损失要求。表中可行阶数不作最短性证明。',table(designs),
'7-13 另按课件第 34 页的主瓣宽度估算，Blackman 窗取 240 阶、241 点。相同频率检查得到的通带和阻带最大误差约为 0.0001721 和 0.0001720。',
'## 逐题页码']
for j,name in enumerate(NAMES,1):
 rows=['|题号|题目|原书页|详解页|方法出处|','|---|---|---:|---:|---|']
 for q in book:
  if q['c']==j:rows.append(f"|[{q['code']}](DISCUSSION.md#q{q['code']})|{q['title']}|{q['src']}|[{fmtpg(q)}](DSP-135.pdf#page={q['pg']})|{fmt(q)}|")
 C+=[f'### {j}　{name}','\n'.join(rows)]
C+=['## 参考材料','\n'.join('- '+p.name for p in sorted(ATT.rglob('??-*）*.pdf'),key=lambda p:p.stem)),
'原题、部分演算和原题图来自《DSP 135 题逐题复习与详解》。第 11、12 部分还参考《有限字长效应_框图与噪声》《多采样率_理论》《多采样率_17题答案》。可读取的课程讲义共 10 份，未取得 07《离散余弦变换》。本合订本没有独立的 DCT 题。']
write('PPT-CHECK.md',C)
shutil.copy2('MEMORY.md',OUT/'MEMORY.md')
print('chapters',len(nav)-3,'questions',len(book),'window designs',len(designs))
