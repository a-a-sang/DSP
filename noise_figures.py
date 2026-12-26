import json
from pathlib import Path
params=[
('0.9','-0.18','1','1'),('','0.64','1','-1'),
(r'0.8\sqrt2','-0.64','b','b'),(r'0.8\sqrt2','-0.64','1','-1'),
('0.75','','1','1'),('0.75','','1','0.5'),('0.75','-0.125','1',''),
('-0.75','-0.125','7','2.75'),('0.75','-0.125','1',''),
('0.5','-0.04','1','0.5'),None,('0.7','-0.12','1','1'),('-0.75','-0.125','1','-0.5')]
def fig(i,co):
    s=r'''\figstart
\tikzset{sum/.style={circle,draw,fill=white,inner sep=1pt},delay/.style={draw=a,fill=a!8,minimum width=9mm}}
'''
    if not co:
        s+=r'''\draw[a,->] (-1,0) node[left]{$x$}--(0,0);
\node[sum] (y) at (10,0){$+$};
\draw[a,->](y)--(11,0) node[right]{$y$};
\foreach \h/\u/\v/\m/\n in {0.7/0.9/0.36/1/3,-0.7/0.8/-0.32/2/4}{
\node[sum] (w) at (2,\h){$+$};
\draw[a,->](0,0)|-(w);
\draw[a,->](w)--(9,\h) node[midway,above]{$\times(\v)\quad {\color{purple}+e_{\n}}$}-|(y);
\draw[b,->](3,\h)--(3,2.9*\h)--(2,2.9*\h) node[midway,left,xshift=-4mm]{$\times\u\quad {\color{purple}+e_{\m}}$}--(w);
\node[delay] at (3,1.96*\h){$z^{-1}$};}'''
    else:
        s+=r'''\node[sum](w) at (0,0){$+$};
\draw[a,->](-5,0)node[left]{$x$}--(w);
\draw[a,->](w)--(2,0) node[above]{$w[n]$}--(7,0) node[midway,above]{$\times B0$};
\node[sum](y) at (7,0){$+$};\draw[a,->](y)--(8,0)node[right]{$y$};
'''.replace('B0',co[2]+(r'\ {\color{purple}+e_{f0}}' if co[2]!='1' else ''))
        for j,v in enumerate(co[:2],1):
            if j==2 and not v:break
            s+=rf'''\draw[a,->](2,{1-j})--(2,{-j});\node[delay] at (2,{.5-j}){{$z^{{-1}}$}};
'''
            if v:
                s+=rf'''\draw[b,->](2,{-j})--({-2*j},{-j}) node[pos=.59,above,fill=white,inner sep=1pt]{{$\times({v})\ {{\color{{purple}}+e_{{b{j}}}}}$}} --({-2*j},-.22);\node[sum] at ({-2*j},0){{$+$}};
'''
        if co[3]:
            s+=r'''\draw[teal!80!black,->](2,-1)--(7,-1)node[midway,above]{$\times(B1)$}--(y);'''.replace('B1)',co[3]+(')' if co[3] in ('1','-1') else r')\ {\color{purple}+e_{f1}}'))
    return s+r'''\node[below] at (current bounding box.south){原结构　{\color{a}信号与延迟}　{\color{b}反馈}　{\color{purple}非单位乘积后的舍入误差}（按题设计入）};
\figend'''
Path('diagrams11.json').write_text(json.dumps({f'11-{i}':fig(i,c) for i,c in enumerate(params,1)},ensure_ascii=False,indent=2))
