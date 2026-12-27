"""Reflow the answer sources and recover embedded figures from the original vector editions."""
from pathlib import Path
import re,fitz,subprocess
from windows import results
from window_details import wt

def tidy(s):
    return re.sub(r'\\citep\{[^}]*\}',r'\\par ',s).replace(r'\textbf{复习}\quad','').replace('按课件 09 第 35 至 37 页计算。','').replace('按课件从','从').replace('课件第 06 讲第 9 页','课堂例题').replace('课件 09 第 35 至 37 页','窗函数公式').replace('另解','法二')

def artwork(chapters,tmp):
    images={}
    i=0
    for chapter in chapters:
        for _,title,n in chapter.get_toc():
            i+=1
            if 106<=i<=118: continue
            for x in chapter[n-1].get_image_info(xrefs=True):
                w=x['width']
                if w not in [1399,1381,1350,2055,2339,2142]: continue
                name={2055:'fold',2339:'window',2142:'near'}.get(w,f'plot{i}')+'.png'
                fitz.Pixmap(chapter,x['xref']).save(tmp/name)
                if i!=38:
                    images[i]=r'\par{\centering\includegraphics[width='+('435' if w==1381 else '478')+'bp]{'+name+r'}\par}'
            g=Path(f'edition/g{i}.tex')
            if g.exists():images[i]=images.get(i,'')+'\n'+g.read_text()
    assert all((tmp/name).exists() for name in ['fold.png','window.png','near.png'])
    assert all(i in images for i in [28,29,30,67,68,90,91,119,122,123,125,127,128,129,130,131,133,134,135])
    return images

def arrange(i,s):
    # Method order and all reasoning live in the exercise source.
    s=tidy(s)
    assert len(re.findall(r'\\one\b',s))==1, i
    if not re.search(r'\\two\b',s):
        assert not re.search(r'\\three\b',s),i
        s=s.replace(r'\one',r'\solved',1)
    return s.replace(r'\textbf{（',r'\textbf{\color{a}（')

def render(chapters,tmp,boxes,knowledge,charts,deep):
    pre=Path('round.tex').read_text().split('记 $W_{2N}')[0]
    pre=pre.replace('paperwidth=510bp,paperheight=1300bp,margin=10bp','a4paper,left=52.64bp,right=52.64bp,top=39bp,bottom=39bp').replace(r'\usepackage{fontspec',r'\usepackage{needspace,fontspec')
    pre+=r'''
\definecolor{second}{HTML}{006A62}
\definecolor{third}{HTML}{006A62}
\definecolor{variant}{HTML}{175683}
\definecolor{note}{HTML}{175683}
\raggedbottom\sloppy\emergencystretch=50pt
\clubpenalty=10000\widowpenalty=10000\displaywidowpenalty=10000
\newcommand{\X}{X(e^{j\omega})}
\newcommand{\Hh}{H(e^{j\omega})}
\definecolor{ink}{HTML}{000000}
\definecolor{seagreen}{HTML}{175683}
\newcommand{\st}[1]{\par\smallskip}
\newsavebox{\tempbox}
\newcommand{\eq}[1]{\par\smallskip\begingroup\setbox\tempbox=\hbox{$\displaystyle #1$}\centering
\ifdim\wd\tempbox>488bp\resizebox{488bp}{!}{\usebox{\tempbox}}\else\usebox{\tempbox}\fi\par\endgroup\smallskip}
\newcommand{\methodroom}{35bp}
\newcommand{\solved}{\par\Needspace{\methodroom}{\color{second}\bfseries 解}\quad}
\renewcommand{\one}{\par\Needspace{\methodroom}{\color{second}\bfseries 法一：快解}\quad}
\renewcommand{\two}{\par\Needspace{\methodroom}{\color{second}\bfseries 法二}\quad}
\renewcommand{\three}{\par\Needspace{\methodroom}{\color{third}\bfseries 法三}\quad}
'''
    images=artwork(chapters,tmp)
    windows={}
    for row in results():windows[row[0]]=windows.get(row[0],'')+r'\par '+tidy(wt(row))
    thirds={}
    for f in ('angles3','angles4','focus','views'):
        for block in re.split(r'\\(?:newpage|medskip)',Path(f+'.tex').read_text()):
            m=re.match(r'\\textbf\{(\d+-\d+)　法三　([^}]+)\}',block.strip())
            thirds[m[1]]=r'\three \textbf{'+m[2]+r'}\quad '+block.strip()[m.end():].strip()
    assert len(thirds)==15
    parts=[pre+r'\setlength\parskip{1.8pt}\fontsize{10.5}{15.6}\selectfont']
    titles=[t for d in chapters for _,t,n in d.get_toc()]
    for i,title in enumerate(titles,1):
        code=title.split()[0]
        h=boxes[code][1].height*493/boxes[code][1].width
        s=arrange(i,Path(f'edition/{i}.tex').read_text())
        s=re.sub(r'\\textbf\{\\color\{a\}(（\d）)\}\\one ',lambda m:r'\par\Needspace{65bp}\textbf{\color{a}'+m[1]+r'}\quad{\color{second}\bfseries 法一：快解}\quad ',s)
        # Keep the solution sequence together, with diagrams and extensions after it.
        if code in thirds:
            s+='\n'+thirds[code]
        if i in images:
            if i==28: # The first solution explicitly introduces the matrix diagram.
                s=s.replace(r'\two ','\n'+images[i]+'\n'+r'\two ',1)
            else:
                s+='\n'+images[i]+'\n'
        # Tighten only paragraph and display gaps where a few lines spill over.
        compact={2,4,8,10,12,13,15,18,19,23,31,32,33,35,36,37,67,68,91,113,118,123,126}

        reserve=(r'\fontsize{10.5}{14.5}\selectfont\parskip=1pt\abovedisplayskip=3pt\belowdisplayskip=3pt\abovedisplayshortskip=2pt\belowdisplayshortskip=2pt' if i in compact else '')
        if i in (2,12,31,32,33,35,123,126):
            reserve+=r'\fontsize{10.5}{14}\selectfont\parskip=0pt\enlargethispage{6bp}'
        if i in (12,32,123,126):
            reserve+=r'\let\smallskip\relax\abovedisplayskip=2pt\belowdisplayskip=2pt'

        if i in {10,15,18,21,48,78,113,120,122}:
            reserve+=r'\fontsize{10.5}{14.2}\selectfont\parskip=1pt\abovedisplayskip=3pt\belowdisplayskip=3pt\abovedisplayshortskip=2pt\belowdisplayshortskip=2pt\let\smallskip\relax'
        if i in {15,18,120,122}:
            reserve+=r'\parskip=0pt\abovedisplayskip=2pt\belowdisplayskip=2pt\enlargethispage{5bp}'
        if i in {27,109,117,131}:
            reserve+=r'\renewcommand{\methodroom}{96bp}'
        if i in {2,8,23,31,32,35,41,48,67,68,105,115,118,130}:
            reserve+=r'\fontsize{10.5}{14.3}\selectfont\parskip=.7pt\abovedisplayskip=2pt\belowdisplayskip=2pt\abovedisplayshortskip=1pt\belowdisplayshortskip=1pt'
        s=re.sub(r'第(\d{2,3})题',lambda m:'第 '+titles[int(m[1])-1].split()[0]+' 题',s)
        if i in (31,32,35):
            reserve+=r'\let\smallskip\relax\parskip=0pt'
        if i in (116,118):
            reserve+=r'\fontsize{10.5}{14.6}\selectfont\parskip=1pt\abovedisplayskip=3pt\belowdisplayskip=3pt'
        if i in (123,126):
            s=s.replace(r'\two ',r'\par\Needspace{275bp}\two ',1)
        if i==116:
            s=s.replace(r'\textbf{\color{a}（4）}',r'\par\Needspace{410bp}\textbf{\color{a}（4）}',1)
        if i==118:
            deep[code]=deep[code].replace(r'\par\Needspace{30bp}',r'\par\Needspace{80bp}')
        parts.extend([r'\clearpage\begingroup\label{q'+str(i)+r'}\vspace*{'+str(h+1)+'bp}',reserve,r'\par '+knowledge[i-1],r'\par '+charts.get(code,''),r'\par '+s,windows.get(i,''),r'\par\Needspace{'+('230' if i==118 else '240' if i==113 else '44')+r'bp}{\color{note}\textbf{进一步讨论　'+code+r'}}\quad '+deep[code],r'\par\endgroup'])
    parts.append(r'\end{document}')
    (tmp/'body.tex').write_text('\n'.join(parts))
    subprocess.run(['xelatex','-no-shell-escape','-interaction=nonstopmode','-halt-on-error','body.tex'],cwd=tmp,stdout=subprocess.DEVNULL,check=True)
    log=(tmp/'body.log').read_text()
    errors=re.findall(r'(?:Missing character|Overfull).*',log)
    assert not errors,errors[:10]
    d=fitz.open(tmp/'body.pdf')
    starts=[int(n)-1 for n in re.findall(r'\\newlabel\{q\d+\}\{\{.*?\}\{(\d+)\}',(tmp/'body.aux').read_text())]
    assert len(starts)==135
    return d,starts+[len(d)]
