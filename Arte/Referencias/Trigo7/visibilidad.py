"""Compara el primer impacto opaco antes y después, sin modificar Presencia ni el juego.
Requiere c++17, SciPy, NumPy y Shapely 2.1 o superior.
"""
from pathlib import Path
import numpy as np
import csv,sys,json,ctypes,tempfile,subprocess
aqui=Path(__file__).parent.resolve()
sys.dont_write_bytecode=True
sys.path.insert(0,str(aqui.parent))
from geometria_control import triangulos, distancia_superficie
sys.path.insert(0,str(aqui.parents[1]/'Geometria'/'Presencia'))
import ensayo as P
def comprobar(so):
    # Si el estudio ya forma parte del montaje, excluirlo solo de la copia en memoria.
    P.control={k:v for k,v in P.control.items() if k!='Encuentro'}
    escena=P.Escena(ctypes.CDLL(str(so)))
    t,sha=triangulos(aqui/'Encuentro_Trigo7.glb')
    nueva=object.__new__(P.Escena)
    nueva.comp=escena.comp
    nueva.t=np.ascontiguousarray(t,dtype=np.float64)
    nueva.k=np.ascontiguousarray(np.where(t[:,:,0].mean(axis=1)<42,7,8),dtype=np.int32)
    ids=['F0542-00-030','F0747-00-000','F0748-00-008','F0541-00-000','F0549-00-001']
    estaciones=P.leer_tabla(P.base/'Estaciones.csv')
    opticas=P.leer(P.proyecto/'Pruebas/Web/Lectura/W/tomas.json')
    W=next(v for v in opticas['tomas']if v['vista']=='Calle')
    r=[]
    for f in estaciones:
        k=f['vista']
        if k not in ['Calle','I01','I15','V22','Banco_carcel']:continue
        pos=np.array([float(f[c])for c in ['X','Y','Z']])
        rumbo,el=[float(f[c])for c in ['rumbo_rad_desde_norte','elevacion_rad']]
        if k=='Calle':
            x,z,y=W['camara']
            assert np.allclose([x,-y,z],pos) and np.allclose([W['direccion'][0],-W['direccion'][1]],[el,rumbo])
        for w,h in ([(720,405),(1440,810)]if k=='Calle'else [(int(f['ancho_px']),int(f['alto_px']))]):
            a,d0,_,_=escena.ver(pos,rumbo,el,w,h,56.,48.)
            b,d1,_,_=nueva.ver(pos,rumbo,el,w,h,56.,48.)
            delante=d1>d0
            pct=lambda q:round(100.*np.count_nonzero(q)/q.size,5)
            fichas={}
            for i in ids:
                mask=(a%P.escala==P.tokens[i])&(a>=P.escala)
                if mask.any():
                    fichas[i]=dict(encuadre_anterior_pct=pct(mask),remanente_pct=pct(mask&~delante),
                                   cubierto_de_ese_paño_pct=round(100*np.count_nonzero(mask&delante)/np.count_nonzero(mask),4))
            r.append(dict(vista=k,ancho_px=w,alto_px=h,visible_T7_pct=pct(delante&(b==7)),visible_T8_pct=pct(delante&(b==8)),paños=fichas))
    puntos=np.array([[float(f[c])for c in ['X','Y','Z']]for f in estaciones if f['grupo']in ['ida','vuelta']])
    # En rayos lejanos se descartan piezas a más de 9 m en planta para acotar el coste.
    lo,hi=np.min(t[:,:,:2],axis=(0,1)),np.max(t[:,:,:2],axis=(0,1))
    distancia=np.linalg.norm(np.maximum.reduce([lo-puntos[:,:2],puntos[:,:2]-hi,np.zeros_like(puntos[:,:2])]),axis=1)
    cercanos=puntos[distancia<9.]
    d=distancia_superficie(t,cercanos)
    assert np.min(d)<9. and np.min(d)>.5
    return dict(control_aplicado=P.sha(P.geom/'control_glb.json'),sha256_glb_de_prueba=sha,
       procedimiento='Comparación del primer impacto opaco frente a Geometria/Presencia sin alterar archivos de producción. Solo cambian los triángulos de Encuentro_Trigo7. Cámara 56 grados de campo vertical. Máscaras de la geometría, sin actores, vegetación, coches ni transparencias. La cobertura no estima el parecido.',
       vistas=r,muestreo=dict(referencia='Cámaras de ida y vuelta, cada 2 m y extremos. Radio de interés 9 m. Prueba discreta, no certifica el despeje de un avatar ni sustituye un recorrido con colisiones.',n_camaras=len(puntos),n_cercanas=len(cercanos),minima_distancia_camara_m=round(float(np.min(d)),5)))
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        so=Path(tmp)/'proyeccion.so'
        subprocess.run(['c++','-std=c++17','-O2','-fPIC','-shared',str(P.base/'proyeccion.cpp'),'-o',str(so)],check=True)
        res=comprobar(so)
    P.guardar(aqui/'Presencia_local.json',res)
    print(next(t for t in res['vistas']if t['vista']=='Calle'))
    print(res['muestreo'])
