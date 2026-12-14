"""Repetir el paseo de control en Chromium local, con un archivo web y sin descargas."""
import sys,json,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parents[2]/'Pruebas'))
from browser import BASE,abrir,sync_playwright
archivo=Path(sys.argv[1]).resolve()
rev=BASE/'Revision'/'AK'
sha=lambda q:hashlib.sha256(q.read_bytes()).hexdigest()
original=json.loads((rev/'ruta.json').read_text(encoding="utf-8"))
script=(BASE/'reproducir.js').read_text(encoding="utf-8")
script=script.replace('d.s.ramal,d.yaw])','d.s.ramal,d.yaw,v.position,v.yaw,v.pitch])')
with sync_playwright() as pw:
    b,a=abrir(pw,1024,576,game=str(archivo))
    a.wait_for_function('()=>game.stage.scene.children.filter(c=>c.name.startsWith("Estudio")).length===game.totalModelos',timeout=180000)
    a.evaluate(script,dict(kind='ruta',debug=False))
    for t in (0,5,15,22,30,41,45,47,48,50,60,75,85):
        a.evaluate('t=>advance(60*t)',t)
    datos=a.evaluate('metrics')
    b.close()
    out=[]
    for anterior,registro in zip(original['muestras'],datos):
        if not 54<=anterior[0]<=84:continue
        assert max(abs(u-v) for u,v in zip(anterior,registro))<1e-6
        out.append(dict(segundo=registro[0],progreso_m=registro[1],xyz=[*registro[10],registro[6]],yaw=registro[11],pitch=-registro[12],width=1024,height=576,fov=56,far=740))
    assert len(out)==61
    result=dict(juego_sha256=sha(archivo),lectura_sha256=sha(rev/'ruta.json'),poses=out)
    (p/'Poses_AK.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding="utf-8")
    print([x for x in out if x['segundo'] in [60,75]])
