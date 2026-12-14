"""Ensayo en Chromium de la copia enlazada y el HTML portátil. Sin servidor."""
from camara import sync_playwright, R
from portatil import tablas,portable,hashlib,json,Path,sys
def verificar(out,png=None):
    assert out.read_bytes()==portable()
    fallos=[]
    registro=[]
    with sync_playwright()as pw:
        c=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--disable-dev-shm-usage'])
        for local in [False,True]:
            f=R/'Cotejo.html' if local else out
            # Entrega en memoria. El navegador de pruebas no admite URL file.
            from urllib.parse import urljoin
            url='http://127.0.0.1:7787/AccesoEste/'+f.name
            rutas={url:(f,'text/html;charset=utf-8')}
            if local:rutas.update({urljoin(url,k):(R/k,'image/png') for k,_ in tablas()})
            def interceptar(r):
                if r.request.url in rutas:
                    ff,tipo=rutas[r.request.url]
                    r.fulfill(body=ff.read_bytes(),content_type=tipo)
                else:
                    fallos.append(r.request.url[:150]);r.abort()
            p=c.new_page(viewport=dict(width=1320,height=960),locale='es-ES')
            p.on('pageerror',lambda e:fallos.append(str(e)))
            p.route('**/*',interceptar)
            p.goto(url)
            p.set_default_timeout(10000)
            for w,h in [(1320,960),(768,1024),(390,844),(320,620)]:
                p.set_viewport_size(dict(width=w,height=h))
                for i in range(4):
                    p.locator('nav button').nth(i).click()
                    p.evaluate('async()=>Promise.all([...document.images].map(el=>el.decode()))')
                    assert p.evaluate('()=>[...document.images].every(el=>el.naturalWidth===1024&&el.naturalHeight===576)')
                    assert p.evaluate('()=>document.documentElement.scrollWidth<=innerWidth')
                    assert p.locator('nav button[aria-pressed=true]').count()==1
                    st=p.locator('.stage')
                    b=st.bounding_box()
                    if png and not local and w in (1320,390)and i==0:p.screenshot(path=png/f'vista_{w}.png',full_page=True)
                    p.locator('.modes button').nth(0).click()
                    assert p.locator('.divider').is_hidden()
                    z=p.locator('input')
                    assert z.input_value()=='100'
                    z.press('ArrowLeft');assert z.input_value()=='99'
                    z.press('Home');assert z.input_value()=='0'
                    z.click(position=dict(x=b['width']*.75,y=b['height']*.5))
                    assert abs(int(z.input_value())-75)<=1
                    p.locator('.modes button').nth(2).click()
                    assert z.input_value()=='0'
                    p.locator('.modes button').nth(1).click()
                    assert z.input_value()=='52'
                    registro.append([f.name,w,i+1,round(b['width'],1)])
                p.locator('summary').click()
                assert p.evaluate('()=>document.documentElement.scrollWidth<=innerWidth')
                p.locator('summary').click()
            p.close()
        c.close()
    assert not fallos,fallos
    stats=dict(modo="Respuesta en memoria sin servidor, contenido enlazado y autónomo. Protocolo file no probado.",html=hashlib.sha256(out.read_bytes()).hexdigest(),bytes=out.stat().st_size,externas=0,casos=registro,archivos_vinculados=[n for n,_ in tablas()])
    print('Correctos',len(registro),stats['html'])
    return stats
if __name__=='__main__':
    prueba=verificar(Path(sys.argv[1]),Path(sys.argv[1]).parent if '--capturas'in sys.argv else None)
    if '--guardar'in sys.argv:(R/'Control_visor.json').write_text(json.dumps(prueba,ensure_ascii=False,indent=1)+'\n')
