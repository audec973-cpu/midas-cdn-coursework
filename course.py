"""Local coursework jobs. Never connects to, or simulates, a solver."""
from pathlib import Path
import argparse, hashlib, json, os, re, shutil, subprocess, tempfile, zipfile
from decimal import Decimal as D
import pymupdf as fitz
from datetime import date
from lxml import etree as ET

A=Path(__file__).resolve().parent
def need(x,msg):
    if not x: raise ValueError(msg)
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def dump(p,x):
    p.write_text(json.dumps(x,ensure_ascii=False,indent=2,allow_nan=False),'utf8')
def read(p):return json.loads(p.read_text('utf-8-sig'))
def compact(t):return re.sub(r'\s+','',t)
def pdftext(d):return compact(''.join(p.get_text() for p in d))
def validate(sid,name):
    need(re.fullmatch('[0-9]{4,20}',sid) and re.fullmatch('[一-鿿·]{2,18}',name),'学号或中文姓名格式不符')
def fingerprint(name):
    return hashlib.sha256((A/name).read_text("utf-8-sig").encode("utf8")).hexdigest()
def base():
    need(fingerprint('T45.json')=='ddf29e712eb50b1686ca5d65cc642a52eb1a087d8e4bf84a66f87f34200dcfa3' and fingerprint('T45.mct.in')=='048571a11b2b5e517e89a0d05d84c38261e6f7be187afe9e77322ee12beaa722','基准文件已变更')
    return read(A/'T45.json')
def init(args):
    validate(args.id,args.name)
    src=args.source.resolve(strict=True)
    ext=src.suffix.lower()
    need(ext in ['.pdf','.docx','.doc','.png','.jpg','.jpeg','.webp','.bmp'],'请提供任务书 PDF、Word 或图片')
    h=sha(src)
    root=args.out.resolve()/(args.id+args.name+'_'+h[:12])
    root.mkdir(parents=True,exist_ok=True)
    f=root/('原任务书'+ext)
    if not f.exists():shutil.copyfile(src,f)
    need(sha(f)==h,'原件变动')
    txt=root/'提取.txt'
    if not txt.exists():
        text=''
        if ext=='.pdf':
            with fitz.open(f) as d:text='\n'.join(f'【{p.number+1}】\n'+p.get_text() for p in d)
        elif ext=='.docx':
            with zipfile.ZipFile(f) as z:x=ET.fromstring(z.read('word/document.xml'),ET.XMLParser(resolve_entities=False))
            text='\n'.join(''.join(p.xpath('.//*[local-name()="t"]/text()')) for p in x.xpath('//*[local-name()="p"]'))
        txt.write_text(text,'utf8')
    cfg=root/'任务.json'
    if not cfg.exists():
        dump(cfg,dict(学号=args.id,姓名=args.name,原件=f.name,原件摘要=h,指导教师='',日期=date.today().strftime('%Y年%m月'),设计依据='',人群规则='待核',人群值=None,人群依据='',模型路线='待核',结构={},任务书页=[1],挠度组合=['挠度1','挠度2','挠度3'],说明=''))
    extracted=txt.read_text('utf8')
    print(root,'提取字数',len(extracted),'请核对原件和任务.json')
    if re.search('桥梁工程[(（]([ⅠI1一]+)[）)]|桥梁工程课程设计',compact(extracted)):
        print('原页可能为桥梁工程课程设计。请按本次要求区分原页、软件应用封面和提交清单。')
def context(root):
    path=root/'任务.json'
    c=read(path)
    validate(c['学号'],c['姓名'])
    f=root/c['原件']
    need(f.resolve().parent==root and sha(f)==c['原件摘要'] and root.name==c['学号']+c['姓名']+'_'+sha(f)[:12],'工单与来源不匹配')
    return c,f,root/('版本_'+sha(path)[:16])
def mct(c,q):
    text=(A/'T45.mct.in').read_text('utf-8-sig')
    text=text.replace('@@NAME@@',c['姓名']).replace('@@ID@@',c['学号'])
    for label in ('Walk-L','Walk-R'):
        i=text.index('*USE-STLD, '+label)
        j=text.index('; ['+label+']',i)
        block=text[i:j]
        for val,n in [('0.2178',2),('0.4356',39),('-3.96',80)]:
            need(block.count(val)==n,'人群记录异常')
            block=block.replace(val,format(D(val)*q/D('2.64'),'f'))
        text=text[:i]+block+text[j:]
    return text.encode('gbk')
def assign(f,pages,out):
    need(isinstance(pages,list) and pages and all(type(n)==int and n>0 for n in pages),'核对任务书页码')
    if f.suffix.lower() in ['.docx','.doc']:return
    with fitz.open() as d:
        if f.suffix.lower()=='.pdf':
            with fitz.open(f) as src:
                for n in pages:
                    need(n<=len(src),'选页超范围')
                    d.insert_pdf(src,from_page=n-1,to_page=n-1)
        else:
            need(pages==[1],'图片仅一页')
            from PIL import Image,ImageOps
            import io
            with Image.open(f) as im:
                data=io.BytesIO()
                ImageOps.exif_transpose(im).convert('RGB').save(data,'PNG')
            d.new_page(width=595,height=842).insert_image(fitz.Rect(28,28,567,814),stream=data.getvalue())
        d.save(out)
def prepare(root):
    c,f,v=context(root)
    rule=c['人群规则']
    need(rule in ['尾号','定值','不适用'] and c['人群依据'].strip() and c['设计依据'].strip() and c['结构'],'先按任务书核对人群、结构及来源')
    q=None
    if rule!='不适用':
        need(c['人群值'] is not None,'请填写人群值')
        q=D(str(c['人群值']))+(D(c['学号'][-2:])/100 if rule=='尾号' else 0)
        need(q.is_finite() and q>=0,'人群荷载异常')
    mode=c['模型路线']
    need(mode in ['T45','新建'],'选择 T45 或新建')
    if mode=='T45':
        need(c['结构']==base() and q is not None and q>0,'模型条件不匹配，切换新建')
    v.mkdir(exist_ok=True)
    if not (v/'封面.docx').exists():
        from cover import make_cover
        make_cover(c,v/'封面.docx')
    if not (v/'任务书.pdf').exists():assign(f,c['任务书页'],v/'任务书.pdf')
    if mode=='T45':
        buf=mct(c,q)
        target=v/'待导入.mct'
        if not target.exists():target.write_bytes(buf)
        need(target.read_bytes()==buf,'初始 MCT 与输入不符，请在独立副本上迭代')
    if not (v/'输入.json').exists():shutil.copyfile(root/'任务.json',v/'输入.json')
    state={'路线':mode,'人群kN每平方米':None if q is None else str(q),'原件':sha(f),'输入':sha(root/'任务.json')}
    if mode=='T45':state.update(线荷载=str(q*D('1.5')),输入模型=sha(v/'待导入.mct'))
    dump(v/'准备.json',state)
    print(v,mode,'人群',q,'需实际求解与核对')
def render(f):
    f=f.resolve(strict=True)
    targets=[os.environ.get('SOFFICE'),shutil.which('soffice'),r'C:\Program Files\LibreOffice\program\soffice.com']
    exe=next((x for x in targets if x and Path(x).exists()),None)
    need(exe and f.suffix.lower() in ['.doc','.docx'],'需本机 Word 或 LibreOffice')
    with tempfile.TemporaryDirectory() as tmp:
        temp=Path(tmp)
        subprocess.run([exe,'-env:UserInstallation='+(temp/'profile').as_uri(),'--headless','--norestore','--convert-to','pdf','--outdir',tmp,str(f)],check=True,timeout=420,capture_output=True,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        target=f.with_suffix('.pdf')
        shutil.copyfile(temp/target.name,target)
        with fitz.open(target) as d:print(target,len(d),'页')
def status(root):
    c,f,v=context(root)
    print(v,c['模型路线'])
    for file in ['准备.json','待导入.mct','模型.mcb','CDN原始.docx','封面.pdf','任务书.pdf','设计简介.pdf','CDN打印版.pdf','复核.json']:
        p=v/file
        if p.exists():print(file,p.stat().st_size,sha(p)[:10])
    if (v/'进度.md').exists():print((v/'进度.md').read_text('utf8')[-480:])
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    cmds=parser.add_subparsers(dest='cmd',required=True)
    p=cmds.add_parser('init')
    p.add_argument('source',type=Path)
    p.add_argument('id')
    p.add_argument('name')
    p.add_argument('--out',type=Path,default=Path.home()/'桥梁工单')
    for k in ('prepare','status','check','pack','render'):cmds.add_parser(k).add_argument('path',type=Path)
    a=parser.parse_args()
    if a.cmd=='init':init(a)
    elif a.cmd in ('check','pack'):
        from deliver import run
        run(a.path.resolve(),a.cmd=='pack')
    else:globals()[a.cmd](a.path.resolve())

