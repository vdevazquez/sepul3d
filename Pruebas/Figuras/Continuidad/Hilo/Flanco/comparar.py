"""Compara los ensayos históricos de giro, envolvente, salida y viaje."""
from pathlib import Path
from hashlib import sha256
import json
D=Path(__file__).resolve().parent
leer=lambda f:json.loads((D/(f+'.json')).read_text())
sha=lambda f:sha256((D/f).read_bytes()).hexdigest()
sitios=leer('Lugares')
assert len(sitios['lugares'])==16
datos={'lugares':len(sitios['lugares']),'claras':sitios['claras'],'propuestas':sitios['propuestas'],'series':{}}
for nombre in ['Inicial','A','B','C','Activo']:
 q=leer(nombre if nombre=='Inicial'else nombre+'/Volumen')
 assert len(q)==32
 x=datos['series'][nombre]={k:sum(r[k]for r in q)for k in ('tics','pruebas','cruces','crucesRigidos','hueco','huecoRigido')}
 x['acciones']=sum(len(r['acciones'])for r in q)
 x['aceptadas']=sum(sum(a[2]for a in r['acciones'])for r in q)
 x['oculta']=sum(r['contactos']['oculta']for r in q)
 x['max_interseccion']=max(r['interseccion']for r in q)
 assert x['acciones']==x['aceptadas']==32
 print(nombre,x)
assert datos['series']['C']==datos['series']['Activo'] and datos['series']['C']['cruces']==0
assert leer('C/Presion')==leer('Activo/Presion')
altura=[x for r in q for x in r.get('pruebasAltura',[])]
datos['altura']={'muestras':len(altura),'cortes':sum(r['corta']for r in altura),'despeje_minimo':min(r['despeje']for r in altura)}
assert len(altura)==datos['series']['Activo']['hueco'] and datos['altura']['cortes']==0
a=leer('Activo/Salida')['casos']
datos['salida']={'primer_cuarto_metro':sum(bool(x['primeraSalida'])for x in a),
 'en_tics_hasta':max(x['primeraSalida']or 0 for x in a),
 'excepciones':[[x['k'],x['nombre'],x['lugar']]for x in a if not x['primeraSalida']]}
p=leer('Peldaños/Escalera')
assert not p['aviso']['ok']and not p['mulaEnPeldaños']['ok']
datos['escalera']={k:p[k]for k in ('salidas','retomas','menorTic','distanciaEje','lugar','aviso')}
assert datos['escalera']['retomas']==3
r=leer('Activo/Viaje')
assert r['completo']and len(r['recorridos'])==6
assert r['recorridos']==leer('C/Viaje')['recorridos']
datos['viaje']={'rutas':6,'tics':sum(x['tics']for x in r['recorridos']),'acciones':sum(len(x['acciones'])for x in r['recorridos']),
 'errores':sum(x['errores']for x in r['recorridos'])}
assert datos['viaje']['errores']==0
datos['fuentes']={x:sha(x)for x in ['geoSegmento7.js.txt','Activo/motor.js.txt','Activo/contactoMula.js.txt','Peldaños/motor.js.txt','Peldaños/contactoMula.js.txt']}
for k in ('altura','salida','escalera','viaje'):print(k,datos[k])
(D/'Comparacion.json').write_text(json.dumps(datos,indent=2,ensure_ascii=False)+'\n')
