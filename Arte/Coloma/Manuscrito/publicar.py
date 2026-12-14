"""Empaqueta el visor de las tres caras como HTML autocontenido, sin conexión."""
import base64,hashlib,json
from pathlib import Path
D=Path(__file__).resolve().parent
def cargar():
 fmt=lambda k:json.loads((D/k).read_text())
 p=fmt('Procedencia.json')
 a=fmt('Pasajes.json')
 for f in p['folios']:
  b=(D/f['archivo']).read_bytes()
  assert hashlib.sha256(b).hexdigest()==f['sha256']
  f['imagen']='data:image/jpeg;base64,'+base64.b64encode(b).decode()
 p['articulos']=a
 return p
def crear():
 base=(D/'Lector.html.in').read_text()
 assert base.count('FOLIOS_EMBEBIDOS')==1
 v=base.replace('FOLIOS_EMBEBIDOS',json.dumps(cargar(),ensure_ascii=False,separators=(',',':')))
 (D/'Lector.html').write_text(v)
 print(len(v.encode()),'bytes')
if __name__=='__main__':crear()
