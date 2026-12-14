"""Control en planta del cambio de cinco tabicas. Ejecutar antes de tabicas_blender.py.
La pieza Visible conserva sus triángulos originales, incluidos los verticales.
Solo se recorta la proyección gráfica del material ES01, como sobre la malla continua.
"""
import numpy as np, shapely as sh, hashlib, json
from pathlib import Path
aqui=Path(__file__).resolve().parent
G=aqui.parents[1]
S=G.parent/'Subida'
fuentes=[S/'Planeamiento/Perfil_2.json',S/'Tabicas/Visible.json',S/'firme.json',S/'Frentes/Bordes/Pavimento/Texturas.json',G/'paños.npz']
def leer(p):return json.loads(p.read_text(encoding='utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def borde(V,F):
    E=np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]])
    e,c=np.unique(np.sort(E,axis=1),axis=0,return_counts=True)
    assert set(c)=={1,2}
    q=V[e[c==1],:3].astype('f4')
    return set(tuple(sorted([tuple(a),tuple(b)]))for a,b in q)
def fosa(F,celdas):
    # Los centros de los triángulos con proyección positiva evitan ambigüedad de borde.
    q=F[:,:,:2].astype(float).mean(1)
    i=np.floor(305-2*q[:,1]).astype(int)
    j=np.floor(305+2*q[:,0]).astype(int)
    k=np.zeros((610,610),bool)
    a,b=np.asarray(celdas).T
    k[a,b]=True
    return (i>=0)&(j>=0)&(i<610)&(j<610)&k[np.clip(i,0,609),np.clip(j,0,609)]
def comprobar():
    import shapely as sh
    a,b,firmes,tex=map(leer,fuentes[:4])
    assert set(map(tuple,a['celdas']))==set(map(tuple,b['celdas']))
    vv=np.array(b['vertices']).astype('f4')
    ff=np.array(b['triangulos']).astype('i4')
    v=np.array(a['vertices']).astype('f4')
    f=np.array(a['triangulos']).astype('i4')
    borde_a=borde(v,f[:,:3])
    borde_b=borde(vv,ff[:,:3])
    assert borde_a==borde_b and len(borde_a)==70
    vt=vv[ff[:,:3]].astype(float)
    cruz=np.cross(vt[:,1]-vt[:,0],vt[:,2]-vt[:,0])
    H=ff[:,3]==0
    assert H.sum()==5002 and (~H).sum()==220
    assert np.all(cruz[H,2]>0) and np.all(np.abs(cruz[~H,2])<1.e-9)
    assert abs(cruz[:,2].sum()/2-30.25)<1.e-7
    plano=sh.Polygon(next(x for x in firmes if x['id']=='ES01')['puntos'])
    K=np.load(fuentes[4])
    ES=K['verticesES01'][K['carasES01']].astype(float)
    corte=fosa(ES,a['celdas'])
    h=sh.polygons(ES[corte])
    P=sh.union_all(sh.polygons(v[f[:,:3],:2]))
    previsto=P.intersection(plano)
    assert sh.symmetric_difference(sh.union_all(h),previsto).area<.00005
    # Recortar cara por cara. La altura en el labio depende de cuál de los dos planos
    # llega al punto, de ahí la interpolación baricéntrica en el triángulo de origen.
    caras=vt[H]
    objetivo,indice=sh.get_parts(sh.intersection(sh.polygons(caras[:,:,:2]),plano),return_index=True)
    d=sh.area(objetivo)>1.e-10
    triangulos,referencia=sh.get_parts(sh.constrained_delaunay_triangles(objetivo[d]),return_index=True)
    ref=caras[indice[d][referencia]]
    assert np.all(sh.get_num_coordinates(triangulos)==4)
    xy=sh.get_coordinates(triangulos).reshape(-1,4,2)[:,:3]
    i=np.linalg.inv(ref[:,1:,:2]-ref[:,:1,:2])
    p=(xy-ref[:,:1,:2])@i
    z=(p@(ref[:,1:,2:]-ref[:,:1,2:]))+ref[:,:1,2:]
    assert p.min()>-1.e-5 and p.sum(2).max()<1.00001
    xyz=np.concatenate((xy,z+.004),axis=2).astype('f4')
    area=sh.area(sh.polygons(xyz[:,:,:2]))
    xyz=xyz[area>1.e-9]
    cruz=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0])
    xyz[cruz[:,2]<0]=xyz[cruz[:,2]<0,::-1]
    superficie=sh.polygons(xyz[:,:,:2])
    error=sh.symmetric_difference(sh.union_all(superficie),previsto).area
    assert error<.0001
    puntos,ids=np.unique(xyz.reshape(-1,3),axis=0,return_inverse=True)
    caras=ids.reshape(-1,3).astype('i4')
    out=aqui/'Empedrado_04.npz'
    np.savez_compressed(out,vertices=puntos,caras=caras,retirar=corte,uv=np.asarray(tex['uv_blender_desde_abajo']))
    r=dict(fuentes={p.relative_to(G.parent).as_posix():sha(p) for p in fuentes},derivado=sha(out),
       celdas=len(a['celdas']),aristas_perimetro_coincidentes_float32=len(borde_b),
       continuas=len(f),nuevas=len(ff),verticales=int((~H).sum()),area_horizontal_m2=float(P.area),
       area_es01_m2=float(previsto.area),area_original_m2=float(sh.area(h).sum()),area_nueva_m2=float(sh.area(superficie).sum()),
       diferencia_simetrica_m2=float(error),triangulos_es01_retirados=int(corte.sum()),triangulos_es01_insertados=len(caras),
       criterio='La pieza de 5.222 caras se mantiene íntegra. La lámina del material recorta solo la proyección positiva del paño. Misma separación de dibujo de 4 mm que en 03.')
    (aqui/'Tabicas_04.json').write_text(json.dumps(r,ensure_ascii=False,indent=1)+'\n')
    print(r)
if __name__=='__main__':comprobar()
