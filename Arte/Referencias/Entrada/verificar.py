"""Igualdad de primitivas GLB entre estudio y paquete del piloto. Incluye UV y normales."""
import json,struct,hashlib
from pathlib import Path
base=Path(__file__).resolve().parent
def perfil(p):
    data=p.read_bytes()
    n=20+struct.unpack_from('<I',data,12)[0]
    d=json.loads(data[20:n])
    return dict(archivo=p.name,sha256=hashlib.sha256(data).hexdigest(),
            geometria=hashlib.sha256(data[n+8:]).hexdigest(),tamano=len(data),
            materiales=[m['name'].split(' · ')[0]for m in d['materials']],
            desplazamientos=[q.get('translation')for q in d['nodes']])
a,b=perfil(base/'Fachadas.glb'),perfil(base.parent/'Ladera_ensayo.glb')
for k in ('geometria','materiales','desplazamientos'):assert a[k]==b[k],k
r=json.loads((base/'Control.json').read_text(encoding='utf-8'))
assert not r['cruces_exteriores_proyeccion_incluye_vuelos_m2']
assert not any(q['nuevos_contactos_a_30cm']for q in r['control_ejes'])
assert a['sha256']==r['sha256']
assert a['sha256']==json.loads((base/'Incidencia.json').read_text(encoding='utf8'))['ladera']
(base/'Integracion.json').write_text(json.dumps(dict(estudio=a,activo=b),ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(a['sha256'],b['sha256'],a['geometria'])
