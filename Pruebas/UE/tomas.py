"""Empaqueta y coteja las estaciones peatonales compartidas con Three.js y Blender."""
import csv
import json
import math
import struct
import sys
from pathlib import Path

root=Path(__file__).resolve().parents[2]
arte=root/'Arte'/'Geometria'
destino=root/'Content'/'Datos'/'Camaras.spl'


def geometria(peatonales):
    # El archivo de ópticas conserva el eje final de Blender. En Three.js se
    # utiliza un blanco a veinte metros en ese eje. Contrastar un punto corto
    # de estudio como si fuera el último objetivo confundiría longitud y giro.
    originales=json.loads((arte/'Opticas.json').read_text(encoding='utf-8'))
    assert set(originales)-{'C17','C48','C76'}==peatonales
    with (arte/'Camaras.csv').open(encoding='utf-8-sig',newline='') as f:
        filas=list(csv.DictReader(f,delimiter=';'))
        assert len(filas)==16
        for i,r in enumerate(filas,1):
            clave=r['camara'].split(' ')[0]
            assert clave==f'C{i:02d}' and float(r['sensor_mm'])==36
            ficha=originales[clave]
            assert math.dist(tuple(float(r[k]) for k in ('X','Y','Z')),ficha['xyz'])<.0001
            assert abs(float(r['focal_mm'])-ficha['focal_mm'])<.00001
    return originales


def generar():
    vistas=json.loads((root/'PrototipoWeb'/'vistas.json').read_text(encoding='utf-8'))
    referencia=geometria({v['id'] for v in vistas})
    assert len(vistas)>=16
    b=bytearray(struct.pack('<4sI',b'CAM1',len(vistas)))
    previo=0
    errores=[]
    for v in vistas:
        codigo=v['id']
        i=int(codigo[1:])
        assert i>previo and i not in (17,48,76) and codigo in referencia
        previo=i
        t=(*v['p'],*v['objetivo'],v['focal'])
        assert len(t)==6 and all(math.isfinite(x) and abs(x)<=152.5 for x in t)
        ficha=referencia[codigo]
        assert abs(ficha['altura_m']-1.65)<.0001
        assert math.dist(v['p'],ficha['xyz'][:2])<.00001 and abs(t[-1]-ficha['focal_mm'])<.00001
        assert math.dist(v['objetivo'],[q+20.*d for q,d in zip(ficha['xyz'],ficha['frente'])])<.00001
        puntos=struct.pack('<i6f',i,*t)
        errores.extend(abs(a-b) for a,b in zip(t[:5],struct.unpack_from('<5f',puntos,4)))
        b.extend(puntos)
    print(f'CAM1 · {len(vistas)} vistas de a pie, contraste con Camaras.csv y Opticas.json, conversión máxima XYZ {1000*max(errores):.6f} mm.')
    return bytes(b)


if __name__=='__main__':
    datos=generar()
    if '--comprobar' in sys.argv:assert destino.read_bytes()==datos
    else:destino.write_bytes(datos)
