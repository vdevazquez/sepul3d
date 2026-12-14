"""Dos fotogramas del mismo instante. La alternativa solo cambia ramal y brazo."""
from pathlib import Path
import sys,os,json,hashlib,base64
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d.parents[4]))
from browser import abrir,sync_playwright
html=Path(os.environ['JUEGO']).resolve()
archivo=os.getenv('POSES','Poses.json')
alt=d/os.getenv('ALTERNATIVA','L')/archivo
base=d/'../Peldaños'/archivo
salida=d/os.getenv('SERIE','Calle')
salida.mkdir(exist_ok=True,parents=True)
sha=lambda ruta:hashlib.sha256(ruta.read_bytes()).hexdigest()
invertir=os.getenv('INVERTIR')=='1'
planes=json.loads(os.getenv('TOMAS','{"s2":[66,176,282,338],"retroceder":[78,208,216,240],"giro":[64,80,154],"pared":[100]}'))
registro={'html':sha(html),'base':sha(base),'alternativa':sha(alt),'visor':sha(d/'visor.js'),'invertir':invertir,'planes':planes,'tomas':[],'errores':[]}
def guardar():
 (salida/'Registro.json').write_text(json.dumps(registro,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':
 with sync_playwright()as pw:
  b,p=abrir(pw,1280,720,qs='?qa=1',game=html)
  p.set_default_timeout(360000)
  p.on('pageerror',lambda e:registro['errores'].append(str(e)))

  print('Inicio',html.name,flush=True)
  for j,(nombre,tics)in enumerate(planes.items()):
   if j:p.reload()
   p.wait_for_function('()=>window.game?.stage?.scene.children.filter(x=>x.name.startsWith("Estudio")).length===game.totalModelos')
   p.evaluate((d/'visor.js').read_text(),dict(original=json.loads(base.read_text()),alternativa=json.loads(alt.read_text()),invertir=invertir))
   p.evaluate('n=>caso(n)',nombre)
   for i in tics:
    q=p.evaluate('t=>tomarRamal(t)',i)
    if q.get('diverge'):raise RuntimeError((nombre,q))
    for lado in 'AB':
     img=salida/f'{nombre}_{i:04d}_{lado}.jpg'
     img.write_bytes(base64.b64decode(q[lado].pop('imagen')))
     q[lado].update(imagen=img.name,sha=sha(img))
    registro['tomas'].append(q);guardar()
    print(nombre,i,q['A']['pixeles'],q['B']['pixeles'],max(q['comprobacion'].values()),flush=True)
  b.close();guardar()
 assert not registro['errores']
