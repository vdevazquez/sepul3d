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
         2001:leer(raiz/'Arte'/'Villa'/'Casco'/'partes.json'),2002:[817,819]}
apoyos={2008:[834],2007:[539,541,542]}
ocultas=set(leer(datos/'Sustituidas.json'))
previstas=set()
cab=struct.unpack_from('<4sI',(datos/'Ensayos.spl').read_bytes())
assert cab[0]==b'VIS1'
assert cab[1]==sum(len(f['materiales']) for f in lista)
activas=[e['parte'] for f in lista if f['parte']==2006 for e in f['elementos']]
ajustes=set(map(int,leer(raiz/'Arte'/'Geometria'/'apoyos_2025.json')))
assert set(activas)==ajustes-ocultas
prolongaciones=next(f for f in lista if f['parte']==2006)
for cambio in prolongaciones['ajustes']:
    assert sha(raiz/cambio['archivo'])==cambio['sha256']
    for k,v in leer(raiz/cambio['archivo']).items():
        if int(k) in ocultas:continue
        assert next(e['hasta_m'] for e in prolongaciones['elementos'] if e['parte']==int(k))==v
assert {f['elementos'][0]['id'] for f in firmes}=={f['id'] for f in leer(datos/'firmes.json')}|{'J01','LF02','BA01','BA02'}
for f in lista:
    assert sha(raiz/f['archivo'])==f['sha256'],f['archivo']
area=sum(f['elementos'][0]['sector_m2'] for f in firmes)
suma=f"{area:.2f}".replace('.',',')
nuevos=len(leer(datos/'mobiliario_lotes.json'))
assert sum(f.get('prismas',f.get('objetos',0)) for f in mallas if f.get('mobiliario'))==nuevos
for f in mallas:
    if f.get('rasante_visita'):
        assert f['rasante_visita_sha256']==sha(raiz/f['rasante_visita'])
    if f.get('perfil'):
        assert f['perfil_sha256']==sha(raiz/f['perfil'])

L=['# Inventario para la prueba de Unreal','','Resultado del conversor y sus lectores. No se inició el motor. Los conteos de triángulos describen archivos de intercambio y no indican cuántas caras renderizará una cámara.','',
   f"El archivo VIS1 contiene {n(cab[1])} secciones, {n(sum(f['vertices'] for f in lista))} vértices y {n(sum(f['triangulos'] for f in lista))} triángulos. Incluye {len(mallas)} GLB y las capas geométricas de ensayo.",'',
   f"Hay {len(ocultas)} partes catastrales ocultas solo en el laboratorio más la excepción 0591, cuyo paso provisional tiene una colisión independiente. El resto de sustituciones mantiene las huellas de referencia. Se conservan {len(activas)} prolongaciones inferiores. Se omiten los apoyos de {ids(sorted(ajustes&ocultas))} porque se oculta el volumen original.",'',
   f"Los contornos de colisión comprenden 3 obstáculos del museo, 4 del frente de la casa consistorial y {nuevos} prismas adicionales. Los 22 contornos del pretil de Los Fueros se dividen en 152 prismas convexos según los apoyos de su perfil, conservando las esquinas originales. Los 19 contornos de La Peña y San Bartolomé conservan sus aristas exteriores al separar los entrantes. El conjunto de {len(firmes)} superficies de calle y jardín mide {suma} m² al sumar sus máscaras. Sus juntas y alturas están pendientes de medición.",'',
   '## Implantación visual','','| Fuente | Sustituye | Superpuesta a | Triángulos | Obstáculos adicionales | SHA-256 abreviado |','|---|---|---|---:|---:|---|']
for f in mallas:
    parte=f['parte']
    p=Path(f['archivo'])
    elimina=f.get('sustituye_visual',numeros.get(parte,[]))
    previas=f.get('sobre_parte',apoyos.get(parte,[]))
    assert not set(elimina)&previstas
    previstas.update(elimina)
    if parte>=2100 or parte in (394,2009,2010):
        assert sha(raiz/p.with_suffix('.json'))==f['ficha_sha256'],p.with_suffix('.json')
        if f.get('mobiliario'): assert sha(raiz/f['mobiliario'])==f['mobiliario_sha256'],f['mobiliario']
    txt='[Selección de cubiertas](../../Arte/Villa/Casco/partes.json)' if parte==2001 else ids(elimina)
    L.append(f"| [{p.stem}](../../{p.as_posix()}) | {txt} | {ids(previas)} | {n(f['triangulos'])} | {f.get('objetos',0)} | `{f['sha256'][:12]}` |")
assert previstas==ocultas|{591}
assert len({Path(f['archivo']).stem for f in mallas})==len(mallas)
precision=[Path(f['archivo']) for f in mallas if f['archivo'].startswith('Arte/Precision/')]
assert all(len(ruta.parts)==3 for ruta in precision)
assert {'Merlones_ensayo','Fueros_ensayo'} <= {ruta.stem for ruta in precision}
L.extend(['','## Superficies','','| Sector | Material | Área en planta (m²) | Triángulos |','|---|---|---:|---:|'])
for f in firmes:
    e=f['elementos'][0]
    superficie=f"{e['sector_m2']:.3f}".replace('.',',')
    L.append(f"| {e['id']} | {f['materiales'][0]} | {superficie} | {n(f['triangulos'])} |")
paño=next(f['elementos'][0] for f in firmes if f['elementos'][0]['id']=='T01')
traza=paño['despiece']
assert sha(raiz/traza['archivo'])==traza['sha256']
assert sha(raiz/'Arte/Trigo/Firme/Texturas.json')==traza['texturas_sha256']
L.extend(['',f"En T01 se han recortado {traza['piezas']} losas al contorno. "
          f"En {traza['extremos_observados']} de ellas se distinguen los dos extremos en la foto. "
          f"Las piezas cubren {str(paño['piezas_m2']).replace('.',',')} m². "
          "El argumento `-SinAtlas` permite contrastar los colores planos por pieza. "
          f"Consulta el [despiece](../../{traza['archivo']}) para distinguir las hipótesis."])
plaza=[p['elementos'][0] for p in firmes if 'modulos_sha256' in p['elementos'][0].get('uv',{})]
assert [p['id'] for p in plaza]==['P01','P05']
for p in plaza:
    uv=p['uv']
    assert sha(raiz/'Arte/Plaza/Modulos.json')==uv['modulos_sha256']
    assert sha(raiz/'Arte/Plaza/Texturas.json')==uv['texturas_sha256']
    assert uv['material']=='M_Adoquin_'+p['id']
L.extend(['','En P01 y P05 la [tesela de la plaza](Adoquin.json) sigue la superficie de 390,875 m² de los dos sectores. Se emplean dos normales de escala propia, una sola textura de color y rugosidad, y 10 mm de separación visual sobre la rasante.'])
for p in (m['elementos'][0] for m in firmes if m['elementos'][0]['id'] not in ('T01','T02','P01','P05','ES01','J01','LF02','BA01','BA02')):
    nom=p['uv']['material'].removeprefix('M_Adoquin_')
    assert nom in ('Losa','Azogue','Plaza')
    assert p['uv']['texturas_sha256']==sha(raiz/'Arte/Luz/Calzadas'/(nom+'.json'))
    if p['id']=='LF01':assert p['uv']['curva']==98
lf02=next(p['elementos'][0] for p in firmes if p['elementos'][0]['id']=='LF02')
assert lf02['uv']['texturas_sha256']==sha(raiz/'Arte/Precision/Fueros/Tono/Texturas.json')
assert lf02['uv']['material']=='M_Tono_LF02' and lf02['uv']['desvanecer_m']==.55
for codigo,ruta,d in (('BA01','Arte/Calzada/Adoquin/Texturas.json',.58),('BA02','Arte/Precision/Fueros/Tono/Texturas.json',.28)):
    tramo=next(p['elementos'][0] for p in firmes if p['elementos'][0]['id']==codigo)
    assert tramo['uv']['texturas_sha256']==sha(raiz/ruta) and tramo['uv']['desvanecer_m']==d
ba01=next(p['elementos'][0]['uv'] for p in firmes if p['elementos'][0]['id']=='BA01')
assert ba01['material']=='M_Adoquin_BA01' and ba01['eje_sha256']==sha(raiz/'Arte/Calzada/Adoquin/Hiladas.json')
assert ba01['asfalto']['material']=='M_Calzada' and ba01['asfalto']['texturas_sha256']==sha(raiz/'Arte/Calzada/Texturas.json')
t02=next(p['elementos'][0]['uv'] for p in firmes if p['elementos'][0]['id']=='T02')
assert t02['material']=='M_Losas_T02' and t02['texturas_sha256']==sha(raiz/'Arte/Referencias/Pavimentos/Texturas.json')
castillo=next(p for p in mallas if p['parte']==540)
assert {'Sillería · Regidor','Mampostería · Castillo'}<=set(castillo['materiales'])
L.extend(['','El [paño T02](Carcel.json) usa una sola proyección de 24 × 12 m frente a la Cárcel. '
          'Los sectores LF02 y BA02 mantienen el tono intermedio de grano fino. En BA01 se ensaya un '
          '[adoquín oscuro](Barbacana.json) con las hiladas orientadas según el eje curvo de la calle. '
          'La opción `-Asfalto` devuelve a BA01 el material anterior. Las transiciones de LF02, BA02 y BA01 '
          'ocupan los 55, 28 y 58 cm finales. Se conservan las mallas físicas y el sonido de las pisadas.',
          '', 'El [paño del Regidor](Regidor.json) mantiene el origen y la extensión de las UV de glTF. '
          'Los [torreones del Castillo](Torreones.json) repiten la mampostería cada 4 m. '
          'Son hipótesis de acabado sobre la geometría 0540, pendientes de cotejo en campo.'])
es01=next(p['elementos'][0] for p in firmes if p['elementos'][0]['id']=='ES01')
assert es01['uv']['texturas_sha256']==sha(raiz/'Arte/Subida/Frentes/Bordes/Pavimento/Texturas.json')
L.extend(['','La [canaleta de la Subida](AtlasCanal.json) proyecta ES01 mediante UV con origen superior izquierdo. En J01, el [mantillo de ensayo](Mantillo.json) se proyecta sobre el plano dominante del talud. El mantillo sigue la malla de origen a 10 mm y ES01 a 0,5 mm de la rasante y carecen de colisión. J01 se excluye del registro de pisadas sobre adoquín.'])
L.extend(['','El resto de sectores emplea las [tres familias de pavimento de Three](Calzadas.json) a 10 mm de la rasante. En LF01 la banda sigue el eje de 98 estaciones de Los Fueros. Se conserva un color por vértice para equipos sin estos mapas. La colisión sigue el terreno. El despiece es una hipótesis de estudio.','',
          'El [inventario completo](../../Content/Datos/Ensayos.json) contiene las procedencias, las cajas espaciales y las huellas SHA-256. El [registro de pruebas](resultados.txt) permite comprobar el lector C++ y el resto de datos del cliente.','',
          'SHA-256 de la superficie de 2025','',f"`{ficha['suelo_sha256']}`",'','SHA-256 de VIS1','',f"`{ficha['sha256']}`",''])
archivo=Path(__file__).with_name('Inventario.md')
if '--comprobar' in sys.argv:assert archivo.read_text(encoding='utf-8')=='\n'.join(L)
else:archivo.write_text('\n'.join(L),encoding='utf-8')
print(f'23 OK  Inventario cotejado. {len(mallas)} GLB, {len(ocultas)} sustituciones visuales más 0591, {len(firmes)} firmes y {len(activas)} cierres visibles.')
