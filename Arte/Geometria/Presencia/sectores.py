"""Presencia por arista en los seis itinerarios completos del Atlas.
Calcula muestras de visibilidad. No decide la transitabilidad de un eje ni una superficie.
Ejecutar después de ensayo.py. Utiliza el mismo criterio para separar caras y extrusiones.
"""
from pathlib import Path
import math,tempfile,ctypes,subprocess
from collections import defaultdict, Counter
import numpy as np
import ensayo as e

perfiles=e.geom/'Perfiles.csv'
rutas=defaultdict(list)
for row in e.leer_tabla(perfiles):
    rutas[row['trayecto']].append([float(row[k])for k in ('s_m','ETRS_E_m','ETRS_N_m','LiDAR_2025_m')])

def vistas(trayecto,paso=2.):
    # Se usa el perfil firmado del Atlas, extremo a extremo.
    p=np.asarray(rutas[trayecto],float)
    assert np.all(np.diff(p[:,0])>0)
    S=p[-1,0]
    def xyz(s):
        return np.array([np.interp(s,p[:,0],p[:,i])for i in [1,2,3]])-[437250,4572050,898.35]
    estaciones=np.r_[np.arange(0.,S,paso),S]
    for k,s in enumerate(estaciones,1):
        a=xyz(s)
        for signo,d in [(1,'ida'),(-1,'vuelta')]:
            b=xyz(s+signo*6.)
            if np.linalg.norm((b-a)[:2])<.01:
                b=2*a-xyz(s-signo*6.)
            delta=b-a
            # En esta serie la mirada tiene en cuenta la cota del siguiente punto.
            yield d,float(s),a,math.atan2(delta[0],delta[1]),math.atan2(delta[2],math.hypot(*delta[:2]))

def evaluar(mundo):
    fov=float(e.leer(e.proyecto/'PrototipoWeb'/'control.json')['fovVertical'])
    poses=[];filas=[];items=[];conteos={}
    for via in ['Subida','Enlace','Plaza','Barbacana','Museo','Inicio']:
        se=defaultdict(list)
        for d,s,xyz,yaw,pitch in vistas(via):
            clave=via[0]+d[0].upper()+'%03d'%(len(poses)+1)
            id0,_,_,_=mundo.ver(xyz,yaw,pitch,320,180,fov,48.)
            totales,partes=e.muestreo(id0)
            reparto=Counter()
            for id,n in sorted(totales.items()):
                porc=n*100./id0.size
                if porc<.03:continue
                estado=e.frentes.get(id,{}).get('estado','fuera del registro')
                pct=100.*sum(partes[id][:2])/id0.size
                se[id].append((porc,pct,s,clave))
                reparto[estado]+=porc
                items.append([via,clave,id,estado,*partes[id],round(porc,5),round(pct,5)])
            poses.append([via,clave,d,round(s,5),*xyz.round(5),round(yaw,7),round(pitch,7),
                          *[round(reparto[q],4)for q in ('pendiente','aproximado','fuera del registro')]])
        hist=Counter()
        for id,observaciones in se.items():
            f=e.frentes.get(id,{})
            r=e.tramos[e.tokens[id]]
            estado=f.get('estado','fuera del registro')
            hist[estado]+=1
            g=max(observaciones)
            p=max(observaciones,key=lambda v:v[1])
            filas.append([via,id,estado,r['clasificacion'],f.get('via_candidata',''),', '.join(e.direccion[id]),
                len(observaciones),min(q[2]for q in observaciones),max(q[2]for q in observaciones),
                g[-1],round(g[0],4),p[-1] if p[1] else '',round(p[1],4)])
        conteos[via]={'vistas':sum(t[0]==via for t in poses),'longitud_m':rutas[via][-1][0],'aristas':dict(hist)}
        print(via,conteos[via],flush=True)
        for row in sorted([q for q in filas if q[0]==via and q[2]!='aproximado'and q[-3]>1],key=lambda t:-t[-3])[:8]:
            print('   ',row[1],row[-4:],flush=True)
    e.tabla(e.base/'Sectores.csv','via|id|estado|clasificacion|eje_candidato|portal_DGC_proximo|vistas|primera_muestra_m|ultima_muestra_m|vista_max|porcentaje_max|vista_max_neutro|porcentaje_max_neutro',
            sorted(filas,key=lambda r:(r[0],r[2]=='aproximado',-r[-3],r[1])))
    e.tabla(e.base/'Sectores_camaras.csv','via|vista|sentido|s_m|x|y|z|rumbo_rad_desde_norte|elevacion_rad|pendiente_pct|aproximado_pct|sin_candidato_pct',poses)
    e.tabla(e.base/'Sectores_muestras.csv','via|vista|id|estado|muestras_extrusion|muestras_Casco|muestras_estudio|porcentaje|porcentaje_extrusion_y_Casco',items)
    e.guardar(e.base/'Sectores.json',{
        'criterio':'Primer triángulo visible con el método de ensayo.py, 320 × 180, FOV vertical de 56°, 0,03 % del encuadre como mínimo. Se muestrea cada 2 m y en los extremos.',
        'direccion':'A 1,65 m del suelo de Perfiles.csv, mirando al punto de igual altura sobre la rasante situado 6 m más adelante o al extremo. En los extremos se prolonga la última dirección. A diferencia de la serie del primer tramo, el ángulo vertical sigue la pendiente.',
        'advertencia':'La visibilidad sobre los ejes originales no garantiza holgura de tránsito. En particular, el eje del Azogue atraviesa la colisión de ensayo y el Teatro queda demasiado cerca del arranque de la Subida. Un frente próximo puede recibir muestras de una pieza volada del vecino. Excluye personas, vehículos, efectos visuales, mobiliario fuera de los GLB y vegetación exterior.',
        'rutas':conteos,'vistas':len(poses),'pares_vista_arista':len(items),'aristas_distintas':len({r[1]for r in filas}),
        'triangulos':len(mundo.k),'sha256_perfiles':e.sha(perfiles),'sha256_glb_control':e.sha(e.geom/'control_glb.json'),
        'sha256_terreno_control':e.sha(e.geom/'control_terreno.json'),'sha256_frentes':e.sha(e.geom/'Frentes.csv'),
        'credito':e.leer(e.base/'control.json')['credito']})
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as carpeta:
        p=Path(carpeta)/'proyeccion.so'
        subprocess.run(['c++','-std=c++17','-O2','-fPIC','-shared',str(e.base/'proyeccion.cpp'),'-o',str(p)],check=True)
        mundo=e.Escena(ctypes.CDLL(str(p)))
        e.mundo=mundo
        e.ver_banco()
        evaluar(mundo)
