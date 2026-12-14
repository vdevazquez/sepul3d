"""Contraste de la doble rasante junto al 0571 en Fernán González.
Las medidas usan solo datos públicos del proyecto. Ningún nodo se reescribe.
"""
from pathlib import Path
import hashlib,json,numpy as np
D=Path(__file__).resolve().parent
R=D.parents[5]
assert (R/'Arte/Nube/puntos.xyzc').is_file(),R
puntos=R/'Arte/Nube/puntos.xyzc'
malla=R/'Arte/Nube/suelo2025.json'
calles=R/'BaseOriginal/Base_Sepulveda/Calles_OSM.json'
parcelas=R/'BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json'
orto=R/'Arte/Subida/PNOA_expedita_2025.jpg'
firma=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def flotante(x): return round(float(x),5)
def vector(p):return [flotante(v) for v in p]
def geo(p):return vector(np.array(p)+np.array([437250,4572050,900])[:len(p)])
def volcar(q,f):f.write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n')
def leer(p):return json.loads(p.read_text())
def datos():
 n=puntos.stat().st_size//10
 x,y,z=np.fromfile(puntos,dtype='<i2',count=n*3).reshape(3,n).cumsum(axis=1)*.01
 c=np.fromfile(puntos,dtype='u1',count=n,offset=n*9)
 nubes=np.stack([x,y,z,c],1)
 franja=nubes[(abs(x+29.3)<3.5)&(abs(y-75)<1.5)]
 contexto=nubes[(abs(x+29.3)<12.4)&(abs(y-75)<11.6)]
 return contexto,franja
grid=np.array(leer(malla))
def cota(p):
 x,y=p;j=2*(152.5+x);i=2*(152.5-y);a,b=int(i),int(j);v=j-b;u=i-a
 if u+v<=1:return grid[a,b]*(1-u-v)+grid[a+1,b]*u+grid[a,b+1]*v
 return grid[a+1,b+1]*(u+v-1)+grid[a+1,b]*(1-v)+grid[a,b+1]*(1-u)
def cercano(linea,p):
 a=np.array(linea)[:-1];v=np.diff(linea,axis=0);longitud=np.linalg.norm(v,axis=1)
 u=np.clip(((p-a)*v).sum(axis=1)/longitud**2,0,1)
 b=a+v*u[:,None]
 d=np.linalg.norm(p-b,axis=1);i=d.argmin()
 return dict(distancia=flotante(d[i]),pk=flotante(longitud[:i].sum()+u[i]*longitud[i]),punto=geo([*b[i],cota(b[i])]))
def cerca(q,p):
 d=np.linalg.norm(p-q[:,:2],axis=1)
 v=q[d.argmin()]
 return dict(distancia=flotante(d.min()),punto=geo(v[:3]),clase=int(v[3]))
def plano(q):
 x=q[:,:2]-q[:,:2].mean(axis=0)
 A=np.c_[x,np.ones(len(x))]
 z=q[:,2]
 a=np.linalg.lstsq(A,z,rcond=None)[0]
 return dict(pendiente=vector(a[:2]),modulo=flotante(np.linalg.norm(a[:2])),residuo_p95=flotante(np.quantile(abs(A@a-z),.95)))
def perfil(q):
 return dict(n=len(q),z_min=flotante(q[:,2].min()+900),z_max=flotante(q[:,2].max()+900),
  z_mediana=flotante(np.median(q[:,2])+900),ajuste=plano(q))
def medir():
 contexto,franja=datos();suelo=franja[franja[:,3]==2]
 orden=suelo[:,2].argsort();cambio=np.diff(suelo[orden,2]).argmax()+1
 bajo=suelo[orden[:cambio]];alto=suelo[orden[cambio:]]
 dist=np.linalg.norm(alto[:,None,:2]-bajo[None,:,:2],axis=-1)
 i,j=np.unravel_index(np.argmin(dist),dist.shape)
 a,b=alto[i],bajo[j]
 centro=(a[:2]+b[:2])*.5
 eje=(a[:2]*(1-np.linspace(0,1,31)[:,None])+b[:2]*np.linspace(0,1,31)[:,None])
 metrica=np.array([cota(p)for p in eje])
 huella=leer(parcelas)[571][1][0]
 vias={c[5]:c for c in leer(calles)if c[5]in ('292739207','292739247')}
 resultado=dict(fuentes={str(f.relative_to(R)):firma(f)for f in(puntos,malla,calles,parcelas,orto)},
  coordenadas='EPSG 25830. E, N y cotas en metros. Puntos del vuelo de 13 de septiembre de 2025 al centímetro.',
  recinto=[*geo([-32.8,73.5]),*geo([-25.8,76.5])],clases={int(k):int(v)for k,v in zip(*np.unique(franja[:,3],return_counts=True))},
  alto=perfil(alto),bajo=perfil(bajo),minimo_entre_cotas=flotante(alto[:,2].min()-bajo[:,2].max()),
  par=dict(alto=geo(a[:3]),bajo=geo(b[:3]),distancia=flotante(dist[i,j]),
   desnivel=flotante(a[2]-b[2]),pendiente=flotante((a[2]-b[2])/dist[i,j]),
   cota_malla=vector([metrica[0]+900,metrica[-1]+900]),max_pendiente_malla=flotante(max(abs(np.diff(metrica)))*30/dist[i,j])),
  pie0571=cercano(huella+[huella[0]],centro),
  vias={k:dict(nombre=v[0],tipo=v[1],puente=bool(v[3]),tunel=bool(v[4]),**cercano(v[2],centro))for k,v in vias.items()},personajes={})
 posiciones=leer(D/'../Lugares.json')['lugares']
 caso=leer(D/'../C/Altura.json')[0]['pruebasAltura']
 minimo=min(caso,key=lambda r:r['aparente'])
 for nom,st in [('inicio1',posiciones[1]),('inicio15',posiciones[15]),('paso15',minimo)]:
  r=resultado['personajes'][nom]={}
  for id in 'pm':
   p=np.array(st[id]);r[id]=dict(punto=geo([*p,cota(p)]),suelo=cerca(suelo,p),alto=cerca(alto,p),bajo=cerca(bajo,p),
     parte571=cercano(huella+[huella[0]],p),via=cercano(vias['292739207'][2],p))
  r['separacion']=flotante(np.linalg.norm(np.array(st['p'])-st['m']))
  r['desnivel']=flotante(cota(st['m'])-cota(st['p']))
 volcar(resultado,D/'Contraste.json')
 print(resultado['alto'],resultado['bajo'],resultado['par'])
 print(resultado['vias'])
 print([(k,q['separacion'],q['desnivel'])for k,q in resultado['personajes'].items()])
if __name__=='__main__':medir()
