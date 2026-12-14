"""Reproduce el paseo desde una partida nueva. Registra el ojo y las imágenes de Chromium."""
from pathlib import Path
import base64,sys,os,json,hashlib,math
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parent))
from browser import abrir,sync_playwright
fuente=Path(os.environ.get('JUEGO',base.parents[1]/'PrototipoWeb'/'Jugar.html'))
caso=json.loads((base/'Recorrido.json').read_text(encoding='utf-8'))
guardar=base/sys.argv[1]
guardar.mkdir(exist_ok=True,parents=True)
informe={'pagina':hashlib.sha256(fuente.read_bytes()).hexdigest(),'tomas':[]}
def validar(toma):
    if not toma['ojo']:return
    ref=next(x for x in caso['fotos'] if x['id']==toma['id'])
    assert ref['i']==toma['i']
    assert math.dist(ref['p'],toma['p'])<.00001
    assert math.dist(toma['ojo_render'],ref['etrs89'])<.00001
    assert abs(toma['fov']-56)<.001
with sync_playwright() as pw:
    b,p=abrir(pw,1440,810,qs='?qa=1&inicio=1',game=fuente)
    p.set_default_timeout(180000)
    errores=[]
    p.on('pageerror',lambda e:errores.append(str(e)))
    p.wait_for_function('()=>game.totalModelos>0&&game.stage.scene.children.filter(c=>c.name.startsWith("Estudio")).length===game.totalModelos')
    p.wait_for_selector('#load',state='hidden')
    informe.update(navegador=b.version,escena=p.evaluate('game.totalModelos'))
    p.evaluate("xs=>{game.opt.names=false;game.opt.solar=610;game.applyLayers();game.press('hide');window.paseo=("+ (base/'recorrido.js').read_text(encoding='utf8')+"\n)({vistas:xs})}",caso['vistas'])
    while True:
        t=p.evaluate("""()=>{
          const {stage,w}=game
          const a=paseo.avanzar()
          if(a.fin)return a
          game.draw(1/60,true)
          const {cam,renderer}=stage
          const xyz=cam.position.toArray()
          return {...a,sol:game.opt.solar,minuto:w.data.s.minuto,ojo_render:[437250+xyz[0],4572050-xyz[2],900+xyz[1]],fov:cam.fov,angulo:cam.rotation.toArray(),tris:renderer.info.render.triangles,
          url:renderer.domElement.toDataURL('image/jpeg',.98).split(',')[1]}
        }""")
        if t.get('fin'):
            assert t['i']==round(caso['tiempo_s']*60)
            assert abs(t['m']-caso['distancia_m'])<.0001
            break
        validar(t)
        f=guardar/(t['id']+'.jpg')
        f.write_bytes(base64.b64decode(t.pop('url'),validate=True))
        t.update(foto=hashlib.sha256(f.read_bytes()).hexdigest())
        informe['tomas'].append(t)
        print(t['id'],t['i'],t['ojo_render'],t['tris'],flush=True)
    b.close()
    assert not errores,errores
    assert len(informe['tomas'])==6
(guardar/'Camaras.json').write_text(json.dumps(informe,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
