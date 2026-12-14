"""Muestrea C110 a C113 en la escena 03 reabierta, al terminar visibilidad.py."""
from pathlib import Path
import bpy,hashlib,math,json
import numpy as np
from mathutils import Vector

G=Path(__file__).resolve().parent
def sha(f):return hashlib.sha256((G/f).read_bytes()).hexdigest()
def leer(f):return json.loads((G/f).read_text(encoding='utf-8'))
def n(t):return np.asarray(t).round(7).tolist()

def medir(camara,objetivo,escena,deps):
    w,h=64,36
    ojo=camara.location
    giro=camara.matrix_world.to_3x3()
    assert camara['formato']=='1440 × 810'
    assert camara.data.sensor_fit in ('HORIZONTAL','AUTO')
    assert abs(camara.data.sensor_width-36.)<1.e-5
    def trazar(x,y):
        q=18/camara.data.lens
        v=giro@Vector((x*q,y*h/w*q,-1))
        ok,hit,_,i,obj,_=escena.ray_cast(deps,ojo,v.normalized(),distance=60)
        if not ok or obj!=objetivo:return None
        return i,list(hit)
    centro=trazar(0.,0.)
    assert centro is not None,camara.name
    muestras=[centro];indices_pantalla=[]
    for j in range(h):
        for i in range(w):
            hit=trazar((2*i+1)/w-1,(2*j+1)/h-1)
            if hit is not None:
                muestras.append(hit)
                # Fila cero en el borde superior de la imagen del comparador.
                indices_pantalla.append((h-j-1)*w+i)
    mesh=objetivo.data
    caras=np.array([p.vertices[:] for p in mesh.polygons])
    uv=np.array([a.uv[:]for a in mesh.uv_layers.active.data]).reshape(-1,3,2)
    T=mesh.color_attributes.get('Tinte')
    alfa=np.array([a.color[3]for a in T.data])if T else np.ones(len(mesh.vertices))
    xyz=np.array([(objetivo.matrix_world@v.co)[:]for v in mesh.vertices])
    ids=np.array([i for i,_ in muestras])
    hits=np.array([q for _,q in muestras])
    indices=caras[ids]
    tri=xyz[indices]
    # Baricéntricas de la intersección exacta en planta. Las caras son
    # triángulos orientados hacia arriba en ambos paños gráficos.
    mat=np.transpose(tri[:,1:,:2]-tri[:,:1,:2],(0,2,1))
    vw=np.linalg.solve(mat,(hits[:,:2]-tri[:,0,:2])[:,:,None])[:,:,0]
    bar=np.c_[1.-vw.sum(1),vw]
    error=np.linalg.norm((bar[:,:,None]*tri).sum(1)-hits,axis=1)
    assert error.max()<.0001 and bar.min()>-.001
    tinta=(bar*alfa[indices]).sum(1)
    coords=(bar[:,:,None]*uv[ids]).sum(1)
    rango=coords[1:]
    celdas=[[indice,*n(x),*n(u),n(t)]for indice,x,u,t in zip(indices_pantalla,hits[1:],coords[1:],tinta[1:])]
    return celdas,dict(objeto=objetivo.name,origen_m=n(ojo[:]),primer_contacto_m=n(hits[0]),distancia_m=n(np.linalg.norm(hits[0]-ojo[:])),uv_centro=n(coords[0]),alfa_centro=n(tinta[0]),
        tamano=[w,h],rayos=w*h,primer_impacto=len(muestras)-1,caras_distintas=len(np.unique(ids[1:])),
        fraccion_geometrica=n((len(muestras)-1)/(w*h)),fraccion_ponderada_alfa=n(tinta[1:].sum()/(w*h)),
        fraccion_opaca=n(np.count_nonzero(tinta[1:]>.999)/(w*h)),error_en_m=n(error.max()),
        limites_uv=n([rango.min(0),rango.max(0)]))

def cobertura():
    s=next(q for q in bpy.data.scenes if q.name.startswith('03 ·'))
    bpy.context.window.scene=s
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    vistas=leer('Opticas.json')
    report={'sha256':{k:sha(k)for k in ['miradas_calzada.py','Miradas_calzada.json','control_montaje.json','Opticas.json','paños.npz']},
        'lectura':'Primer triángulo en una cuadrícula uniforme de 64 × 36, a 1,65 m de altura y 56° de campo vertical. Alcance de 60 m. El centro es un rayo adicional. La cobertura alfa se pondera con Tinte interpolado en la intersección. Se ignoran iluminación, filtrado y opacidad de otras superficies.',
        'vistas':{}}
    cuadricula={'formato':'Índice de celda de 64 × 36, x,y,z en metros, u,v de Blender, alfa de Tinte. Fila cero arriba. Cada rayo pasa por el centro de una celda. Se omiten los que no alcanzan el paño como primera superficie.',
                'tamano':[64,36],'vistas':{}}
    for i in range(110,114):
        k=f'C{i}'
        zona='T02' if i==110 else 'BA01'
        cam=s.objects[vistas[k]['nombre']]
        obj=next(q for q in s.objects if q.name.startswith('Apariencia · '+zona+' ·'))
        celdas,d=medir(cam,obj,s,deps)
        cuadricula['vistas'][k]=celdas
        assert d['alfa_centro']>.99
        assert d['fraccion_ponderada_alfa']>.20
        print(k,d['fraccion_geometrica'],d['fraccion_ponderada_alfa'],d['fraccion_opaca'],flush=True)
        report['vistas'][k]=d
    ruta='Calzadas/Rayos.json'
    (G/ruta).write_text(json.dumps(cuadricula,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
    report['sha256'][ruta]=sha(ruta)
    (G/'control_miradas_calzada.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':cobertura()
