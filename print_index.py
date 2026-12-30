"""Render a local read-only report and refresh its generated fields with an isolated Writer instance."""
import uno,os,subprocess,time,sys,uuid,traceback,json
from pathlib import Path
from com.sun.star.beans import PropertyValue as PV
def prop(k,v):
 p=PV();p.Name=k;p.Value=v;return p
def props(**kwargs):return tuple(prop(k,v)for k,v in kwargs.items())
p=Path.cwd()
app=Path(os.environ['LO_PROGRAM'])/'soffice.com'
prof=p/'profile'
name="bridgeprint"+uuid.uuid4().hex
pipe="pipe,name="+name+";urp;StarOffice.ComponentContext"
def url(f):return uno.systemPathToFileUrl(str(f.resolve()))
def main():
 f=p/('CDN_print.docx' if len(sys.argv)<2 else sys.argv[1])
 out=p/'render'/(f.stem+'.pdf')
 assert f.is_file() and f.is_relative_to(p)
 assert not (prof/'.lock').exists()
 t0=time.monotonic()
 proc=subprocess.Popen([str(app),'-env:UserInstallation='+prof.as_uri(),'--headless','--invisible','--norestore','--nodefault','--nologo','--nofirststartwizard','--accept='+pipe],creationflags=subprocess.CREATE_NO_WINDOW,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 local=uno.getComponentContext()
 resolver=local.ServiceManager.createInstanceWithContext('com.sun.star.bridge.UnoUrlResolver',local)
 desktop=None
 doc=None
 def show(*s):print(round(time.monotonic()-t0,1),*s,flush=True)
 try:
  for _ in range(240):
   try:ctx=resolver.resolve('uno:'+pipe);break
   except Exception:time.sleep(.25)
  else:raise RuntimeError('renderer not ready')
  desktop=ctx.ServiceManager.createInstanceWithContext('com.sun.star.frame.Desktop',ctx)
  show("local PDF engine ready")
  doc=desktop.loadComponentFromURL(url(f),'_blank',0,props(Hidden=True,Silent=True,ReadOnly=True,MacroExecutionMode=0,UpdateDocMode=0))
  assert doc
  show("input",f.name,doc.DocumentIndexes.Count,doc.TextTables.Count,len(doc.EmbeddedObjects.ElementNames))
  ind=doc.getDocumentIndexes()
  assert ind.Count==1 and doc.TextTables.Count>=7
  try:show('tables with header',[doc.TextTables.getByIndex(k).Rows.Count for k in range(doc.TextTables.Count)])
  except Exception as e: show('table observation',str(e)[:80])
  # Preserve the original three-level native table of contents and update only cached entries.
  style=doc.StyleFamilies.getByName('ParagraphStyles')
  ix=ind.getByIndex(0)
  show('contents ready')
  for j in range(1,4):
   try:
    stylename=getattr(ix,'ParaStyleLevel'+str(j),'Contents '+str(j))
    st=style.getByName(stylename)
    st.ParaTopMargin=0
    st.ParaBottomMargin=0
    line=uno.createUnoStruct("com.sun.star.style.LineSpacing")
    line.Mode=3
    line.Height=625 if j==1 else 565
    st.ParaLineSpacing=line
    show('toc level',j,stylename)
   except Exception as e:show('TOC style',str(e)[:112])
  doc.getCurrentController().getViewCursor().jumpToLastPage()
  show('first pass pages',doc.CurrentController.PageCount)
  for _ in range(2):
   try:ix.update()
   except Exception as e:show('index',str(e)[:128])
   doc.CurrentController.getViewCursor().jumpToLastPage()
   show("updated",doc.CurrentController.PageCount,"entries",len(ix.Anchor.String.splitlines()))
  (p/(f.stem+'_toc.txt')).write_text(ix.Anchor.String,encoding='utf-8')
  data=props(UseLosslessCompression=True,ReduceImageResolution=False,ExportBookmarks=True,ExportNotes=False,ExportFormFields=False,IsSkipEmptyPages=False)
  fil=PV();fil.Name='FilterData';fil.Value=uno.Any('[]com.sun.star.beans.PropertyValue',data)
  try:doc.storeToURL(url(out),(prop('FilterName','writer_pdf_Export'),prop('Overwrite',True),fil))
  except Exception as e:
   show('filter options',str(e)[:90]);doc.storeToURL(url(out),props(FilterName='writer_pdf_Export',Overwrite=True))
  show('pdf',out.stat().st_size)
 finally:
  if doc:
   try:doc.close(True)
   except:doc.dispose()
  if desktop:
   try:desktop.terminate()
   except:pass
  try:proc.wait(timeout=12)
  except:pass
if __name__=='__main__': main()

