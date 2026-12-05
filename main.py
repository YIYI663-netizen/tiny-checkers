import json,os,random,sys,urllib.request
U=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("MAKEFUN_ENV_URL unset")
def post(p,b):
 q=urllib.request.Request(U+p,data=json.dumps(b).encode(),headers={"content-type":"application/json"})
 with urllib.request.urlopen(q) as r:return json.load(r)
D=[];JM={}
for i in range(32):
 r,f=i//4,(i%4)*2+(i//4&1);ds=[]
 for df,dr in((1,1),(-1,1),(1,-1),(-1,-1)):
  a,b=f+df,r+dr;s=l=-1
  if 0<=a<8 and 0<=b<8:
   s=b*4+a//2;c,d=f+2*df,r+2*dr
   if 0<=c<8 and 0<=d<8:l=d*4+c//2;JM[(i,l)]=s
  ds.append((s,l))
 D.append(ds)
R=random.Random(7);Z=[[R.getrandbits(64)for _ in range(5)]for _ in range(32)]
PV=[[0]*32 for _ in range(5)]
for i in range(32):
 r,f=i//4,(i%4)*2+(r&1)
 for p in(1,-1):
  a=r if p>0 else 7-r
  PV[p+2][i]=p*(100+7*a+(5 if 2<=f<=5 else 0)+(9 if a==6 else 0)+(5 if a==0 else 0))
 PV[4][i]=285+(4 if 1<r<6 and 1<f<7 else 0);PV[0][i]=-PV[4][i]
def jc(bd,i,s,path,out):
 p=bd[i];k=abs(p)==2;any=0
 for d in(range(4) if k else((0,1) if s>0 else(2,3))):
  m,l=D[i][d]
  if l>=0 and not bd[l] and bd[m]*s<0:
   v=bd[m];bd[m]=0;bd[i]=0;bd[l]=p;any=1
   if not k and l//4==(7 if s>0 else 0):out.append(path+(l,))
   elif not jc(bd,l,s,path+(l,),out):out.append(path+(l,))
   bd[i]=p;bd[m]=v;bd[l]=0
 return any
def gen(bd,s):
 out=[]
 for i in range(32):
  if bd[i]*s>0:jc(bd,i,s,(i,),out)
 if out:return out,1
 for i in range(32):
  p=bd[i]
  if p*s>0:
   for d in(range(4) if abs(p)==2 else((0,1) if s>0 else(2,3))):
    l=D[i][d][0]
    if l>=0 and not bd[l]:out.append((i,l))
 return out,0
SC=0;H=0;NP=0
def do(bd,mv):
 global SC,H,NP
 p=bd[mv[0]];dh=Z[mv[0]][p+2];dsc=-PV[p+2][mv[0]];bd[mv[0]]=0;cap=[];a=mv[0]
 for b in mv[1:]:
  if abs(b//4-a//4)==2:
   m=JM[(a,b)];v=bd[m];cap.append((m,v));bd[m]=0;dh^=Z[m][v+2];dsc-=PV[v+2][m]
  a=b
 cr=abs(p)==1 and a//4 in(0,7);np=p*2 if cr else p
 bd[a]=np;dh^=Z[a][np+2];dsc+=PV[np+2][a]
 SC+=dsc;H^=dh;NP-=len(cap)
 return p,cap,dsc,dh
def undo(bd,mv,st):
 global SC,H,NP
 p,cap,dsc,dh=st;bd[mv[-1]]=0;bd[mv[0]]=p
 for m,v in cap:bd[m]=v
 SC-=dsc;H^=dh;NP+=len(cap)
TT={};ND=[0];CAP=10**9
class X(Exception):pass
def qs(bd,s,al,be):
 ND[0]+=1
 if ND[0]>CAP:raise X
 mv,cp=gen(bd,s)
 if not cp:return s*(SC+(SC//6 if NP<=10 else 0))
 for m in mv:
  st=do(bd,m);v=-qs(bd,-s,-be,-al);undo(bd,m,st)
  if v>al:al=v
  if al>=be:break
 return al
def sr(bd,s,dep,al,be,ply):
 ND[0]+=1
 if ND[0]>CAP:raise X
 if dep<=0:return qs(bd,s,al,be)
 k=(H,s);e=TT.get(k);bm=None
 if e and e[0]>=dep:
  if e[2]==0:return e[1]
  if e[2]==1:al=max(al,e[1])
  else:be=min(be,e[1])
  if al>=be:return e[1]
  bm=e[3]
 mv,cp=gen(bd,s)
 if not mv:return -99999+ply
 def sc(m):
  v=10000 if m==bm else 0
  a=m[0]
  for b in m[1:]:
   if abs(b//4-a//4)==2:v+=10*abs(bd[JM[(a,b)]])
   a=b
  if abs(bd[m[0]])==1 and m[-1]//4 in(0,7):v+=50
  return v
 mv.sort(key=sc,reverse=True)
 a0=al;best=mv[0]
 for m in mv:
  st=do(bd,m);v=-sr(bd,-s,dep-1,-be,-al,ply+1);undo(bd,m,st)
  if v>al:al=v;best=m
  if al>=be:break
 TT[k]=(dep,al,2 if al<=a0 else 1 if al>=be else 0,best)
 return al
def choose(pos,legal):
 global SC,H,NP,CAP
 f=pos.split();bd=[{"b":1,"B":2,"w":-1,"W":-2,".":0}[c] for c in f[0]];s=1 if f[1]=="b" else -1
 if len(legal)==1:return legal[0]
 SC=0;H=0;NP=0
 for i,p in enumerate(bd):
  if p:SC+=PV[p+2][i];H^=Z[i][p+2];NP+=1
 cand=[]
 for t in legal:
  cand.append((tuple((ord(t[j+1])-49)*4+(ord(t[j])-97)//2 for j in range(0,len(t),2)),t))
 CAP=14000+(24-NP)*700;best=cand[0][1];ND[0]=0
 if len(TT)>300000:TT.clear()
 try:
  for dep in range(1,16):
   al=-1000000;cur=None;scored=[]
   for path,t in cand:
    st=do(bd,path);v=-sr(bd,-s,dep-1,-1000000,-al,1);undo(bd,path,st)
    scored.append((v,path,t))
    if v>al:al=v;cur=t
   scored.sort(key=lambda x:-x[0]);cand=[(p,t) for v,p,t in scored];best=cur
 except X:pass
 return best
while True:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  g=post("/move",{"game":g["game"],"move":choose(g["position"],g["legal_moves"])})
print("done",file=sys.stderr)
