"""Registro de los modelos que realmente entran en la copia de ejecución."""
from pathlib import Path
import json
import hashlib
import sys
import struct
raiz=Path(__file__).resolve().parents[2]
datos=raiz/'Content'/'Datos'
def leer(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def n(x):return f'{x:,}'.replace(',','.')
def ids(ns):return ', '.join(f'{i:04d}' for i in ns) or '—'
ficha=leer(datos/'Ensayos.json')
assert ficha['sha256']==sha(datos/'Ensayos.spl')
assert ficha['suelo_sha256']==sha(raiz/'Arte'/'Nube'/'suelo2025.json')
lista=ficha['fuentes']
firmes=[f for f in lista if f['parte']==2003]
mallas=[f for f in lista if f['archivo'].endswith('.glb')]
numeros={591:[591],540:[540],586:[586],394:[394,395,396],551:[551],821:[821],
         2001:leer(raiz/'Arte'/'Geometria'/'Techos'/'partes.json'),2002:[817,819]}
apoyos={2008:[834],2007:[539,541,542]}
ocultas=set(leer(datos/'Sustituidas.json'))
previstas=set()
cab=struct.unpack_from('<4sI',(datos/'Ensayos.spl').read_bytes())
assert cab[0]==b'VIS1'
assert cab[1]==sum(len(f['materiales']) for f in lista)
activas=[e['parte'] for f in lista if f['parte']==2006 for e in f['elementos']]
ajustes=set(map(int,leer(raiz/'Arte'/'Geometria'/'apoyos_2025.json')))
assert set(activas)==ajustes-ocultas
assert len(firmes)==len(leer(datos/'firmes.json'))
for f in lista:
    assert sha(raiz/f['archivo'])==f['sha256'],f['archivo']
area=sum(f['elementos'][0]['sector_m2'] for f in firmes)
suma=f"{area:.2f}".replace('.',',')
nuevos=len(leer(datos/'mobiliario_lotes.json'))
L=['# Inventario para la prueba de Unreal','','Resultado del conversor y sus lectores. No se inició el motor. Los conteos de triángulos describen archivos de intercambio y no indican cuántas caras renderizará una cámara.','',
   f"El archivo VIS1 contiene {n(cab[1])} secciones, {n(sum(f['vertices'] for f in lista))} vértices y {n(sum(f['triangulos'] for f in lista))} triángulos. Incluye {len(mallas)} GLB y las capas geométricas de ensayo.",'',
   f"Hay {len(ocultas)} partes catastrales ocultas solo en el laboratorio más la excepción 0591, cuyo paso provisional tiene una colisión independiente. El resto de sustituciones mantiene las huellas de referencia. Se conservan {len(activas)} prolongaciones inferiores. Se omiten los apoyos de {ids(sorted(ajustes&ocultas))} porque se oculta el volumen original.",'',
   f"Los contornos de colisión comprenden 3 obstáculos del museo, 4 del frente de la casa consistorial y {nuevos} de las entregas adicionales. El conjunto de {len(firmes)} sectores de pavimento mide {suma} m² al sumar sus máscaras. Sus juntas y alturas están pendientes de medición.",'',
   '## Implantación visual','','| Fuente | Sustituye | Superpuesta a | Triángulos | Obstáculos adicionales | SHA-256 abreviado |','|---|---|---|---:|---:|---|']
for f in mallas:
    parte=f['parte']
    p=Path(f['archivo'])
    elimina=f.get('sustituye_visual',numeros.get(parte,[]))
    previas=f.get('sobre_parte',apoyos.get(parte,[]))
    assert not set(elimina)&previstas
    previstas.update(elimina)
    if parte>=2100:
        assert sha(raiz/p.with_suffix('.json'))==f['ficha_sha256'],p.with_suffix('.json')
        if f.get('mobiliario'): assert sha(raiz/f['mobiliario'])==f['mobiliario_sha256'],f['mobiliario']
    txt='[Selección de cubiertas](../../Arte/Geometria/Techos/partes.json)' if parte==2001 else ids(elimina)
    L.append(f"| [{p.stem}](../../{p.as_posix()}) | {txt} | {ids(previas)} | {n(f['triangulos'])} | {f.get('objetos',0)} | `{f['sha256'][:12]}` |")
assert previstas==ocultas|{591}
L.extend(['','## Superficies','','| Sector | Material | Área en planta (m²) | Triángulos |','|---|---|---:|---:|'])
for f in firmes:
    e=f['elementos'][0]
    superficie=f"{e['sector_m2']:.3f}".replace('.',',')
    L.append(f"| {e['id']} | {f['materiales'][0]} | {superficie} | {n(f['triangulos'])} |")
L.extend(['','Se emplean 4 mm de separación gráfica para la junta y 10 mm para la pieza. La colisión sigue el terreno. Se aplican las formas y tonalidades como hipótesis de estudio.','',
          'El [inventario completo](../../Content/Datos/Ensayos.json) contiene las procedencias, las cajas espaciales y las huellas SHA-256. El [registro de pruebas](resultados.txt) permite comprobar el lector C++ y el resto de datos del cliente.','',
          'SHA-256 de la superficie de 2025','',f"`{ficha['suelo_sha256']}`",'','SHA-256 de VIS1','',f"`{ficha['sha256']}`",''])
archivo=Path(__file__).with_name('Inventario.md')
if '--comprobar' in sys.argv:assert archivo.read_text(encoding='utf-8')=='\n'.join(L)
else:archivo.write_text('\n'.join(L),encoding='utf-8')
print(f'23 OK  Inventario cotejado. {len(mallas)} GLB, {len(ocultas)} sustituciones visuales más 0591, {len(firmes)} firmes y {len(activas)} cierres visibles.')
