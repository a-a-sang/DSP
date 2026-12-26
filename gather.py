from source import *
from PIL import Image
def pic(p,w):
 s=w/p.rect.width;t=p.get_pixmap(matrix=fitz.Matrix(s,s));return Image.frombytes('RGB',(t.width,t.height),t.samples)
def sheet(L,w,cols,n):
 h=max(x.height for x in L);out=Image.new('RGB',(w*cols,h*((len(L)+cols-1)//cols)),'white')
 for i,x in enumerate(L):out.paste(x,(w*(i%cols),h*(i//cols)))
 out.save(n+'.png')
Q=[2,4,13,24,51,63,69,85,94,105,106,120]
if __name__=='__main__':
 L=[]
 for f in sorted([*ATT.rglob('第*作业*pdf'),*ATT.rglob('*ism*pdf')],key=lambda x:x.name,reverse=True):
  p=fitz.open(f);print(f.name,len(p));L.append(pic(p[0 if '作业' in f.name else 2],300))
 sheet(L,300,4,'model')
 p=fitz.open('parts.pdf')
 L=[pic(p[qs[i-1]['parts'][0]],555) for i in Q];out=Image.new('RGB',(555,sum(x.height+6 for x in L)),'white');y=0
 for x in L:out.paste(x,(0,y));y+=x.height+6
 out.save('tasks.png')
