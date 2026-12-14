"""Selección de la franja vertical de terreno entre Borde y la 0585.
No modifica las alturas, el terreno, las colisiones ni el coronamiento.
La geometría se expresa como ternas XYZ locales con 1 m por unidad.
"""
import json,hashlib
import numpy as np
from collections import Counter
from pathlib import Path
from shapely import Polygon,union_all
d=Path(__file__).resolve().parent
g=d.parents[1];arte=g.parent
read=lambda p:json.loads(p.read_text(encoding='utf8'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
borde=arte/'Nube/Borde.json'
pie=arte/'Nube/bajo0585.json'
suelo=arte/'Nube/suelo2025.json'
secciones=arte/'Precision/Barbacana/roturas.json'
s=read(secciones)
O,T,N=[np.array(s[k])for k in ('O_local','T','N')]
local=lambda p:np.stack([(p[...,:2]-O)@T,(p[...,:2]-O)@N,p[...,2]],axis=-1)
a,b=local(np.c_[s['solape_norte']['huella_local'][1:3],np.zeros(2)])[:,:2]
maxu=lambda w:b[0]+(w-b[1])*(b[0]-a[0])/(b[1]-a[1])
def candidatos():
    q=read(borde);A=np.array(q['vertices'])
    for i,(a,b,c,m)in enumerate(q['triangulos']):
        if m==0:yield 'B'+str(i),A[[a,b,c]]
    excl={tuple(x)for x in q['celdas']}
    p=read(pie);ocultas=set(p['indices'])
    cortes={z['indice']:z['triangulos']for z in p['cortes']}
    Z=read(suelo)
    for i in range(207,223):
        for j in range(322,340):
            if (i,j) in excl:continue
            vs=np.array([[.5*(j+x)-152.5,152.5-.5*(i+y),Z[i+y][j+x]]for x,y in [(0,0),(0,1),(1,0),(1,1)]])
            for lr,ids in enumerate([[0,1,2],[1,3,2]]):
                k=2*(i*610+j)+lr
                if k in ocultas:continue
                if k not in cortes:yield 'R'+str(k),vs[ids]
                else:
                    for z,t in enumerate(cortes[k]):yield 'C'+str(k)+'_'+str(z),np.array(t)
def recortar(v,f):
    w=[]
    for i,a in enumerate(v):
        b=v[(i+1)%len(v)]
        ea,eb=f(a),f(b)
        if ea>=0:w.append(a)
        if (ea>0 and eb<0) or(ea<0 and eb>0):
            w.append(a+(b-a)*(ea/(ea-eb)))
    return w
def seleccionar():
    t=[]
    umbral=.45
    minimo=76.88
    for id,tri in candidatos():
        a,b,c=tri
        n=np.cross(b-a,c-a)
        if np.linalg.norm(n)<1.e-10:continue
        n/=np.linalg.norm(n)
        if n[2]>umbral or n[:2]@N>-.39:continue
        u,w,z=local(tri).T
        if u.max()<21.50001 or u.min()>22.571 or w.min()>.9 or w.max()<-1.65:continue
        v=recortar(tri,lambda p:local(p)[0]-21.50025)
        v=recortar(v,lambda p:maxu(local(p)[1])-local(p)[0]+.001)
        v=recortar(v,lambda p:p[2]-minimo)
        if len(v)<3:continue
        v=np.array(v)
        if Polygon(local(v)[:,[0,2]]).area<1.e-7:continue
        t.append((id,n,v))
    return t
def main():
    idx={};caras=[];normal=[];id=[];aristas=Counter()
    planos=[]
    polys=[]
    for nombre,n,vertices in seleccionar():
        ids=[]
        for v in vertices:
            k=tuple(v.round(7));ids.append(idx.setdefault(k,len(idx)))
        assert len(set(ids))==len(ids)
        c=local(vertices)
        polys.append(Polygon(c[:,[0,2]]))
        z0,w0=c[0,[2,1]]
        for a,b in zip(ids,ids[1:]+ids[:1]):aristas[tuple(sorted([a,b]))]+=1
        normal.append(n)
        id.append(nombre)
        caras.append(ids)
    V=np.array(list(idx))
    E=[e for e,n in aristas.items()if n==1]
    assert max(aristas.values())==2
    nodos=Counter(i for e in E for i in e)
    assert set(nodos.values())=={2},nodos
    geom=union_all(polys)
    print('caras',id,'cubierta',geom.geom_type,geom.area,sum(k.area for k in polys),'mínimo',min(k.area for k in polys))
    assert abs(sum(k.area for k in polys)-geom.area)<1e-6
    deltas=-(np.array(normal)[:,:2]@N)*.015
    record=dict(origen='Metros locales del proyecto. Paramento del extremo norte de Barbacana.',
       metodo='Se recortan exclusivamente caras de terreno visibles en la junta, más inclinadas de 63 grados y orientadas a la calle. Extremos por recta del límite de 0585 y u=21,5 del Borde. Se corta a z 76,88 para mantener libre la franja peatonal.',
       sha256={p.name:sha(p)for p in [borde,pie,suelo,secciones]},
       espacio={'N':N.tolist(),'O':O.tolist(),'T':T.tolist()},
       salida_m=.015,entrada_m=.009,
       limite='Revestimiento aproximado sobre triángulos existentes. Sin datos sobre roca al pie o peldaños. No da continuidad al remate superior.',
       puntos=V.tolist(),caras=caras,fuentes=id,bordes=E,
       contacto=dict(n_vertices=len(V),n_caras=len(caras),n_bordes=len(E),
          z_min_max_m=[round(float(f(V[:,2])),6)for f in (min,max)],
          u_min_max_m=[round(float(f(local(V)[:,0])),6)for f in (min,max)],
          area_proyectada_m2=round(float(geom.area),6),
          inclinacion_minima_grados=round(float(np.rad2deg(np.arccos(max(np.array(normal)[:,2])))),5),
          separacion_normal_min_max_m=[round(float(f(deltas)),6)for f in (min,max)]))
    print(record['contacto'])
    (d/'Junta.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
if __name__=='__main__':main()
