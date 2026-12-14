"""Reanudar y cambiar de capa con las acciones reales del HTML, en un perfil desechable."""
from camara import sync_playwright,Path,R,digest,json,subprocess,argparse
def prueba(f):
    html=f.read_bytes();url='http://127.0.0.1:7787/LevantePartidas.html?qa=1&verificar=1&ahorro=1'
    datos=json.loads(subprocess.run(['node','menu_prueba.mjs'],cwd=R,capture_output=True,check=True).stdout)
    assert len(datos)==7
    res=dict(html=f.name,sha256=digest(html),metodo='HTML con controles de juego en perfil aislado. Pruebas sintéticas, sin datos personales ni servidor. Planos antiguos forzados sobre posiciones de control.',resultados={})
    fallos=[]
    def interceptar(r):
        if r.request.url==url:r.fulfill(body=html,content_type='text/html;charset=utf-8')
        else:fallos.append(r.request.url[:120]);r.abort()
    with sync_playwright()as pw:
        c=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--disable-dev-shm-usage','--enable-unsafe-swiftshader','--use-angle=swiftshader'])
        res['version']=c.version
        pg=c.new_page(viewport=dict(width=768,height=570),device_scale_factor=1)
        pg.set_default_timeout(200000)
        pg.on('pageerror',lambda e:fallos.append(str(e)))
        pg.route('**/*',interceptar)
        pg.goto(url)
        pg.wait_for_function('window.game&&window.sumasGLB&&Object.keys(window.sumasGLB).length===window.game.totalModelos')
        res['modelos'],res['glb']=pg.evaluate('[game.totalModelos,sumasGLB.Levante]')
        assert res['glb']==digest((R/'../../../../Levante_ensayo.glb').read_bytes())
        for k,ej in datos.items():
            r=pg.evaluate("""({d,antiguo,p,m,ma,cambio})=>{
                const g=game, comprueba=(v,t)=>{if(!v)throw Error(t)}
                const boton=t=>{
                    const b=[...document.querySelectorAll('#sheet button')].find(b=>b.textContent.includes(t))
                    comprueba(b,'Falta botón '+t)
                    b.click()
                }
                const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b)
                const estado=q=>[q.p,q.m,q.ma,q.s,q.plano,q.lab]
                g.close();g.resume(d);g.press('map')
                boton('Probar el paso')
                const aviso=document.getElementById('message').textContent
                comprueba(g.w.data.lab===!cambio,'Cambio de capa inesperado')
                comprueba(eq(g.w.data.p,d.p)&&eq(g.w.data.m,d.m),'Se movieron los actores')
                comprueba(eq(g.w.data.s,d.s),'Se alteró el relato')
                if(cambio)comprueba(aviso.includes('obstáculo'),'Aviso de obstáculo ausente')
                else{
                    g.press('map');boton('Restituir la maqueta')
                    comprueba(!g.w.data.lab,'Fallo al desactivar')
                }
                localStorage.setItem('sepulveda.v2.manual',JSON.stringify(antiguo))
                g.press('settings');boton('Recuperar copia manual')
                const nuevo=structuredClone(g.w.data)
                comprueba(!!g.w.ajustePlano===cambio,'No migró al leer el guardado')
                comprueba(eq(nuevo.s,d.s)&&nuevo.plano===8&&nuevo.lab,'Estado alterado')
                const max=Math.max(...[p,m,[ma]].flat().map((v,i)=>Math.abs(v-[...nuevo.p,...nuevo.m,nuevo.ma][i])))
                comprueba(max<1e-6,'Coordenadas distintas al control de Node')
                comprueba(eq(estado(g.read('auto')),estado(nuevo)),'Autoguardado')
                g.press('settings');boton('Guardar copia manual')
                comprueba(eq(estado(g.read('manual')),estado(nuevo)),'Guardado manual')
                g.close();g.resume(d)
                g.press('settings');boton('Recuperar copia manual')
                comprueba(!g.w.ajustePlano&&eq(estado(g.w.data),estado(nuevo)),'Segundo desplazamiento')
                return {aviso,traslado:cambio,p:nuevo.p,m:nuevo.m,maximo_m_rad:max,sacos:nuevo.s.sacos,ramal:nuevo.s.ramal}
            }""",ej)
            print(k,r['traslado'],r['maximo_m_rad'],flush=True)
            res['resultados'][k]=r
        pg.evaluate("()=>{game.close();game.press('settings')}")
        with pg.expect_file_chooser(timeout=25000) as el:
            pg.locator('#sheet button').filter(has_text='Importar JSON').click(timeout=25000)
        v=datos['cargada']['antiguo']
        el.value.set_files(dict(name='partida_de_control.json',mimeType='application/json',buffer=json.dumps(v,ensure_ascii=False).encode()))
        pg.wait_for_function("()=>game.w.ajustePlano&&game.w.data.s.sacos.S2==='mula'&&game.menu===''",timeout=25000)
        w=pg.evaluate('()=>game.read("auto")')
        assert w['s']==v['s']and w['plano']==8 and w['p']==datos['cargada']['p']
        res['importacion_json']=dict(plano=w['plano'],ramal=w['s']['ramal'],sacos=w['s']['sacos'],coincide=True)
        c.close()
    assert not fallos,fallos
    return res
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('html',type=Path)
    p.add_argument('--guardar',action='store_true')
    a=p.parse_args();d=prueba(a.html)
    if a.guardar:(R/'Menu_web.json').write_text(json.dumps(d,ensure_ascii=False,indent=1)+'\n')
    print('HTML verificado',d['sha256'])
