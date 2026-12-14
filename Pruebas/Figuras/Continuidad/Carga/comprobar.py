"""Verifica el gesto, los anclajes, el contacto con el suelo y las fotografías."""
from pathlib import Path
import json,hashlib
D=Path(__file__).resolve().parent
def leer(s):return json.loads((D/s).read_text())
def sha(s):return hashlib.sha256((D/s).read_bytes()).hexdigest()
a,b,r,v=map(leer,['Base.json','Gesto3.json','Contactos.json','Vista/tomas.json'])
assert r['ramal']==v['ramal']==b['propuesta']==sha('ramal.mjs')
assert r['partida']==a['partida']==b['partida']==v['partida']==sha('05.json')
assert a['motor']==b['motor']==r['motor']==sha('../AM4/motor.js.txt')
assert a['escena']==b['escena']==sha('../escenaAM.js.txt')
assert v['pagina']==leer('../AM/registro.json')['pagina']
assert not v['errores'] and len(v['fotos'])==15
for f in v['fotos']:
 assert f['sha256']==sha('Vista/'+f['archivo'])
 assert f['carga']==1 and f['s2']
 assert f['n']==(10 if f['atada']else 9 if f['propuesta']else 0)
assert len(a['esquemas'])==len(b['esquemas'])==6
for x,y in zip(a['esquemas'],b['esquemas']):
 for k in ('caso','carga','op','acciones','suelta','retoma'):assert x[k]==y[k]
 assert len(x['cuadros'])==len(y['cuadros'])
 for u,w in zip(x['cuadros'],y['cuadros']):
  assert u['i']==w['i'] and u['tomada']==w['tomada']
  assert w['tramos']==(10 if w['tomada']else 9)
  if u['i']==x['suelta'] or u['i']==x['retoma']:
   assert w['dmano']<.03 and w['dmano']<u['dmano']
   assert w['dboca']<.04 and w['dboca']<u['dboca']
   assert 0<w['largo']<1.25
s=r['casos']
assert len(s)==24 and sum(len(q['acciones'])for q in s)==63
for q in s:
 assert all(t['ok']for t in q['acciones'])
 assert q['shaControl']==q['shaPropuesta']
 assert q['matrices']==q['pausa']==0
 assert max(q[k]for k in ('mano','anilla','juntas'))<1e-9
 assert q['altura']>.012
assert sum(q['comparados']for q in s)==15864
assert sum(q['eventos']for q in s)==465
print('Seis comparaciones de gesto, 24 pruebas de acciones y 15 fotografías verificadas.')
