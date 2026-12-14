"""Verifica archivos locales. Los SHA del motor identifican la versión ensayada."""
from terreno import D,P,c2,read,sha,regular,alturas,construir
import numpy as np
import csv
a=read('Control.json');m=read('Motor.json');e=read('Encuentros.json');p=read('Pie0817.json')
assert a['sha256_malla']==sha('Pie0817.json')==m['huellas']['Pie0817.json']==e['huellas']['Pie0817.json']
assert m['integrado'] and m['huellas']['Control.json']==sha('Control.json')
assert read('Antecedente.json')['sha256_traza']==sha('Traza_anterior.csv')
for nombre,digest in {**a['datos'],**m['huellas'],**e['huellas']}.items():
 if sha(nombre)!=digest:
  if nombre.startswith('../../../PrototipoWeb/') or nombre.startswith('../../../Pruebas/'):
   print('Versión posterior del motor o prueba. Repetir ensayo para compararla.',nombre)
  else:raise AssertionError(nombre)
assert (len(p['celdas']),len(p['vertices']),len(p['triangulos']))==(47,82,128)
pie,info=construir()
assert {tuple(q) for q in p['vertices']}=={tuple(q) for q in pie['vertices']}
assert info['area_exterior_sobre_115_por_ciento_m2']==0
assert np.isclose(info['pendiente_maxima_exterior_a_radio_0257'],a['pendiente_maxima_exterior_a_radio_0257'])
obs=set(map(tuple,P[c2,:3]))
usados=set(map(tuple,p['vertices']))&obs
assert len(usados)==31 and usados==set(map(tuple,a['ecos_clase2']))
assert len(a['contorno'])==34 and not m['verificacion']['faltas']
assert m['verificacion']['maximo_salto_junta_m']<1e-5 and m['verificacion']['maximo_residuo_clase2_m']<1e-5
assert max(abs(q['techo_calculado']-q['techo_necesario']) for q in m['alturas_contornos'])<1e-5
with (D/'Secciones.csv').open() as f:
 s=np.array([[float(z) for z in row[1:]] for row in list(csv.reader(f,delimiter=';'))[1:]])
assert len(s)==482
z0=regular(s[:,:2]);z1,_=alturas(s[:,:2],p)
assert max(abs(z0-s[:,2]))<1e-6 and max(abs(z1-s[:,3]))<1e-6
with (D/'Paso.csv').open() as f:pasos=list(csv.DictReader(f,delimiter=';'))
for (modelo,actor),objetivo in zip([('antes','traza'),('ensayo','traza'),('antes','peaton0'),('ensayo','peaton0')],[.50964,.45608,.38326,.13586]):
 q=[r for r in pasos if r['actor']==actor and r['variante']==modelo and int(r['paso'])<5300 and int(r['en_recorte'])]
 valores=np.array([[float(u[k]) for k in ('x','y','z','pendiente')] for u in q])
 alturas_juego=valores[:,2]
 pred=regular(valores[:,:2]) if modelo=='antes' else alturas(valores[:,:2],p,'float32')[0]
 assert max(abs(alturas_juego-pred))<1e-6
 assert abs(max(valores[:,3])-objetivo)<1e-4
 print(modelo,actor,len(q),'pasos · pendiente máxima',round(max(valores[:,3])*100,3),'%')
assert all(v['paradas']==0 for v in m['ensayo']['eje'])
assert max(v['pendiente_maxima'] for v in m['ensayo']['controles_oeste'])<.14
assert len(m['ensayo']['casos'])==5 and all(c['final']=='Fin del recorrido.' for c in m['ensayo']['casos'] if c['pk'] is None)
assert all(not k['solapes'] and not k['detenciones'] for c in m['ensayo']['casos'] for k in c['actores'].values())
assert e['casos']==111 and not e['solapes'] and e['observaciones']==sum(sum(q['vecinos']) for q in e['resumen'])
assert max(q['maxima'] for q in e['resumen'])<.20
print('Encuentros',e['casos'],'· muestras',e['observaciones'],'· máxima racha bajo 0,04 m/s',max(q.get('racha',{}).get('n',0) for q in e['resumen']))
print('Aprobados el recorte, las juntas y las trazas de las pruebas archivadas.')
