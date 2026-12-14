"""Cuenta los empalmes intencionados del ramal y las interferencias sin agruparlos."""
import json,hashlib,os
from pathlib import Path
D=Path(__file__).resolve().parent
prev=D.parent/'Hilo/Flanco/Cordon'
paso=os.environ.get('FASE','Actual')
ref=paso in ('D','H05')
resultados={'propuesta':hashlib.sha256((D/'ramalH05.js.txt' if paso=='H05' else D.parents[3]/'PrototipoWeb'/'ramal.js').read_bytes()).hexdigest(),'series':{}}
for hz in (30,60):
 for caso in ('Juego','Cordon'):
  orig=prev/('U/'+caso+'.json' if hz==30 else 'Dibujo60/U_'+caso+'.json')
  if not ref:orig=D/'H05'/(caso+str(hz)+'.json')
  actual=D/paso/(caso+str(hz)+'.json')
  a,b=[json.loads(p.read_text()) for p in [orig,actual]]
  assert len(a)==len(b)==(11 if caso=='Juego'else 32)
  campos=['cuadros','atada','suelta','atraviesa','terreno','paredes','tocaAnimal','tocaElvira']
  resumen={'anterior':{k:sum(q[k]for q in a)for k in campos},'variante':{k:sum(q[k]for q in b)for k in campos},
           'cambios':[],'totalAbriendo':0,'picoManoEnSerie':0,'otras':0}
  for u,v in zip(a,b):
   assert (u['k'],u['nombre'])==(v['k'],v['nombre'])
   cambio={k:v[k]-u[k] for k in campos if v[k]!=u[k]}
   dedos=v['piezas'].get('Elvira/Palma y dedos Izq',{})
   antes=u['piezas'].get('Elvira/Palma y dedos Izq',{})
   total=dedos.get('suelta',0)-antes.get('suelta',0)
   if cambio:
    resumen['cambios'].append({'k':u['k'],'nombre':u['nombre'],'diferencias':cambio,'dedos':total,
                               'radioMaximo':dedos.get('maximo')})
    resumen['totalAbriendo']+=total
    resumen['picoManoEnSerie']=max(resumen['picoManoEnSerie'],dedos.get('maximo',0))
    resumen['otras']+=sum(abs(cambio.get(k,0)-(total if k in ['atraviesa','tocaElvira'] else 0))for k in campos)
  resumen['cortesExteriores']=resumen['variante']['atraviesa']-resumen['totalAbriendo']
  resultados['series'][caso+str(hz)]=resumen
  print(caso,hz,resumen['variante']['atraviesa'],resumen['totalAbriendo'],resumen['picoManoEnSerie'],resumen['otras'],resumen['cortesExteriores'])
  if caso=='Cordon':print(resumen['cambios'][:4])
 if paso!='H05':
  f='Poses'+str(hz)+'.json'
  antiguo=prev/('U/Poses05.json' if hz==30 else 'Dibujo60/U_Poses.json') if ref else D/'H05'/f
  u,v=(json.loads(x.read_text())['series'] for x in [antiguo,D/paso/f])
  assert list(u)==list(v)
  assert all(u[k]['huella']==q['huella'] for k,q in v.items())
  assert all(q['pausa']==0 for q in v.values())
  resultados['series']['Poses'+str(hz)]={'matricesIguales':sum(q['matrices']for q in v.values()),
      **{k:max(q[k]for q in v.values()) for k in ('mano','anilla','juntas','pausa')}}
(D/paso/'Comparacion.json').write_text(json.dumps(resultados,indent=2)+'\n')
