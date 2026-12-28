"""Run python compare_teacher.py /path/to/DSP-teacher-print.zip after rebuilding."""
import hashlib
from pathlib import Path
import re
import sys
from zipfile import ZipFile
import fitz

def question_text(doc):
    marks = [(title.split()[0], page - 1) for level,title,page in doc.get_toc()
             if level == 2 and re.match(r'^\d+-\d+\s',title)]
    text = [''.join(p.get_text(clip=fitz.Rect(0,0,p.rect.width,810)).split()) for p in doc]
    stops = sorted({n-1 for _,_,n in doc.get_toc()} | {len(doc)})
    return {k: ''.join(text[n:next(i for i in stops if i > n)]) for k,n in marks}

def compare(path):
    print('# 教师打印包与本地源码的比对记录\n')
    print('上传文件的 SHA-256 为',hashlib.sha256(path.read_bytes()).hexdigest()+'\n')
    print('以下页数按 PDF 物理页计。未生成表示本分支没有构建该专册的对应流程。\n')
    print('|文件|上传包|本地重建|\n|---|---:|---:|')
    with ZipFile(path) as archive:
        for item in archive.namelist():
            name=Path(item).name
            if not name.endswith('.pdf'):
                continue
            file=Path(name) if name in ('DSP-openbook.pdf','DSP-review.pdf') else Path('study')/name
            teacher=fitz.open(stream=archive.read(item),filetype='pdf')
            local=fitz.open(file) if file.exists() else None
            print(f"|{name}|{len(teacher)}|{len(local) if local else '未生成'}|")
            if name=='DSP-openbook.pdf':
                a,b=question_text(teacher),question_text(local)
    assert len(a)==135 and list(a)==list(b)
    changed=[k for k in a if a[k]!=b[k]]
    print('\n精讲本的 135 个题号及顺序相同。按书签截取每题至下一书签前，去掉页脚及空白后比较可提取文字。'
          f'{135-len(changed)} 题一致，{len(changed)} 题有差异。图像、字体与公式的视觉位置未纳入此比较。')
    print('\n有差异的题号\n\n'+'、'.join(changed))
if __name__=='__main__':
    compare(Path(sys.argv[1]))
