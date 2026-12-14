"""Contraste y dirección cromática relativos en las dos vistas y los pares A/B."""
from pathlib import Path
import numpy as np
from PIL import Image
import os,sys
sys.dont_write_bytecode=True
from observacion import leer,sha,guardar,agregar,serie,D,G,n
salida=Path(os.getenv('FABRICA',D)).resolve()
# En las vistas ortográficas se recortan tramos del mismo paño. Se evitan
# molduras y proyectores de sombra, que no coinciden con la óptica fotográfica.
# Las regiones son idénticas entre A y B.
regiones={
    'PB':('Baja',[(336,73,421,159),(738,176,786,278),(761,270,920,312),(43,63,105,104)]),
    'P1':('Altas',[(383,267,447,341),(672,267,751,338),(109,267,157,336)]),
    'P2':('Altas',[(55,45,119,164),(377,42,474,80),(690,42,772,77)]),
    'torreon_central':('Central',[(150,64,256,417),(310,54,428,424)]),
    'torreon_derecho':('Derecho',[(68,45,202,371),(256,46,339,372)])}
indicadores=['angulo_RG_GB_grados','croma_relativo','luma_mediana','contraste_3cm','contraste_8cm','razon_y_x']
def medidas(v,archivo=None):
    coleccion={}
    for clave,(toma,cajas)in regiones.items():
        path=salida/'Vistas'/(toma+'_'+v+'.png')
        if archivo:
            r=archivo['lotes'][v]['vistas'][toma]
            assert sha(path)==r['sha256']
            assert abs(r['tamano_px'][0]/r['ancho_m']-100)<.00001
        with Image.open(path)as im:
            img=np.asarray(im).astype(float)
            patches=[serie(img[b:d,a:c],np.array([100,100]))for a,b,c,d in cajas]
            coleccion[clave]=dict(toma=toma,rectangulos_px=cajas,medidas=patches,mediana=agregar(patches))
    return coleccion
def tabla(t):
    for k,j in t.items():
        print(k,'RGB',j['rgb_mediana'],'·',*[f'{j[q]:.4f}'for q in indicadores])
def comparar():
    vistas=leer(salida/'Vistas.json')
    ref=leer(D/'Observacion.json')['medianas']
    ja,jb=(medidas(v,vistas)for v in ('A','B'))
    for carpeta in [vistas['lotes']['A'],vistas['lotes']['B']]:
        for f in carpeta['vistas'].values():assert sha(salida/'Vistas'/f['captura'])==f['sha256']
    control={'metodo':'Regiones entre vanos en 0540, sectores visibles de ambos tambores. Mismos rectángulos sobre las ortogonales de A y B. Las fotos y los cortes comparten zonas de pared, sin buscar correspondencia píxel a píxel. Medianas por grupo, todas sin ponderación por tamaño del recorte.',
        'limites':'Difieren luces, exposición, perspectiva, ruido, procesado y óptica. La diferencia cuantifica la apariencia en estas condiciones. El valor observado en las fotos no es una medición de reflectancia o de profundidad del aparejo.',
        'entradas':{'observacion':sha(D/'Observacion.json'),'vistas':sha(salida/'Vistas.json'),
            'contraste':sha(salida/'Contraste.json'),'script':sha(Path(__file__))},
        'muestras':{'A':ja,'B':jb},'medianas':{},'resumen':{}}
    for v,j in [('fotografia',ref),('A',ja),('B',jb)]:
        serie=j if v=='fotografia'else {k:q['mediana']for k,q in j.items()}
        control['medianas'][v]=serie
        print(v);tabla(serie)
        if v!='fotografia':
            control['resumen'][v]={grupo:{indice:n(np.mean([abs(serie[k][indice]-ref[k][indice])for k in claves]))for indice in indicadores}
                  for grupo,claves in [('0540',('PB','P1','P2')),('torreones',('torreon_central','torreon_derecho'))]}
    guardar(salida/'Medidas.json',control)
if __name__=='__main__':comparar()
