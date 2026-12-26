from pathlib import Path
def art(i,t):
 Path(f'edition/g{i}.tex').write_text('\n\\figstart\n'+t+'\n\\figend\n')
art(3,r'''
\foreach \y/\fs in {1.55/4.5,0/5}{
\draw[->](-.8,\y)--(11,\y)node[right]{$f\;(\mathrm{kHz})$};
\node[left]at(-.85,\y+.35){$f_s=\fs$};
\draw[thick,a](0,\y)rectangle(4,\y+.48);
\draw[thick,b,dashed]({4*\fs-16},\y+.05)rectangle({4*\fs-12},\y+.61);
\foreach \x/\v in {0/3,2/4,4/5,6/6,8/7}{\draw(\x,\y)--++(0,-.08)node[below]{$\v$};}}
\node at(6.6,2.48){负频带右移 $2f_s$};
\node at(1,2.48){原正频带};
\fill[b,opacity=.18](2,1.55)rectangle(4,2.03);
\node at (9.28,1.91){重叠 $1$ kHz};
\node at (9.32,.36){仅端点相接};
''')
art(5,r'''
\draw[->](-2.1,0)--(2.1,0)node[right]{$\Re$};
\draw[->](0,-1.58)--(0,1.62)node[above]{$\Im$};
\draw[dashed,gray](0,0)circle(1.22);
\foreach \n in {0,...,5}{\draw[a,->,thick](0,0)--({-60*\n}:1.22);
\node at({-60*\n}:1.65){$\n$};}
\node[align=left,anchor=west]at(3.2,0){箭头表示 $e^{-jn\pi/3}$，数字表示 $n\bmod 6$。\\[4pt]$0,3$ 反向，权值为 $5-(-5)=10$。\\$1,4$ 反向，权值为 $-3-4=-7$。\\$2,5$ 反向，权值为 $3-(-2)=5$。};
''')
art(8,r'''
\foreach \y/\u in {3.35/{x[n-2]},1.65/{x[-n-2]},0/{y[n]}}{
\draw[->](-3.6,\y)--(3.65,\y)node[right]{$n$};
\node[left]at(-3.75,\y){$\u$};}
\foreach \n/\x/\z in {-3/0/-2,-2/0/-1,-1/1/1,0/2/2,1/1/1,2/-1/0,3/-2/0}{
\draw[a,thick](\n,3.35)--++(0,{.32*\x})node[circle,fill,inner sep=1.3pt]{};
\draw[b,thick](\n,1.65)--++(0,{.32*\z})node[circle,fill,inner sep=1.3pt]{};
\draw[thick](\n,0)--++(0,{.16*(\x+\z)})node[circle,fill,inner sep=1.3pt]{};
\node at(\n,-.69){$\n$};}
\node[right]at(4.2,.14){逐列取平均};
''')
art(10,r'''
\foreach \n/\v in {0/2,1/{1+j},2/0,3/{1-j}}{
\node at(2*\n,0){$X[\n]$};\node at(2*\n,-.6){$\v$};}
\draw[a,<->] (2,.26) to[bend left=26] (6,.26);
\node[above] at (4,.8){共轭};
\foreach \n in {0,4}{\node[below]at(\n,-.94){自配对};}
''')
art(11,r'''
\foreach \y/\t in {2/{末尾补零},1/{中间插零},0/{相邻重复}}{
\node[left]at(-.55,\y){\t};
\foreach \i in {0,...,7}{\draw[gray](\i-.46,\y-.31)rectangle(\i+.46,\y+.31);}}
\foreach \i/\t in {0/a,1/b,2/c,3/d}{
\node at(\i,2){$\t$};\node[gray]at(\i+4,2){$0$};
\node at(2*\i,1){$\t$};\node[gray]at(2*\i+1,1){$0$};
\node at(2*\i,0){$\t$};\node[a]at(2*\i+1,0){$\t$};}
''')
art(12,r'''
\foreach \x/\u/\v in {0/2/30,2.3/6/26,4.6/20/12,6.9/7/25,9.2/16/16}{
\node[draw=b]at(\x,1.2){$\u$};\draw[<->](\x,.91)--(\x,.3);\node at(\x,0){$\v$};}
\node[left]at(-.6,1.2){缺失};\node[left]at(-.6,0){共轭位置};
\draw[a](0,-.42)--(4.6,-.42)node[midway,below]{可恢复};
\node[below]at(6.9,-.42){成对丢失};\node[below]at(9.2,-.42){仅知为实};
''')
art(18,r'''
\foreach \y/\u/\v/\t in {0/0/31/{0\le n\le31},1/0/7/{c[n+32]},1/29/31/{c[n-32]}}{
\draw[thick,a](.35*\u,\y)rectangle(.35*\v+.35,\y+.46);
\node[above]at(.175*\u+.175*\v+.175,\y+.46){$\t$};}
\fill[b,opacity=.22](0,0)rectangle(2.8,.46);
\fill[b,opacity=.22](10.15,0)rectangle(11.2,.46);
\foreach \x/\n in {0/0,2.8/8,9.8/28,10.85/31}{\node[below]at(\x+.175,0){$\n$};}
\node at(6.47,.22){不受折叠影响};
''')
for i,n in [(20,47),(22,23),(34,24)]:
 art(i,r'''
\foreach \i/\v in {'''+','.join(str(j)+'/'+str(v) for j,v in enumerate(format(n,'07b')))+r'''}{
\node[draw,minimum size=.68cm]at(\i,1){$\v$};
\ifnum\i=0\node[draw,fill=b!15,minimum size=.68cm]at(\i,0){$1$};\else\node[draw,minimum size=.68cm]at(\i,0){$\v$};\fi}
\node[left]at(-.55,1){$'''+str(n)+r'''$};\node[left]at(-.55,0){$'''+str(n+64)+r'''$};
\node[right]at(6.63,.5){低六位相同};
''')
for i,L,M in [(31,160,97),(32,80,49),(35,100,80)]:
 a=4*(M-1)/L
 art(i,rf'''
\draw[a,thick](0,1)rectangle({4+a},1.56);
\draw[b,thick](4,0)rectangle({8+a},.56);
\fill[gray,opacity=.17](4,0)rectangle({4+a},1.56);
\node at(2,1.28){{第 $r$ 段}};
\node at({6+a},.28){{第 $r+1$ 段}};
\draw[<->](0,.65)--(4,.65)node[midway,below]{{$L={L}$}};
\draw[<->](4,1.9)--({4+a},1.9)node[midway,above]{{重合 {M-1} 点}};
''')
