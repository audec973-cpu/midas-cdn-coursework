from front import *
import json
src=raw
doc=xml(raw)
base=xt(doc,'//w:body/*')
def join(a):
 return [''.join(el.itertext()) for el in xt(a,'//w:t|//w:instrText')]
def stick(pp):
 prop(pp,'keepNext',val=1)
 prop(pp,'keepLines',val=1)
def exactline(par,h,b=0,a=0):
 return pfix(par,h,None,b,a)
def table(t,idx):
 # Total width remains within the original text area. All values are from the native export.
 wide=[
 [45,53,53,43,46,46,44,44,44,44],
 [70,71,66,70,63,63,66],
 [49,52,51,51,45,40,47,42,41,43],
 [74,81,70,71,71,71],
 [64,231,127],
 [52,61,55,59,63,57,57,57],
 [51,37,35,33,32,37,38,41,37,37,38,40]
 ][idx]
 w0=[int(a*20)for a in wide]
 assert sum(w0)<9639
 tp=child(t,'tblPr',True)
 prop(tp,'tblW',w=sum(w0),type='dxa')
 prop(tp,'tblLayout',type='fixed')
 prop(tp,'jc',val='center')
 def margin(pc):
  y=child(pc,'tblCellMar')
  for i in ['left','right','top','bottom']:
   prop(y,i,w=40 if i in ['left','right'] else 23,type='dxa')
 margin(tp)
 cols=xt(t,'./w:tblGrid/w:gridCol')
 assert len(cols)==len(w0)
 for v,l in zip(cols,w0):v.set(w('w'),str(l))
 rows=xt(t,'./w:tr')
 for n,r in enumerate(rows):
  trpr=child(r,'trPr')
  prop(trpr,'cantSplit',val=1)
  prop(trpr,'trHeight',val=376 if n==0 else 303,hRule='atLeast')
  margin(child(r,'tblPrEx',True))
  for j,c in enumerate(xt(r,'./w:tc')):
   pr=child(c,'tcPr',True)
   prop(pr,'tcW',w=w0[j],type='dxa')
   prop(pr,'vAlign',val='center')
   for par in xt(c,'./w:p'):
    size=(17 if idx==6 else 18 if idx in (0,2,5) else 19)
    fmt=exactline(par,240 if idx==6 else 263)
    if n<len(rows)-1:stick(fmt)
    prop(fmt,'jc',val='center')
    for run in xt(par,'./w:r'):
     rpr=child(run,'rPr',True)
     prop(rpr,'sz',val=size);prop(rpr,'szCs',val=size)
     prop(rpr,'rFonts',ascii='Times New Roman',hAnsi='Times New Roman',eastAsia='宋体')
 return len(rows)
def allocate():
 # Typesetting only. No text, heading, computed row or chart data is replaced.
 prop(child(base[-1],'pgMar').getparent(),'pgMar',top='1570',bottom='1370')
 for j in range(0,28):
  a=base[j]
  if a.tag!=w('p'):continue
  if not wt(a).strip():
   exactline(a,480 if j<4 else 425 if j<15 else 390 if j<20 else 210)
  elif j in (4,5):exactline(a,966)
  elif j in (15,17,19):exactline(a,565)
 for j in range(29,74):
  a=base[j]
  if a.tag==w('p'):exactline(a,345)
 for i,o in enumerate(base[75:],75):
  if o.tag!=w('p'):continue
  style=xt(o,'./w:pPr/w:pStyle/@w:val')
  label=wt(o).strip()
  pp=child(o,'pPr',True)
  if style in (['1'],['20'],['30']):
   stick(pp)
   if style==['1'] and i in (111,270,383,531,605,647):prop(pp,'pageBreakBefore',val=1)
  if style==['afc']:
   if label.startswith('表格'):
    stick(pp)
    pfix(o,312,None,90,44)
   else:
    pfix(o,315,'center',0,74)
    prop(pp,'keepLines',val=1)
  if xt(o,'.//w:drawing'):
   stick(pp)
   prop(pp,'jc',val='center')
   prop(pp,'snapToGrid',val=0)
   rm(pp,'spacing');prop(pp,'spacing',before=94,after=0,lineRule='auto',line=240)
  if not label and not xt(o,'.//w:drawing|.//w:object|.//w:instrText|.//w:pict|.//w:br|.//w:fldChar'):
   if i in range(370,377):exactline(o,32)
   else:exactline(o,110)
  if 154<=i<270:
   prop(pp,'keepLines',val=1)
   prop(pp,'snapToGrid',val=0)
   rm(pp,'spacing');prop(pp,'spacing',before=15,after=15,line=310,lineRule='exact')
  if label in ['结论：','结论:','荷载组合列表：','荷载工况列表：']:stick(pp)
  if label.startswith('按照《桥规》第5.1.2-1条公式验算'):stick(pp)
  if i in [117,118,119,120,121,122,123,124,125]:stick(pp)
  if i>=501 and i<=525:prop(pp,'keepLines',val=1)
 # Make each table appear on one page when it fits.
 counts=[table(t,i) for i,t in enumerate(xt(doc,'//w:tbl'))]
 assert counts==[3,2,2,5,13,11,16],counts
 return counts
