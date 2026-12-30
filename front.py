from pathlib import Path
from zipfile import ZipFile
import shutil,hashlib,os,sys
from lxml import etree as E
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
p=Path.cwd()
raw=p/'CDN.docx'
ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','c':'http://schemas.openxmlformats.org/drawingml/2006/chart'}
def xml(f): return E.fromstring(ZipFile(f).read('word/document.xml'))
def xt(el,path):return el.xpath(path,namespaces=ns)
def wt(el):return ''.join(xt(el,'.//w:t/text()'))
import re
def w(k):return '{'+ns['w']+'}'+k
def child(n,k,first=False):
 e=n.find(w(k))
 if e is None:
  e=E.Element(w(k))
  if first:n.insert(0,e)
  else:n.append(e)
 return e
def prop(n,k,**attrs):
 e=child(n,k)
 for a,b in attrs.items():e.set(w(a),str(b))
 return e
def rm(n,tag):
 for e in n.findall(w(tag)):n.remove(e)
def pfix(p1,line,align=None,before=0,after=0):
 a=child(p1,'pPr',True)
 rm(a,'spacing')
 prop(a,'snapToGrid',val=0)
 prop(a,'spacing',line=line,lineRule='exact',before=before,after=after)
 if align:prop(a,'jc',val=align)
 return a
def write(source,doc,filename):
 with ZipFile(source)as z, ZipFile(p/filename,'w')as t:
  for k in z.infolist():
   b=z.read(k.filename)
   if k.filename=='word/document.xml':b=E.tostring(doc,encoding='UTF-8',standalone=True,xml_declaration=True)
   t.writestr(k,b)
 assert not ZipFile(p/filename).testzip()
 return p/filename
def fontpara(a,font=None,size=None):
 for r in xt(a,'.//w:r'):
  pr=child(r,'rPr',True)
  if font:prop(pr,'rFonts',eastAsia=font)
  if size is not None:prop(pr,'sz',val=size)
