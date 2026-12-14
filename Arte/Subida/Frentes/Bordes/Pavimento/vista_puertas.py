"""Cámaras de diagnóstico de los dos accesos del pórtico. No crean una ruta de juego."""
from prueba_web import S,R,sync_playwright,Path,read,digest,base64,json,subprocess,argparse
from math import atan2,hypot
POSES=[
    ('Poniente',[-103,40],[-94.1,47.0,114.2]),
    ('Reja_O',[-100,55.2],[-96.36,55.85,112.48]),
    ('Suelo_O',[-98.8,55.3],[-96.36,55.85,111.52]),
    ('Levante',[-68.8,41.3],[-76.19,43.85,112.08]),
    ('Reja_E',[-72.6,42.1],[-76.19,42.7,110.48]),
    ('Podio',[-90,39.7],[-88.8,42.7,111.87]),
]
def controles():
    verificador="""import{height,wall}from'../../../../../PrototipoWeb/geo.js'
    console.log(JSON.stringify("""+json.dumps(POSES)+""".map(([nombre,p,a])=>({nombre,p,a,suelo:height(p),obstaculo:wall(p,.35,true)}))))"""
    poses=json.loads(subprocess.run(['node','--input-type=module','-e',verificador],cwd=S,check=True,capture_output=True).stdout)
    for e in poses:
        assert not e['obstaculo'],e
        x,y=e['p'];u,v,w=e['a'];z=e['suelo']+1.65
        e.update(yaw=atan2(u-x,v-y),pitch=atan2(z-w,hypot(u-x,v-y)))
    return poses
def generar(original):
    html=Path(original).read_bytes()
    ruta='http://127.0.0.1:7787/Portales.html?qa=1&verificar=1'
    def interceptar(r):
        if r.request.url==ruta:r.fulfill(body=html,content_type='text/html;charset=utf-8')
        else:r.abort()
    resultado=dict(sha256=digest(html),tamano=[1024,576],uso='Cámaras fijas del prototipo a 1,65 m sobre la malla de juego. Sin activación de recorridos ni accesos.',tomas=[])
    poses=controles()
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--disable-dev-shm-usage','--enable-unsafe-swiftshader','--use-angle=swiftshader'])
        pg=browser.new_page(viewport=dict(width=1024,height=576),device_scale_factor=1)
        pg.set_default_timeout(220_000)
        errores=[]
        pg.on('pageerror',lambda e:errores.append(str(e)))
        pg.on('console',lambda msg:errores.append(msg.text) if msg.type=='error' else None)
        pg.route('**/*',interceptar)
        pg.goto(ruta,wait_until='load')
        if errores:raise RuntimeError(errores)
        pg.wait_for_function('window.game&&window.sumasGLB&&Object.keys(window.sumasGLB).length===window.game.totalModelos')
        encabezado=pg.evaluate("""()=>{
            const g=game
            Object.assign(g.opt,{eye:true,scale:1,eco:false,trees:true,cars:false,names:false,traces:false,gentle:false})
            g.stage.resize();g.trial(g.hill,1);g.opt.eye=true;g.opt.traces=false;g.w.updateNPCs()
            return {sha_glb:sumasGLB[394],modelos:g.totalModelos,camara:g.stage.cam.fov}
        }""")
        assert encabezado['sha_glb']==digest((R/'../../../../Referencias/Salvador_ensayo.glb').read_bytes())
        resultado.update(encabezado,version=browser.version)
        print(encabezado,flush=True)
        for pose in poses:
            data=pg.evaluate("""({p,yaw,pitch})=>{
                const g=game,w=g.w,s=g.stage,r=s.renderer,gl=r.getContext()
                Object.assign(w.data,{p,yaw,pitch:pitch+.225})
                let com=performance.now()
                g.draw(0,true);gl.finish()
                const ms=performance.now()-com
                const v=s.view,c=r.domElement,lienzo=c.toDataURL('image/png')
                return {ms,pose:[...v.position,v.z,v.yaw,-v.pitch],dibujos:r.info.render.calls,triangulos:r.info.render.triangles,lienzo}
            }""",pose)
            img=base64.b64decode(data.pop('lienzo').split(',')[1])
            assert len(img)>10000
            err=max(abs(p-q) for p,q in zip(data['pose'],[*pose['p'],pose['suelo']+1.65,pose['yaw'],-pose['pitch']]))
            assert err<.00003,(pose,data)
            print(pose['nombre'],data['pose'],round(data['ms']),data['triangulos'],len(img),flush=True)
            name=R/'Capturas'/(pose['nombre']+'_nativo.png')
            name.parent.mkdir(exist_ok=True)
            name.write_bytes(img)
            data.update(**pose,png_sha256=digest(img),delta_maximo_m_rad=err)
            resultado['tomas'].append(data)
        browser.close()
        if errores:raise RuntimeError(errores)
        assert len(resultado['tomas'])==len(poses)
        (R/'Vistas_portico.json').write_text(json.dumps(resultado,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--html',required=True)
    generar(p.parse_args().html)
