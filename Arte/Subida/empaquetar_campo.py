"""Empaquetado local tras validar HTML y PDF. Se excluyen íntegramente las fotos y los archivos de prueba."""
import json, hashlib, zipfile
from pathlib import Path
p=Path(__file__).resolve().parent
info=json.loads((p/'prueba_campo.json').read_text('utf8'))
for ext in ('html','pdf'):
 assert info[ext+'_sha256']==hashlib.sha256((p/('Campo.'+ext)).read_bytes()).hexdigest()
dest=p/'Cuaderno_Subida.zip'
names=['Uso_del_cuaderno.txt','Campo.html','Campo.pdf','Tomas.csv','Estaciones.json']
with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for name in names:z.write(p/name,name)
with zipfile.ZipFile(dest) as z:
 assert z.namelist()==names and z.testzip() is None
 for name in names:assert z.read(name)==(p/name).read_bytes()
print(dest.name,dest.stat().st_size,hashlib.sha256(dest.read_bytes()).hexdigest())
