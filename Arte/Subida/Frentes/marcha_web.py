"""Monta las propuestas en memoria, mide el recorrido y guarda capturas del lienzo WebGL.
No guarda ni modifica una partida local. No establece una conexión saliente.
"""
from pathlib import Path
import json,sys,subprocess,hashlib,base64,time,argparse
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parent
def read(p):return json.loads(Path(p).read_text('utf8'))
def digest(v):return hashlib.sha256(v).hexdigest()
def evaluar(casco,ancho,nombres):
    html=subprocess.run(['node',str(R/'aislado.mjs'),str(casco)],capture_output=True,check=True).stdout
    control=read(R/'Vistas_estudio.json')
    glb=read(R/'Reimportacion.json')
    alto=ancho*9//16
    ruta='http://127.0.0.1:7787/Estudio.html?qa=1&verificar=1'
    def interceptar(r):
        if r.request.url==ruta:r.fulfill(body=html,content_type='text/html;charset=utf-8')
        else:r.abort()
    resultado=dict(copia_html_sha256=digest(html),casco_sin_0507=digest((casco/'Casco_2025.glb').read_bytes()),tamano=[ancho,alto],modelo='Escena local con lotes candidatos, visor sin interfaz, z del ojo según el motor. Los tiempos son de renderizado forzado en Chromium sin GPU dedicada, no una estimación de un PC de juego.',tomadas=[])
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--disable-dev-shm-usage','--enable-unsafe-swiftshader','--use-angle=swiftshader'])
        pg=browser.new_page(viewport=dict(width=ancho,height=alto),device_scale_factor=1)
        pg.set_default_timeout(120_000)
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
            return {gl:info?gl.getParameter(info.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER),modelos:totalModelos,eulogio:sumasGLB[506],fernan5:sumasGLB[527]}
        }''')
        assert salida['eulogio']==glb['Eulogio']['sha256']
        assert salida['fernan5']==glb['Fernan5']['sha256']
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
                data=pg.evaluate('''([paso,dt])=>{
                    const g=game,w=g.w,s=g.stage,r=s.renderer,gl=r.getContext()
                    let ms=performance.now()
                    while(pasos<paso){w.step(dt,{});w.camera(dt,g.opt.eye,false);pasos++}
                    const ms_marcha=performance.now()-ms
                    ms=performance.now()
                    g.draw(0,true)
                    gl.finish()
                    const v=s.view,c=r.domElement,lienzo=c.toDataURL('image/png')
                    const forma=id=>s.scene.getObjectByName('Estudio_'+id)?.visible
                    return {paso,ms_marcha,ms_dibujo_lectura:performance.now()-ms,pose:[...v.position,v.z,v.yaw,-v.pitch],
                     eulogio:forma(506),fernan5:forma(527),dibujos:r.info.render.calls,triangulos:r.info.render.triangles,lienzo}
                }''',[t['paso'],dt])
                img=base64.b64decode(data.pop('lienzo').split(',')[1])
                assert len(img)>10000
                err=max(abs(p-q)for p,q in zip(data['pose'],t['pose']))
                print(t['id'],t['pk_m'],round(data['ms_dibujo_lectura']),data['triangulos'],len(img),'máx diferencia pose',round(err,8),flush=True)
                name=R/'Capturas'/('Marcha_'+t['id']+'.png')
                name.parent.mkdir(exist_ok=True)
                name.write_bytes(img)
                data.update(id=t['id'],pk_m=t['pk_m'],diferencia_maxima_m_o_rad=err,png_sha256=digest(img))
                resultado['tomadas'].append(data)
        browser.close()
        if errores:raise RuntimeError(errores)
        assert len(resultado['tomadas'])==len(nombres)
    (R/'Prueba_Three.json').write_text(json.dumps(resultado,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--casco',type=Path,default=R.parents[1]/'Geometria/Techos')
    p.add_argument('--ancho',type=int,default=1280)
    p.add_argument('--vistas',nargs='+',default=['PI03','PI16','PI27','PV37','PV08','HI05','HV30'])
    a=p.parse_args()
    evaluar(a.casco,a.ancho,a.vistas)
