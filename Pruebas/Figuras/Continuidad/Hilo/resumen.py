"""Resume la proyección de cada cámara y el contraste de trigo a 1280 × 720."""
from pathlib import Path
import hashlib,json,sys
D=Path(__file__).resolve().parent
def leer(f):return json.loads(f.read_text())
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def cargar(p):
 v=leer(p)
 return v,[dict(zip(v['columnas'],x)) for x in v['muestras']]
def tramos(filas,cond,cada):
 r=[]
 for x in filas:
  if not cond(x):continue
  i=x['tic']
  if r and r[-1][-1]+cada==i:r[-1][-1]=i
  else:r.append([i,i])
 return r
def resumen(nombre):
 dir=D/nombre
 ref=leer(dir/'registro.json')
 if 'guion' in ref:assert ref['guion']==sha(D/'guion.js')
 assert ref['medir']==sha(D/'../medir.js')
 salida={'unidades':'Metros y porcentajes. Tics de 1/60 de segundo. Las diferencias entre muestras se miden en el paso de dibujo especificado.',
  'cada':ref['cada'],'divisor':ref['divisor'],'fuente':sha(dir/'registro.json'),'casos':{}}
 for q in ref['ensayos']:
  base=q['caso']+'_'+q['modo']
  f=dir/(base+'.json')
  assert sha(f)==q['sha256']
  info,filas=cargar(f)
  assert all(x[2]for x in info['acciones'])
  assert len(filas)==q['n']
  assert all(r['carga']==0 for r in filas)
  assert all(r['tic']==i*ref['cada'] for i,r in enumerate(filas))
  def extremo(k,inversa=False,vals=filas):
   n=(min if inversa else max)(vals,key=lambda r:r[k])
   return dict(valor=n[k],tic=n['tic'])
  ocultas=[v for v in filas if v['visible']==0 and v['mula']>.001]
  cambios=[]
  for a,b in zip(filas,filas[1:]):
   if a['visible']!=b['visible']:cambios.append([b['tic'],a['visible'],a['mula'],b['visible'],b['mula']])
  firma=hashlib.sha256(json.dumps([[r['tic'],r['distancia'],r['pk'],r['grupos']] for r in filas]).encode()).hexdigest()
  m={'n':len(filas),'acciones':info['acciones'],'hilo':firma,'grupos':filas[-1]['grupos'],
    'oculta_en_campo':len(ocultas),'cambios':cambios,'interposicion_cabeza':tramos(filas,lambda r:r['visible']and r['elviraCabeza']>.01,ref['cada']),
    'cabeza_completa':tramos(filas,lambda r:r['visible']and r['elviraCabeza']>=99.99,ref['cada']),
    'solape_mula':tramos(filas,lambda r:r['visible']and r['mulaTapada']>1,ref['cada'])}
  visibles=[r for r in filas if r['visible']]
  for k in ('ojoMula','ojoCabeza','distancia'):m[k]=extremo(k,True)
  for k in ('dCamara','dBoca','dCostura'):m[k]=extremo(k)
  for k in ('mula','testera','elviraCabeza','elvira','mulaTapada','testeraTapada'):m[k]=extremo(k,False,visibles)
  mano=[r for r in visibles if not r['hombro'] and r['tic']>0]
  if mano:
   m['dMano']=extremo('dMano',False,mano)
  if info['acciones'] and mano:
   a=[r for r in mano if r['tramo']]
   if a:
    m['extremos']=max(max(r['anclajeBoca'],r['anclajeMano'])for r in a)
    m['en_toma']=next((r for r in a if r['tic']>info['acciones'][0][0]),None)
  salida['casos'][base]=m
  print(base,'ocultos',len(ocultas),'cabeza',m['elviraCabeza']['valor'],'tapa mula',m['mulaTapada']['valor'],'tapa testera',m['testeraTapada']['valor'])
 (dir/'Resumen.json').write_text(json.dumps(salida,ensure_ascii=False,indent=2)+'\n')
def capturas(nombre):
 dir=D/nombre
 q=leer(dir/'tomas.json')
 assert not q['errores']
 if 'medida'in q:assert q['medida']==sha(D/'lectura.js')
 for a in q['capturas']:
  assert sha(dir/a['archivo'])==a['sha256']
  if a.get('hud'):assert sha(dir/a['hud'])==a['sha_hud']
  assert not a['carga'] and set(a['sacos'].values())=={'corral'}
  print(a['archivo'],str((a.get('aire')or {}).get('visibles','-')),str((a.get('aire')or {}).get('rotulo','-')),str((a.get('suelo')or {}).get('visibles','-')))
for nombre in (sys.argv[1:]or ['Guion','Vista']):
 if (D/nombre/'registro.json').exists():resumen(nombre)
 elif (D/nombre/'tomas.json').exists():capturas(nombre)
