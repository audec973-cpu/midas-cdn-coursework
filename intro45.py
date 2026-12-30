import io,math,os,re,sys,textwrap
from pathlib import Path
from reportlab.lib.colors import HexColor as color
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from reportlab.lib import colors
import numpy as np
for name,f in [('math','segoeui.ttf'),('song','simsun.ttc'),('hei','simhei.ttf'),('kai','simkai.ttf'),('ya','msyh.ttc'),('bold','msyhbd.ttc'),('eng','times.ttf'),('engb','timesbd.ttf'),('num','arial.ttf'),('nb','arialbd.ttf')]:
 pm.registerFont(TTFont(name,str(Path('C:/Windows/Fonts')/f),subfontIndex=0))
N='#192C3B';K='#192430';Q='#3D5362';T='#18556B';L='#A7B7C1';G='#D0DBE0';Pale='#E5F1F0';Fog='#F4F7F8';B='#23557E';Rust='#A7402F';Wht='#FFFFFF';LF='#718895'
pw,ph=A4
left=53;right=pw-left;cw=right-left;mx=pw/2
import json,hashlib
from decimal import Decimal as D
tmp=Path(sys.argv[1]).resolve(strict=True)
template=Path(__file__).resolve().parent/'T45.json'
def load(p):return json.loads(p.read_text('utf-8-sig'))
cfg=load(tmp/'输入.json')
state=load(tmp/'准备.json')
if cfg['模型路线']!='T45' or cfg['结构']!=load(template) or state['输入']!=hashlib.sha256((tmp/'输入.json').read_bytes()).hexdigest():
 raise ValueError('非 T45 原构造或版本不符')
sid,student=cfg['学号'],cfg['姓名']
q=D(state['人群kN每平方米'])
amount=format(q,'f')
if cfg['人群规则']=='尾号':
 amount=f"{D(str(cfg['人群值'])):.2f} ＋ {int(sid[-2:])/100:.2f} ＝ {q:.2f}" if q==q.quantize(D('0.01')) else amount
pdf=tmp/'设计简介.pdf'
can=canvas.Canvas(str(pdf),pagesize=A4,pageCompression=1)
can.setTitle('设计简介　构造与配筋')
can.setAuthor(student);can.setSubject('道路桥梁与渡河工程  |  '+sid)
can.setCreator(student+' · 桥梁工程软件应用')
ys=[]
from functools import lru_cache
@lru_cache(None)
def fontset(f):
 return pm.getFont(f).face.charToGlyph
@lru_cache(25000)
def runs(s,f):
 out=[]
 for u in s:
  a=f
  if not fontset(f).get(ord(u),0):
   a=next((z for z in ['math','ya','eng','song'] if fontset(z).get(ord(u),0)),f)
   if not fontset(a).get(ord(u),0):print('MISSING',u,f)
  if out and out[-1][0]==a:out[-1]=(a,out[-1][1]+u)
  else:out.append((a,u))
 return out
def tw(s,font,size):return sum(pm.stringWidth(u,f,size)for f,u in runs(str(s),font))
def txt(x,y,s,f='song',z=11,c=K,align='l',w=None):
 s=str(s)
 if w and tw(s,f,z)>w:
  z1=w/tw(s,f,z)*z
  if z1<z*.84:print("SHRINK",can.getPageNumber(),round(z1,1),s[:45])
  z=z1
 ln=tw(s,f,z)
 r=x+{'l':0,'c':-ln/2,'r':-ln}[align]
 if r<17 or r+ln>pw-17 or y<20 or y>ph-18:print("EDGE",r,y,s)
 can.setFillColor(color(c))
 for name,u in runs(s,f):
  can.setFont(name,z);can.drawString(r,ph-y,u);r+=pm.stringWidth(u,name,z)
def mid(x,y,s,f='ya',z=9,c=K,w=None):txt(x,y,s,f,z,c,'c',w)
def rt(x,y,s,f='ya',z=9,c=K,w=None):txt(x,y,s,f,z,c,'r',w)
def line(x,y,X,Y,c=G,d=.6,dash=None):
 can.saveState();can.setStrokeColor(color(c));can.setLineWidth(d)
 if dash:can.setDash(dash)
 can.line(x,ph-y,X,ph-Y);can.restoreState()
def rect(x,y,w,h,fill=None,stroke=None,sw=.65):
 if fill:can.setFillColor(color(fill))
 if stroke:can.setLineWidth(sw);can.setStrokeColor(color(stroke))
 can.rect(x,ph-y-h,w,h,stroke=int(bool(stroke)),fill=int(bool(fill)))
def poly(pts,fill=None,stroke=N,d=.8,closed=True):
 p=can.beginPath();p.moveTo(pts[0][0],ph-pts[0][1])
 for x,y in pts[1:]:p.lineTo(x,ph-y)
 if closed:p.close()
 if fill:can.setFillColor(color(fill))
 if stroke:can.setStrokeColor(color(stroke));can.setLineWidth(d)
 can.drawPath(p,fill=int(bool(fill)),stroke=int(bool(stroke)))
def dot(x,y,r=2,c=T,edge=None,sw=.6):
 can.setFillColor(color(c))
 if edge:can.setStrokeColor(color(edge));can.setLineWidth(sw)
 can.circle(x,ph-y,r,fill=1,stroke=int(bool(edge)))
def parts(s,w,f,z):
 s=str(s);out=[];r=''
 for a in re.findall(r'[A-Za-z0-9]+(?:[._,/+-][A-Za-z0-9]+)*|.',s):
  if r and tw(r+a,f,z)>w:
   if a in '。．，、）】〕》”’％！？℃。':
    if tw(r+a,f,z)<=w+z*.85:r+=a;out.append(r);r='';continue
    else:out.append(r[:-1]);r=r[-1]
   elif r[-1] in '（《“【〔':out.append(r[:-1]);r=r[-1]
   else:out.append(r);r=''
  r+=a.lstrip() if not r else a
 if r:out.append(r)
 return out
def para(y,s,x=left,w=cw,f='song',z=11.1,g=18.2,c=K,indent=False):
 lines=parts(('　　' if indent else '')+s,w-.6,f,z)
 for j,u in enumerate(lines):txt(x,y+j*g,u,f,z,c,w=w)
 return y+len(lines)*g
def block(y,no,s):
 txt(left,y,no,'nb',11.4,T);txt(left+32,y,s,'bold',12.4,N)
 line(left+38+tw(s,'bold',12.4),y-4,right,y-4,G,.55)
 return y+22
def cap(y,s):mid(mx,y,s,'ya',8.9,Q,cw)
def note(y,s):return para(y,s,left,cw,'ya',9.15,15.3,Q)
def eq(y,s):mid(mx,y,s,'ya',10.7,N,cw-8)
def hl(y,s,z=10.1):
 lines=parts(s,cw-28,'ya',z);hh=len(lines)*17+14
 rect(left,y,cw,hh,Pale);rect(left,y,2.6,hh,T)
 for j,u in enumerate(lines):txt(left+13,y+18+17*j,u,'ya',z,N,w=cw-25)
 return y+hh
def tab(y,head,rows,widths=None,h=23,zh=9.2,zb=9.5,al=None,pad=5,hi=(),font='ya'):
 widths=widths or [1]*len(head)
 widths=[w*cw/sum(widths) for w in widths]
 al=al or 'c'*len(head)
 for ri,row in enumerate([head]+rows):
  assert len(row)==len(head),row
  yy=y+h*ri
  fc=N if not ri else Pale if ri in hi else Fog if ri%2==0 else Wht
  rect(left,yy,cw,h,fc)
  x=left
  for j,(val,w) in enumerate(zip(row,widths)):
   alg=al[j] if ri else 'c';f='bold' if ri==0 else font;z=zb if ri else zh
   cc=Wht if not ri else T if ri in hi else N if j==0 else K
   if ri and j==0 and len(str(val))<8 and not re.search('[a-z0-9]',str(val)):f='bold'
   a=x+{'r':w-pad,'l':pad,'c':w/2}[alg]
   txt(a,yy+h/2+z*.355,val,f,z,cc,alg,w-2*pad)
   x+=w
  if ri:line(left,yy+h,right,yy+h,G,.35)
 line(left,yy+h,right,yy+h,L,.65)
 return yy+h
def pathfig(x,y,w,h,file,top=.29,btm=.71):
 can.saveState()
 p=can.beginPath();p.rect(x,ph-y-h,w,h);can.clipPath(p,stroke=0,fill=0)
 H=w*.75
 can.drawImage(str(file),x,ph-y-h*.5-H*.5,w,H)
 can.restoreState()
def hdim(x1,x2,y,s,ey=None,z=8,c=Q,dy=-3):
 if ey is not None:
  for x in [x1,x2]:line(x,ey,x,y+(-3 if ey>y else 3),L,.42)
 line(x1,y,x2,y,c,.5)
 for x in [x1,x2]:line(x-1.7,y+2.7,x+1.7,y-2.7,c,.68)
 mid((x1+x2)/2,y+dy,s,'ya',z,c,max(21,x2-x1-1))
def vdim(x,y1,y2,s,ex,z=8,c=Q):
 for y in [y1,y2]:
  line(ex,y,x+(-3 if ex>x else 3),y,L,.42);line(x-2.5,y+1.7,x+2.5,y-1.7,c,.64)
 line(x,y1,x,y2,c,.5)
 can.saveState();can.translate(x-4,ph-(y1+y2)/2);can.rotate(90)
 can.setFillColor(color(c));can.setFont('ya',z);can.drawCentredString(0,0,s);can.restoreState()
def tri(x,y,a=4,roller=False):
 poly([(x,y),(x-a,y+1.55*a),(x+a,y+1.55*a)],Wht,N,.7)
 yy=y+1.55*a
 if roller:
  for dx in (-a*.62,a*.62):dot(x+dx,yy+1.3,1.1,Wht,N,.5)
  yy+=2.7
 line(x-a-1,yy,x+a+1,yy,N,.8)
def leader(x,y,X,Y,label,side='l',cc=Q,zz=8.4):
 l=9 if side=='l' else -9
 poly([(x,y),(X-l,Y-3),(X,Y-3)],None,cc,.55,False);dot(x,y,1.25,cc)
 txt(X+(2 if l>0 else -2),Y,label,'ya',zz,cc,side)
def plot(x,y,w,h,series,ymin,ymax,ticks,xticks,fmt=lambda v:str(v),unit='',marks=()):
 x0=x+40;x1=x+w-7;y0=y+h-19;y1=y+13
 fy=lambda p:y0-(p-ymin)*(y0-y1)/(ymax-ymin);fx=lambda p:x0+(p-xticks[0][0])/(xticks[-1][0]-xticks[0][0])*(x1-x0)
 txt(x+1,y+2,unit,'ya',8.3,Q)
 for p in ticks:
  yy=fy(p);line(x0,yy,x1,yy,L if p==0 else G,.5)
  rt(x0-7,yy+2.8,fmt(p),'num',8.2,Q)
 for p,tag in xticks:
  xx=fx(p);line(xx,y1,xx,y0,G,.4,[1.5,2])
  mid(xx,y0+13,tag,'ya',8.05,Q)
 line(x0,y0,x1,y0,L,.55);line(x0,y1,x0,y0,L,.55)
 for xs,vals,cc,th in series:
  pts=[(fx(a),fy(j))for a,j in zip(xs,vals)]
  poly(pts,None,cc,th,False)
  if len(xs)<12:
   for a,j in pts:dot(a,j,2.8,Wht,cc,1.2)
 for a,j,s,cc in marks:
  dot(fx(a),fy(j),2.5,cc)
  mid(fx(a),fy(j)-6,s,'nb',8.6,cc)
def legend(y,ar,x=left):
 for t,c in ar:
  line(x,y-3,x+14,y-3,c,1.8);txt(x+19,y,t,'ya',8.5,Q)
  x+=tw(t,'ya',8.5)+35
def pg(n,group,title,summary=None):
 can.bookmarkPage('p'+str(n))
 can.addOutlineEntry(f'{n:02d}    {title}','p'+str(n),level=0,closed=False)
 txt(left,38,'桥梁工程软件应用','bold',9.4,N)
 rt(right,38,sid+'　'+student,'ya',8.8,Q)
 line(left,48,right,48,N,.75);line(left,48,left+64,48,T,1.8)
 txt(left,74,'设计简介　构造与配筋','bold',10.8,T)
 txt(left,105,title,'bold',18.4,N,w=cw)
 if summary:
  val=para(128,summary,left,cw,'ya',10.2,16.2,Q)
  if val>164:print('LONG LEDE',n,val)
 line(left,789,right,789,L,.55)
 txt(left,807,'45 m 预应力混凝土装配式简支 T 梁桥','ya',8.7,Q)
 rt(right,807,f'设计简介　{n-1} / 4','ya',8.8,N)
def stop(y):
 ys.append(round(y))
 if y>781:print('TOO LONG',len(ys),y)
 can.showPage()
def n1(x):return f'{x:,.1f}'
def n2(x):return f'{x:,.2f}'
def n3(x):return f'{x:,.3f}'
def num(x):return f'{x:,.0f}'


SKY='#DCEAF0';GD='#C3D5DC';AH='#8BABB8';TEAL='#247973';AM='#A65A21'
def gpoly(cx,cy,k,webw):
 a=webw/2
 verts=[(-1100,0),(-1100,180),(-a,280),(-a,2210),(-400,2400),(-400,2800),(400,2800),(400,2400),(a,2210),(a,280),(1100,180),(1100,0)]
 return [(cx+x*k,cy+y*k)for x,y in verts]
def ducts(w):
 e=(w==740)
 for j in range(3):
  for u in (-1,1):yield(u*(184 if e else 85),2800-((775+450*j) if e else (290+180*j)))
def profile(cx,cy,k,webw,drawduct=True,reb=False,fill='#F0F5F6',sw=.8):
 poly(gpoly(cx,cy,k,webw),fill,N,sw)
 def pt(x,y):return (cx+k*x,cy+k*y)
 if drawduct:
  for x,y in ducts(webw):
   dot(*pt(x,y),max(.74,50*k),Wht,Rust,.65);dot(*pt(x,y),max(.5,29*k),Rust)
 if reb:
  for x in range(-12,13):dot(*pt(x*84,75),16*k,B)
  for y in [80,160]:
   for x in range(-4,5):dot(*pt(x*80,2800-y),16*k,B)
  if webw==740:
   for m,s,h in [(6,100,150),(4,140,225)]:
    for x in range(m):dot(*pt((x-(m-1)/2)*s,h),16*k,B)
def arrangement():
 pg(2,'设计简介  01','总体布置与桥面构造','本桥按二级公路设计，标准跨径 45 m，桥宽 11 m。上部结构采用 5 片后张法预应力混凝土简支 T 梁。设计使用年限 50 年，安全等级一级，环境类别为Ⅵ类。')
 block(177,'1','纵向布置')
 x0=left+22;k=(cw-44)/44.92;xf=lambda x:x0+(x+.46)*k;x1=xf(44.46)
 hdim(xf(-.5),xf(44.5),210,'标准跨径 45 000',230,8.8)
 rect(x0,229,x1-x0,28,SKY,N,.85);rect(x0,225,x1-x0,4,GD,N,.63);rect(x0,251,x1-x0,6,GD,N,.55)
 for j in range(9):
  u=xf(5.5*j);line(u,229,u,251,Q,.49,[2,1.6])
 tri(xf(0),258,4.2);tri(xf(44),258,4.2,True)
 hdim(xf(0),xf(44),282,'计算跨径 44 000 ＝ 8 × 5 500',270,8.9)
 cap(305,'图 1　纵向布置示意（单位为 mm，竖向放大）')
 para(330,'每片梁长 44.92 m，支座中心距两端各 0.46 m，计算跨径为 44.00 m。两端各留 40 mm 构造间隙，沿跨径每隔 5.50 m 设一道横隔梁，含两个支点共 9 道。')
 block(395,'2','横断面布置')
 a=left+30;z=(cw-60)/11000;yst=487
 def fx(v):return a+v*z
 hdim(a,fx(11000),429,'桥面全宽 11 000',yst-8,9)
 for v0,v1,lab in [(250,1750,'1 500'),(1750,5500,'3 750'),(5500,9250,'3 750'),(9250,10750,'1 500')]:
  hdim(fx(v0),fx(v1),451,lab,yst-9,8)
 for j in range(5):
  xc=fx(1100+2200*j);profile(xc,yst,z,480,False,False,sw=.68)
  line(xc,yst+9,xc,yst+2800*z+6,L,.42,[3,2]);mid(xc,yst+2800*z+19,'G'+str(j+1),'nb',9.25,T)
 rect(a,yst-5,cw-60,5,GD,N,.5)
 for v0 in [0,9250]:rect(fx(v0),yst-10,1750*z,5,SKY,Q,.48)
 for v0 in [0,10750]:rect(fx(v0),yst-29,250*z,19,GD,Q,.64)
 for xi in [3625,7375]:
  mid(fx(xi),475,'行车道','ya',8.6,Q)
 for j in range(4):hdim(fx(1100+2200*j),fx(3300+2200*j),642,'2 200',623,8.4)
 cap(664,'图 2　桥面分带及五片 T 梁横断面（单位为 mm）')
 y=para(690,'两侧各设 0.25 m 栏杆带和 1.50 m 人行道，中间为双向两车道。主梁间距 2.20 m，边梁中心距桥缘 1.10 m。汽车荷载取公路Ⅰ级，人群荷载取 ' + amount + ' kN/m²。')
 y=note(y+8,'整体梁格含 215 个节点和 374 个单元。CDN 验算 210 个主梁单元，其余 164 个为横向单元。')
 y=note(y,'G1、G5 为边梁，G2、G4 为次边梁，G3 为中梁。')
 stop(y)


def geom():
 pg(3,'设计简介  02','主梁截面及横向连接','主梁采用 C50 混凝土，梁高 2.80 m，计算跨高比为 15.71。梁端加厚腹板以布置锚具和承受支点附近的剪力，跨中下缘设马蹄以容纳纵向钢筋和钢束。')
 block(175,'3','跨中与端部截面')
 for j,w in enumerate((480,740)):
  cx=mx+(j-.5)*245;cy=224;k=.071
  profile(cx,cy,k,w,True,False)
  hdim(cx-1100*k,cx+1100*k,208,'2 200',cy,8.2)
  vdim(cx-94,cy,cy+2800*k,'2 800',cx-1100*k)
  hdim(cx-400*k,cx+400*k,438,'800',cy+2800*k,8.3)
  hdim(cx-w*k/2,cx+w*k/2,cy+785*k,str(w),None,8.3)
  vdim(cx+93,cy+2400*k,cy+2800*k,'400',cx+400*k,7.3)
  mid(cx,461,['（a）跨中 T280-W480','（b）梁端 T280-W740'][j],'ya',9,N)
 cap(481,'图 3　成桥计算截面与六束孔道（单位为 mm，红色为预应力孔道）')
 y=para(507,'自梁顶向下依次为 180 mm 翼板、100 mm 上承托、1 930 mm 直腹板、190 mm 下承托和 400 mm 马蹄，合计 2 800 mm。截面关于腹板中心线对称。')
 y=tab(554,['距近侧支座 / m','梁端至 2.2','2.2～3.3','3.3～4.4','4.4～5.5','5.5～6.6','6.6～22.0'],[['腹板厚 / mm','740','700','640','580','520','480']],[1.42,1.15,1,1,1,1,1.1],23,8.8,9.1,pad=2.5)
 block(633,'4','拼装与横隔梁')
 y=para(657,'标准内梁预制翼板取 1.80 m，梁间设 0.40 m 湿接缝。外梁外侧悬臂延长 0.20 m，五片预制翼板与四条湿接缝合计 2 × 2.00 ＋ 3 × 1.80 ＋ 4 × 0.40 ＝ 11.00 m。')
 y=para(y+5,'两道端横隔梁厚 240 mm、净高 1.95 m，七道中横隔梁厚 180 mm、净高 1.90 m。每道横隔梁连接 4 个梁间空档。横向连接达到设计强度后施工桥面系。')
 y=note(y+3,'梁格中每片梁按成桥等效翼宽 2.20 m 计算。预制、存放阶段沿用该等效截面，连接刚度在 CS3 激活。')
 stop(y)
def zprof(x,i):
 u=abs(x-22.46)
 return 290+180*i+(485+270*i)*np.where(u<=21.26,u*u,(2*u-21.26)*21.26)/(21.26*(44.92-21.26))
def yprof(x):
 t=np.clip(np.minimum(x,44.92-x)-1.3,0,6.2)/6.2
 return 184-99*t*t*(3-2*t)
def strands():
 pg(4,'设计简介  03','钢束线形、锚固与孔道','采用 1 × 7 型钢绞线，公称直径 15.2 mm，抗拉强度标准值为 1 860 MPa。每片梁 6 束，每束 16 股，按 3 排 2 列布置，全桥共 30 束。')
 block(176,'5','钢束定位')
 xx0=np.linspace(0,44.92,302);xx1=left+20;xx2=right-20
 fx=lambda x:xx1+x/44.92*(xx2-xx1)
 rect(xx1,205,xx2-xx1,115,'#F5F8F9',Q,.62)
 for x0 in [.46,11.46,22.46,33.46,44.46]:
  line(fx(x0),205,fx(x0),320,L,.53,[2,2]);mid(fx(x0),336,f'{x0:g}','num',8.1,Q)
 for j,c in enumerate([Rust,B,T]):
  yy=320-zprof(xx0,j)*115/2800
  poly(list(zip(fx(xx0),yy)),None,c,1.4,False)
  for x0 in [.46,11.46,22.46,33.46,44.46]:dot(fx(x0),320-zprof(x0,j)*115/2800,1.7,Wht,c,.8)
 legend(224,[('下排 N1、N2',Rust),('中排 N3、N4',B),('上排 N5、N6',T)],left+93)
 cap(357,'图 4　钢束立面投影（横坐标从左梁端起算，单位为 m，竖向放大）')
 rows=[]
 for pos,x in [('左梁端',0),('起点支座',.46),('平弯结束',7.5),('四分点',11.46),('跨中',22.46)]:
  rows.append([pos,f'{x:.2f}',f'±{yprof(x):.1f}']+[f'{zprof(x,i):.1f}' for i in range(3)])
 y=tab(375,['位置','距梁端 / m','横向偏距','下排高','中排高','上排高'],rows,[1.1,1.18,1,1,1,1],21.7,9.2,9.2,hi=(5,))
 y=note(y+17,'偏距及排高均为 mm，横向以腹板中线为零，竖向自梁底向上量取。右半跨按跨中镜像。')
 block(556,'6','线形与孔道构造')
 y=para(579,'竖向线形按两端 1.20 m 切线段与中部抛物线衔接。平弯在距端 1.30～7.50 m 区间内完成，设 t ＝ (x − 1.30) / 6.20，横向偏距绝对值为 184 − 99t²(3 − 2t) mm。')
 y=para(y+5,'孔道按外径 100 mm 控制。跨中同排净距 2 × 85 − 100 ＝ 70 mm，上下净距 180 − 100 ＝ 80 mm。直线段构造限值取 max(40，0.6 × 100) ＝ 60 mm。')
 y=para(y+5,'孔道内净面积应不小于 2 × 2 240 ＝ 4 480 mm²，内径宜取 90 mm。锚下采用配套承压板与螺旋筋，端部增配防劈裂钢筋网。张拉后及时压浆，浆体强度不低于 50 MPa。')
 y=note(y+2,'每束面积 2 240 mm²。两端对称张拉，控制应力 1 311.30 MPa，单束控制力 2 937.31 kN。')
 stop(y)
def reinforcement():
 pg(5,'设计简介  04','普通钢筋及耐久性构造','主梁纵筋和箍筋采用 HRB400 钢筋。跨中底部纵筋分两排布置，顶部纵筋沿翼板宽度均布。梁端增设两排纵筋，腹板内设置闭合箍筋。')
 block(174,'7','纵向普通钢筋')
 cx=left+108;cy=199;k=.0765
 profile(cx,cy,k,480,True,True)
 path=[(192,48),(192,2228),(352,2418),(352,2752)]
 poly([(cx+k*a,cy+k*b) for a,b in path]+[(cx-k*a,cy+k*b) for a,b in path[::-1]],None,T,.84,True)
 for sx in (-1,1):
  for val in range(16):dot(cx+sx*171*k,cy+(180+val*134)*k,11*k,T)
 leader(cx+171*k,cy+(180+10*134)*k,left+236,285,'腹板两侧抗扭纵筋示意',cc=T,zz=9.25)
 leader(cx+84*8*k,cy+75*k,left+236,213,'顶缘 25Φ32，间距 84 mm',cc=B,zz=9.3)
 leader(cx+192*k,cy+1100*k,left+236,261,'闭合箍筋 Φ16，纵向间距 100 mm',cc=T,zz=9.25)
 leader(cx+85*k,cy+(2800-650)*k,left+236,311,'6 束内置钢绞线，孔道 Φ100',cc=Rust,zz=9.2)
 leader(cx+240*k,cy+2640*k,left+236,363,'底缘两排各 9Φ32，间距 80 mm',cc=B,zz=9.2)
 txt(left+238,387,'两排中心至梁底分别为 80、160 mm','ya',8.65,Q)
 cap(439,'图 5　跨中纵筋、闭合箍筋与预应力孔道布置示意')
 rows=[['底部主筋','2 排各 9Φ32','14 476','合力点距底 120 mm'],['顶部纵筋','25Φ32','20 106','中心距顶 75 mm'],['梁端增配','6Φ32 ＋ 4Φ32','8 042','距顶 150、225 mm'],['抗剪箍筋','双肢 Φ16@100','402.12','每组双肢面积'],['抗扭箍筋','闭合 Φ16@100','201.06','单肢面积，与抗剪共用'],['抗扭纵筋','等效 32Φ22','12 164','沿闭合箍筋周边布置']]
 y=tab(459,['部位','配筋','面积 / mm²','说明'],rows,[.94,1.31,.97,1.78],22.1,9.2,9.25,'cccl',6)
 block(647,'8','连接与防护')
 y=para(670,'湿接缝取 C50，横向连接筋采用上下层 Φ16@150，横隔梁每侧配置 Φ16@150 钢筋网。梁端附加纵筋用于 740 mm 腹板段。连接筋、锚固和搭接按构造另行落实。')
 y=para(y+6,'Ⅵ 类化学腐蚀环境按 50 年使用期考虑。普通钢筋名义保护层取 40 mm，采用密实混凝土并加强养护。桥面设防水层，梁端封锚、泄水和接缝处重点防渗。')
 y=note(y+4,'抗扭纵筋按等效面积计入模型。湿接缝与横隔梁的构造钢筋不计入主梁纵向受力钢筋面积。')
 stop(y)


for pagefn in [arrangement,geom,strands,reinforcement]:pagefn()
print(ys);assert max(ys)<783;can.save()
