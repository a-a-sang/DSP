from fractions import Fraction
from math import pi
def tx(s):
 dic={'π':r'\pi','ω':r'\omega','β':r'\beta','±':r'\pm','−':'-','ₚ':'{}_p','₂':'{}_2','₀':'{}_0','²':'{}^2','³':'{}^3','₈':'{}_8'}
 return ''.join('$'+dic[c]+'$' if c in dic else '\\'+c if c in '%&#_$' else c for c in s)
def eq(s):
 return '\\eq{'+s+'}\n'
def dec(x):
 if abs(x-round(x,4))<1e-8:return f'{x:g}'
 q=Fraction(float(x)).limit_denominator(240)
 return f'{q.numerator}/{q.denominator}'
def arg(x):
 if x==1:return r'\pi t'
 if abs(x-round(x,4))<1e-8:return f'{x:g}'+r'\pi t'
 q=Fraction(float(x)).limit_denominator(240)
 return (str(q.numerator) if q.numerator>1 else '')+r'\pi t/'+str(q.denominator)
def band(x):return (dec(x) if x!=1 else '')+r'\pi'
def wt(r):
 i,t,a,b,A,d,beta,m,u,v,k,p,s=r
 tex=r'\st{一　从带边求窗参数}\noindent '
 typ={'LP':'I 型' if k%2==0 else 'II 型','BP':'I 型','IQ':'复系数解析带通','REV':'III 型','HT':'III 型' if k%2==0 else 'IV 型'}[t]
 bound=10**(-A/20)
 wo='，以通带增益 '+('3' if i==135 else '2')+' 归一化' if i==135 or t=='IQ' else ''
 tex+=tx(f'选用{typ}{wo}。按课件 09 第 35 至 37 页计算。以 π 为单位，验算的正频通带为 [{dec(a+d/2 if a else 0)}, {dec(b-d/2 if b<1 else 1)}]，'+('负频率范围均为阻带。' if t=='IQ' else '负频率部分的幅频响应与正频率部分对称。'))
 tex+=eq(r'\alpha_2='+str(A)+r'\ \mathrm{dB},\quad\delta=10^{-'+str(A)+r'/20}\simeq '+f'{bound:.8f}'+r',\quad\Delta\omega='+f'{d:g}'+r'\pi')
 tex+=eq(r'\beta='+('0.1102('+str(A)+'-8.7)' if A>50 else r'0.5842('+str(A)+r'-21)^{0.4}+0.07886('+str(A)+'-21)')+r'\simeq '+f'{beta:.6f}')
 tex+=eq(r'M\simeq{'+str(A)+r'-8\over2.285\times '+str(d)+r'\pi}='+f'{(A-8)/(2.285*d*pi):.3f}'+r'\quad\Longrightarrow\quad M_{\rm initial}='+str(m))
 tex+=r'\st{二　取整后代回频率响应}'
 if i==104:
  tex+=r'{\color{extra}\textbf{'+('实带通' if t=='BP' else '复带通')+r'}}\quad '
 tex+=tx('将估计阶数向上取整，再按滤波器类型调整阶数的奇偶性。在 262144 个等间隔频率点及通、阻带边缘处计算幅频响应，分别求出通带内幅度相对于 1 的最大偏差和阻带内的最大幅度。')
 tex+=r'\par\medskip{\centering\renewcommand{\arraystretch}{1.15}\begin{tabular*}{0.93\linewidth}{@{\extracolsep{\fill}}cccc}\hline 阶数 & 长度 & 通带误差 & 阻带误差 \\\hline '
 for M,P,S in [(m,u,v)]+([(k,p,s)] if k!=m else []):
  tex+=str(M)+' & '+str(M+1)+' & '+f'{P:.8f} & {S:.8f}'+r'\\'
 tex+=r'\hline\end{tabular*}\par}\medskip '
 why={80:'146 阶的通带误差超过千分之一。将阶数逐次增加 2，分别计算通带和阻带的最大误差。取 168 阶时，二者均满足设计要求。',81:'只要求 61 dB 的阻带衰减，74 阶的阻带峰值已经低于上限，故直接采用。',99:'若只要求阻带衰减满足指标，45 阶即可。正文同时控制通带误差，故取 47 阶，延迟 23.5 拍。',100:'52 阶的阻带峰值超限。依次验算 54、56、58、60 阶，最后取 60 阶。',103:'若只要求阻带衰减满足指标，45 阶即可。为使通带误差也低于 0.01，正文采用 47 阶。',104:'若仅规定阻带衰减，可采用 46 阶。实带通的通带误差仍大于 0.01，两路统一改为 48 阶，延迟 24 拍。'}
 tex+=tx(why.get(i,'按题目给定的阻带限制，初估设计通过验算。' if i in (79,101,102) else '初估设计已通过数值验算。'))
 tex+=r'\st{三　平移理想响应并加窗}'
 tex+=eq(r'M='+str(k)+r',\quad N='+str(k+1)+r',\quad t=n-'+f'{k/2:g}'+r',\quad w[n]=\frac{I_0\!\left(\beta\sqrt{1-(t/'+f'{k/2:g}'+r')^2}\right)}{I_0(\beta)}')
 A0=arg(a);B0=arg(b)
 num={'LP':('3' if i==135 else '')+r'\sin('+B0+')','BP':r'\sin('+B0+r')-\sin('+A0+')','HT':r'\cos('+A0+r')-\cos('+B0+')','REV':r'\cos('+B0+r')-\cos('+A0+')','IQ':'e^{j'+B0+'}-e^{j'+A0+'}'}[t]
 tex+=eq(r'h[n]=w[n]\,{'+num+r'\over '+('j' if t=='IQ' else '')+r'\pi t},\quad 0\le n\le '+str(k)+r',\quad t\ne0')
 tex+=tx('其余区间取零。'+('延迟为半整数，不会取到零分母。' if k%2 else '在中心处用极限补上 '))+('' if k%2 else '$h['+str(k//2)+']='+dec(0 if t in ['HT','REV'] else (b-a)*(3 if i==135 else 1))+'$。')
 # Keep the band edges with beta and the order, and the table with its interpretation.
 return r'\par\begin{minipage}{\linewidth}'+tex.replace(r'\st{二',r'\end{minipage}\par\begin{minipage}{\linewidth}\st{二').replace(r'\st{三',r'\end{minipage}\par\begin{minipage}{\linewidth}\st{三')+r'\end{minipage}\par'
