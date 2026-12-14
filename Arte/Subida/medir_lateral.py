"""Diagnóstico del giro bajo la iglesia. No crea pasos ni interviene en la malla de juego.
python medir_lateral.py PNOA_2025_437_4573.laz
python medir_lateral.py --local
"""
import sys,numpy as np,shapely as sg,collections
from scipy.spatial import cKDTree,Delaunay
from scipy.interpolate import LinearNDInterpolator
from medir_pretil import P,Q,T,N,L,R,G,antigua,xy,se,read,save,valorar,rangeq,hist,sha
ways=read(R.parents[1]/'BaseOriginal/Base_Sepulveda/Calles_OSM.json')
road=np.array(next(r[2] for r in ways if int(r[-1])==292739246))
A,B,C,D=road;L0=np.linalg.norm(B-A);L1=np.linalg.norm(C-B);L2=np.linalg.norm(D-C)
AB=(B-A)/L0;BC=(C-B)/L1;CD=(D-C)/L2
def frame(Q,origin,u):
 return np.column_stack([(Q-origin)@u,(Q-origin)@np.array([-u[1],u[0]])])
def eje(v):
 return np.array([A+np.clip(v,0,L0)[:,None]*AB,np.clip(v-L0,0,L1)[:,None]*BC,np.clip(v-L0-L1,0,L2)[:,None]*CD]).sum(axis=0)
def extract(src):
 import laspy
 assert sha(src)==read(R/'contraste_0530.json')['lidar']['sha256']
 a=[]
 with laspy.open(src) as f:
  for q in f.chunk_iterator(500000):
   x=np.asarray(q.x)-437250;y=np.asarray(q.y)-4572050
   cut=(abs(x+87)<15)&(abs(y-33)<14)&(np.asarray(q.withheld)==0)&(np.asarray(q.classification)!=7)
   if cut.any():
    z=q[cut];a.append(np.column_stack([x[cut],y[cut],np.asarray(z.z)-900,z.classification,z.intensity,z.gps_time,z.return_number,z.number_of_returns,z.point_source_id,z.scan_angle]))
 v=np.vstack(a);s,e=se(v[:,:2]).T
 x,y,z,c,i,t,n,nn,srcid,ang=v.T
 # Conservar los pulsos completos de los que hay al menos un retorno en el área de estudio.
 region=(s>=15)&(s<=34)&(e>=.75)&(e<=12)&(z>=100)&(z<=111.5)
 uu=np.unique(t[region])
 k=np.isin(t,uu);index=np.searchsorted(uu,t[k])
 assert np.unique(srcid[k]).size==1
 data=np.column_stack([v[k,:5],index,n[k],nn[k],srcid[k],ang[k]*.006]).round(6)
 base=read(R/'contraste_0530.json')
 out=dict(archivo_sha256=sha(src),origen_local=[437250,4572050,900],codigo_crs='EPSG:25830',campos=['X','Y','Z','clase','intensidad','pulso_local','número','total','pasada','ángulo_grados'],unidades='Metros en el sistema de juego. Sumar 900 m a Z. Los identificadores locales solo agrupan retornos de un mismo pulso.',datos=data.tolist(),credito=base['credito'])
 save('observaciones_lateral.json',out)
 return out
def plano_lineal(s,y):
 p=np.polyfit(s,y,1);fit=np.polyval(p,s)
 return dict(pendiente=round(float(p[0]),6),interseccion=round(float(p[1]),6),error_m=valorar(fit-y))
def perfil(Q,t,v):
 t=np.array(t);z=antigua(Q)
 out=[]
 for s,r,h in zip(t,Q,z):
  a,b=se(r);out.append([round(float(j),6) for j in [s,*r,a,b,h]])
 return out
def clasificar(w):
 x,y,z,c,i,t,n,nn,srcid,ang=w.T;s,e=se(w[:,:2]).T
 v,f=frame(w[:,:2],C,CD).T
 # Corredor de clase 2 del camino bajo y su prolongación medida en la parte recta sur.
 lowerA=(s>=18.5)&(s<=26.1)&(e>=2.30)&(e<=4.89)&(z>105.1)&(z<107.45)
 lowerB=(v>=.65)&(v<=9.0)&(abs(f)<1.14)&(z>103.)&(z<106.25)
 inside=np.zeros(len(w),dtype=bool)
 for idx in [353,354,494,495]:inside|=sg.contains_xy(sg.Polygon(G[idx][1][0]),x,y)
 low=(lowerA|lowerB)&(c==2)&(~inside)
 up=(s>=18.5)&(s<=26.95)&(e>=.87)&(e<=1.97)&(c==2)&(z>107.5)&(z<109.20)
 # Son franjas de observación, no superficies confirmadas de paso. Mantener la clase original.
 top=(s>20.5)&(s<=26.95)&(e>=1.84)&(e<=2.62)&(c>=3)&(c<=4)&(abs(z-(106.65+.091*s))<=.16)
 middle=(s>=23.98)&(s<=26.88)&(e>=2.44)&(e<=3.35)&(c>=2)&(c<=4)&(abs(z-(104.45+.145*s))<=.13)
 assert not any(np.sum(a&b)>0 for a,b in [(low,middle),(low,up),(up,top),(middle,top)])
 return dict(calle_baja=low,camino_superior=up,banda_superior=top,banda_intermedia=middle)
def bandas(w,masks):
 x,y,z,c,i,t,n,nn,srcid,ang=w.T;s,e=se(w[:,:2]).T
 p=[];both=(masks['banda_superior']|masks['banda_intermedia'])
 for u in np.unique(t[both]):
  k=np.flatnonzero(t==u);k=k[np.argsort(n[k])]
  if len(k)<2 or not masks['calle_baja'][k[-1]]:continue
  p.append(dict(indices=k.tolist(),numero=len(k),xy_z_local=w[k,:3].tolist(),cotas_absolutas_m=(w[k,2]+900).round(3).tolist(),diferencia_z_m=round(float(z[k[0]]-z[k[-1]]),3),distancia_xy_m=round(float(np.linalg.norm(w[k[0],:2]-w[k[-1],:2])),5)))
 out={}
 for name,k in masks.items():
  g=w[k]
  u=dict(n=int(k.sum()),indices=np.flatnonzero(k).tolist(),clases=hist(c[k]),perfil_s_m=rangeq(s[k]),perfil_e_m=rangeq(e[k]),z_m=rangeq(z[k]),residuo_cuadricula_m=valorar(antigua(g[:,:2])-z[k]))
  if name.startswith('banda'):
   u.update(recta_e_en_s=plano_lineal(s[k],e[k]),recta_z_en_s=plano_lineal(s[k],z[k]))
  out[name]=u
 return dict(bandas=out,pulsos_entre_niveles=p)
def tin(p,maxedge=1.1,tmin=.002):
 # Solo triángulos con los tres apoyos medidos. Se preservan huecos y no se extrapola.
 t=Delaunay(p[:,:2]);f=t.simplices
 q=p[f];d=q[:,1:,:]-q[:,:1,:]
 cross=np.cross(d[:,0],d[:,1])
 edges=np.linalg.norm(q[:,:,:2]-np.roll(q[:,:,:2],1,axis=1),axis=2)
 grade=np.linalg.norm(cross[:,:2],axis=1)/np.abs(cross[:,2])
 valid=(edges.max(axis=1)<=maxedge)&(grade<=.95)&(cross[:,2]>2*tmin)
 triangles=f[valid]
 poly=sg.union_all(sg.polygons(p[triangles,:2]))
 return t,triangles,valid,poly
def proyectar(p,t,ok,pts):
 idx=t.find_simplex(pts)
 valid=(idx>=0)&ok[idx]
 h=np.full(len(pts),np.nan)
 if valid.sum():
  q=idx[valid];u=t.transform[q,:2];v=t.transform[q,2]
  k=(u@(pts[valid]-v)[...,None])[...,0];bc=np.column_stack([k,1-k.sum(axis=1)])
  h[valid]=np.sum(p[t.simplices[q],2]*bc,axis=1)
 return h
def evaluar_tin(p,lim):
 t,f,v,area=tin(p,lim)
 used=np.unique(f)
 # Una vez retirado el propio punto, solo medir allí donde sigue existiendo apoyo.
 out=[];reg=[]
 for i,pt in enumerate(p):
  w=np.delete(p,i,axis=0);q,_,k,_=tin(w,lim)
  h=proyectar(w,q,k,pt[None,:2])[0]
  if not np.isfinite(h):continue
  out.append(h-pt[2]);reg.append(antigua(pt[None,:2])[0]-pt[2])
 aa=np.arange(-.50,9.001,.01);line=C+aa[:,None]*CD
 h=proyectar(p,t,v,line);u=np.isfinite(h)
 def intervalos(a,m):
  edges=np.diff(np.r_[False,m,False].astype(int))
  return [[round(float(a[i]),3),round(float(a[j-1]),3)] for i,j in zip(np.flatnonzero(edges==1),np.flatnonzero(edges==-1))]
 # Distancia en planta desde los dos segmentos visibles del eje al área observada.
 vs=np.arange(8.50,L0+L1,.01);qs=eje(vs)
 r=proyectar(p,t,v,qs)
 xx=np.arange(18.5,26.101,.01);camino=xy(xx,np.full(len(xx),3.70))
 d=dict(n=len(p),triangulos=len(f),puntos_usados=len(used),area_m2=round(area.area,5),componentes=sg.get_num_geometries(area).item(),clase_2_retirar_un_eco=valorar(np.array(out)),cuadricula_en_esos_puntos_con_todos_los_datos=valorar(np.array(reg)),tramos_del_eje_a_partir_del_codo=intervalos(aa,u),antes_del_codo_desde_8_50_m=intervalos(vs,np.isfinite(r)),distancia_hasta_vertice_codo=round(area.distance(sg.Point(C)),6),distancia_hasta_detencion=round(area.distance(sg.Point([-86.638733,37.8588433])),6),tramos_del_corte_e_3_70=intervalos(xx,np.isfinite(proyectar(p,t,v,camino))))
 return d,dict(vertices=p.round(4).tolist(),caras=f.tolist())
def medir(data):
 w=np.array(data['datos']);m=clasificar(w);result=bandas(w,m)
 x,y,z,c,i,t,n,nn,srcid,ang=w.T;s,e=se(w[:,:2]).T
 at=read(R.parent/'Calles'/'Atributos_OSM.json')
 version=next(v for v in at['vias'] if int(v['id'])==292739246)
 assert version['etiquetas']['highway']=='steps'
 pos=np.array([-86.638733,37.8588433])
 pts=eje(np.arange(10446,10644,3)/1000)
 pks=frame(pts,B,BC)[:,0]+L0
 idx=sg.LineString(road).project(sg.Point(pos))
 vq=idx+np.arange(-6,13)*.03;prof=eje(vq)
 assert np.linalg.norm(prof[6]-pos)<1.e-5
 near={}
 for name,pt in [('detencion',pos),('codo',C)]:
  sub={}
  for k,mask in m.items():
   sel=np.flatnonzero(mask);u=sel[np.argmin(np.linalg.norm(w[sel,:2]-pt,axis=1))]
   sub[k]=dict(d_m=round(float(np.linalg.norm(w[u,:2]-pt)),6),indice=int(u),xyz=w[u,:3].tolist(),clase=int(c[u]))
  near[name]=sub
 low=w[m['calle_baja'],:3]
 check={}
 for g in [.9,1.10,1.30]:
  d,b=evaluar_tin(low,g);check[str(g)]=d
  if g==1.10:
   b.update(activo=False,uso='Malla de inspección de la calle inferior solo donde hay apoyo de clase 2. La geometría no autoriza crear conexiones y queda excluida del terreno de juego.',credito=read(R/'control_escalera.json')['credito'])
   save('Calle_inferior_estudio.json',b)
 main=read(R/'prueba_pretil.json')['propuesta']['guiadas']
 blocked=[r for r in main if not r['fin']]
 assert all(r['linea']=='escalera_lateral' and np.linalg.norm(np.array(r['posicion_final'])-pos)<.00001 for r in blocked)
 result.update(fecha='2026-12-14',origen_local=data['origen_local'],P=P.tolist(),Q=Q.tolist(),T=T.tolist(),N=N.tolist(),sha256_laz=data['archivo_sha256'],sha256_lecturas=sha(R/'observaciones_lateral.json'),sha256_estudio=sha(R/'Calle_inferior_estudio.json'),eje=version,distancia_planimetra_vertices_m=np.r_[0,np.cumsum(np.linalg.norm(np.diff(road,axis=0),axis=1))].round(5).tolist(),xy_juego=road.tolist(),distancia_de_detencion_al_origen_m=round(idx,6),distancia_de_detencion_al_giro_m=round(L0+L1-idx,6),perfil_incidencia=perfil(prof,vq,None),campos_perfil=['Distancia OSM desde el extremo oeste','X','Y','S','E','Z local'],salto_en_15cm_m=round(float(antigua(prof)[6]-antigua(prof)[11]),6),observaciones_mas_cercanas=near,control_malla_inferior=check,detenciones=len(blocked),puntos_originales_sin_rasante_validada=True,credito=read(R/'control_escalera.json')['credito'])
 save('medicion_lateral.json',result)
 print('bandas',[(k,v['n'],v['clases'],v['residuo_cuadricula_m']) for k,v in result['bandas'].items()])
 print('pulsos',len(result['pulsos_entre_niveles']),[v for v in result['pulsos_entre_niveles'] if v['numero']==3])
 print('perfil',idx,result['distancia_de_detencion_al_giro_m'],result['salto_en_15cm_m'])
 print('cercanos',near)
 print('triangulacion',check['1.1'])
if __name__=='__main__':
 d=read(R/'observaciones_lateral.json') if '--local' in sys.argv else extract(sys.argv[1])
 medir(d)
