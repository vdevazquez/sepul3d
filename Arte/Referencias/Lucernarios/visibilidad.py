"""Muestreo de profundidad opaca. No edita la escena, el catálogo, el motor ni las imágenes."""
import sys,subprocess,ctypes,tempfile,math,hashlib
sys.dont_write_bytecode=True
from camaras import *
from geometria_control import triangulos,corte_vertical
sys.path.insert(0,str(base.parents[1]/'Geometria'/'Presencia'))
import ensayo as P
def rasterizar(comp,d,t,k):
    x,y,z,a,e,g=d['pose']
    w,h=d['tamano_px']
    R=Rotation.from_euler('ZYX',[a,g,e]).as_matrix().T
    cam=np.ascontiguousarray(np.vstack(([x,y,z],R[[0,2,1]])),dtype=np.float64)
    ids=np.empty((h,w),dtype=np.int32)
    inv=np.empty((h,w),dtype=np.float64)
    assert t.flags.c_contiguous and t.dtype==np.float64 and k.flags.c_contiguous and k.dtype==np.int32
    comp(len(k),t.ctypes.data,k.ctypes.data,w,h,cam.ctypes.data,d['focal_px'],.052,128.,ids.ctypes.data,inv.ctypes.data)
    return ids,inv
def contacto(ta,tb,q):
    # Examen sobre una cuadrícula de la piel superior cada centímetro.
    w,v=q['ancho_m']*.5,q['fondo_horizontal_m']*.5
    ds,dv=np.meshgrid(np.arange(-w+.005,w,.01),np.arange(-v+.005,v,.01))
    s=np.concatenate([(a+ds).ravel()for a in q['centros_s_m']])
    y=q['v_m']+np.tile(dv.ravel(),5)
    xy=A+np.c_[s,y]@R
    a,b=corte_vertical(ta,xy),corte_vertical(tb,xy)
    assert np.isfinite(a+b).all()
    assert min(b-a)>.002
    assert np.max(b-F(s,y))<=.06901
    assert np.max(tb[:,:,2])<np.max(ta[:,:,2])
    return dict(n=len(s),paso_m=.01,distancia_minima_entre_pieles_superiores_m=round(float(min(b-a)),6),
                maximo_agregado_sobre_F_m=round(float(np.max(b-F(s,y))),6),
                max_z_antes_m=round(float(np.max(ta[:,:,2])),5),max_z_agregado_m=round(float(np.max(tb[:,:,2])),5),
                delta_en_altura_total_m=0)
def control(so):
    estudio=leer(base/'Ajuste.json')
    q=estudio['propuesta']
    ta,h1=triangulos(base/'Anterior/Trigo.glb');tb,h2=triangulos(base/'Sobre0551.glb')
    assert h1==estudio['control_modelo_sha256']
    datos=contacto(ta,tb,q)
    npla=np.argmin(abs((tb[:,:,:2].mean(axis=1)-A)@T[:,None]-np.asarray(q['centros_s_m'])),axis=1)
    kb=np.ascontiguousarray(npla+1,dtype=np.int32)
    assert np.all(np.bincount(kb)[1:]==72)
    tb=np.ascontiguousarray(tb)
    ka=np.ones(len(ta),dtype=np.int32)
    ta=np.ascontiguousarray(ta)
    cams=camaras()
    # El montaje vigente puede incluir ya los lucernarios. Solo en memoria, volver a 0551 anterior.
    lotes_previos=P.lotes
    original=P.control
    def lotes_de_control():
        for n in original:
            if n=='Trigo':
                yield from P.lote(base/'Anterior/Trigo.glb',[551],False)
            else:
                P.control={n:original[n]}
                yield from lotes_previos()
        P.control=original
    P.lotes=lotes_de_control
    try:mundo=P.Escena(ctypes.CDLL(str(so)))
    finally:
        P.lotes=lotes_previos
        P.control=original
    def medir(d,local=False):
        k,di=rasterizar(mundo.comp,d,tb,kb)
        if np.any(k):
            ant,da=rasterizar(mundo.comp,d,ta,ka) if local else rasterizar(mundo.comp,d,mundo.t,mundo.k)
            vis=(di>da+1.e-10)
            cielo=int(np.count_nonzero(vis&(ant==0)))
        else:
            vis=k!=0;cielo=0
        total=int(vis.sum())
        if local:return total
        v,u=np.where(vis)
        por=np.bincount(k[vis],minlength=6)[1:]
        return dict(marco=d['tamano_px'],sin_oclusores_px=int(np.count_nonzero(k)),
                    primer_plano_px=total,visibles_por_pieza_px=por.tolist(),
                    porcentaje=round(100*total/k.size,6),tocan_cielo_px=cielo,
                    filas_distintas=int(len(np.unique(v))),
                    max_pixeles_en_una_columna=int(np.max(np.bincount(u)))if total else 0)
    pruebas={n:medir(d)for n,d in cams.items()}
    ruta={}
    for row in P.leer_tabla(P.base/'Estaciones.csv'):
        if row['grupo'] not in ['ida','vuelta'] and row['vista']not in ['Calle','Ayuntamiento','Banco_carcel','Portal']:continue
        d=dict(pose=[float(row[q])for q in ['X','Y','Z']]+[-float(row['rumbo_rad_desde_norte']),float(row['elevacion_rad']),0.],
               focal_px=360./math.tan(math.radians(28)),tamano_px=[1280,720])
        r=medir(d)
        ruta[row['vista']]=[r['sin_oclusores_px'],r['primer_plano_px'],r['tocan_cielo_px']]
    aux=[]
    for D in np.arange(10.0,13.51,.05):
        X,Y,_=xyz(7.3,-D,0)
        eye=[X,Y,piso(X,Y)+1.65]
        t=medir(vista(eye,xyz(7.3,1.6,84.3),640,360),True)
        aux.append([round(float(D),2),t])
    return dict(estado='Estudio adicional aislado. Dos caras opacas, primero por profundidad. No se incluyen actores, vehículos, vegetación ni transparencia.',
      control_GLBlote=P.sha(P.geom/'control_glb.json'),control_estaciones=P.sha(P.base/'Estaciones.csv'),
      lotes=len(P.control),triangulos_base=len(mundo.k),triangulos_agregados=len(tb),
      sha256_base=h1,sha256_agregado=h2,comprobacion_superficie=datos,
      vistas=pruebas,
      estacion='1280 x 720. Campo vertical de 56°. Valores por vista en píxeles potenciales, visibles, sobre cielo.',
      recorrido=ruta,
      prueba_parcial='Sólo 0551 y el añadido, sin el resto de la escena. Observador 1,65 m en s=7,30. Campo vertical 56°, 640 x 360. Distancia perpendicular a fachada en m y píxeles visibles.',
      aproximacion=aux)
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        so=Path(tmp)/'proyeccion.so'
        subprocess.run(['c++','-std=c++17','-O2','-fPIC','-shared',str(P.base/'proyeccion.cpp'),'-o',str(so)],check=True)
        d=control(so)
    P.guardar(base/'Presencia.json',d)
    print('CONTACTO',d['comprobacion_superficie'])
    print('VISTAS',d['vistas'])
    print('RUTA',{k:v for k,v in d['recorrido'].items()if v[1]})
    print('FRENTE',[v for v in d['aproximacion']if v[1]][:5])
