"""Igualdad de las posiciones, normales, UV, colores y caras de las dos exportaciones."""
from pathlib import Path
import json,struct,hashlib
base=Path(__file__).resolve().parent
def leer(p):
    b=p.read_bytes()
    f=20+struct.unpack_from('<I',b,12)[0]
    doc=json.loads(b[20:f]);bin=b[f+8:]
    return {'glb_sha256':hashlib.sha256(b).hexdigest(),'cuerpo_sha256':hashlib.sha256(bin).hexdigest(),'bytes':len(b),
            'origenes':[n.get('translation')for n in doc['nodes']],'primitivas':len(doc['materials'])}
a=leer(base/'Cubiertas.glb')
b=leer(base.parents[1]/'Fondo_ensayo.glb')
assert a['cuerpo_sha256']==b['cuerpo_sha256'] and a['origenes']==b['origenes'] and a['primitivas']==b['primitivas']
out=dict(estudio=a,juego=b)
(base/'Integracion.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(out)
