"""Reproduce the checked input for the CDN final import. Add three load rows, never edit MRB results.
In Designer set the types of D1, D2, D3 to 挠度I, 挠度II, 挠度III before running.
"""
from pathlib import Path
import xml.etree.ElementTree as ET,hashlib,os,shutil,copy,re,json,math
import sys
if not __debug__:raise RuntimeError("Run without -O")
src=Path(sys.argv[1]).resolve(strict=True)
out=Path(sys.argv[2]).resolve()
if out.exists():raise FileExistsError('请用新目录')
imp=float(sys.argv[3])
if not math.isfinite(imp) or imp<1:raise ValueError('核对 1+μ')
f=out/src.name
data=src.read_text("utf8")
start="<POOLROOT:LOADCOMB>"
end="</POOLROOT:LOADCOMB>"
before,orig=data.split(start);org,after=orig.split(end)
tree=ET.fromstring(org)
cnt=tree.find('mapStructDataCount')
assert cnt.text=='125'
base=next(m for m in tree if m.findtext('value/LoadCombName')=='频遇05')
d={u.findtext('csLCName'):u for u in base.find('value/aCombination') if u.find('csLCName') is not None}
assert not any(n.findtext('value/enLcomType')=='3' and n.findtext('value/LoadCombName','').startswith('挠度') for n in tree)
assert {'Walk-L','Walk-R','Highway-I','恒荷载'} <= set(d)
for kname in ['Walk-L','Walk-R']:assert abs(float(d[kname].findtext('dFactor'))-.4)<1e-8
k=round(.7/imp,7)
assert abs(k-float(d['Highway-I'].findtext('dFactor')))<.0000001
terms={'Walk-L':0.4,'Walk-R':0.4,'Highway-I':k}
defc=[{'恒荷载':1,**terms},terms,{'恒荷载':1,**{a:b/2 for a,b in terms.items()}}]
desc=['恒载和不计冲击的汽车、人群频遇作用','不计冲击的汽车与人群频遇作用','恒载与二分之一可变作用频遇值']
items=[]
for i,mapping in enumerate(defc):
 x=copy.deepcopy(base);x.tag=f'mapStructData{125+i}';x.find('key').text=str(125+i)
 v=x.find('value');v.find('Key').text=str(113+i);v.find('LoadCombId').text=str(113+i)
 v.find('LoadCombName').text='挠度'+str(1+i)
 v.find('Description').text=desc[i]
 comb=v.find('aCombination');comb.clear()
 ET.SubElement(comb,'vctStructDataCount').text=str(len(mapping))
 for n,(load,factor) in enumerate(mapping.items()):
  new=copy.deepcopy(d[load]);new.tag=f'vctStructData{n}';new.find('dFactor').text=f'{factor:.9g}';comb.append(new)
 ET.indent(x,space='\t',level=2)
 items.append('\t\t'+ET.tostring(x,encoding='unicode',short_empty_elements=False).strip()+'\n')
org2=org.replace('<mapStructDataCount>125','<mapStructDataCount>128').replace('\t</m_mapData>',''.join(items)+'\t</m_mapData>')
tree2=ET.fromstring(org2)
assert len(tree2)==129
for s,e in zip(list(tree)[1:],list(tree2)[1:126]):assert ET.tostring(s).rstrip()==ET.tostring(e).rstrip()
def sha(p):
 with open(p,'rb') as b:return hashlib.file_digest(b,'sha256').hexdigest()
newdata=(before+start+org2+end+after).encode('utf-8')
for key in ['Key','LoadCombId']:
 ids=[m.findtext('value/'+key) for m in list(tree2)[1:]]
 for new in ids[-3:]:assert ids.count(new)==1
source=src.with_suffix('.mrb')
assert source.stat().st_size>0
out.mkdir(parents=True)
f.write_bytes(newdata)
mr=f.with_suffix('.mrb')
shutil.copyfile(source,mr)
assert sha(mr)==sha(source)
record={'source':sha(src),'cml':sha(f),'mrb':sha(mr),'original':125,'extra':defc,'imp':imp,'k':k,'intended_CDN_types':['挠度Ⅰ','挠度Ⅱ','挠度Ⅲ']}
(out/'supplement.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),'utf-8')
print(f,'核对三类挠度并重新验算，汽车项系数',k)



