"""Audita las referencias cruzadas de partidas, capturas y controles archivados."""
from pathlib import Path
import hashlib,json
d=Path(__file__).resolve().parent
def leer(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for base in [d/'AN8',d/'AN10',d]:
    registros=['Aventura','Recargas']
    if base==d:registros+=['UnViaje','Pantallas']
    for k in registros:
        doc=leer(base/(k+'.json'))
        assert not doc['errores']
        for nombre,h in {**doc['archivos'],**doc['capturasSHA']}.items():
            if nombre.endswith('.html'):continue
            p=base/nombre
            if nombre=='browser.py':p=d.parents[1]/nombre
            if nombre=='jugador.py':p=d.parent/'Jugador'/nombre
            if not p.exists():p=Path(str(p)+'.txt')
            if not p.exists()and nombre=='jugada.py':p=base/('jugada_'+k.lower()+'.py.txt')
            assert p.is_file() and sha(p)==h,p
        for nombre,h in doc.get('archivosImportados',{}).items():assert sha(base/'Estados'/nombre)==h
        if 'reloj'in doc:
            pasos=sum(x['pasos']for grupo in ['tramos','lecturas','duracion_porte']for x in doc[grupo])
            assert abs(pasos/60-doc['reloj']['total_s'])<1e-7
            l=leer(base/('LecturasUnViaje.json'if k=='UnViaje'else'Lecturas.json'))
            assert l['sha']==sha(base/(k+'.json'))
        if k=='Recargas':
            assert len(doc['resultados'])==len({r['caso']for r in doc['resultados']})==18
            assert all(not r['diferencias']['pasos']and max(r['diferencias'].values())<.0001 for r in doc['resultados'])
            assert len(doc['copias'])==30
        print(base.name,k,doc['html'],len(doc['acciones']),'decisiones',len(doc['capturas']),'capturas')
