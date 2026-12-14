"""Contrastar la actividad de la imagen con las entradas y los traslados registrados."""
import argparse,json,subprocess,sys
from pathlib import Path
sys.dont_write_bytecode=True
from control import limitar,guardar,sha

def leer(p):
    return json.loads(p.read_text(encoding='utf8'))

def acciones(registro):
    tramos=[('marcha',t['cuadro_inicio'],t['cuadro_fin']) for t in registro['tramos']]
    cortes={}
    marcas={e['nombre']:e['cuadro'] for e in registro['eventos']}
    for nombre,i in marcas.items():
        if nombre.startswith('Viaje_') and nombre.endswith('_inicio'):
            id=nombre.removesuffix('_inicio')
            j=marcas[id+'_fin']
            tramos.append((id,i,j))
            cortes.setdefault(i,[]).append('Comienza el traslado')
            cortes.setdefault(j,[]).append('Termina el traslado')
    teclas={}
    for i,op,dato in registro['entradas']:
        if op in ('press','clic','diario'):cortes.setdefault(i,[]).append(str(dato))
        if op=='down':teclas[dato]=i
        if op=='up' and dato in teclas:tramos.append((dato,teclas.pop(dato),i))
        if op=='pulsar ratón':teclas['ratón']=i
        if op=='soltar ratón':tramos.append(('ratón',teclas.pop('ratón'),i))
    assert not teclas,teclas
    return sorted(tramos,key=lambda v:v[1]),cortes

def intervalos(datos,inicio,fin):
    lista=[]
    for i in range(inicio,fin):
        if not datos[i]:continue
        if lista and lista[-1][1]==i:lista[-1][1]+=1
        else:lista.append([i,i+1])
    return lista

def medir(video):
    import numpy as np
    d=leer(video.with_suffix('.json'))
    assert sha(video)==d['sha256']
    f=video.parent/'Recorrido.json'
    assert sha(f)==d['registro']
    tramos,acciones_en=acciones(leer(f))
    fps,n=d['fps_salida'],d['cuadros']
    a,b=d['primero'],d['fin_exclusivo']
    assert a+n==b
    cmd=['ffmpeg','-hide_banner','-v','error','-xerror','-threads','1','-filter_threads','1',
        '-i',str(video),'-map','0:v:0','-vf','scale=288:162:flags=area','-pix_fmt','gray',
        '-threads','1','-f','rawvideo','-']
    vacia=np.zeros(n,dtype=bool)
    inmovil=np.zeros(n,dtype=bool)
    grandes=np.zeros(n,dtype=float)
    diferencia=np.zeros(n,dtype=float)
    ant=None
    with subprocess.Popen(cmd,stdout=subprocess.PIPE) as p:
        for i in range(n):
            pix=p.stdout.read(288*162)
            assert len(pix)==288*162
            imagen=np.frombuffer(pix,dtype=np.uint8).reshape(162,288).astype(np.int16)
            vacia[i]=np.count_nonzero(imagen>16)<=.01*imagen.size
            if ant is not None:
                delta=np.abs(imagen-ant)
                inmovil[i]=np.count_nonzero(delta>=10)<=.0025*delta.size
                centro=delta[30:130,24:264]
                grandes[i]=np.count_nonzero(centro>=24)/centro.size
                diferencia[i]=centro.mean()
            ant=imagen
        assert not p.stdout.read(1) and p.wait()==0
    assert int(np.count_nonzero(inmovil))==d['analisis']['imagen']['quietas']
    movimientos=[]
    dinamica=np.zeros(n,dtype=bool)
    for nombre,x,y in tramos:
        # El intervalo entre las imágenes k-1 y k se debe al paso k-1. Omitir
        # los límites para excluir la apertura o el cierre simultáneo de un panel.
        i,j=max(1,x-a+1),min(n,y-a)
        if i>=j:continue
        dinamica[i:j]=True
        pausas=intervalos(inmovil,i,j)
        movimientos.append(dict(accion=nombre,desde=i,hasta_exclusivo=j,comparaciones=j-i,
            quietas=int(inmovil[i:j].sum()),pausa_maxima_cuadros=max((v-u for u,v in pausas),default=0),
            pausas_desde_100ms=[[u,v] for u,v in pausas if (v-u)*10>=fps]))
    def punto(k):
        i=int(k)
        return dict(cuadro=i,instante_s=i/fps,en_movimiento=bool(dinamica[i]),
            fraccion_desde_24=round(float(grandes[i]),5),diferencia_media=round(float(diferencia[i]),3),
            acciones=acciones_en.get(i+a,[]))
    candidatos=[punto(i) for i in np.flatnonzero(grandes>=.30)]
    sin_orden=[e for e in candidatos if not e['acciones']]
    # Conservar también los cambios máximos aunque estén bajo el umbral.
    maximos=[]
    for i in np.argsort(grandes)[::-1]:
        if not dinamica[i] or i+a in acciones_en:continue
        if all(abs(e['cuadro']-i)>=fps for e in maximos):maximos.append(punto(i))
        if len(maximos)>=8:break
    return dict(video=sha(video),registro=sha(f),continuidad_py=sha(__file__),fps_salida=fps,cuadros=n,
        criterio='Imágenes descodificadas en gris a 288 × 162. En los tramos activos se considera quieto un cambio de 10 niveles o más en un máximo del 0,25 % del área. Se separan las pausas de al menos 100 ms. Para buscar saltos se revisan aparte los cambios de al menos 24 niveles en el 30 % o más del rectángulo central de 240 × 100. Las teclas, decisiones y límites de cada traslado acompañan a los candidatos. Son indicios para inspección, sin medición de rendimiento.',
        negro_99pct_hasta_nivel_16=intervalos(vacia,0,n),comparaciones_en_movimiento=int(dinamica.sum()),
        quietas_en_movimiento=int((inmovil&dinamica).sum()),movimientos=movimientos,
        candidatos=candidatos,cambios_grandes_sin_orden=sin_orden,maximos_en_movimiento=maximos)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('video',type=Path)
    p.add_argument('--salida',type=Path)
    op=p.parse_args()
    limitar()
    r=medir(op.video)
    if op.salida:guardar(op.salida,r)
    print(r['comparaciones_en_movimiento'],'cambios con desplazamiento,',r['quietas_en_movimiento'],'quietos.')
    print('Posibles fundidos a negro',r['negro_99pct_hasta_nivel_16'])
    print('Cambios grandes sin orden',r['cambios_grandes_sin_orden'])
