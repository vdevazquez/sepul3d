"""Escenas comparables en el motor local, sin altas de catálogo ni escritura de partidas."""
from pathlib import Path
import json,os,sys,subprocess,hashlib,base64,time,argparse
from playwright.sync_api import sync_playwright
S=Path(__file__).resolve().parent
R=S.parent/'Curva' if os.environ.get('COPAS')=='Curva' else S
def read(p):return json.loads(Path(p).read_text('utf8'))
def digest(v):return hashlib.sha256(v).hexdigest()
def evaluar(ancho,nombres,modos):
    html=subprocess.run(['node',str(S/'probar.mjs')],capture_output=True,check=True).stdout
    control=read(R.parents[1]/'Cierre/Vistas_estudio.json')
    glb=read(R.parents[1]/'Reimportacion.json')
    alto=ancho*9//16
    ruta='http://127.0.0.1:7787/Copas.html?qa=1&verificar=1'
    def interceptar(r):
        if r.request.url==ruta:r.fulfill(body=html,content_type='text/html;charset=utf-8')
        else:r.abort()
    resultado=dict(copia_html_sha256=digest(html),ramaje_sha256=digest((R/'Ramaje.json').read_bytes()),tamano=[ancho,alto],modelo='Escena local con el cierre de 0506 y 0507. Se conserva la escena activa del arranque. La opción clara deja proyectar sombra a un tercio de las hojas. Tiempo de lectura y dibujo con sincronización de WebGL.',tomadas=[])
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--disable-dev-shm-usage','--enable-unsafe-swiftshader','--use-angle=swiftshader'])
        pg=browser.new_page(viewport=dict(width=ancho,height=alto),device_scale_factor=1)
        pg.set_default_timeout(220_000)
        errores=[]
        pg.on('pageerror',lambda e:errores.append(str(e)))
        pg.on('console',lambda msg:print('Consola',msg.type,msg.text[:190],flush=True) if msg.type in ['error','warning']else None)
        pg.route('**/*',interceptar)
        pg.goto(ruta,wait_until='load')
        if errores:raise RuntimeError(errores)
        pg.wait_for_function('window.game&&window.sumasGLB&&Object.keys(window.sumasGLB).length===window.game.totalModelos')
        print('Modelos cargados',flush=True)
        salida=pg.evaluate('''() => {
            const {stage,totalModelos,opt}=game,gl=stage.renderer.getContext(),info=gl.getExtension('WEBGL_debug_renderer_info')
            Object.assign(opt,{eye:true,scale:1,eco:false,trees:true,cars:false,names:false,traces:false,gentle:false})
            stage.resize()
            const o=stage.scene.getObjectByName('Estudio · vegetación del cierre')
            if(!o)throw Error('No hay ramaje')
            window.follaje=o
            const native=o.parent?.name==='Vegetación · cierre de El Salvador · 2025'
            if(native&&o.parent.children.length!==1)throw Error('Duplicidad de Curva')
            return {seto_nativo:native,gl:info?gl.getParameter(info.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER),modelos:totalModelos,cierre:sumasGLB.Cierre,brotes:o.children.find(q=>q.isLOD).levels.map(k=>[k.distance,k.object.children.map(m=>m.count)])}
        }''')
        assert salida['cierre']==glb['Cierre']['sha256']
        resultado.update(salida,version=browser.version)
        for grupo in control['recorridos']:
            if grupo['suave']:continue
            tomadas=[f for f in grupo['estaciones']if f['id']in nombres]
            if not tomadas:continue
            tomadas.sort(key=lambda t:t['paso'])
            pg.evaluate('''([sentido,primera])=>{
                const g=game;g.trial(g.hill,sentido);g.opt.eye=primera;g.opt.traces=false;window.pasos=-1
                g.w.updateNPCs()
            }''',[grupo['sentido'],grupo['primera']])
            for t in tomadas:
                dt=1/control['hz']
                for modo in modos:
                    data=pg.evaluate((S/'medir.js').read_text('utf8'),[t['paso'],dt,modo,read(R.parents[1]/'Formas.json')['Cierre']])
                    img=base64.b64decode(data.pop('lienzo').split(',')[1])
                    assert len(img)>10000
                    err=max(abs(p-q)for p,q in zip(data['pose'],t['pose']))
                    print(t['id'],modo,t['pk_m'],round(data['ms_dibujo_lectura']),data['triangulos'],len(img),'máx diferencia pose',round(err,8),flush=True)
                    name=R/'Capturas'/(t['id']+'_'+modo+'.png')
                    name.parent.mkdir(exist_ok=True)
                    name.write_bytes(img)
                    data.update(id=t['id'],modo=modo,pk_m=t['pk_m'],diferencia_maxima_m_o_rad=err,png_sha256=digest(img))
                    resultado['tomadas'].append(data)
                    (R/'Prueba_Three.json').write_text(json.dumps(resultado,ensure_ascii=False,indent=2)+'\n')
        browser.close()
        if errores:raise RuntimeError(errores)
        assert len(resultado['tomadas'])==len(nombres)*len(modos)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--ancho',type=int,default=1024)
    p.add_argument('--vistas',nargs='+',default=['PI18','PI26','PV37','HV32'])
    p.add_argument('--modos',nargs='+',default=['sin','clara','plena'])
    a=p.parse_args()
    evaluar(a.ancho,a.vistas,a.modos)
