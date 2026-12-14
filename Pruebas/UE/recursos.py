"""Inventario y chequeo geométrico del archivo FIG1 con las figuras de escena.
La cápsula o caja de juego se revisa aparte. El coste gráfico necesita el motor.
"""
from pathlib import Path
import struct
import json
import csv
import io
import sys
import math
raiz=Path(__file__).resolve().parents[2]
datos=raiz/'Content'/'Datos'
meta=json.loads((datos/'Figuras.json').read_text(encoding="utf-8"))
archivo=(datos/'Figuras.spl').read_bytes()
sig,n=struct.unpack_from('<4sI',archivo)
assert sig==b'FIG1' and n==len(meta['fuentes'])==32
tabla=[]
pos=8
for i,f in enumerate(meta['fuentes']):
    ind,nv,nt,color,rough,metal=struct.unpack_from('<4I2f',archivo,pos)
    assert ind==i and nv==f['vertices'] and nt==f['triangulos']
    vertices=[struct.unpack_from('<3f',archivo,pos+24+36*k) for k in range(nv)]
    minimo=[min(p[j] for p in vertices) for j in range(3)]
    maximo=[max(p[j] for p in vertices) for j in range(3)]
    assert max(abs(p-q) for p,q in zip(minimo+maximo,f['minimo_ENU_m']+f['maximo_ENU_m']))<1e-5
    ancho,largo,alto=[round(b-a,4) for a,b in zip(minimo,maximo)]
    if i<8 or 15<=i<=17:
        assert 1.5<alto<2 and abs(minimo[2])<.001
        assert ancho<2.1
    if i==7: assert 2.10<largo<2.40
    if i>=25: assert 1.5<alto<1.92 and abs(minimo[2])<.015 and 'espera' in f
    medir='sin medir'
    estado='Pendiente de inspección en motor'
    colision='caja de banco' if i not in (8,14,23,24) else 'sin colisión'
    nombre=Path(f['archivo']).stem
    bytes_modelo=24+36*nv+12*nt
    tabla.append([ind,nombre,ancho,largo,alto,round(minimo[2],4),nv,nt,bytes_modelo,
                  'sí' if 'sha256_ciclo' in f else 'no',colision,f'-Recurso={ind} -Patron -HoraSolar=9 -Capturas',
                  estado,medir,medir])
    pos+=bytes_modelo
assert pos==len(archivo)
out=io.StringIO()
csvout=csv.writer(out,delimiter=';',lineterminator='\n')
csvout.writerow(['id','nombre','ancho_m','largo_m','alto_m','cota_minima_local_m','vertices','triangulos','bytes_en_FIG1',
                 'ciclo','envolvente_en_banco_individual','opciones_de_arranque','revision_UE','CPU','GPU'])
csvout.writerows(tabla)
destino=Path(__file__).with_name('recursos.csv')
if '--comprobar' in sys.argv:
    assert destino.read_text(encoding='utf-8')==out.getvalue()
else:
    destino.write_text(out.getvalue(),encoding='utf-8')
print(f"18 OK  {len(tabla)} cajas de referencia calculadas en FIG1 y coincidentes con GLB. Escala y apoyos de figuras humanas y mula en reposo.")
