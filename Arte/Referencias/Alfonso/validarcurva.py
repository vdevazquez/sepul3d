"""Control directo de los GLB. Verifica contorno XY, apoyo, UV, orientación y topología.
Por defecto lee los modelos integrados en Referencias. Para cotejar una variante se puede indicar otra carpeta.
"""
from pathlib import Path
from collections import Counter
import json,sys,numpy as np
from shapely.geometry import Polygon,Point
from shapely.ops import unary_union
from union import leer_lote,G
from base import D,leer,guardar,sha,suelo,niveles,r
def verificar(carpeta,id,fichero,material):
 prefijo=id+'_ensayo'
 glb=carpeta/(prefijo+'.glb')
 t=leer_lote(glb)
 d=leer(glb.with_suffix('.json'))
 assert d['sha256']==sha(glb)
 obs=carpeta/d['mobiliario']
 assert sha(obs)==sha(D/fichero)==d['sha256_prismas']
 contornos=leer(obs)
 assert list(t)==[material]
 obj=t[material]
 a=obj['caras']
 XYZ=lambda v:v[:,:,[0,2,1]]*[1,-1,1]
 V=XYZ(a['POSITION']+obj['t'])
 N=XYZ(a['NORMAL'])
 n=len(V);assert n==d['malla']['triangulos']
 normales=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]);areas=np.linalg.norm(normales,axis=1)*.5
 volumen=np.einsum('nt,nt->n',V[:,0],normales).sum()/6
 UV=a['TEXCOORD_0'];u,v=UV[:,1]-UV[:,0],UV[:,2]-UV[:,0]
 uvarea=np.abs(u[:,0]*v[:,1]-u[:,1]*v[:,0])*.5
 assert areas.min()>1e-8 and uvarea.min()>1e-10
 dot=np.sum(N*(normales/(2*areas[:,None]))[:,None,:],axis=2)
 assert dot.min()>.98 and volumen>0
 vertices,ind=np.unique(V.reshape(-1,3),axis=0,return_inverse=True)
 f=ind.reshape(-1,3)
 dirigidas=Counter((i,j)for a in f for i,j in zip(a,np.roll(a,-1)))
 assert all(n==1 and dirigidas[(j,i)]==1 for (i,j),n in dirigidas.items())
 E=len(dirigidas)//2
 assert len(vertices)-E+n==2
 lista=[Polygon(m['puntos'])for m in contornos]
 assert all(q.exterior.is_ccw and q.is_valid for q in lista)
 pol=unary_union(lista)
 assert pol.geom_type=='Polygon' and not pol.interiors and abs(sum(q.area for q in lista)-pol.area)<1e-7
 superficie=unary_union([Polygon(v[:,:2])for v in V if Polygon(v[:,:2]).area>1e-12])
 desv=pol.symmetric_difference(superficie).area
 assert desv<1e-5,(desv,superficie.area,pol.area)
 esperado=[];sondas=[];margen=[]
 for m in contornos:
    assert m['Zsuperior']==max(m['Zcorona']) and m['Zinferior']==min(vertices[:,2]).round(6)
    p=np.asarray(m['puntos'])
    if id=='Curva':
        for a,b,h in [(p[0],p[1],m['Zcorona'][0]),(p[2],p[3],m['Zcorona'][2])]:
            for u in [.25,.75]:esperado.append([*(u*a+(1-u)*b),h])
        margen.append(m['Zsuperior']-min(m['Zcorona']))
    else:
        centro=np.array(leer(D/'LecturaPeana.json')['encaje_xy_m']['centro'])
        esperado.extend([[*(a*.977+.023*centro),m['Zsuperior']]for a in p])
        margen.append(0.)
    for j,(a,b)in enumerate(zip(p,np.roll(p,-1,axis=0))):
        for u in np.linspace(0,1,25,endpoint=False):
            q=(1-u)*a+u*b
            h=(1-u)*m['Zcorona'][j]+u*m['Zcorona'][(j+1)%len(p)]
            piso=suelo(*q)
            sondas.append((h-piso,piso-m['Zinferior']))
 sondas=np.asarray(sondas)
 esq=np.linalg.norm(np.asarray(esperado)[:,None,:]-vertices[None,:,:],axis=2).min(axis=1)
 assert max(esq)<1e-5 and sondas.min()>0
 vista={}
 for k,o in leer(G/'Opticas.json').items():
    xyz=o['xyz']
    dist=Point(*xyz[:2]).distance(pol)
    if dist<.275:raise ValueError((k,id,dist))
    if k not in ('C95','C99','C103','C104'):continue
    ndc=np.c_[vertices,np.ones(len(vertices))]@np.asarray(o['ndc_filas']).T
    q=ndc[:,:3]/ndc[:,3:]
    dentro=(np.abs(q).max(axis=1)<=1)&(ndc[:,3]>0)
    vista[k]=dict(distancia_XY_m=r(dist),margen_pie_m=r(dist-.275),vertices_en_cuadro=int(dentro.sum()),vertices_totales=int(len(q)))
 return dict(id=id,sha256_glb=d['sha256'],sha256_prismas=d['sha256_prismas'],material=material,primitivas=len(t),triangulos=n,aristas=E,vertices=len(vertices),
            superficie_m2=r(sum(areas)),volumen_incluida_base_m3=r(volumen),area_min_mm2=r(areas.min()*1e6),area_uv_min_mm2=r(uvarea.min()*1e6),
            coseno_min_normal_cara=r(dot.min()),area_en_planta_m2=r(pol.area),diferencia_planta_mm2=r(desv*1e6),
            error_max_anclas_mm=r(max(esq)*1000),mayor_exceso_Z_por_prisma_m=r(max(margen)),altura_corona_sobre_rejilla=niveles(sondas[:,0]),base_enterrada=niveles(sondas[:,1]),camaras=vista)
def principal(carpeta):
 c=verificar(carpeta,'Curva','Prismas.json','Mampostería clara')
 p=verificar(carpeta,'Peana','PrismasPeana.json','Piedra')
 return dict(nota='La proyección cuenta vértices en el campo de la cámara, sin interpretar oclusiones. El perfil biselado no afecta a la huella de contacto en planta. Las cotas del muro se conservan en los extremos aunque la colisión del motor usa un máximo por tramo.',curva=c,peana=p)
if __name__=='__main__':
 if len(sys.argv)>3:raise SystemExit('Uso python validarcurva.py [control.json] [carpeta GLB]')
 q=principal(Path(sys.argv[2])if len(sys.argv)>2 else D.parent)
 if len(sys.argv)>1:guardar(sys.argv[1],q)
 else:print(json.dumps(q,ensure_ascii=False,indent=1))
