"""Conversión local, recorte virtual y comprobaciones compartidas por los dos guiones de Blender."""
from pathlib import Path
import os,json
import numpy as np
from mathutils import Vector
D=Path(__file__).resolve().parent
S=Path(os.environ.get('S',D.parent)).resolve()
SAL=Path(os.environ.get('RECTA_OUT',D)).resolve()
SAL.mkdir(parents=True,exist_ok=True)
def leer(p):return json.loads(Path(p).read_text())
def guardar(n,datos):(SAL/n).write_text(json.dumps(datos,ensure_ascii=False,indent=1,allow_nan=False)+'\n')
def fuente(n):return (SAL/n)if (SAL/n).exists() else D/n
P=leer(fuente('Perfil_recta.json'));R=leer(fuente('Terraza.json'))
eje=leer(S/'medicion_desembarco.json')
ori=np.array(eje['extremo']);T=np.array(eje['direccion_ascendente']);N=np.array(eje['normal_positiva'])
largo=eje['longitud_eje_m']
k=P['modulos']['10']['k']
qs=R['segmento']
Q0=np.array(qs['desde']);us=np.array(qs['direccion']);vs=np.array(qs['hacia_jardin'])
corte=np.array(R['diseño']['secciones'])
des=R['diseño']['desplazamiento']
jardin=leer(fuente('Apoyo_jardin.json'))
ajuste=np.array(jardin['base_ajustada'])
assert np.max(abs(ajuste[:,0]-corte[:,0]))<1.e-5
corte[:,6]=ajuste[:,1]
qmin,qmax=corte[0,0],corte[-1,0]
derecha=-2.165
izquierda=2.866
pie=87.52
cabeza=92.12
def se(p):
    s,e,z=p
    return Vector((*(ori+(s-largo)*T+e*N),z))
def te(p):
    t,e,z=p
    return se((t+k*e,e,z))
def qr(p):
    q,r,z=p
    return Vector((*(Q0+q*us+r*vs),z))
def cierre(q):
    return float(np.interp(q,corte[:,0],corte[:,6]))
def corona(q):
    return float(np.interp(q,corte[:,0],corte[:,3]))
def plataforma(q,r):
    a,b,c=R['suelo_alto']['plano']
    return a+b*q+c*r
def recorte(ob,escalera=True,terraza=True):
    # Solo en una copia de memoria. Retirar rasante y empedrado bajo las tres
    # alternativas. El juego y el archivo de escena común permanecen intactos.
    if ob.location.length>1e-5 or ob.rotation_euler.to_matrix().is_negative or any(abs(u-1)>1.e-6 for u in ob.scale):
        raise ValueError('Comprobar el origen y transformación del soporte.')
    M=ob.data
    xyz=np.empty((len(M.vertices),3),dtype=np.float32)
    M.vertices.foreach_get('co',xyz.ravel())
    caja=(xyz[:,0]>-68)&(xyz[:,0]<-49)&(xyz[:,1]>31)&(xyz[:,1]<64)
    h=xyz[caja].astype(float)
    a=h[:,:2]-ori
    s,e=a@T+largo,a@N
    t=s-k*e
    # Reserva bajo el diente y sus contornos. Se mantienen los extremos de enlace.
    dt=np.minimum(t-(pie+.015),cabeza-t)
    de=np.minimum(e-derecha+.235,izquierda-e+.235)
    peso=np.minimum(np.clip(dt/.415,0.,1.),np.clip(de/.32,0.,1.))
    tramo=P['modulos']['10']
    t0,t1,z0=tramo['s_inferior'],tramo['s_superior'],tramo['z_inferior']
    u=np.clip((t-t0+.5*tramo['huella'])/(tramo['huella']*10),0.,1.)
    z=z0+u*(tramo['z_superior']-z0)-.285
    zz=h[:,2]+np.minimum(0.,z-h[:,2])*peso
    antes=h[:,2].copy()
    if not escalera:zz=antes.copy()
    # El paño del jardín solo cambia en nodos sin observación de clase 2 de 2025.
    probados=0
    if terraza and ob.name.startswith('Rasante'):
        for i,j,x,y,z0,z1 in jardin['banda']['nodos']:
            m=(abs(h[:,0]-x)<.00001)&(abs(h[:,1]-y)<.00001)&(abs(h[:,2]-z0)<.0002)
            assert m.any(),(i,j,x,y,z0,z1)
            assert np.max(abs(zz[m]-h[m,2]))<.00001
            zz[m]=z1
            probados+=1
    h[:,2]=zz
    xyz[caja]=h
    M.vertices.foreach_set('co',xyz.ravel())
    M.update()
    parte=doblar(M,xyz) if probados else None
    return dict(objeto=ob.name,union=parte,cambios=int(np.sum(abs(antes-zz)>1.e-5)),jardin=probados,subida_maxima=round(float((zz-antes).max()),5),rebaja_maxima=round(float((antes-zz).max()),5))

def doblar(M,xyz):
    # Se altera la copia de malla que se encuentra en memoria. Los índices de
    # la cuadrícula son independientes de la numeración interna de Blender.
    import bmesh
    c=leer(fuente('Canto.json'))
    registros=np.array(c['origenes'])
    n=np.array(c['vertices'])
    arbol={}
    caja=np.flatnonzero((xyz[:,0]>-66.)&(xyz[:,0]<-53.)&(xyz[:,1]>41.)&(xyz[:,1]<61.))
    for j in caja:
        p=xyz[j]
        key=(round(float((152.5+p[0])*2.)),round(float((152.5-p[1])*2.)))
        if abs(.5*key[0]-152.5-p[0])<.00001 and abs(152.5-.5*key[1]-p[1])<.00001:arbol[611*key[1]+key[0]]=j
    remap={k:arbol[k]for k in registros if k>=0}
    assert max(np.max(abs(n[j]-xyz[remap[k]]))for j,k in enumerate(registros)if k>=0)<.00001
    bm=bmesh.new()
    bm.from_mesh(M);bm.verts.ensure_lookup_table()
    primeros={k:bm.verts[int(value)]for k,value in remap.items()}
    borrados=[]
    for a,b,d in c['sustituye']:
        f=bm.faces.get([primeros[a],primeros[b],primeros[d]])
        assert f is not None
        borrados.append(f)
    idx=borrados[0].material_index;suave=borrados[0].smooth
    for f in borrados:bm.faces.remove(f)
    puntos=[primeros[k]if k>=0 else bm.verts.new(n[j])for j,k in enumerate(registros)]
    for a,b,d in c['triangulos']:
        f=bm.faces.new((puntos[a],puntos[b],puntos[d]));f.material_index=idx;f.smooth=suave
    aristas={e for p in puntos for e in p.link_edges if not e.link_faces and e.verts[0]in puntos and e.verts[1]in puntos}
    for e in aristas:bm.edges.remove(e)
    bm.normal_update();bm.to_mesh(M);bm.free();M.update()
    return dict(caras_iniciales=len(borrados),caras_finales=len(c['triangulos']),nuevos=int((registros<0).sum()))

