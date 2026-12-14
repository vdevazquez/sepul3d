"""Lee copias PDF de la ficha local sin modificar los originales. Requiere pypdf.
Ejemplo de uso
  python lectura_trigo.py ida.pdf vuelta.pdf > mediciones_privadas.json
Los resultados de campo y los nombres de fotos se mantienen fuera del paquete público.
No guarda nombres de entradas ni escribe en la escena.
"""
from pathlib import Path
from pypdf import PdfReader
import json,re,sys,hashlib,io
p=Path(__file__).resolve().parent
cab=['fecha','pase','cuenta','mesetas','serie','extremos']
ext=['hoja','origen','error','observacion_1','observacion_2','observacion_3']
per=['n','tipo','avance','alto','ancho','foto','obs'];tub=['punto','d','e','h','dext','foto']
def campos():
 return cab+ext+[g+'_'+str(i)+'_'+k for g,n,cols in [('perfil',10,per),('tubo',5,tub)] for i in range(1,n+1) for k in cols]
def leer(file):
 raw=Path(file).read_bytes()
 d=PdfReader(io.BytesIO(raw)).get_fields() or {}
 if set(d)!=set(campos()):raise ValueError('La ficha no conserva todos los campos originales de Trigo 3.')
 vals={k:str(a.get('/V','')).strip() for k,a in d.items()}
 alertas=[]
 def normal(key,integer=False):
  txt=vals[key]
  if not txt or txt in ('?','¿?'):return None
  if integer:
   if re.fullmatch(r'[0-9]{1,6}',txt):return int(txt)
  else:
   if re.fullmatch(r'[0-9]{1,6}([.,][0-9]{1,4})?',txt):return float(txt.replace(',','.'))
  alertas.append('Revisar el valor de '+key+'. Se conserva el original.');return None
 def filas(grupo,n,cols,nums):
  resultado=[]
  for i in range(1,n+1):
   pref=grupo+'_'+str(i)+'_';txt={k:vals[pref+k] for k in cols}
   if any(txt.values()):
    dato={k:normal(pref+k) for k in nums}
    if not txt['foto']:alertas.append('Falta referencia de foto en '+grupo+' '+str(i)+'.')
    resultado.append(dict(fila=i,original=txt,lectura_cm=dato))
  return resultado
 pase=vals['pase'].casefold()
 sentido={'subida':'subida','ascenso':'subida','subir':'subida','bajada':'bajada','descenso':'bajada','bajar':'bajada'}.get(pase)
 if not sentido:alertas.append('Indicar subida o bajada en el sentido del pase.')
 info=dict(sha256=hashlib.sha256(raw).hexdigest(),registro={k:vals[k] for k in cab+ext},sentido=sentido,tabicas=normal('cuenta',True),descansos=normal('mesetas',True),perfil=filas('perfil',10,per,['avance','alto','ancho']),pasamanos=filas('tubo',5,tub,['d','e','h','dext']),revisar=alertas)
 if (info['perfil'] or info['pasamanos']) and not vals['origen']:alertas.append('Falta describir el origen de las medidas.')
 return info
def cotejar(files):
 pases=[leer(f) for f in files]
 def rec(k):
  q={t:[r[k] for r in pases if r['sentido']==t and r[k] is not None] for t in ('subida','bajada')}
  vals=q['subida']+q['bajada']
  if len(set(vals))>1:estado='discrepancia'
  elif all(q.values()):estado='coincidencia declarada'
  else:estado='incompleto'
  return dict(estado=estado,lecturas=q)
 return dict(via_osm=292662910,unidad='cm',aviso='Lecturas privadas sin contrastar. Las coincidencias no verifican las medidas. No se modifica la geometría del juego.',pases=pases,tabicas=rec('tabicas'),mesetas=rec('descansos'))
if __name__=='__main__':
 if len(sys.argv)<2:raise SystemExit('Indica las copias PDF locales que quieras comparar.')
 print(json.dumps(cotejar(sys.argv[1:]),ensure_ascii=False,indent=2))
