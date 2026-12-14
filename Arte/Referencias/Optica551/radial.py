"""Sensibilidad angular en una toma de móvil de 2025. No transforma ni guarda fotografías."""
import sys
sys.dont_write_bytecode=True
from poses import *

def series():
    # Un eje prolongado, dos líneas de dintel, una de alféizares y otra de umbrales.
    yield 'canalon',mini(P.canalon)
    for j in [0,1]:
        for side in [0,1]:
            indices=np.array([i for i in range(40) if i//20==j and i%4//2==side and not(i//4 in [2,7] and side)])
            a=mini(np.asarray(P.vanos).reshape(-1,2)[indices])
            yield [['dinteles_bajos','alféizares'],['dinteles_altos','umbrales_altos']][j][side],a

def recta(y,k):
    # Hipótesis de división en las coordenadas observadas respecto al centro.
    q=y-centro
    r2=(q**2).sum(axis=1)/f0**2
    x,h=(q/(1+r2[:,None]*k)).T
    return np.polyval(np.polyfit(x,h,1),x)-h
def calculo(grupos):
    r=least_squares(lambda x:np.concatenate([recta(a,x[0]) for a in grupos]),[.06],
        bounds=([-.16],[.16]),loss='soft_l1',f_scale=1.)
    return float(r.x[0])
def rms(q):return round(float(np.mean(q**2)**.5),4)
def comprobar():
    datos=list(series())
    k=calculo([a for _,a in datos])
    r=dict(fuente='Puntos geométricos de una lectura de Casa consistorial de Sepúlveda, Rastrojo, 11/10/2025, Wikimedia Commons, CC BY-SA 4.0.',
       marco='Píxeles de 1280 × 721. q es el punto observado menos el centro. Se ensaya q / (1 + k · |q|² / focal²), focal 850,5403 px. Cada conjunto se ajusta a su propia recta. RMS en el eje v.',
       supuesto='Cada grupo se contrasta como si fuera recto. La alineación arquitectónica, la inclinación del canalón y las correcciones previas de la cámara no se conocen. Los umbrales junto al centro apenas identifican k. No se aplica esta hipótesis al juego ni a los renders.',
       k_hipotesis=round(k,6),grupos={})
    for nombre,a in datos:
        resto=calculo([b for n,b in datos if n!=nombre])
        prop=calculo([a])
        r['grupos'][nombre]=dict(n=len(a),rms_base_px=rms(recta(a,0)),rms_conjunto_px=rms(recta(a,k)),k_sin_este=round(resto,6),
           rms_reserva_px=rms(recta(a,resto)),k_solo_esta_recta=round(prop,6),toca_limite=bool(abs(prop)>.15999))
    guardar("Radial.json",r)
    return r
if __name__=='__main__':print(comprobar())
