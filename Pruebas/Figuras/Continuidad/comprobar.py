"""Control de integridad y criterios de lectura de la llegada y la suelta."""
import hashlib,json
from pathlib import Path
from resumen import D,cargar
def sello(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def leer(f):return json.loads(f.read_text())
resumen=leer(D/'Resumen.json')
for caso in ['Z1','AL','AM','AN2']:
 reg=leer(D/caso/'registro.json')
 assert reg['guion']==sello(D/'../../reproducir.js')
 if 'medir'in reg:assert reg['medir']==sello(D/'medir.js')
 assert not reg['errores']
 for modo,registro in reg['modos'].items():
  datos=cargar(D/caso/(modo+'.json'))
  assert len(datos)==registro['n']==3224
  assert registro['tics']==6447
  assert registro['acciones'][0][1] and registro['acciones'][1][1]
  assert datos[27]['tomada']==0 and datos[28]['tomada']==1
  assert datos[1410]['tomada']==1 and datos[1411]['tomada']==0
  for imagen in registro['fotos']:
   assert sello(D/caso/imagen['archivo'])==imagen['sha256']
  if caso in ('AM','AN2'):
   assert all(f['visible'] for f in datos[:2155])
   for ventana in ['toma','suelta']:
    medida=resumen['series'][caso][modo][ventana]
    assert not medida['cambios_visibilidad'] and not medida['ocultos_en_camara']
    assert medida['mayor_salto_de_area']['delta']<.35
    assert medida['mayor_interposicion_rostro']['valor']<4
for caso in ('AM','AL','AN2'):
 for nombre,r in resumen['control'][caso].items():
  assert r['igual_byte_a_byte'] and r['n']==r['m']==3224
  assert (D/caso/(nombre+'.json')).read_bytes()==(D/r['banco']/(nombre+'.json')).read_bytes()
for caso in ['Candidato','AM2','AM3','AM4']:
 registro=leer(D/caso/'registro.json')
 assert registro['motor']==sello(D/caso/'motor.js.txt')
assert not leer(D/'AM3/Cadencia.json')['identicas']
assert leer(D/'AM4/Cadencia.json')['identicas']
for imagen in leer(D/'Referencia/registro.json')['fotos']:
 assert sello(D/'Referencia'/imagen['archivo'])==imagen['sha256']
print('Correctas las cuatro páginas, los nueve controles de reproducción de 3.224 cuadros y la independencia de cadencia en AM4.')
