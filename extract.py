import fitz as f,sys,re,json
from pathlib import Path
d=f.open(sys.argv[1])
qs=[]
blocks=f.open()
for i,p in enumerate(d):
 if i<7: continue
 t=p.get_text()
 if "知识复习与补充" in t[:130]:
  h=t.splitlines()
  q=dict(title=h[3],src=i,parts=[],head=h[1],orig=(re.findall(r'原题：第\s*(\d+)',t.replace('\n','')) or [''])[0])
  qs.append(q)
 for ref,name,parent,box in p.get_xobjects():
  if parent:continue
  w,h=box[2:]
  a=blocks.new_page(width=w,height=h)
  obj=blocks.get_new_xref()
  blocks.update_object(obj,"<<>>")
  blocks.update_stream(obj,("/"+name+" Do").encode())
  a.show_pdf_page(a.rect,d,i,clip=f.Rect(0,0,w,min(h,840)))
  b=a.get_xobjects()
  page=next(x[0] for x in b if x[1]=='fullpage')
  blocks.xref_set_key(a.xref,"Resources",blocks.xref_get_key(page,"Resources")[1])
  blocks.xref_set_key(a.xref,"Contents",str(obj)+" 0 R")
  q['parts'].append(a.number)
assert len(qs)==135
print('count',len(blocks))
blocks.save('parts.pdf',garbage=4,deflate=True)
Path('index.json').write_text(json.dumps(qs,ensure_ascii=False,indent=1))
for i,q in enumerate(qs):
 print(i+1,q['head'],q['title'],*[str(int(blocks[k].rect.height))+' '+blocks[k].get_text()[:7].replace('\n','') for k in q['parts']])
