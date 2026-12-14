"""Guardar en el transporte por bloques un ZIP normal que ya se ha comprobado."""
from pathlib import Path
import hashlib,sys,json,zipfile,tempfile
p=Path(sys.argv[1]).absolute()
a=p.read_bytes()
assert zipfile.is_zipfile(p)
size=7200000
report={}
for i,start in enumerate(range(0,len(a),size),start=1):
 data=a[start:start+size]
 k=p.with_name(p.name+('.%03d'%i))
 with tempfile.NamedTemporaryFile(dir=p.parent,delete=False) as t:
  t.write(data)
 Path(t.name).replace(k)
 report[k.name]=hashlib.sha256(data).hexdigest()
dest=p.with_name(p.name+'.json')
dest.write_text(json.dumps({'archivo':p.name,'sha256':hashlib.sha256(a).hexdigest(),'bytes':len(a),'partes':report},ensure_ascii=False,indent=2)+'\n')
print(p.name,len(report),len(a))
