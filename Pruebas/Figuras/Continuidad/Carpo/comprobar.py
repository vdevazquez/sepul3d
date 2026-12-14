"""Integridad de las muestras y criterios de aceptación de las cuatro patas."""
from pathlib import Path
from hashlib import sha256
import json
D=Path(__file__).resolve().parent
def cargar(k):return json.loads((D/(k+'.json')).read_text())
def sha(f):return sha256((D/f).read_bytes()).hexdigest()
a,b,c,m,e,umbral,fotos=map(cargar,['Antes','Despues','Ampliado','Control','Igualdad','Umbral','Vista/tomas'])
fuente=(D/'../AN2/figuras.js.txt').read_text()
candidato=fuente[:fuente.index('// Al arrancar, la amplitud de la zancada')]+(D/'girar.inc').read_text()+fuente[fuente.index('export function mula()'):]
assert a['figuras']==e['antes']==sha('../AN2/figuras.js.txt')
assert b['figuras']==c['figuras']==e['despues']==umbral['firmas']['figuras']==sha256(candidato.encode()).hexdigest()
assert a['motor']==b['motor']==c['motor']==m['motor']==umbral['firmas']['motor']==sha('../AN2/motor.js.txt')
assert a['partida']==b['partida']==c['partida']==m['partida']==fotos['partida']==sha('../Carga/05.json')
assert m['propuesta']==fotos['propuesta']==sha('ajuste.mjs')
assert fotos['pagina']==cargar('../AN2/registro')['pagina']
for caso in fotos['casos']:
 referencia=caso['imagenes'][0]['manos']
 for i in caso['imagenes']:
  assert i['sha256']==sha('Vista/'+i['archivo'])
  assert [p['casco']for p in referencia]==[p['casco']for p in i['manos']]
for x in e['casos'].values():assert x['antes']==x['despues'] and x['antes']['tics']==900
for x in m['casos']:
 for grupo in x['modos'].values():assert grupo['casco']==0 and grupo['ancla']<1e-6
assert set(a['casos'])==set(b['casos'])
for k,r in b['casos'].items():assert r['testigos']==a['casos'][k]['testigos']
assert sum(r.get('cruces',0)for r in a['casos'].values())==1020
q={**b['casos'],**c['casos']}
assert len(q)==18
n=sum(r['cuadros']for r in q.values())
for x in q.values():
 assert not x.get('dudosos') and not x.get('cruces') and not x.get('sinApoyo')
 assert min(x['cascos'],x['canas'],x['distintos'])>.02
 assert x['contrastes']==24*x['cuadros']
 assert not x['deslizamientos'] and max(x['deriva'],x['apoyo'],x['ancla'])<1e-6
assert n==21019
for x in umbral['casos']:
 assert x['malla']>.25 and x['vertical']>.46 and x['disco']>.29
 assert not x['oculta'] and not x['dentro'] and not x['cruces']
 assert not x['encuadre']['cabeza'] and not x['encuadre'].get('intrusiones')
print(f'Verificadas {n} poses y {n*24} contrastes de volumen en 18 secuencias.')
