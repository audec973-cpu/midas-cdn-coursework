from course import *
from contextlib import ExitStack
def inspect(c,report,printed):
    with zipfile.ZipFile(report) as z:
        need(z.testzip() is None,'报告损坏')
        x=ET.fromstring(z.read('word/document.xml'),ET.XMLParser(resolve_entities=False))
    ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
    def tx(n):return compact(''.join(n.xpath('.//w:t/text()',namespaces=ns)))
    raw=tx(x)
    for s in (raw,printed):
        need(c['姓名'] in s and '计算书' in s,'核对计算书设计人和打印文本')
        bad=re.search('不满足|未通过|不通过|超限|不合格|(?<![a-z])N[.]?G[.]?(?![a-z])|未验算|不符合|(?<![a-z])FAIL(?:ED)?(?![a-z])',s,re.I)
        if bad:raise ValueError('核实疑似失败或缺项 '+s[max(0,bad.start()-18):bad.end()+18])
        combos=c['挠度组合']
        need(len(set(combos))>=3 and all(k and k in s for k in combos),'挠度三组未齐')
    if c['模型路线']=='T45':
        for name in combos:
            def expr(t):
                m=re.search(re.escape(name)+r'[:：]挠度[；;]([^;；]+)[;；]',t)
                need(m,'核查挠度表达式 '+name)
                return m.group(1)
            need(expr(raw)==expr(printed),'挠度表达式打印不一致')
    rows=[]
    for tab in x.xpath('//w:tbl',namespaces=ns):
        grid=[[tx(cell) for cell in row.xpath('./w:tc',namespaces=ns)] for row in tab.xpath('./w:tr',namespaces=ns)]
        if not grid or '挠度' not in ''.join(grid[0]) or not any(k.endswith('验算结果') for k in grid[0]):continue
        col=next(i for i,k in enumerate(grid[0]) if k.endswith('验算结果'))
        for row in grid[1:]:
            need(len(row)>col and row[col]=='OK','挠度未通过或空行 '+str(row[:12]))
            rows.append(row)
    need(rows and printed.count('OK')==raw.count('OK') and printed.count('OK')>=len(rows),'挠度表缺失或打印丢行')
    need(raw.count('满足规范要求')==printed.count('满足规范要求')>0,'结论数量不符')
    if c['模型路线']=='T45':
        need(len(rows)==3*c['结构']['主梁数'],'主梁验算点未齐，核对表格')
    return dict(挠度行=len(rows),正向结论=raw.count('满足规范要求'),原件图表=len(x.xpath('//*[local-name()="chart"]')))
def run(root,release):
    c,f,v=context(root)
    stem=c['学号']+c['姓名']
    names=['封面.pdf','任务书.pdf','设计简介.pdf','CDN打印版.pdf','CDN原始.docx','模型.mcb','输入.json','准备.json']
    files=[v/n for n in names]
    for p in files:need(p.is_file() and p.stat().st_size,'缺失 '+str(p))
    hashes={p.name:sha(p) for p in files}
    need(hashes['输入.json']==sha(root/'任务.json')==read(files[-1])['输入'],'任务已变')
    # Detect stale artifacts from a different design revision within this job.
    for old in root.glob("版本_*/准备.json"):
        if old.parent==v:continue
        previous=read(old)
        previous_cfg=old.parent/'输入.json'
        if not previous_cfg.exists():continue
        if previous['人群kN每平方米']==read(files[-1])['人群kN每平方米'] and read(previous_cfg)['结构']==c['结构']:continue
        for n in ['模型.mcb','CDN原始.docx']:
            prior=old.parent/n
            need(not prior.is_file() or hashes[n]!=sha(prior),'工程数据变化后混入旧版 '+n)
    with ExitStack() as stack:
        docs=[stack.enter_context(fitz.open(p)) for p in files[:4]]
        need(len(docs[0])==1 and len(docs[1])==len(c['任务书页']),'检查封面和任务页数')
        texts=list(map(pdftext,docs))
        need(all(compact(k) in texts[0] for k in ['桥梁工程软件应用',c['学号'],c['姓名'],c['指导教师'],c['日期']]),'封面信息不一致')
        need(all(k in texts[2] for k in [c['学号'],c['姓名'],'构造','配筋']),'简介信息不全')
        if c['模型路线']=='T45':
            expected=D(read(files[-1])['人群kN每平方米'])
            section=texts[2].partition('人群荷载')[2].split('kN/m')[0]
            numbers=re.findall(r'[0-9]+(?:[.][0-9]+)?',section)
            need(numbers and D(numbers[-1])==expected,'简介人群荷载不符')
        stats=inspect(c,files[4],texts[3])
        print([len(d) for d in docs],stats)
        keys=['NX求解及同版证据','CDN各项控制值及覆盖范围','挠度组合与结果','原文和版面核查']
        if not release:
            dump(v/'待复核.json',{'哈希':hashes,'初筛':stats,**dict.fromkeys(keys,'' )})
            return
        r=read(v/'复核.json')
        need(r['哈希']==hashes and r['初筛']==stats and all(isinstance(r.get(k),str) and r[k].strip() for k in keys),'复核未完成或输入变动')
        out=v/'提交版'/sha(v/'复核.json')[:12]
        out.mkdir(parents=True,exist_ok=True)
        target=out/(stem+'.pdf')
        model=out/(stem+'.mcb')
        archive=out/(stem+'.zip')
        with fitz.open() as book:
            outline=[]
            for name,d in zip(['封面','课程设计任务书','设计简介','CDN 原始计算书'],docs):
                n=len(book)
                outline.append([1,name,n+1])
                for level,title,page in d.get_toc():
                    if 1<=page<=len(d):outline.append([min(level+1,outline[-1][0]+1),title,n+page])
                book.insert_pdf(d)
            book.set_toc(outline,collapse=2)
            book.embfile_add('CDN-Original.docx',files[4].read_bytes())
            book.save(target,garbage=4,deflate=True)
        with fitz.open(target) as d:
            need(len(d)==sum(map(len,docs)) and d.embfile_get('CDN-Original.docx')==files[4].read_bytes(),'成册核对失败')
            need(pdftext(d)==''.join(texts),'成册文字不一致')
        shutil.copyfile(files[5],model)
        need(all(sha(p)==hashes[p.name] for p in files) and sha(model)==hashes['模型.mcb'],'生成时文件发生变动')
        with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
            for p in (target,model):z.write(p,p.name)
        with zipfile.ZipFile(archive) as z:
            need(z.namelist()==[target.name,model.name] and z.testzip() is None and all(z.read(p.name)==p.read_bytes() for p in (target,model)),'压缩失败')
        print(archive)


