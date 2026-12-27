import fitz, re, numpy as np
from pathlib import Path
def questions():
    pdf=fitz.open(Path(__file__).parent/'archive/open-book-252/DSP_纯题目版_修订.pdf')
    rects={}
    c=0
    for p in list(pdf)[2:]:
        starts=sorted((y,int(s[:-1])) for x,y,_,_,s,*_ in p.get_text('words') if x<78 and re.fullmatch(r'\d+\.',s))
        if starts[0][1]==1:c+=1
        pix=p.get_pixmap(colorspace=fitz.csGRAY)
        ink=np.frombuffer(pix.samples,np.uint8).reshape(pix.height,-1)<250
        rows=np.where(ink.any(axis=1))[0]
        for j,(y,n) in enumerate(starts):
            end=starts[j+1][0]-10 if j+1<len(starts) else 790
            r=rows[(rows>y-9)&(rows<end)]
            gaps=np.where(np.diff(r)>77)[0]
            if len(gaps):r=r[:gaps[0]+1]
            cols=np.where(ink[r].any(axis=0))[0]
            # Preserve the original scale, expanding only for ink near the margin.
            left=min(34,int(cols[0])-5)
            right=max(562,int(cols[-1])+6)
            rects[f'{c}-{n}']=(p.number,fitz.Rect(left,r[0]-4,right,r[-1]+4))
    assert len(rects)==135
    return pdf,rects
if __name__=='__main__':
    import openbook,difflib
    pdf,rects=questions()
    for d in openbook.chapters:
        for _,t,k in d.get_toc():
            p=d[k-1];q=fitz.Rect(p.get_xobjects()[0][3])*p.transformation_matrix
            i,r=rects[t.split()[0]]
            a,b=[''.join(s.split()) for s in (p.get_text(clip=q),pdf[i].get_text(clip=r))]
            if a!=b or abs(q.height/.952-r.height)>10:print(t.split()[0],round(q.height/.952),round(r.height),round(difflib.SequenceMatcher(None,a,b).ratio(),2),a[:12],b[:12])
