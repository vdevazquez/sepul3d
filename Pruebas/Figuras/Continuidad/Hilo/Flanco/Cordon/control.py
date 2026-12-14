"""Consolida el cotejo del ramal a 30 y 60 Hz sobre la misma física.
Solo lee los archivos de prueba. Rechaza divergencias de actores, cámara,
puntos de apoyo, agarre, pausas o fuentes en un mismo cotejo.
"""
from pathlib import Path
from hashlib import sha256
import json,math
D=Path(__file__).resolve().parent
h=lambda f:sha256(f.read_bytes()).hexdigest()
leer=lambda f:json.loads(f.read_text())
def guardar(f,obj):
 f.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')
def nombres(hz,v):
 if hz==30 and (D/'Dibujo30/Base_Cordon.json').exists() is False:
  if v=='Base':return [D.parent/'Peldaños'/x for x in ['Poses05.json','Juego05.json','Cordon.json']]
  return [D/'U'/x for x in ['Poses05.json','Juego.json','Cordon.json']]
 return [D/f'Dibujo{hz}/{v}_{x}.json'for x in ('Poses','Juego','Cordon')]
def resumen(q):
 base={k:sum(r[k]for r in q)for k in ('cuadros','atada','suelta','ocultos','atraviesa','paredes','terreno','tocaAnimal','tocaElvira')}
 base['dibuja']=base['atada']+base['suelta']
 assert base['dibuja']+base['ocultos']==base['cuadros']
 base['porcentaje_interseccion_visible']=round(100*base['atraviesa']/base['dibuja'],4)
 base['cruces_por_guion']={str(x['k'])+'_'+x['nombre']:x['atraviesa']for x in q}
 base['anclas']={k:sum(x['cabos'][k]for x in q)for k in ('mano','anilla','manoSuelo','anillaSuelo')}
 base['acciones']={k:sum(1 for r in q for a in r['acciones']if a[2]==ok)for k,ok in [('acepta',True),('deniega',False)]}
 base['cambios']={k:sum(x['curva'][k]for x in q if 'curva'in x)for k in ('codo','agudos','atras')}
 for k in ['saltoLocal','variacion','soltar','longitudAtada','sueloAtada','sueloSuelta']:
  m=[x['extremos'][k]['dato']for x in q if k in x['extremos']]
  base[k]=(min(m)if k.startswith('suelo')else max(m))if m else None
 return base
def angulos(f):
 curvas=[f['mano']]
 for tramo in f['tramos']:
  if not tramo[0]:return []
  curvas.append([2*x-y for x,y in zip(tramo[1:4],curvas[-1])])
 v=[[x-y for x,y in zip(q,p)]for p,q in zip(curvas,curvas[1:])]
 return [round(math.degrees(math.acos(max(-1,min(1,sum(x*y for x,y in zip(a,b))/math.hypot(*a)/math.hypot(*b))))),2)for a,b in zip(v,v[1:])]
def banco(hz):
 lectores=[nombres(hz,v)for v in ('Base','U')]
 a,b=[leer(q[0])for q in lectores]
 assert a['ramal']==h(D/'../../../Carga/ramal.mjs') and b['ramal']==h(D/'U/ramal.js.txt')
 assert a['dibujoHz']==b['dibujoHz']==hz
 fuentes={k:b[k]for k in ['motor','perfil','figuras','geo','partida','fisicaHz','dibujoHz']}
 assert all(a[k]==z for k,z in fuentes.items())
 assert b['partida']==h(D.parent/'Peldaños/05.json')
 assert list(a['series'])==list(b['series']) and len(b['series'])==7
 for k,x in a['series'].items():
  y=b['series'][k]
  for id in ('huella','mandos','acciones','cuadros','matrices','datos'):assert y[id]==x[id],(k,id)
  for f,g in zip(x['tomas'],y['tomas'],strict=True):
   for id in ('p','m','a','ma','apoyos','ojo','tic','anilla'):assert f[id]==g[id],(k,id,f['tic'])
  assert y['pausa']==0 and max(y['mano'],y['anilla'],y['juntas'])<1e-10
 series=list(b['series'].values())
 q={'fuentes':fuentes,'matrices':sum(r['matrices']for r in series),'pausas':sum(len(r['tomas'])for r in series),
    'error_max_agarrado':max(max(r[k]for k in ('mano','anilla','juntas'))for r in series)}
 assert len(series)==7
 for v,f in zip(('Base','U'),lectores):
  datos,j,c=map(leer,f)
  assert len(j)==11 and len(c)==32,(len(j),len(c))
  q[v]={'sha256':datos['ramal'],'giros_s2':{str(i['tic']):angulos(i)for i in datos['series']['s2']['tomas']},
        'guiones':resumen(j),'marcha':resumen([r for r in j if r['nombre']not in ('alrededor','rodear','camino')]),
        'giros_cerrados':resumen([r for r in j if r['nombre']in ('alrededor','rodear','camino')]),'estres':resumen(c)}
 for x in ('guiones','marcha','giros_cerrados','estres'):
  for k in ('acciones','cuadros','atada','suelta','ocultos'):assert q['Base'][x][k]==q['U'][x][k]
  assert q['U'][x]['atraviesa']<q['Base'][x]['atraviesa']
 u=q['U']
 assert u['guiones']['terreno']==u['guiones']['paredes']==0
 if hz==30:
  assert (u['guiones']['atraviesa'],u['estres']['atraviesa'])==(29,1040)
  assert (u['guiones']['cuadros'],u['estres']['cuadros'])==(5455,6400)
 return q
def imagenes(nombre,alt):
 registro=leer(D/nombre/'Registro.json')
 assert not registro['errores']
 assert registro['base']==h(D.parent/'Peldaños/Poses05.json')
 assert registro['alternativa']==h(D/alt/'Poses05.json')
 assert registro['visor']==h(D/'visor.js')
 lista=[]
 for r in registro['tomas']:
  assert max(r['comprobacion'].values())<1e-7 and max(r['prueba'].values())<1e-7
  for k in ('A','B'):assert h(D/nombre/r[k]['imagen'])==r[k]['sha']
  lista.append([r['nombre'],r['tic'],r['A']['pixeles'],r['B']['pixeles']])
 assert len(lista)==sum(len(x)for x in registro['planes'].values())
 return lista
if __name__=='__main__':
 import sys
 datos={}
 for hz in map(int,sys.argv[1:]or[30,60]):
  q=datos[str(hz)]=banco(hz)
  print(hz,q['matrices'],q['pausas'])
  for ensayo in ('guiones','marcha','giros_cerrados','estres'):
   for v in ('Base','U'):
    r=q[v][ensayo]
    print(ensayo,v,*[r[k]for k in ('cuadros','dibuja','atraviesa','tocaAnimal','tocaElvira','paredes','terreno')])
 for nombre in ('P','U'):
  datos['Calle'+nombre]=imagenes('Calle'+nombre,nombre)
 if all(k in datos for k in ('30','60')):guardar(D/'Control.json',datos)
