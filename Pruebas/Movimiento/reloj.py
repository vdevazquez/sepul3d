"""Comparar a tiempo fijo los arrastres del ratón y las pulsaciones en el juego web."""
from pathlib import Path
import argparse,hashlib,json,sys
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parent))
from browser import abrir,sync_playwright
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('archivo',type=Path)
parser.add_argument('salida',type=Path)
parser.add_argument('--base',action='store_true',help='Admitir diferencias para registrar la versión anterior')
parser.add_argument('--solo',nargs='+',default=['deriva','giroSuave','giroRapido','rueda','balanceo'])
args=parser.parse_args()
guion=(base.parent/'Mision/Decision/entrada.js').read_text(encoding='utf-8')
jugar=(base/'arrastre.js').read_text(encoding='utf-8')
fallos=[]
with sync_playwright() as pw:
 b,p=abrir(pw,652,410,'?qa=1&inicio=1&sinMSAA&ahorro',str(args.archivo.resolve()))
 p.set_default_timeout(260000)
 p.on('pageerror',lambda e:fallos.append(str(e)))
 p.on('console',lambda msg:fallos.append(msg.text) if msg.type=='error' else None)
 try:
    p.wait_for_selector('#load',state='hidden')
    ordenes=p.evaluate(guion)
    v=p.evaluate(jugar,{k:ordenes[k]for k in args.solo})
    v['juego']=hashlib.sha256(args.archivo.read_bytes()).hexdigest()
    v['entorno']=b.version
    v['errores']=fallos
    v['metodo']='Tiempos simulados de dibujo, sin contar FPS. Se registran las posiciones, orientación, velocidad, pulsaciones y cámara en todos los pasos físicos de 1/60 s.'
    args.salida.parent.mkdir(parents=True,exist_ok=True)
    args.salida.write_text(json.dumps(v,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
    for k in args.solo:
        a=[r for r in v['resultados']if r['nombre']==k]
        print(k,sum(r['pasos'] for r in a),[round(r['maxPosicion_m'],5)for r in a],max(r['maxCamara_m']for r in a))
    assert not fallos,fallos
    assert v['iguales']or args.base
 finally:b.close()
