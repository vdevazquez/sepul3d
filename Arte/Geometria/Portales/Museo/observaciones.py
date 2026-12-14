"""Ventana del Museo. Las coordenadas de juego y el recuento de superficies proceden de la pasada H05.
Se repite aquí el contraste de esas alturas visibles con las dos campañas.
No altera ninguna huella o cota del escenario.
"""
import sys
from scipy.optimize import least_squares
from pathlib import Path
import csv, numpy as np, json, shapely as sh
aqui=Path(__file__).resolve().parent
G=aqui.parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(aqui.parent))
from campanas import ventana
def escribir(nombre,datos):
 (aqui/nombre).write_text(json.dumps(datos,ensure_ascii=False,indent=1)+'\n', encoding='utf-8')

read=lambda p:list(csv.DictReader(open(p,encoding='utf-8-sig'),delimiter=';'))
A={r['id']:r for r in read(G/'Tramos_DGC.csv')}
P=json.load(open(G/'../../BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json'))
V=json.load(open(G/'volumenes.json'))
vistas=read(aqui/'medidas.csv')
partes=[(590,5),(586,0),(586,41),(566,4),(570,4),(560,4),(559,6),(559,7),(559,8),(571,4),(582,1)]
nubes=[(t,ventana(t,-48,8,66,125)) for t in (2018,2025)]
def Q(a):return np.quantile(a,[.05,.5,.95]).round(3).tolist() if len(a) else []
def info(i,j):
 k=f'F{i:04d}-00-{j:03d}'
 r=A[k];a,b=np.array([float(r['local_'+t+s])for s in '01' for t in 'XY']).reshape((2,2));w=np.linalg.norm(b-a);d=(b-a)/w
 normal=np.deg2rad(float(r['azimut_exterior_grados']));N=np.array([np.sin(normal),np.cos(normal)])
 rows=[r for r in vistas if r['arista']==k and r['modo'] in ['tercera','ocular'] and 169<=float(r['pk'])<=183]
 Z=min(float(r['zmin'])for r in rows),max(float(r['zmax'])for r in rows)
 print(k,Z,'zbase',np.round(V[i],2),'A',a,'B',b,'normal',np.round(N,2))
 pt=sh.Polygon(P[i][1][0],P[i][1][1:]).buffer(-.33)
 data={}
 for t,h in nubes:
  x,y,z,c=h[:,:4].T;u=(h[:,:2]-a)@d;v=(h[:,:2]-a)@N
  visto=(np.abs(v)<=.23)&(u>.24)&(u<w-.24)&(z>Z[0])&(z<Z[1])
  techo=sh.contains_xy(pt,x,y)
  met=np.unique(c[visto],return_counts=True)
  data[t]=dict(eco=int(visto.sum()),z_vista=Q(z[visto]),clases={int(x):int(y) for x,y in zip(*met)},n_techo=int(techo.sum()),z_techo=Q(z[techo]),z_clase6=Q(z[techo&(c==6)]),n_clase6=int((techo&(c==6)).sum()))
  print(t,*data[t].values())
 return dict(visible=Z,nube=data)
escribir('ecos.json',{str(i)+'/'+str(j):info(i,j)for i,j in partes})

def definir(i,j):
 p=P[i][1][0];a,b=map(np.array,[p[(j+1)%len(p)],p[j]]);w=np.linalg.norm(b-a);d=(b-a)/w;N=np.array([d[1],-d[0]])
 return a,b,w,d,N
def Q5(a):return np.round(np.quantile(a,[0,.05,.5,.95,1]),4).tolist() if len(a) else []
def proyectar(t,h):
 x,y,z,c=h[:,:4].T;u=(h[:,:2]-a)@d;v=(h[:,:2]-a)@N
 return u,v,z,c
def recta(u,v):
 r=least_squares(lambda p:v-p[0]-p[1]*u,[.5,.04],loss='soft_l1',f_scale=.063)
 return r.x
dic={}
a,b,w,d,N=definir(571,4)
def datos(i,j,t,op):
 h=nubes[0 if t==2018 else 1][1]
 A,B,W,D,K=definir(i,j)
 pt=sh.Polygon(P[i][1][0],P[i][1][1:]).buffer(-.33)
 x,y,z,c=h[:,:4].T;u=(h[:,:2]-A)@D;v=(h[:,:2]-A)@K
 mask=sh.contains_xy(pt,x,y)
 f=mask&op(u,v,z,c)
 return np.c_[u[f],v[f],z[f],c[f]],h[mask][:,:4]
for t in (2018,2025):
 a1,raw=datos(571,4,t,lambda u,v,z,c:(z>94.35)&(z<96.7))
 print(571,t,len(a1),len(raw))
 print('z',Q5(raw[:,2]))
 f=lambda p,x:np.minimum(np.minimum(p[0]+p[1]*x[:,0]+p[2]*x[:,1],p[3]+p[4]*x[:,0]+p[5]*x[:,1]),p[6]+p[7]*x[:,0]+p[8]*x[:,1])
 def fit(x):return least_squares(lambda p:f(p,x)-x[:,2],[94.62,.02,-.42,97.66,.01,.446,95,.42,0],loss='soft_l1',f_scale=.055).x
 r=fit(a1);print('faldones',r.round(3));print('residuo',Q5(abs(f(r,a1)-a1[:,2])))
 idx=np.arange(len(a1));err=np.concatenate([abs(f(fit(a1[idx%5!=j]),a1[idx%5==j])-a1[idx%5==j,2]) for j in range(5)])
 print('validacion',Q5(err))
 dic['571_'+str(t)]={'n':len(a1),'todos':len(raw),'coef':r.tolist(),'err':Q5(abs(f(r,a1)-a1[:,2])),'muestra_retenida':Q5(err),'z_todas':Q5(raw[:,2])}
 for i,j in [(559,7),(560,4)]:
  a2,r0=datos(i,j,t,lambda u,v,z,c:((v<-1.5)&(v>-5.0))if i==559 else ((v<-.33)&(v>-4.0)&(z<81.5)))
  print(i,t,len(a2),Q5(a2[:,2]),dict(zip(*np.unique(a2[:,3],return_counts=True))))
  dic[str(i)+'_'+str(t)]={'n':len(a2),'todos':len(r0),'z':Q5(a2[:,2]),'clases':{str(int(x)):int(y)for x,y in zip(*np.unique(a2[:,3],return_counts=True))}}
escribir('alturas.json',dic)

# Alcance de la cubierta 0590 por tramos. El retorno extremo no implica una pared en ese plano.
a,b,w,d,N=definir(590,5)
json0={'A':a.tolist(),'B':b.tolist(),'T':d.tolist(),'N':N.tolist(),'ancho':w}
for t,h in nubes[::-1]:
 u,v,z,c=proyectar(t,h)
 f=(u>.20)&(u<w-.20)&(v>-1.0)&(v<1.8)&(z>86.80)&(z<87.95)
 p=(u>.20)&(u<w-.20)&(v>-.20)&(v<1.8)&(z>79.65)&(z<86.8)&(c==6)
 r=least_squares(lambda r:z[f]-(r[0]+r[1]*u[f]+r[2]*v[f]),[87.2,0,-.18],loss='soft_l1',f_scale=.045)
 res=abs(z[f]-(r.x[0]+r.x[1]*u[f]+r.x[2]*v[f]))
 print('PLANO',t,r.x, int(f.sum()),Q5(res))
 print('exteriores .54 y .8',sum(f&(v>.54)),sum(f&(v>.8)),Q5(v[f]))
 puntos=[]
 for delta in [0,.20,.35]:
  ext=[int(np.argmax(np.where(f&(u>=x)&(u<x+1),v,-99))) for x in np.arange(delta,14.85,1) if (f&(u>=x)&(u<x+1)).any()]
  coef=recta(u[ext],v[ext]);print('recta',delta,coef,'zext',Q5(z[ext]),'u0 y u15',coef[0],coef[0]+15*coef[1])
  puntos.extend(ext)
 pts=np.unique(puntos)
 lin=recta(u[pts],v[pts])
 disp=Q5(v[pts]-lin[0]-u[pts]*lin[1]);print('RECTA TOTAL',lin,disp)
 probe=[]
 for s in [.5,3,5,8,10,12,14.75]:
  e=s*lin[1]+lin[0];H=(r.x[0]+r.x[1]*s+r.x[2]*e);probe.append([s,e,H])
 print(np.round(probe,3))
 obs=np.column_stack([u,v,z,c])[p]
 if len(obs):
  print(t,'lateral -0.49 m',np.round(np.column_stack([obs[:,:3],obs[:,1]-lin[0]-lin[1]*obs[:,0]+.49])[obs[:,0].argsort()],3))
 json0[str(t)]={'plano':r.x.tolist(),'n':int(f.sum()),'residuo_plano_abs_m':Q5(res),'ecos_fuera_0_54_m':int(sum(f&(v>.54))),'ecos_fuera_0_8_m':int(sum(f&(v>.8))),'extremos':len(pts),'regresion_maximos':lin.tolist(),'residuos_q5_m':disp,'max_alcances_por_tramo':np.round(np.array(probe),3).tolist()}
escribir('vuelo590.json',json0)

# Ensayo independiente del plano de fachada con los ecos laterales.
a,b,w,d,N=definir(590,5)
stud={}
for t,h in nubes:
 u,v,z,c=proyectar(t,h)
 m=(u>.20)&(u<w-.20)&(v>-.20)&(v<1.8)&(z>79.65)&(z<86.8)&(c==6)
 if t==2018:
  co=recta(u[m],v[m]);err=abs(v[m]-co[0]-co[1]*u[m]);print('est 2018',co,Q5(err))
  v0=co[0]+co[1]*w;print('extremo',v0)
  assert m.sum()==16
  vals=[]
  for val in np.random.default_rng(560).integers(0,16,(55,16)):
   fit=recta(u[m][val],v[m][val]);vals.append([fit[0],fit[1],fit[0]+fit[1]*w])
  print('variación',np.round(np.percentile(vals,[5,50,95],axis=0),3))
  stud.update(n_2018=int(m.sum()),pared_2018=co.tolist(),extremo_2018=v0,sensibilidad_55_tandas=np.percentile(vals,[5,50,95],axis=0).round(4).tolist(),error_abs_2018=Q5(err))
  continue
 print('control lateral 2025',v[m]-co[0]-co[1]*u[m])
 f=(u>.20)&(u<w-.20)&(v>-1.0)&(v<1.8)&(z>86.80)&(z<87.95)
 pts=[]
 for x in np.arange(0,15,1.):
  assert (f&(u>=x)&(u<x+1)).any()
  i=np.argmax(np.where(f&(u>=x)&(u<x+1),v,-99))
  pts.append([u[i],v[i],z[i],v[i]-co[0]-co[1]*u[i]])
 print('vuelo comparado',Q5(np.array(pts)[:,3]))
 print('dif z con tejas antiguas',Q5(np.array(pts)[:,2]-87.092-.106/w*np.array(pts)[:,0]-.062))
 print('ecos suelo 2025 fachada hasta kerb')
 m=(u>.20)&(u<w-.20)&(v>-.2)&(v<1.55)&(c==2)
 print(int(m.sum()),Q5(v[m]-co[0]-co[1]*u[m]), np.round(np.column_stack([u,v,z])[m&(v<co[0]+co[1]*u)],3))
 stud.update(teja_cotas_2025_Q=Q5(np.array(pts)[:,2]-87.092-.106/w*np.array(pts)[:,0]-.062),voladizo_2025_Q=Q5(np.array(pts)[:,3]),eco_suelo_2025_n=int(m.sum()),dist_suelo_2025_Q=Q5(v[m]-co[0]-co[1]*u[m]))
escribir('lateral590.json',stud)

# Comprobar qué superficie se encerraría y si afecta a la puerta del retorno.
param=stud
co=np.array(param['pared_2018'])
def G0(t):return a+d*t+N*(co[0]+co[1]*t)
en_suelo=[]
for row in [0,.08,.17,.25,.36,.47,.55,.66]:
 band=sh.Polygon([a,b,G0(w)+N*row,G0(0)+N*row])
 if row==0:print('alt',G0(0),G0(w),band.area)
 for t,h in nubes:
  u,v,z,c=proyectar(t,h)
  inside=sh.contains_xy(band,h[:,0],h[:,1])&np.isin(c,[2,11])
  en_suelo.append(dict(ano=t,ampliacion_m=row,suelo=int(inside.sum())))
  print(t,row,int(inside.sum()), np.round(np.column_stack([u,v,z,c])[inside][:4],3).tolist() if row<.1 else '',end=' / ')
 print()
geom=sh.Polygon([a,b,G0(w),G0(0)])
topo={}
for i,p in enumerate(P):
 if i==590:continue
 edge=sh.Polygon(p[1][0],p[1][1:])
 dd=geom.distance(edge)
 if dd<3.5:
  topo[str(i)]={'dist':dd,'solape_area':geom.intersection(edge).area}
  print(i,dd,geom.intersection(edge).area)
marcha=json.loads((aqui/'marcha.json').read_text())
def dd(que):
 zz=sorted((float(geom.distance(sh.Point(r[que][:2]))),j)for j,r in enumerate(marcha[33:]))
 return zz[:1]
rutas={k:dd(k) for k in ['camara','ojo','p']}
print('rutas',rutas)
u,v,z,c=proyectar(2018,nubes[0][1])
print('c2 dist 2018')
m=(u>.2)&(u<w-.2)&(v>-.2)&(v<1.8)&np.isin(c,[2,11])
print(int(m.sum()),Q5(v[m]-co[0]-co[1]*u[m]))
p=P[590][1][0]
S1=sh.LineString([G0(0)-d*3,G0(w)+d*3])
d0=np.array(p[6])-np.array(p[7]);d0/=np.linalg.norm(d0)
d1=np.array(p[5])-np.array(p[4]);d1/=np.linalg.norm(d1)
ext=[]
for j,n,t in [(6,7,d0),(5,4,d1)]:
 l=sh.LineString([p[n],np.array(p[j])+t*3]);x=S1.intersection(l)
 if x.is_empty:continue
 print('corte rectas',j,p[j],x,sh.Point(p[j]).distance(x), np.dot(np.array(x.xy).ravel()-a,d));ext.append([j,x.x,x.y,sh.Point(p[j]).distance(x)])
escribir('contraste590.json',{'anclajes':[G0(0).tolist(),G0(w).tolist()],'area_desde_huella_m2':geom.area,'dist_otras':topo,'rutas':rutas,'suelo_por_banda':en_suelo,'corte_prolongaciones':ext,'n_2018_c2_c11':int(m.sum()),'d_2018_suelo':Q5(v[m]-co[0]-co[1]*u[m])})
