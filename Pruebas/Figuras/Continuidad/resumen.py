"""Resume las áreas proyectadas y los cambios de visibilidad desde el cuadro cero."""
from pathlib import Path
import json,sys,hashlib
D=Path(__file__).resolve().parent
def cargar(f):
 r=json.loads(f.read_text())
 return [dict(zip(r['columnas'],x)) for x in r['cuadros']]
def realizado(c):
 return c['visible']*c['alpha']*c['potencial']
def medicion(filas):
 medidas=[f for f in filas if f['potencial']is not None]
 saltos=[];ocultas=[];todo=[];movimiento=[]
 for i,c in enumerate(medidas):
  if i and c['n']==medidas[i-1]['n']+1:
   p=medidas[i-1]
   delta=abs(realizado(p)-realizado(c))
   cambio=dict(n=c['n'],s=round(c['n']/30,5),antes=realizado(p),despues=realizado(c),delta=round(delta,5),
    anterior=p['potencial'],posterior=c['potencial'])
   todo.append(cambio)
   if p['visible']!=c['visible']:saltos.append(cambio)
  if not c['visible'] and c['potencial']>0:ocultas.append(c['n'])
 def mayor(k,con_mula=False):
  f=max(medidas,key=lambda v:v[k]*(v['visible'] if con_mula else 1))
  return {'cuadro':f['n'],'valor':f[k]*(f['visible'] if con_mula else 1)}
 def menor(k):
  f=min(medidas,key=lambda v:v[k])
  return {'cuadro':f['n'],'valor':f[k]}
 return {'locales':len(filas),'rasterizados':len(medidas),'primer_cuadro':filas[0]['n'],'ultimo_cuadro':filas[-1]['n'],
  'cambios_visibilidad':saltos,'ocultos_en_camara':ocultas,
  'mayor_salto_de_area':max(todo,key=lambda v:v['delta']) if todo else None,
  'mayor_salto_camara':mayor('saltoCamara'),'mayor_interposicion_rostro':mayor('contraRostro',True),
  'mayor_interposicion_cuerpo':mayor('contraElvira',True),'mayor_pantalla':mayor('potencial',True),
  'distancia_cabeza':menor('distanciaCabeza'),'distancia_planta':menor('distancia')}
def comparar(p,q):
 return {'n':len(p),'m':len(q),'diferencias_bandera':sum(x['visible']!=y['visible'] for x,y in zip(p,q)),
   'diferencias_relevantes':sum(x['visible']!=y['visible']and max(x['potencial']or 0,y['potencial']or 0)>.001 for x,y in zip(p,q)),
   'error_area':max(abs((x['potencial']or 0)-(y['potencial']or 0))for x,y in zip(p,q)),
   'error_camara':max(abs(x['saltoCamara']-y['saltoCamara'])for x,y in zip(p,q))}
if __name__=='__main__':
 segmentos=[('toma',0,88),('suelta',1365,1530)]
 medidas={'unidades':'Cuadros de 30 Hz desde cero. Áreas relativas en tanto por ciento. Saltos de área en puntos porcentuales. Distancias en metros.',
  'series':{},'control':{}}
 nombres=sys.argv[1:] or ['Z1','AL','Base','Candidato','AM2','AM3','AM4','AM','AN2']
 for caso in nombres:
  for modo in ['tercera','suave','primera']:
   f=D/caso/(modo+'.json')
   if not f.exists():continue
   p=cargar(f)
   obj={'n':len(p),'sha256':hashlib.sha256(f.read_bytes()).hexdigest()}
   for nombre,a,b in segmentos:
    if len(p)<=a:continue
    r=medicion(p[a:b+1]);obj[nombre]=r
    osc=[(x['n'],x['antes'],x['despues'])for x in r['cambios_visibilidad']]
    print(caso,modo,nombre,osc,'ocultos',len(r['ocultos_en_camara']),'delta',r['mayor_salto_de_area']['delta'],'vista',r['mayor_salto_camara']['valor'],'cara',r['mayor_interposicion_rostro']['valor'])
   reflejo={'AL':'Inicial','AM':'Reanudada','AN2':'Integrada'}.get(caso)
   if reflejo and(D/reflejo/f.name).exists():
    prueba=D/reflejo/f.name
    medidas['control'].setdefault(caso,{})[modo]={'banco':reflejo,
     'igual_byte_a_byte':f.read_bytes()==prueba.read_bytes(),**comparar(p,cargar(prueba))}
   if modo=='tercera':
    obj['testigos']=[{'n':q['n'],'visible':q['visible'],'distancia':q['distancia'],'potencial':q['potencial'],'en_pantalla':realizado(q)}
     for q in p if q['n']in [0,6,16,17,29,30,1423,1424,1446,1450,1453]]
   medidas['series'].setdefault(caso,{})[modo]=obj
 (D/'Resumen.json').write_text(json.dumps(medidas,indent=2,ensure_ascii=False)+'\n')
