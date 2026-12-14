"""Escenas comparables en el motor local, sin altas de catálogo ni escritura de partidas."""
from pathlib import Path
import json,os,sys,subprocess,hashlib,base64,time,argparse
from playwright.sync_api import sync_playwright
S=Path(__file__).resolve().parent
R=S
def read(p):return json.loads(Path(p).read_text('utf8'))
def digest(v):return hashlib.sha256(v).hexdigest()
def evaluar(ancho,nombres,modo,original):
    html=Path(original).read_bytes() if original else subprocess.run(['node',str(S/'probar.mjs'),modo],capture_output=True,check=True).stdout
    control=read(R.parent/'Cierre/Vistas_nativo.json')
    glb=read(R.parent/'Reimportacion.json')
    alto=ancho*9//16
    ruta='http://127.0.0.1:7787/Canal.html?qa=1&verificar=1'
    def interceptar(r):
        if r.request.url==ruta:r.fulfill(body=html,content_type='text/html;charset=utf-8')
        else:r.abort()
    resultado=dict(copia_html_sha256=digest(html),prueba=modo,tamano=[ancho,alto],modelo='Motor local con vegetación activa, lectura sincronizada en Chromium y sin interfaz de usuario.',tomadas=[])
    if modo in ['estudio','actual']:
        resultado['archivo_sha256']={f:digest((R/f).read_bytes())for f in ['Firme_estudio.json','Bandas_estudio.json','canaleta_inicial.js' if modo=='estudio' else 'canaleta.js']}
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--disable-dev-shm-usage','--enable-unsafe-swiftshader','--use-angle=swiftshader'])
        pg=browser.new_page(viewport=dict(width=ancho,height=alto),device_scale_factor=1)
        pg.set_default_timeout(220_000)
        errores=[]
        pg.on('pageerror',lambda e:errores.append(str(e)))
        pg.on('console',lambda msg:errores.append(msg.text) if msg.type=='error' else None)
        pg.route('**/*',interceptar)
        pg.goto(ruta,wait_until='load')
        if errores:raise RuntimeError(errores)
        pg.wait_for_function('window.game&&window.sumasGLB&&Object.keys(window.sumasGLB).length===window.game.totalModelos')
        print('Modelos cargados',flush=True)
        salida=pg.evaluate('''() => {
            const {stage,totalModelos,opt}=game,gl=stage.renderer.getContext(),info=gl.getExtension('WEBGL_debug_renderer_info')
            Object.assign(opt,{eye:true,scale:1,eco:false,trees:true,cars:false,names:false,traces:false,gentle:false})
            stage.resize()
            const o=stage.scene.getObjectByName('Firme_ES01')
            if(!o)throw Error('Falta la máscara ES01')
            const geo=o.geometry
            return {gl:info?gl.getParameter(info.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER),modelos:totalModelos,cierre:sumasGLB.Cierre,atributos:Object.keys(geo.attributes),vertices:geo.attributes.position.count,caras:geo.index.count/3,superficie:geo.userData}
        }''')
        assert salida['cierre']==glb['Cierre']['sha256']
        if modo!='nativo':assert ('canalES'in salida['atributos'])==(modo in ['estudio','actual'])
        print(salida,flush=True)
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
                data=pg.evaluate((S/'medir.js').read_text('utf8'),[t['paso'],dt])
                img=base64.b64decode(data.pop('lienzo').split(',')[1])
                assert len(img)>10000
                err=max(abs(p-q)for p,q in zip(data['pose'],t['pose']))
                print(t['id'],modo,t['pk_m'],round(data['ms_dibujo']),data['triangulos'],len(img),'máx diferencia pose',round(err,8),flush=True)
                name=R/'Capturas'/(t['id']+'_'+modo+'.png')
                name.parent.mkdir(exist_ok=True)
                name.write_bytes(img)
                data.update(id=t['id'],modo=modo,pk_m=t['pk_m'],diferencia_maxima_m_o_rad=err,png_sha256=digest(img))
                resultado['tomadas'].append(data)
                (R/('Prueba_Three_'+modo+'.json')).write_text(json.dumps(resultado,ensure_ascii=False,indent=2)+'\n')
        browser.close()
        if errores:raise RuntimeError(errores)
        assert len(resultado['tomadas'])==len(nombres)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--ancho',type=int,default=1024)
    p.add_argument('--vistas',nargs='+',default=['PI26','PI30','PI36','PI40','PV37','PV29','HV32'])
    p.add_argument('--modo',choices=['actual','estudio','base','nativo'],default='actual')
    p.add_argument('--html',default='')
    a=p.parse_args()
    assert (a.modo=='nativo')==bool(a.html)
    evaluar(a.ancho,a.vistas,a.modo,a.html)
