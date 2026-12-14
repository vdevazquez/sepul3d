"""Límites de paso y coincidencia de las mallas de ensayo, en coordenadas métricas."""
from pathlib import Path
import math, json, hashlib, sys
import numpy as np
import shapely as sh
D=Path(__file__).resolve().parent
G=D.parents[1]
sys.path.insert(0,str(G))
sys.dont_write_bytecode=True
from leer_glb import primitivas
def leer(p):return json.loads(Path(p).read_text(encoding="utf-8"))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def zsuperior(triangulos,contorno):
    # Recorte de las caras del GLB sobre la envolvente convexa. Los límites
    # de la losa pueden cruzar un prisma sin que haya ningún vértice dentro.
    v=np.asarray(contorno)
    a=triangulos[:,:,:2].max(1);b=triangulos[:,:,:2].min(1)
    ids=np.where(((a>=v.min(0)-.00001)&(b<=v.max(0)+.00001)).all(1))[0]
    ids=ids[np.argsort(-triangulos[ids,:,2].max(1))]
    signos=[]
    for p,q in zip(v,np.roll(v,-1,axis=0)):
        e=q-p
        n=np.array([-e[1],e[0],0.])/np.linalg.norm(e)
        signos.append((n,p@n[:2]-.00001))
    mejor=-math.inf
    for j in ids:
        t=triangulos[j]
        if t[:,2].max()<mejor:break
        poly=list(t)
        for normal,c in signos:
            restos=[]
            if not poly:break
            for p,q in zip(poly,poly[1:]+poly[:1]):
                x=p@normal-c;y=q@normal-c
                if x>=0:restos.append(p)
                if (x>=0)!=(y>=0):restos.append(p+x/(x-y)*(q-p))
            poly=restos
        if poly:mejor=max(mejor,max(p[2]for p in poly))
    assert math.isfinite(mejor)
    return float(mejor)
def control(k,n):
    p,=G.parent.glob('*/'+k+'_ensayo.glb')
    ficha=p.with_suffix('.json')
    meta=leer(ficha)
    assert not meta['sustituye_visual'] and not meta['sobre_parte']
    camino=p.parent/meta['mobiliario']
    prismas=leer(camino)
    assert sha(camino)==meta.get('sha_prismas',meta.get('sha256_prismas'))
    assert len(prismas)==n
    (nombre,v,normales,c,uv,f),=primitivas(p)
    assert len(f)==meta['malla']['triangulos']
    assert np.isfinite(np.c_[v,normales,c,uv]).all()
    assert np.ptp(uv,axis=0).min()>.05
    e=float(np.max(abs(np.linalg.norm(normales,axis=1)-1)))
    assert e<.00001
    apt=v[f]
    area=.5*np.linalg.norm(np.cross(apt[:,1]-apt[:,0],apt[:,2]-apt[:,0]),axis=1)
    assert area.min()>1.e-10
    huella=[];ad=(0,0)
    for i,elemento in enumerate(prismas):
        q=sh.Polygon(elemento['puntos'])
        assert q.is_valid and q.exterior.is_ccw
        assert abs(elemento['Zsuperior']-elemento['Zinferior']-elemento['alto'])<.00002
        huella.append(q)
    forma=sh.union_all(huella)
    assert forma.geom_type=='Polygon' and not forma.interiors
    vertices=np.unique(v,axis=0)
    q=sh.points(vertices[:,:2])
    dv=sh.distance(q,forma)
    assert dv.max()<.00001
    datos=[]
    for i,(poligono,fisico) in enumerate(zip(huella,prismas)):
        adyacentes=vertices[sh.distance(q,poligono)<=.00001]
        assert len(adyacentes)>0
        z=zsuperior(apt,fisico['puntos'])
        assert z>=float(adyacentes[:,2].max())-.00001
        datos.append(dict(indice=i+1,cota_malla_m=z,cota_prisma_m=fisico['Zsuperior'],
                         diferencia_m=round(float(z-fisico['Zsuperior']),7)))
    diferencias=np.array([i['diferencia_m']for i in datos])
    assert diferencias.max()<.00001
    conjunto={'archivos':{f.relative_to(G.parent).as_posix():sha(f)for f in (p,ficha,camino)},
             'material':nombre,'triangulos':len(f),'vertices_distintos':len(vertices),'superficie_en_planta_m2':forma.area,
             'prismas':len(prismas),'maximo_fuera_xy_m':round(float(dv.max()),7),
             'diferencia_global_z_m':round(float(v[:,2].max()-max(o['Zsuperior'] for o in prismas)),7),
             'min_max_diferencia_tramos_m':np.round([diferencias.min(),diferencias.max()],7).tolist(),
             'error_normal':e,'area_minima_tri_m2':float(area.min()),'extension_uv':np.round(np.ptp(uv,axis=0),7).tolist(),
             'cotas':datos}
    print(k,{a:b for a,b in conjunto.items()if a not in('archivos','cotas')})
    return conjunto
def main():
    datos={'criterio':'Comparación estática de cada GLB con su envolvente de movimiento. Se recorta cada cara contra los planos verticales de cada prisma convexo, con tolerancia XY de 0,01 mm, y se mide la Z máxima. La diferencia es malla menos prisma. Los encuentros y la junta de las piedras pueden dejar libres unos milímetros de borde.',
           'lotes':{k:control(k,n) for k,n in [('Margen',43),('Curva',14),('Peana',1)]}}
    (D/'Prismas.json').write_text(json.dumps(datos,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':main()
