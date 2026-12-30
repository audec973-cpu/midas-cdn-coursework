"""Check the original T45 design, units, pedestrian loads and model coverage after NX re-export."""
from course import *
import sys
v=Path(sys.argv[1]).resolve()
cfg=read(v/'输入.json')
s=read(v/'准备.json')
need(cfg['结构']==base() and cfg['模型路线']=='T45' and s['输入']==sha(v/'输入.json'),'核查版本和路线')
q=D(s['人群kN每平方米'])
p=Path(sys.argv[2]).resolve()
need(p!=(v/'待导入.mct').resolve(),'请提供 NX 重新导出的文件')
b=p.read_bytes()
try:t=b.decode('utf-8-sig')
except UnicodeError:t=b.decode('gbk')
def blocks(text):
    d={}
    for raw in text.splitlines():
        x=raw.partition(';')[0].strip()
        if not x:continue
        if x.startswith('*'):
            current=x.split(',')[0].strip()
            if current=='*USE-STLD':load=x.split(',')[1].strip()
            if current in ['*CONLOAD','*BEAMLOAD']:current+=' '+load
            d.setdefault(current,[])
        elif 'current' in locals():d[current].append([v.strip() for v in x.split(',')])
    return d
actual=blocks(t)
ref=blocks(mct(cfg,q).decode('gbk'))
def equal(a,b):
    if a==b:return True
    try:return abs(D(a)-D(b))<=D('0.0000001')
    except ArithmeticError:return False
def compare(section,key=lambda row:row[0]):
    orig=ref[section]
    data=actual.get(section,[])
    lookup={key(row):row for row in data}
    need(len(data)==len(orig)==len(lookup),'记录数异常 '+section)
    for row in orig:
        other=lookup.get(key(row),[])
        need(len(other)==len(row) and all(equal(a,b) for a,b in zip(row,other)),f'{section} 行 {key(row)} 不匹配')
    return len(orig)
stats={}
for section in ['*UNIT','*NODE','*ELEMENT','*CONLOAD Walk-L','*CONLOAD Walk-R','*BEAMLOAD Walk-L','*BEAMLOAD Walk-R']:
    stats[section]=compare(section)
for section in ['*STAGE','*TDN-PROFILE']:
    ids=lambda d:[row[0] for row in d[section] if row[0].startswith('NAME=')]
    need(ids(ref)==ids(actual),section+' 名称或顺序不符')
    stats[section]=len(ids(actual))
need(cfg['学号'] in t and cfg['姓名'] in t,'工程项目信息不符')
need(all('NAME=挠度校核'+str(n)+',' in t for n in [1,2,3]),'普通挠度校核组合不全')
dump(v/'回读比对.json',dict(导出文件=str(p),摘要=sha(p),比对=stats,范围='仅比对指定记录，施工阶段及钢束仅核对名称和顺序，不代表求解或验算成功'))
print(stats)
