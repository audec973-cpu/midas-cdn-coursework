from cdnpages import *
from copy import deepcopy
import re,sys
def make_visible(parent,idx):
 # Materialize only native EQ fields. Every token comes from w:instrText.
 code=None
 out=[]
 fields=[]
 def add(s,orig=None,sub=False):
  if not s:return
  rr=E.Element(w('r'))
  rp0=orig.find(w('rPr'))if orig is not None else None
  if rp0 is not None:rr.append(deepcopy(rp0))
  rp=child(rr,'rPr',True)
  if orig is None:
   prop(rp,'rFonts',ascii='Times New Roman',hAnsi='Times New Roman',eastAsia='宋体',cs='Times New Roman')
   prop(rp,'sz',val=21)
  if sub:prop(rp,'vertAlign',val='subscript')
  v=E.SubElement(rr,w('t'))
  v.set('{http://www.w3.org/XML/1998/namespace}space','preserve')
  v.text=s
  out.append(rr)
 for r in list(parent):
  if r.tag!=w('r'):
   out.append(deepcopy(r));continue
  for u in r:
   if u.tag==w('rPr'):continue
   if u.tag==w('t'):
    assert code is None;add(u.text,r)
   elif u.tag==w('fldChar'):
    a=u.get(w('fldCharType'))
    if a=='begin':assert code is None;code=''
    elif a=='end':
     assert code.strip().startswith('EQ ')
     val=code.strip()[3:]
     chunks=re.split(r'\\s\\do4\(([^)]+)\)',val)
     assert '\\' not in ''.join(chunks),chunks
     for i,q in enumerate(chunks):add(q,sub=bool(i%2))
     fields.append({'code':code,'display':''.join(chunks)})
     code=None
    else:raise AssertionError(a)
   elif u.tag==w('instrText'):code+=u.text
   else:raise ValueError(u.tag)
 assert code is None
 old=wt(parent)
 for z in list(parent):parent.remove(z)
 for z in out:parent.append(z)
 remain=wt(parent)
 for v in fields:remain=remain.replace(v['display'],'',1)
 assert remain==old,(idx,remain,old)
 return {'block':idx,'native_text':old,'codes':fields,'full':wt(parent)}
def make(name='CDN_final'):
 counts=allocate()
 log=[]
 for i,a in enumerate(base):
  if a.tag!=w('p'):continue
  field=''.join(xt(a,'.//w:instrText/text()')).strip()
  if field.startswith('EQ '):log.append(make_visible(a,i))
  pp=child(a,'pPr',True)
  if i in [111,270,383,605]:rm(pp,'pageBreakBefore')
  if 141<=i<147:stick(pp)
  if i in (129,131,132,135,137,138,139,153):stick(pp)
  if i in range(117,127):
   prop(pp,'snapToGrid',val=0);prop(pp,'spacing',line=296,lineRule='exact',before=0,after=0)
  if i==115:stick(pp)
  if i in [144,145,146]:pfix(a,355,'left')
  if 591<=i<603:stick(pp)
  if i in [422,423,453,454,570,571,641,642]:stick(pp)
  if i>380 and wt(a).strip().startswith('按照《桥规》'):prop(pp,'keepLines',val=1)
  if i in range(370,377):
   assert not wt(a).strip() and not xt(a,'.//w:instrText|.//w:drawing')
   for r in xt(a,'.//w:r'):
    prop(child(r,'rPr',True),'sz',val=2)
   prop(child(pp,'rPr'),'sz',val=2);prop(pp,'spacing',lineRule='exact',line=25)
  if 154<=i<=268:
   # Keep the 115 original expressions together, with legible numbers.
   for run in xt(a,'./w:r'):
    pr=child(run,'rPr',True)
    prop(pr,'rFonts',ascii='Times New Roman',hAnsi='Times New Roman',eastAsia='宋体')
    prop(pr,'sz',val=20)
   prop(pp,'spacing',line=323,before=16,after=16,lineRule='exact')
 for ii,r in enumerate(xt(doc,'//w:tbl')[6].findall(w('tr'))):
  prop(child(r,'trPr'),'trHeight',val=730 if ii==0 else 474,hRule='atLeast')
  for run in xt(r,'.//w:r'):
   pr=child(run,'rPr',True)
   prop(pr,'sz',val=18)
  for pp1 in xt(r,'.//w:pPr'):prop(pp1,'spacing',line=266,lineRule='exact')
 out=write(src,doc,name+'.docx')
 ref=xml(raw)
 dest=xml(out);children=xt(dest,'//w:body/*')
 assert len(children)==len(base)
 for i,el in enumerate(xt(ref,'//w:body/*')):
  if i not in [r['block']for r in log]:
   assert wt(children[i])==wt(el)
 assert len(xt(dest,'//c:chart'))==95
 with ZipFile(raw) as a,ZipFile(out)as b:
  assert a.namelist()==b.namelist()
  assert all(a.read(k)==b.read(k)for k in a.namelist()if k!='word/document.xml')
 print('original fields and paragraph count',sum(len(v['codes'])for v in log),len(log))
 (p/(name+'_fields.json')).write_text(json.dumps(log,ensure_ascii=False,indent=1),'utf8')
if __name__=='__main__':make(*sys.argv[1:])

