"""Prueba de cinco vistas en un navegador sin servidor ni tráfico exterior."""
import sys
from pathlib import Path
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R.parent))
from prueba_web import sync_playwright,read,digest,base64,json,subprocess,argparse
from math import atan2,hypot
def poses():
    d=read(R/'Marcha.json')
    paso={p['ruta']:p['vistas']for p in d['ambos']['guiadas']if p['sentido']==1 and p['camara']=='ojos'}
    res={'PI47':paso['subida'][-1]['pose']}
    res.update({q['nombre']:q['pose']for q in read(R.parent/'Vistas_portico.json')['tomas']if q['nombre']in['Levante','Reja_E']})
    for id,m,a in [('Diagonal',11.22,[-74.3,43.35,109.75]),('Tangente',14.25,[-76.0,42.21,110.02])]:
        x,y,z,*_=min(paso['portico'],key=lambda u:abs(u['m']-m))['pose']
        u,v,w=a
        res[id]=[x,y,z,atan2(u-x,v-y),atan2(w-z,hypot(u-x,v-y))]
    return res
def generar(html,modo):
    url='http://127.0.0.1:7787/AccesoEste.html?qa=1&verificar=1'
    def interceptar(r):
        if r.request.url==url:r.fulfill(body=html,content_type='text/html;charset=utf-8')
        else:r.abort()
    res=dict(html_sha256=digest(html),modo=modo,resolucion=[1024,576],tomas={})
    with sync_playwright() as pw:
        br=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--disable-dev-shm-usage','--enable-unsafe-swiftshader','--use-angle=swiftshader'])
        pg=br.new_page(viewport=dict(width=1024,height=576),device_scale_factor=1)
        pg.set_default_timeout(255_000);errores=[]
        pg.on('pageerror',lambda e:errores.append(str(e)))
        pg.on('console',lambda msg:errores.append(msg.text) if msg.type=='error' else None)
        pg.route('**/*',interceptar)
        pg.goto(url,wait_until='load')
        if errores:raise RuntimeError(errores)
        pg.wait_for_function('window.game&&window.sumasGLB&&Object.keys(window.sumasGLB).length===window.game.totalModelos')
        init=pg.evaluate("""()=>{
            const g=game,gl=g.stage.renderer.getContext(),info=gl.getExtension('WEBGL_debug_renderer_info')
            Object.assign(g.opt,{eye:true,scale:1,eco:false,trees:true,cars:false,names:false,traces:false,gentle:false})
            g.stage.resize();g.trial(g.hill,1);g.opt.eye=true;g.opt.traces=false;g.w.updateNPCs()
            return {motor:info?gl.getParameter(info.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER),salvador:sumasGLB[394],estudio:sumasGLB.LevanteEstudio||sumasGLB.Levante||null,modelos:g.totalModelos,camara:g.stage.cam.fov}
        }""")
        assert init['salvador']==read(R.parent/'OpticaPuertas'/'Geometria.json')['fuente_glb']
        glb=R/'../../../../Levante_ensayo.glb'if modo=='integrado'else R/'Apoyo_levante.glb'
        assert init['estudio']==(digest(glb.read_bytes())if modo in ['ambos','seis','integrado']else None)
        res.update(init,version=br.version);print(init,flush=True)
        for nombre,p in poses().items():
            data=pg.evaluate("""([x,y,z,yaw,phi])=>{
                const g=game,w=g.w,s=g.stage,r=s.renderer,gl=r.getContext()
                Object.assign(w.data,{p:[x,y],yaw,pitch:.225-phi})
                const com=performance.now()
                g.draw(0,true);gl.finish()
                const ms=performance.now()-com
                const v=s.view,c=r.domElement,lienzo=c.toDataURL('image/png')
                const o=s.scene.getObjectByName('Estudio_LevanteEstudio')||s.scene.getObjectByName('Estudio_Levante')
                return {ms,pose:[...v.position,v.z,v.yaw,-v.pitch],seis:o?.visible||false,oclusion:o?.children[0]?.userData?.ao??0,dibujos:r.info.render.calls,triangulos:r.info.render.triangles,lienzo}
            }""",p)
            img=base64.b64decode(data.pop('lienzo').split(',')[1]);assert len(img)>10000
            err=max(abs(a-b)for a,b in zip(data['pose'],p));assert err<.00003,(p,data)
            assert data['seis']==(modo in ['ambos','seis','integrado'])
            data.update(png_sha256=digest(img),delta_maximo_m_rad=err)
            dst=R/'Vistas'/f'{nombre}_{modo}.png'
            dst.parent.mkdir(exist_ok=True)
            dst.write_bytes(img)
            print(nombre,round(data['ms']),data['triangulos'],len(img),flush=True)
            res['tomas'][nombre]=data
        br.close()
        if errores:raise RuntimeError(errores)
    (R/f'Vistas_{modo}.json').write_text(json.dumps(res,ensure_ascii=False,indent=1)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--html');p.add_argument('--modo',choices=['base','rasante','seis','ambos','integrado'],default='ambos')
    a=p.parse_args()
    if a.modo=='integrado' and not a.html:a.html=R/'../../../../../../PrototipoWeb/Jugar.html'
    html=Path(a.html).read_bytes()if a.html else subprocess.run(['node','copia.mjs',a.modo],cwd=R,capture_output=True,check=True).stdout
    generar(html,a.modo)
