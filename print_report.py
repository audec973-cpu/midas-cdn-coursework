"""T45 report layout fast path only. The original DOCX stays untouched."""
from course import *
import sys
v=Path(sys.argv[1]).resolve()
source=v/'CDN原始.docx'
lo=Path(os.getenv('LO_PROGRAM',r'C:\Program Files\LibreOffice\program'))
need((lo/'python.exe').exists() and (lo/'soffice.com').exists(),'指定 LO_PROGRAM 或使用 Word 打印原件副本')
work=v/'打印工作'/sha(source)[:12]
(work/'render').mkdir(parents=True,exist_ok=True)
shutil.copyfile(source,work/'CDN.docx')
src=Path(__file__).resolve().parent
env={**os.environ,'LO_PROGRAM':str(lo),'PYTHONIOENCODING':'utf-8'}
env.pop('PYTHONOPTIMIZE',None)
for cmd in [[sys.executable,src/'field_print.py','CDN_layout'],[lo/'python.exe',src/'print_index.py','CDN_layout.docx']]:
    r=subprocess.run(cmd,cwd=work,env=env,capture_output=True,timeout=450,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    if r.returncode:raise RuntimeError('版式或环境不匹配，改用 Word 打印副本。'+r.stderr.decode('utf8','replace')[-450:])
need(sha(work/'CDN.docx')==sha(source),'原件发生变化')
pdf=work/'render/CDN_layout.pdf'
with fitz.open(pdf) as d:
    need(len(d)>0 and d.get_toc(),'目录缺失')
    print(len(d),'页',len(d.get_toc()),'个书签，需复核打印版')
shutil.copyfile(pdf,v/'CDN打印版.pdf')
