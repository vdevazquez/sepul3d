"""Contraste bajo el mismo motor y óptica. Se impide todo tráfico externo."""
from pathlib import Path
import base64,hashlib,time,json,os
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parent
S=Path(os.getenv('S',R.parent))
DEST=Path(os.getenv('DESTINO',R)).resolve()
D=DEST/'Apoyo';D.mkdir(exist_ok=True,parents=True)
def sha(b):return hashlib.sha256(b).hexdigest()
def read(f):return json.loads(f.read_bytes())
def write(f,v):f.write_text(json.dumps(v,indent=1,ensure_ascii=False)+'\n')
def ejecutar(pw,escenas,ancho=1024):
    alto=ancho*9//16
    html=(DEST/'Revisada.html').read_bytes()
    ref=read(S/'medicion_desembarco.json')
    browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),headless=True,args=['--disable-dev-shm-usage','--enable-unsafe-swiftshader','--use-angle=swiftshader','--renderer-process-limit=2','--num-raster-threads=1'])
    out=dict(sha256=sha(html),sha256_estudio=sha((R/'Visible.json').read_bytes()),resolucion=[ancho,alto],
        chromium=browser.version,creditos=read(S/'Frentes/Bordes/Pavimento/Texturas.json')['procedencia'],
        aviso='Prototipos de malla óptica sobre el perfil continuo de marcha, en la misma copia local, sin interfaz ni servicio. Instantes de inspección a pie y cámaras de estudio. Sin representar recuento total.',variantes={})
    integrado='export const usarTabicas=' in (S.parent.parent/'PrototipoWeb/borde.js').read_text()
    for clave,flag in [('Prueba',''if integrado else '&tabicas'),('Perfil','&perfilContinuo=1'if integrado else '')]:
        pg=browser.new_page(viewport=dict(width=ancho,height=alto),device_scale_factor=1)
        pg.set_default_timeout(480_000)
        errores=[];pg.on('pageerror',lambda msg:errores.append(str(msg)))
        ruta='http://127.0.0.1:7787/Tabicas.html?qa=1&verificar=1'+flag
        pg.route('**/*',lambda req:req.fulfill(body=html,content_type='text/html;charset=utf-8')if req.request.url==ruta else req.abort())
        pg.goto(ruta,wait_until='load')
        if errores:raise RuntimeError(errores)
        pg.wait_for_function('window.game&&window.sumasGLB&&Object.keys(sumasGLB).length===game.totalModelos')
        q=pg.evaluate("""() => {
          Object.assign(game.opt,{eye:true,scale:1,eco:false,trees:true,cars:false,names:false,traces:false,gentle:false,light:true})
          game.stage.resize()
          const gl=game.stage.renderer.getContext(),info=gl.getExtension('WEBGL_debug_renderer_info')
          return {gl:info?gl.getParameter(info.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER),modelos:game.totalModelos,
            caras:tabicaPrueba.caras,cobertura:game.stage.scene.getObjectByName('Firme_ES01').geometry.index.count/3}
        }""")
        print(clave,q,flush=True)
        out['variantes'][clave]=q;q['imagenes']={}
        for esc,hora in escenas:
            pg.evaluate('s=>{game.trial(game.hill,s);game.w.updateNPCs()}',-1 if esc=='Vuelta'else 1)
            obj=pg.evaluate((R/'vista.js').read_text(),[esc,hora,ref])
            png=base64.b64decode(obj.pop('png').split(',')[1]);assert len(png)>10000
            id=f'{esc}_{hora}';f=D/(id+'_'+clave+'.png');f.write_bytes(png)
            obj.update(sha256=sha(png),nombre=f.name)
            print(clave,id,'ms',round(obj['dibujo_ms']),obj['progresiva'],len(png),flush=True)
            if clave=='Perfil':
                anterior=out['variantes']['Prueba']['imagenes'][id]
                for campo in ['camara','p','rumbo','hora_solar','fov','sol']:assert obj[campo]==anterior[campo],(campo,obj[campo],anterior[campo])
            q['imagenes'][id]=obj
            write(DEST/'Vistas_apoyo.json',out)
            if errores:raise RuntimeError(errores)
        pg.close()
    browser.close()
if __name__=='__main__':
    muestras=os.getenv('VISTAS','Bota:15 Bota:9 Bota2:9 Paseo:9 Centro:9 Centro:15 Vuelta:15')
    with sync_playwright()as pw:ejecutar(pw,[(s,int(h))for s,h in [v.split(':')for v in muestras.split()]],int(os.getenv('ANCHO','1024')))
