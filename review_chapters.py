"""从 lessons.txt 生成独立章首复习稿。运行 python review_chapters.py。"""
from pathlib import Path
import os
import subprocess
import fitz

names = '从连续到离散|离散时间傅里叶变换 DTFT|离散傅里叶变换 DFT|快速傅里叶变换 FFT 及应用|滑动 DFT|LTI 系统分析|线性相位与 FIR 设计|IIR 设计与实现|希尔伯特变换|随机信号与谱因子|有限字长效应|多采样率信号处理'.split('|')
cache = Path('cache/chapters').resolve()
cache.mkdir(parents=True, exist_ok=True)
os.environ.update(XDG_CACHE_HOME=str(cache), TEXMFVAR=str(cache/'texmf'))
tex = [r"""\documentclass[a4paper]{article}
\usepackage[left=52.64bp,right=52.64bp,top=39bp,bottom=39bp]{geometry}
\usepackage{fontspec,amsmath,amssymb,tikz,graphicx}
\setmainfont{Noto Serif CJK SC}
\XeTeXlinebreaklocale "zh"
\XeTeXlinebreakskip=0pt plus 1pt
\pagestyle{empty}
\setlength\parindent{0pt}
\definecolor{extra}{HTML}{603C80}\definecolor{sea}{HTML}{175683}
\definecolor{second}{HTML}{006A62}\definecolor{rust}{HTML}{A54118}
\begin{document}
\fontsize{10.5}{16.5}\selectfont
\setlength\parskip{3pt}
\sloppy\emergencystretch=50pt
\abovedisplayskip=5pt \belowdisplayskip=5pt
\newsavebox{\formula}
\newcommand{\eq}[1]{\par\begingroup\setbox\formula=\hbox{$\displaystyle #1$}\centering
\ifdim\wd\formula>\linewidth\resizebox{\linewidth}{!}{\usebox{\formula}}\else\usebox{\formula}\fi\par\endgroup}
"""]
titles = []

def heading(title):
    titles.append(title)
    tex.append(r'\clearpage{\fontsize{21}{28}\selectfont\bfseries\color{sea}' + title + r'\par}\medskip')

def example(filename, title):
    heading(title)
    tex.append(r'{\color{extra}\input{supplements/' + filename + r'.tex}\par}')

for line in Path('lessons.txt').read_text().splitlines():
    if not line.startswith('#') and n <= 3:
        if line.startswith('%'):
            tex.append(r'\input{supplements/formula'+str(n)+'.tex}')
            if n==3:
                example('views','03　从八点谱到奇频投影')
        continue
    if line.startswith('#'):
        n = int(line[1:])
        part = 1
    elif line == '!':
        tex.append(r'\input{supplements/4.tex}')
        example('butterfly', '04　八点蝶形与输出次序')
        example('convolution', '04　线性卷积与循环卷积')
        example('product', '04　从多项式到频域相乘')
        example('ola', '04　重叠相加法')
        example('ols', '04　重叠保留法')
        example('count', '04　第 4-13、4-17 题的末块')
        example('lengths', '04　第 4-12、4-16 题的补零与重叠')
        part += 1
    elif line.startswith('@'):
        tex.append(r'\eq{' + line[1:] + '}')
        continue
    elif line.startswith('%'):
        suffix = '4b' if n == 4 else str(n)
        tex.append(r'\input{supplements/' + suffix + '.tex}')
        if n == 4:
            example('spectra', '04　实余弦的两支频谱')
            example('variants', '04　DFT 与 FFT 常见考法对照')
        if n == 11:
            example('noise', '11　直接 II 型的舍入误差')
        continue
    else:
        tex.append(line + r'\par')
        continue
    title = f'{n:02}　{names[n-1]}' + ('　续' if part > 1 else '')
    heading(title + ('　常用公式与技巧' if n<=3 else ''))
tex.append(r'\end{document}')
src = cache/'chapters.tex'
src.write_text('\n'.join(tex))
subprocess.run(['xelatex','-interaction=nonstopmode','-halt-on-error',f'-output-directory={cache}',str(src)],check=True)
doc = fitz.open(cache/'chapters.pdf')
assert len(doc) == len(titles), [p.get_text()[:18] for p in doc]
doc.set_toc([[1,t,i] for i,t in enumerate(titles,1)])
doc.set_metadata({'title':'数字信号处理 · 十二章复习与推导'})
from study.folios import number
number(doc)
doc.save('DSP-review.pdf',garbage=4,deflate=True)
