"""Verificar el paso de F a H sobre el glTF publicado y los puntos del vuelo."""
from pathlib import Path
from collections import Counter
import json,sys,numpy as np,hashlib
sys.dont_write_bytecode=True
from control_uniones import rutas,leer,revisar_uv
from control import archivo,anterior,aqui,geom,corte_vertical,triangulos
import faldones as F
def revisar(nube):
    archivos=[aqui.parent/'Encuentro_ensayo.glb',geom/'Carcel_ensayo.glb',geom/'Castillo_ensayo.glb']
    pares=[]
    herramientas=[]
    for final,candidato,base in zip(archivos,rutas('G'),rutas('F')):
        nueva,h=triangulos(final);g,hg=triangulos(candidato);f,hf=triangulos(base)
        assert np.array_equal(nueva,g)
        extras=np.empty((0,3,3))
        if not np.array_equal(f,g):
            assert final==archivos[2]
            # Comprobar composición sin depender del nuevo orden de primitivas.
            vasos=Counter(c.tobytes()for c in f)
            otro=[]
            for cara in g:
                b=cara.tobytes()
                if vasos[b]:vasos[b]-=1
                else:otro.append(cara)
            assert not any(vasos.values())
            extras=np.asarray(otro)
            assert len(extras)==72
        pares.append(dict(archivo=final.name,sha256=h,triangulos=len(g),propuesta=candidato.name,sha256_propuesta=hg,
                   mismos_triangulos_y_orden=True,variacion_F=int(len(extras)),extra_z_m=[]if len(extras)==0 else
                   np.percentile(extras[:,:,2],[0,100]).round(6).tolist()))
        herramientas.append(nueva)
    p=leer(aqui/'Control_F.json')['techo']
    _,q=F.muestra(nube)
    z=np.full(len(q),p['cota_base_m'])
    for j in herramientas:
        z=np.maximum(z,corte_vertical(j,q[:,:2]))
    error=z-q[:,2]
    control=p['comparacion_con_cuerpos_altos'][1]
    vertical=np.percentile(abs(error),[0,50,95,100]).round(5).tolist()
    assert vertical==control['error_vertical_m']
    assert np.sum(abs(error)>.25)==control['mayores_025_m']
    assert sum(i['triangulos']for i in pares)==113562
    assert np.round(np.median(error),5)==control['sesgo_vertical_m']
    uv=revisar_uv(archivos[0])['verificaciones']
    materiales=[leer(d/'Enrasada.json')for d in [geom/'Planeamiento/Control',geom.parent/'Luz/Caliza']]
    for k in ['altura','relieve_m','multiplicador','periodo_m']:assert materiales[0][k]==materiales[1][k]
    return dict(estado='H. Geometría idéntica a G en los GLB. Última Enrasada en el material externo y archivos Blender.',piezas=pares,
        triangulos=sum(i['triangulos']for i in pares),ensayo_F=materiales[0]['color'],ensayo_H=materiales[1]['color'],relieve_m=materiales[1]['relieve_m'],
        UV=uv,muestras=len(q),error_vertical_m=vertical,mayores_025_m=int(np.sum(abs(error)>.25)),sesgo_vertical_m=round(float(np.median(error)),5),
        observacion='Control de cubierta sobre la adquisición de ajuste. Diferencias absolutas de altura como mínimo, mediana, percentil 95 y máximo. Las 72 caras nuevas del Castillo corresponden a cuatro terminaciones de cable.')
if __name__=='__main__':
    dato=revisar(archivo(Path(sys.argv[1])))
    (aqui/'Publicado.json').write_text(json.dumps(dato,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(dato['triangulos'],dato['error_vertical_m'])
