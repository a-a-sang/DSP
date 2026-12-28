"""Reflow the answer sources and recover embedded figures from the original vector editions."""
from pathlib import Path
import re,fitz,subprocess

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
    assert s.count(r'\pivot{') == 1, i
    s=tidy(s)
    assert len(re.findall(r'\\one\b',s))==1, i
    if not re.search(r'\\two\b',s):
        assert not re.search(r'\\three\b',s),i
        s=s.replace(r'\one',r'\solved',1)
    return s.replace(r'\textbf{（',r'\textbf{\color{a}（')

def render(chapters,tmp,boxes,charts):
    pre=Path('round.tex').read_text().split('记 $W_{2N}')[0]
    pre=pre.replace('paperwidth=510bp,paperheight=1300bp,margin=10bp','a4paper,left=52.64bp,right=52.64bp,top=39bp,bottom=39bp').replace(r'\usepackage{fontspec',r'\usepackage{needspace,fontspec')
    pre+=r'''
\definecolor{second}{HTML}{006A62}
\definecolor{third}{HTML}{006A62}
\definecolor{hintblue}{HTML}{409BCB}
\definecolor{pivotred}{HTML}{BE2026}
\newcommand{\pivot}[1]{{\color{pivotred}#1}}
\colorlet{extra}{black}
\colorlet{variant}{extra}
\colorlet{note}{extra}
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
\newcommand{\method}[1]{\par\Needspace{67bp}{\color{second}\bfseries #1\par}\nobreak\ignorespaces}
\newcommand{\solved}{\method{解}}
\renewcommand{\one}{\method{法一：快解}}
\renewcommand{\two}{\method{法二}}
\renewcommand{\three}{\method{法三}}
'''
    from worked import load
    hints, variants = load()
    images=artwork(chapters,tmp)
    # These questions now contain their own diagrams next to the derivation.
    for number in (119, 133, 134):
        images.pop(number, None)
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
        # Keep subquestion numbers with the method, without sharing the first line of reasoning.
        s=re.sub(r'\\textbf\{\\color\{a\}(（\d）)\}\\one\b',r'\\one \\textbf{\\color{a}\1}\\quad ',s)
        mark=r'\one' if r'\two' in s else r'\solved'
        if code in thirds and mark==r'\one' and r'\three' not in s:
            s+='\n'+thirds[code]
        if i in images:
            figure = '\n'+images[i]+'\n'
            if i==30:
                figure=figure.replace('478bp','389bp')
            if i==131:
                figure=figure.replace('478bp','448bp')
            if i in (5,22,28,29,30,123,131,135) and r'\two' in s:
                s=s.replace(r'\two',figure+r'\two',1)
            elif i==11:
                s=s.replace(mark,figure+mark,1)
            else:
                s+=figure
        s=re.sub(r'第(\d{2,3})题',lambda m:'第 '+titles[int(m[1])-1].split()[0]+' 题',s)
        intro, method, answer = s.partition(mark)
        assert method, code
        parts.extend([
            r'\clearpage\begingroup\label{q'+str(i)+r'}\vspace*{'+str(h+1)+'bp}',
            # Tighten only inter-line and display spacing when a short comparison
            # would otherwise occupy a separate sheet. Keep the original type size.
            (r'\fontsize{10.5}{14.4}\selectfont\parskip=1pt\abovedisplayskip=3pt'
             r'\belowdisplayskip=3pt\abovedisplayshortskip=2pt\belowdisplayshortskip=2pt'
             if i in (30,31,80,100,102,118,120,123,131) else ''),
            r'\par{\color{hintblue}\textbf{提示　'+code+r'}\quad '+hints[code]+r'\par}',
            r'\par '+charts.get(code,''),
            intro, method+answer,
            r'\par\smallskip\noindent\begin{minipage}{\linewidth}\textbf{变式　'
            +code+r'}\quad '+variants[code]+r'\end{minipage}\par\endgroup'])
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
