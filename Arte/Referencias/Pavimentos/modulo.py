"""Parametrización de la lectura fotográfica sin convertirla en una malla ni rectificar la rasante."""
from pathlib import Path
import math,json
D=Path(__file__).resolve().parent
def leer(n):return json.loads((D/n).read_text(encoding='utf-8'))
def generar():
    control=leer('Mediciones.json')
    cenefa=leer('Bandas2016.json')
    puntos=control['contorno_uv_m']
    x0,y0=-3.4,-1.3
    w,h=24.,12.
    assert all(x0+.5<u<x0+w-.5 and y0+.5<v<y0+h-.5 for u,v in puntos)
    ancho=cenefa['transicion_m']
    marcas=cenefa['juntas_compartidas_m']
    assert len(marcas)==6 and abs(ancho-1.9)<1e-5
    articulo=control['opuesta']
    angulo=round(articulo['angulo_grados']['min_med_p90_max'][1],1)
    paso=round(articulo['modulo_m']['min_med_p90_max'][1],2)
    assert (angulo,paso)==(2.8,3.55)
    data={
      'id':'T02','sitio':'Plaza del Trigo · Cárcel','estado':'Interpretación visual. Contorno y suelo de juego intactos. Provisional en paños tapados o fuera de fotografía.',
      'A':control['A'],'T':control['T'],'N':control['N'],'u0':x0,'v0':y0,'ancho_m':w,'fondo_m':h,'contorno_uv_m':puntos,
      'cenefa':{'orilla':puntos[4:11],'ancho_m':ancho,'juntas_s_m':marcas,'juntas_d_m':[0,.62,1.22,ancho],
        'criterio':'Las seis juntas transversales son candidatos del primer tramo. Las siguientes, separaciones entre filas y despiece en zonas de sombra son aproximaciones.'},
      'campo':{'giro_grados':angulo,'paso_m':paso,'faja_m':1.2,'centro_uv_girado_m':[14.04,3.65],
        'criterio':'La orientación y la distancia del módulo proceden de la imagen opuesta. El reparto completo y la escala de la piedra menuda requieren medida de campo.'},
      'altura_m':.009,'semilla':5422016
    }
    (D/'Modulo.json').write_text(json.dumps(data,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
if __name__=='__main__':generar()
