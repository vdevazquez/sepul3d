"""Comprueba la pareja de paños con el vuelo original y la foto pública de 2016.
Uso: python medir.py ruta/437-4573.laz ruta/437-4572.laz
"""
from pathlib import Path
import numpy as np
import csv,sys,json,hashlib
aqui=Path(__file__).parent.resolve()
sys.dont_write_bytecode=True
sys.path.insert(0,str(aqui.parent))
from lectura_moviles import raiz,geom,piso,leer,proyectar
from geometria_control import triangulos, distancia_superficie
V=leer(raiz.parents[1]/'BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json')
def cargar(paths):
    if len(paths)==1 and paths[0].suffix=='.npy':return np.load(paths[0])[:,:3]
    import laspy
    total=[]
    for p in paths:
        with laspy.open(p)as f:
            for d in f.chunk_iterator(200000):
                x,y,z=(np.asarray(a)-k for a,k in zip([d.x,d.y,d.z],[437250,4572050,900]))
                e=(x>5)&(x<61)&(y>-62)&(y<-20)
                if np.any(e):total.append(np.c_[x[e],y[e],z[e]])
    return np.concatenate(total)
def segmento(i,j):
    q=V[i][1][0]
    return np.asarray(q[(j+1)%len(q)]),np.asarray(q[j])
def perfil(p,a,b):
    w=float(np.linalg.norm(b-a));t=(b-a)/w;n=np.r_[t[1],-t[0]]
    u=(p[:,:2]-a)@t;v=(p[:,:2]-a)@n
    ficha=dict(inicio_xy_m=a.tolist(),fin_xy_m=b.tolist(),ancho_m=round(w,5),z_suelo_extremos_m=piso(*np.array([a,b]).T).round(4).tolist(),
        desnivel_extremos_m=round(float(piso(*b)-piso(*a)),4))
    return ficha,t,n,u,v,p[:,2]
def resultados(p):
    t,sha=triangulos(aqui/'Encuentro_Trigo7.glb')
    t0,h0=triangulos('Esquina25')
    t1,h1=triangulos(geom/'Planeamiento/Control/Carcel.glb')
    t2,h2=triangulos(geom/'Planeamiento/Control/Castillo.glb')
    m=leer(aqui/'Encuentro_Trigo7.json')
    assert len(t)==m['malla']['triangulos'] and np.isfinite(t).all()
    areas=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)*.5
    assert np.min(areas)>1e-10
    q=lambda x:np.round(np.percentile(x,[0,50,95,100]),4).tolist()
    def resumen(g,antes=None):
        d=dict(n=len(g),z_m=q(g[:,2]),distancia_3d_m=q(distancia_superficie(t,g)))
        if antes is not None:d.update(distancia_a_Esquina25_sin_testero_m=q(distancia_superficie(antes,g)))
        return d
    a,b=segmento(542,30)
    f7,t7,n7,u,v,z=perfil(p,a,b)
    elemento=(u>=0)&(u<=f7['ancho_m'])&(v>-.18)&(v<=.27)
    q7=p[elemento&(z>87.28)&(z<88.23)]
    f7['alero']=resumen(q7)
    f7['alero']['abscisa_m']=q(u[elemento&(z>87.28)&(z<88.23)])
    f7['fachada_entre_78_y_87_m']=int(np.sum((u>=0)&(u<=f7['ancho_m'])&(v>=-.18)&(v<=1.05)&(z>78)&(z<87)))
    assert f7['alero']['n']>=8
    with (raiz/'Direcciones.csv').open(encoding='utf-8-sig',newline='')as f:
        fila=next(r for r in csv.reader(f,delimiter=';') if r[:2]==['PZ TRIGO','7'])
    xy=np.array(fila[4:6],dtype=float)
    f7['punto_direccion']=dict(longitud_en_fachada_m=round(float((xy-a)@t7),4),distancia_al_muro_m=round(float((xy-a)@n7),4),
        advertencia='Es una dirección. La posición longitudinal orienta el estudio del acceso. No determina los bordes, la profundidad ni la cota del umbral.')
    pos=leer(geom/'control_carcel.json')['variantes']
    objetos=[('apoyo del farol',.163,.09,81.224,1066,614),('cuerpo del farol',.163,.874,81.654,1098,594),
        ('bajante en sombra',3.127,.165,86.203,1069,435),('canto de la esquina de piedra',.108,.066,85.846,1036,432),
        ('hipótesis de barandilla, solo colección 03',5.444,.589,81.718,1122,606)]
    pruebas=[]
    for nombre,x,y,h,X,Y in objetos:
        punto=np.array([[*(a+t7*x+n7*y),h]])
        vv=np.array([proyectar(cam['pose'],punto,cam['focal_px'],[640,480])[0]for cam in pos])
        pruebas.append(dict(id=nombre,local_xyz_m=punto[0].round(5).tolist(),lectura_px=[X,Y],estimacion_px=vv[1].round(2).tolist(),
            diferencia_px=round(float(np.linalg.norm(vv[1]-[X,Y])),2),variacion_max_focal_5pct_px=round(float(np.max(np.linalg.norm(vv-vv[1],axis=1))),2)))
    f7['foto_2016']=pruebas
    c,d=segmento(747,0)[0],segmento(748,8)[1]
    f8,t8,n8,u,v,z=perfil(p,c,d)
    mismo=(u>=0)&(u<=f8['ancho_m'])
    f8['alero']=resumen(p[mismo&(abs(v)<.21)&(z>85.23)&(z<85.61)],t0)
    alto=mismo&(v>=.10)&(v<1.10)&(z>=82.51)&(z<83.04)
    f8['tablero_alto']=resumen(p[alto],t0)
    f8['tablero_alto']['abscisa_m']=q(u[alto])
    f8['tablero_alto']['vuelo_m']=q(v[alto])
    f8['indicios_inferiores']=resumen(p[mismo&(abs(v)<.21)&(z>78.91)&(z<79.19)],t0)
    assert f8['tablero_alto']['n']>=8
    ext=np.r_[t.reshape((-1,3))]
    cerca8=ext[ext[:,0]>42]
    al_sur=(cerca8[:,:2]-c)@n8
    ras=cerca8[:,2]-piso(*cerca8[:,:2].T)
    f8['muestreo_vertices_holgura_vertical_mas_025_m']=round(float(np.min(ras[al_sur>.25])),4)
    assert f8['muestreo_vertices_holgura_vertical_mas_025_m']>1.91
    # Coincidencia de aristas entre las partes 541 y 543.
    frente=np.asarray(segmento(541,0));contacto=np.asarray(segmento(543,3))[::-1]
    assert np.max(abs(frente-contacto))<1e-6
    f541=dict(arista_0='Tramo compartido con F0543-00-003. Datos insuficientes para interpretar huecos en la medianera.',
              longitud_m=round(float(np.linalg.norm(frente[1]-frente[0])),4),
              desviacion_DGC_m=round(float(np.max(abs(frente-contacto))),6),arista_5='Ya cubierta por Carcel_ensayo.')
    return dict(sistema='EPSG:25830 trasladado. Metros. E − 437250, N − 4572050, H − 900.',
        estadisticos='Todos los grupos de cuatro números corresponden a mínimo, mediana, percentil 95 y máximo.',
        limites='13/09/2025. Ventanas exploratorias elegidas sobre la misma nube empleada para interpretar los aleros y el balcón. La distancia mínima a la superficie del GLB no estima la precisión de las fachadas. La fotografía tampoco es un control de campo independiente.',
        referencia='Benjamín Núñez González, 02/07/2016, CC BY-SA 4.0, ver Fotografias.csv. Focal y pose en Geometria/control_carcel.json, 1280 × 960 píxeles.',
        credito=leer(geom/'Techos/singulares.json')['credito'],
        huellas_sha256=dict(Encuentro_Trigo7=sha,Esquina25=h0,Carcel=h1,Castillo=h2),
        triangulos=len(t),area_minima_m2=float(np.min(areas)),portal_en_glb=m['portal_parcial_en_glb'],F0542_30=f7,F0747_0_y_F0748_8=f8,F0541=f541)
if __name__=='__main__':
    data=resultados(cargar([Path(x) for x in sys.argv[1:]]))
    (aqui/'Medidas.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(data['F0542_30']['alero'],data['F0747_0_y_F0748_8']['tablero_alto'])
