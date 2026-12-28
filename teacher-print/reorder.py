"""python reorder.py DSP-teacher-print.zip   (PyMuPDF, numpy, fonttools, Liberation Serif)"""
from pathlib import Path
import fitz, re, sys, csv, zipfile, hashlib, io
from collections import defaultdict,Counter
import numpy as np
from fontTools import subset

# Key is the original page BEFORE which the listed whole pages are inserted.
before={
25:[227,265],26:[272],27:[283],28:[228],
29:[266],30:[231],33:[284],
36:[280],39:[287],40:[232],42:[234],47:[288],
50:[267],52:[254],56:[289],65:[275],71:[235],76:[290],78:[268],
81:[229],84:[291],86:[230],92:[292],96:[276],97:[260],
99:[293],100:[273],101:[255],107:[285],109:[236,237],116:[278],
117:[269,240],120:[233],121:[295],124:[294],126:[264],127:[262,241,242],129:[296],
132:[281],133:[238],139:[239],143:[270],147:[256],151:[243,244],158:[297,245],
160:[286],161:[261],162:[279],163:[274],166:[298],168:[257],174:[246],
176:[259,301],178:[247],180:[299],183:[258],185:[249],191:[248,300],197:[282,277],
198:[271,250],201:[302],208:[303],209:[263],215:[304],217:[251],220:[252],
222:[305],224:[253]}
order=[i for n in range(1,227) for i in before.get(n,[])+[n]]
assert sorted(order)==list(range(1,306)),set(range(1,306))-set(order)
new={n:i for i,n in enumerate(order,1)}
z=zipfile.ZipFile(sys.argv[1])
item=max(z.infolist(),key=lambda x:x.file_size)
assert item.filename.endswith('/DSP-print.pdf')
source=z.read(item)
print(hashlib.sha256(source).hexdigest())
d=fitz.open(stream=source,filetype='pdf')
assert len(d)==305
toc=d.get_toc()
titles=defaultdict(list)
for level,title,n in toc:
    if n<227 or level>1:titles[n].append((level,title))
assert all(i in titles for i in before)
links={p.number+1:p.get_links() for p in d}
assert all(l['kind']==1 and 0<=l['page']<305 for row in links.values() for l in row)
font=subset.load_font('/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf',subset.Options())
sub=subset.Subsetter()
sub.populate(text='0123456789')
sub.subset(font)
buf=io.BytesIO()
font.save(buf)
digits=buf.getvalue()
masks=defaultdict(list)
for n,row in links.items():
    p=d[n-1]
    for link in row:p.delete_link(link)
    if n>1:
        refs=[r for r in p.get_contents() if d.xref_stream(r).startswith(b'% DSP folio')]
        assert len(refs)==1
        d.update_stream(refs[0],b'')
    if n not in [2,3,4,227,272,273,274]:continue
    edits=[]
    for block in p.get_text('rawdict',flags=0)['blocks']:
        for line in block['lines']:
            for s in line['spans']:
                chars=s['chars']
                text=''.join(c['c'] for c in chars)
                x,y=s['origin']
                if n<5 and x>510 and text.isdigit():matches=[(0,len(chars),int(text))]
                elif n<5 and x==387 and text.isdigit():matches=[(0,len(chars),int(text))]
                elif n==227 and x>460 and text.isdigit():
                    matches=[(0,len(chars),226+int(text))]
                elif n>=272 and x>400:
                    matches=[(*m.span(1),int(m[1])) for m in re.finditer(r'（(\d+)）',text)]
                else:continue
                for a,b,target in matches:
                    assert target-1 in {l['page'] for l in row},(n,text,target)
                    box=fitz.Rect(chars[a]['bbox'])|fitz.Rect(chars[b-1]['bbox'])
                    p.add_redact_annot(box+(1,2,-1,-1),fill=False)
                    edits.append((box,y,str(new[target]),s['size'],fitz.sRGB_to_pdf(s['color'])))
    assert len(edits)==(46 if n<5 else len(row)),(n,len(edits))
    p.apply_redactions(images=0,graphics=0)
    p.insert_font(fontname='FolioDigits',fontbuffer=digits)
    for box,y,val,size,color in edits:
        header=box.y0<45
        width=len(val)*size*(.556 if header else .50)
        scale=min(1,(box.width+3)/width) if n>=272 else 1
        left=box.x0 if header else (box.x0+box.x1-width*scale)/2 if n>=272 else box.x1-width
        pt=fitz.Point(left,y)
        p.insert_text(pt,val,fontname='helv' if header else 'FolioDigits',fontsize=size,
                      color=color,morph=(pt,fitz.Matrix(scale,1)))
        masks[n].append((min(left,box.x0)-1,box.y0-1,max(left+width*scale,box.x1)+1,box.y1+1))
d.select([n-1 for n in order])
topics=dict(enumerate(Path('topics.txt').read_text().splitlines(),227))
assert len(set(topics.values()))==len(topics)==79
labels={n:'专题总结：'+s for n,s in topics.items()}
face=subset.load_font('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',subset.Options(font_number=2))
sub=subset.Subsetter(options=subset.Options(retain_gids=True))
sub.populate(text=''.join(labels.values()))
sub.subset(face)
buffer=io.BytesIO()
face.save(buffer)
label_font=fitz.Font(fontbuffer=buffer.getvalue())
for n,label in labels.items():
    assert label_font.text_length(label,fontsize=12)<485
    titles[n]=[(1 if n==227 else 2,label)]
bookmarks=[]
for i,n in enumerate(order):
    p=d[i]
    if i:
        num=str(i+1)
        p.insert_text(((p.rect.width-fitz.get_text_length(num,fontsize=10))/2,p.rect.height-17),
                      num,fontsize=10,color=(.19,.28,.36))
    for l in links[n]:
        p.insert_link({'kind':1,'from':l['from'],'page':new[l['page']+1]-1,'to':l['to'],'zoom':l['zoom']})
    if n in labels:
        writer=fitz.TextWriter(p.rect)
        writer.append((52.64,26),labels[n],font=label_font,fontsize=12)
        writer.write_text(p,color=(.03,.32,.39))
        masks[n].append((50,10,540,32))
    for lv,t in titles.get(n,[]):
        bookmarks.append([lv,t,i+1])
d.set_toc(bookmarks,collapse=1)
out='DSP-teacher-interleaved.pdf'
d.save(out,garbage=4,deflate=True)
# Compare original and output after masking the new running titles and replaced page numbers.
orig=fitz.open(stream=source,filetype='pdf')
final=fitz.open(out)
assert len(final)==len(orig)
assert final.get_toc()==bookmarks
for i,n in enumerate(order):
    p=final[i]
    if n in labels:
        assert labels[n] in p.get_text(),(n,p.get_text()[-70:])
        assert orig[n-1].get_pixmap(clip=(0,0,595,35)).is_unicolor
    assert Counter((l['page'],tuple(round(x,1) for x in l['from'])) for l in p.get_links())==Counter(
        (new[l['page']+1]-1,tuple(round(x,1) for x in l['from'])) for l in links[n]),n
    nums=[w[4] for w in p.get_text('words') if w[1]>812 and abs((w[0]+w[2])/2-p.rect.width/2)<9]
    assert nums==([str(i+1)] if i else []),(n,nums)
    def render(pg):
        pix=pg.get_pixmap(matrix=fitz.Matrix(2,2),alpha=False)
        arr=np.frombuffer(pix.samples,dtype=np.uint8).reshape(pix.height,pix.width,3).copy()
        for x,y,r,b in masks[n]+[(280,813,315,832)]:
            arr[int(y*2):int(b*2+1),int(x*2):int(r*2+1)]=0
        return arr
    diff=np.any(render(orig[n-1])!=render(p),axis=2)
    if diff.any():
        yy,xx=np.where(diff)
        raise ValueError((n,len(xx),xx.min(),xx.max(),yy.min(),yy.max()))
print('All 305 pages verified',sum(map(len,links.values())),'links')
with open('page-map.csv','w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['新页码','原页码','类型','书签'])
    for n in order:w.writerow([new[n],n,'穿插专题' if n>=227 else '原书',' / '.join(t for lv,t in titles.get(n,[]))])
original_index=z.read(item.filename.rsplit('/',1)[0]+'/INDEX.md').decode('utf-8-sig')
def change(m):
    return f'{m[1]} | {new[int(m[2])]} | {new[int(m[3])]} |'
idx,num=re.subn(r'^(\d+-\d+) \| (\d+) \| (\d+) \|',change,original_index,flags=re.M)
assert num==135,num
Path('INDEX.md').write_text(idx.replace('DSP-transforms.pdf',out).replace('合订本','穿插版').replace('# 135 题检索','# 135 题检索 · 教师打印包穿插版'))

index=['# 79 页专题总结目录','', '[下载穿插版](https://raw.githubusercontent.com/a-a-sang/DSP/main/teacher-print/DSP-teacher-interleaved.pdf) · [按题号检索](INDEX.md)','', '新版页码 | 专题总结 | 原页码','---:|---|---:']
for n in order:
    if n in topics:
        index.append(f'{new[n]} | {topics[n]} | {n}')
Path('TOPICS.md').write_text('\n'.join(index)+'\n')
