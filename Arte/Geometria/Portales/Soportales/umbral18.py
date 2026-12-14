"""Verifica que se observa desde terreno de juego y que se mantiene la pieza 0762."""
from pathlib import Path
import numpy as np
import sys
sys.dont_write_bytecode=True
from pies import P,G,archivo_18,guardar,leer,sha,suelo,tri_18

def verificar():
    datos=leer(G/'control_terreno.json')['pie_0762']
    assert datos['sha256']==sha(archivo_18)
    ojos=leer(G/'Opticas.json')['C114']
    camara=next(v for v in leer(G/'control_montaje.json')['composiciones'] if v['camara']==ojos['nombre'])
    assert 'Sur18_ensayo' in camara['primer_impacto']
    xyz=np.asarray(ojos['xyz'])
    z=float(suelo(xyz[:2]))
    error=abs(float(xyz[2])-1.65-z)
    assert error<.000015
    # Los tres interiores cercanos a las aristas ponen a prueba la selección de celda.
    pesos=np.array([[1/3]*3,[.02,.49,.49],[.49,.02,.49],[.49,.49,.02]])
    q=pesos@tri_18
    dz=suelo(q[...,:2])-q[...,2]
    peor=float(np.max(np.abs(dz)))
    assert dz.shape==(datos['triangulos'],4)
    assert peor<1.e-6
    guardar('Umbral18.json',{
        'sha256':{k:sha(P/k)for k in ('pies.py','umbral18.py','../../../Referencias/Sur18/Pie0762.json',
                    '../../control_terreno.json','../../control_montaje.json','../../Opticas.json')},
        'en_metros':'Este menos 437250, norte menos 4572050 y cota menos 900. C114 sobre rasante de ensayo.',
        'camara':ojos['nombre'],'xyz':xyz.tolist(),'cota_local_m':z,'altura_ojo_m':float(xyz[2])-z,
        'error_respecto_a_165_cm_m':error,'primer_impacto':camara['primer_impacto'],
        'distancia_m':camara['distancia_optica_m'],'triangulos':len(tri_18),'muestras':dz.size,
        'pesos_baricentricos':pesos.tolist(),'error_max_m':peor,
        'limite':'Se comprueba la interpolación dentro de la propuesta de apoyo bajo el soportal. La forma del umbral y el desnivel respecto a la calle están pendientes de medición.'})
    print('C114',z,error,'muestras',dz.size,peor)

if __name__=='__main__':verificar()
