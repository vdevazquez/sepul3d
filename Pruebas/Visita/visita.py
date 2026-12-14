"""Abre el ZIP real de visita, con la red interceptada. Controla geografía, entrada y capturas."""
from pathlib import Path
import math,sys,hashlib,time,tempfile,zipfile,json,os
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from browser import abrir,sync_playwright
archivo=Path(sys.argv[1])
out=Path(sys.argv[2])
out.mkdir(parents=True,exist_ok=True)
informe={'archivo':archivo.name,'sha256':hashlib.sha256(archivo.read_bytes()).hexdigest(),'pruebas':[],'vistas':{},'fallos':[]}
def exige(p,n):
    assert p,n
    informe['pruebas'].append(n)
    print('OK',n,flush=True)
with tempfile.TemporaryDirectory() as tmp,zipfile.ZipFile(archivo) as z,sync_playwright() as pw:
    exige(z.testzip() is None,'Integridad del ZIP')
    exige(all(hashlib.sha256(z.read(p)).hexdigest()==v for v,p in (s.split('  ',1) for s in z.read('CONTENIDO.sha256').decode().splitlines())),'Manifiesto SHA-256')
    html=Path(tmp)/'Visitar.html';html.write_bytes(z.read(html.name))
    informe['html']=hashlib.sha256(html.read_bytes()).hexdigest()
    antes=time.perf_counter()
    b,a=abrir(pw,1280,768,'?qa=1&verificar'+('&sinMSAA' if '--simple' in sys.argv else ''),str(html))
    informe['navegador']=b.version
    a.set_default_timeout(120000)
    a.on('pageerror',lambda e:informe['fallos'].append(str(e)))
    a.on('console',lambda msg:informe['fallos'].append(msg.text[:240]) if msg.type=='error' else None)
    def lista():a.wait_for_function('window.visita?.lista',timeout=160000)
    def registro():lista();return a.evaluate('()=>visita.registro()')
    def key(c):a.keyboard.press(c)
    def foto(k):
        r=registro()
        a.screenshot(path=out/(k+'.jpg'),quality=92)
        informe['vistas'][k]={'estado':r,'dibujo':a.evaluate('()=>visita.stats')}
        print(k,r['zona'],r['modo'],r['utm'],flush=True)
        return r
    r=foto('Casco')
    informe['carga_y_captura_s']=time.perf_counter()-antes
    exige(a.evaluate("!window.game&&!localStorage.length&&!document.getElementById('hud')"),'Sin estado de aventura ni guardado')
    esperados=sorted(q['sha256']for q in json.loads(z.read('geometria-visita.json')))
    suma=a.evaluate('window.sumasGLB')
    exige(sorted(suma.values())==esperados,str(len(esperados))+' mallas exactas en Chromium')
    firmas={q['archivo']:q['control'] for q in json.loads(z.read('capas-visita.json'))}
    exige(firmas==a.evaluate("""async ()=>{
      const r={}
      for(const [k,v]of Object.entries(window.controlesCapa)){
        const q=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(JSON.stringify(v)))
        r[k]=Array.from(new Uint8Array(q),b=>b.toString(16).padStart(2,'0')).join('')
      }return r
    }"""),'Identidad de las capas de relieve y oclusión')
    if 'Territorio.json' in z.namelist():
        territorio=json.loads(z.read('Territorio.json'))
        informe['texturas']=territorio['sha256']
        exige(a.evaluate("100*visita.m.resolucion")==territorio['ortofoto_cm'],'Resolución de ortofoto y teselas')
        if 'canales' in territorio:
            valores=a.evaluate('window.acabadosVilla')
            informe['acabados']={}
            for origen,clave,grupos in [('canales','canales','modelos'),('casco','orientaciones',None)]:
                meta=territorio[clave];datos=valores[origen]
                esperado=meta[grupos]if grupos else territorio['casco']['sectores']
                exige(len(datos)==esperado,'Mallas de '+clave+' en el navegador')
                sumas={k:sum(d[k]for d in datos)for k in datos[0]}
                informe['acabados'][origen]=sumas
                if origen=='canales':
                    exige(all(meta[n]==sumas[n]for n in sumas),'Recuento de paños, triángulos con teja y uniones sin deformar el patrón')
                else:
                    exige(not sumas['dobles'] and all(meta[k]==sumas[j]for k,j in [('partes','piezas'),('cara_cubierta','cubiertas'),('caras_teja','teja'),('planos','planos')]),'Orden y completo de los sectores del casco')
        completos=a.evaluate('visita.stats.triangles')
        barrido=a.evaluate("()=>[visita.m.dibujar(true),visita.m.dibujar(false)]")
        informe['cambio_de_detalle']=barrido
        exige(barrido[0]['triangles']<completos*.80 and barrido[1]['triangles']==completos,'Detalle reducido en movimiento y recuperación al parar')
        a.locator('#avLuz').click();a.locator('#avCampoExterior').uncheck();key('Escape')
        k=registro()
        exige(not k['panorama'] and k['centro']==r['centro'],'Ocultar el fondo sin desplazar el centro')
        a.locator('#avLuz').click();a.locator('#avCampoExterior').check();key('Escape')
        exige(registro()['panorama'],'Fondo de 5 km restaurado')
        if 'vegetacion'in territorio:
            grupos=territorio['vegetacion'].get('grupos_en_visita',territorio['vegetacion']['grupos'])
            exige(a.evaluate("visita.stats.dosel.grupos")>100,'Arboleda visible al inicio')
            a.locator('#avLuz').click();a.locator('#avArboles').uncheck();key('Escape')
            t=foto('SinArboles')
            exige(not t['arboles'] and not a.evaluate("visita.stats.dosel") and t['centro']==r['centro'],'Ocultar arbolado sin mover la cámara')
            a.locator('#avLuz').click();a.locator('#avArboles').check();key('Escape')
            key('1');t=foto('Copas')
            exige(t['arboles'] and a.evaluate("visita.stats.dosel.niveles")==[grupos,0,0,0,0],'Grupos de copas en la vista de toda la villa')
            key('0');lista()
        key('w')
        h=registro()
        exige(math.dist(h['centro'],r['centro'])>.01,'Pulsación breve de avance entre imágenes')
        key('0');r=registro()
    mapa='Datos_OSM/Cauces_OSM.json'in z.namelist()
    if mapa:
        fuentes=a.evaluate("async()=>{await document.fonts.ready;return [...document.fonts].map(a=>[a.family,a.status])}")
        exige(sorted(fuentes)==[['BarlowCondensed','loaded'],['Manrope','loaded']],'Fuentes disponibles sin red')
        for f in ['BarlowCondensed','Manrope']:
            exige(z.read('Tipografia/'+f+'-OFL.txt') in html.read_bytes(),'Aviso de licencia íntegro de '+f)
        cauces=json.loads(z.read('Datos_OSM/Cauces_OSM.json'))
        exige(len(cauces['cauces'])==3 and len(cauces['servicios'])==37,'Hidrografía y servicios con origen OSM')
        def datos():return a.evaluate('visita.plano.estado()')
        def espera():a.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true))))')
        key('h');foto('Controles')
        exige(a.locator('#avAtajos kbd').count()>12,'Controles de teclado')
        a.locator('#avModos button').nth(1).click()
        exige('dedo'in a.locator('#avAtajos').inner_text(),'Controles táctiles')
        a.locator('#avModos button').nth(2).click()
        exige('OpenStreetMap'in a.locator('#avAtajos').inner_text(),'Créditos en la aplicación')
        key('Escape')
        base=registro()
        key('m');foto('Mapa')
        exige(datos()['activo'] and datos()['centro']==base['centro'],'El plano se abre en el centro exacto de la cámara')
        key('1');foto('MapaVilla')
        exige(datos()['centro']==[0,0] and datos()['escala']<.5,'Encuadre de la villa en el mapa')
        key('Home');espera()
        def cursor(d,x,y):return [d['centro'][0]+(x-640)/d['escala'],d['centro'][1]-(y-384)/d['escala']]
        x,y=508,261
        antes_zoom=datos();a.mouse.move(x,y);a.mouse.wheel(0,-242)
        a.wait_for_function('(k)=>visita.plano.estado().escala>k',arg=antes_zoom['escala'])
        espera();despues_zoom=datos()
        exige(math.dist(cursor(antes_zoom,x,y),cursor(despues_zoom,x,y))<1e-8,'Zoom sin deriva del punto bajo el cursor')
        a.mouse.down();a.mouse.move(x+53,y+39,steps=4);a.mouse.up();espera()
        exige(math.dist(cursor(despues_zoom,x,y),cursor(datos(),x+53,y+39))<1e-8,'Arrastre métrico del plano')
        key('u');espera()
        a.mouse.click(565,352,button='right')
        exige(math.dist(datos()['marca']['p'],cursor(datos(),565,352))<1e-8,'Marca directa en las coordenadas del puntero')
        a.locator('#plBorrar').click();key('u')
        exige(not datos()['marca'] and datos()['etiquetas'],'Borrar la marca y restaurar nombres')
        key('l');a.locator('#plTexto').fill('azog');key('Enter')
        foto('MapaAzogue')
        exige(datos()['consulta']['p']==[.33,75.5],'Búsqueda del hito de Azogue')
        a.locator('#plFijar').click()
        key('m');lista()
        exige(datos()['marca']['p']==[.33,75.5] and not datos()['activo'] and base==registro(),'Volver al 3D con marca y sin mover la cámara')
        key('4');lista();key('v');foto('Orientacion')
        exige(a.locator('#avRadar').is_visible() and int(a.locator('#avDistancia').inner_text().split()[0])==round(math.dist([.33,75.5],registro()['pie'])),'Distancia en línea recta al caminar')
        antes_pie=registro();a.locator('#avRadar').click()
        exige(datos()['centro']==antes_pie['pie'],'Abrir desde los pies de la persona visitante')
        key('m')
        exige(antes_pie==registro(),'Orientación y cotas conservadas al cerrar')
        a.locator('#avQuitar').click()
        key('m');key('l');a.locator('#plTexto').fill('trigo');key('Enter')
        a.locator('#plPie').click()
        r=registro()
        exige(r['modo']=='pie' and r['pie']==[13.25,-45.59] and not datos()['marca'],'Descender a la estación del Trigo desde el mapa')
        key('0');r=registro()
    anterior=(r['centro'],r['picada'],r['rumbo'],r['radio'])
    a.locator('[data-capa=avance]').click();r=foto('Avance')
    informe['inventario']=a.evaluate('visita.carta.resumen')
    if 'Territorio.json'in z.namelist()and 'vegetacion'in territorio:
        exige(not a.evaluate("visita.stats.dosel"),'Inventario de frentes sin oclusión vegetal')
        exige(all(a.evaluate('ids=>ids.every(n=>visita.carta.bloques[n].cima>0)',q['partes'])for q in territorio['alzados']),'Cubiertas manuales en la ficha')
        if 'faldones' in territorio:
            ids=json.loads((Path(__file__).resolve().parents[2]/'Arte/Villa/Faldones/Indices.json').read_text(encoding='utf-8'))
            exige(len(set(ids))==territorio['faldones']['piezas'],'Partes únicas con planos de cubierta')
            exige(a.evaluate('ids=>ids.every(n=>visita.carta.bloques[n].estado>=1)',ids),'Planos de cubierta en las fichas del mapa')
    exige(anterior==(r['centro'],r['picada'],r['rumbo'],r['radio']) and r['capa']=='avance','Comparación desde el mismo encuadre')
    a.locator('[data-capa=foto]').click();key('1');r=foto('Villa')
    exige(r['capa']=='foto' and r['vertical'] and r['rumbo']==0 and r['utm'][:2]==[437250,4572050],'Cenital sin giro en el origen UTM')
    a.locator('[data-capa=modelo]').click()
    key('0');lista()
    a.mouse.move(358,281);a.mouse.down();a.mouse.move(445,327,steps=4);a.mouse.up()
    r=registro();exige(math.dist(r['centro'],anterior[0])>5,'Desplazamiento con ratón')
    a.mouse.move(511,248);a.mouse.down(button='right');a.mouse.move(573,282,steps=4);a.mouse.up(button='right')
    r=registro();exige(abs(r['rumbo']-anterior[2])>.1 and abs(r['picada']-anterior[1])>.05,'Órbita e inclinación')
    a.mouse.wheel(0,-350);a.wait_for_function('visita.e.radio<300');r=registro()
    exige(24<=r['radio']<300,'Acercamiento con la rueda')
    key('n');key('c');r=foto('Plano')
    exige(r['rumbo']==0 and r['vertical'],'Norte y cámara ortográfica')
    key('l');a.locator('#avBuscar').fill('0540');a.locator('#avLista button').first.click()
    r=foto('Parte0540');exige(r['seleccion']['parte']=='Parte_0540','Inspección de la parte 0540')
    key('Escape');key('l');a.locator('#avBuscar').fill('barbacana')
    exige(a.locator('#avLista button').count()>0,'Búsqueda de calle')
    key('Escape')
    for i,k in [(2,'Trigo'),(3,'Espana'),(4,'Barbacana'),(5,'Azogue'),(6,'Museo'),(7,'Subida'),(8,'Salvador'),(9,'Reloj')]:
        key(str(i));key('v')
        r=foto(k)
        exige(r['modo']=='pie' and a.evaluate('visita.v.libre(visita.e.pie)'),'Entrada a pie en '+k)
        if i in (4,7):
            a.keyboard.down('w')
            a.wait_for_function('(p)=>Math.hypot(visita.e.pie[0]-p[0],visita.e.pie[1]-p[1])>.70',arg=r['pie'],timeout=60000)
            a.keyboard.up('w')
            s=foto(k+'_Avance')
            exige(math.dist(s['pie'],r['pie'])>.65,'Marcha en '+k)
            key('v');t=registro()
            exige(t['modo']=='aire' and math.dist(t['centro'],s['pie'])<.001,'Vuelta a volar en el mismo punto de '+k)
    if 'Territorio.json' in z.namelist():
        a.evaluate("""()=>{visita.elegir(0);Object.assign(visita.e,{centro:[264.41,-55.83],lugar:-1,rumbo:1.55,radio:58,picada:1.02});visita.pintar()}""")
        r=foto('BartolomeAire')
        key('v');s=foto('BartolomePie')
        exige(s['modo']=='pie' and 'Bartolom' in s['zona'] and s['utm'][2]>991,'Descenso en la cota alta de San Bartolomé')
        a.keyboard.down('w')
        a.wait_for_function('(p)=>visita.e.pie[0]-p[0]>.8',arg=s['pie'],timeout=60000)
        a.keyboard.up('w')
        t=registro()
        exige(t['pie'][0]>s['pie'][0]+.8 and t['utm'][2]>s['utm'][2] and abs(t['pie'][1]-s['pie'][1])<.08,'Marcha ascendente a lo largo del borde de San Bartolomé')
        if any('Figon' in q['lote']for q in territorio.get('alzados',[])):
            key('l');a.locator('#avBuscar').fill('figon');key('Enter')
            t=foto('Figon')
            exige(t['modo']=='aire' and t['centro']==[278.14,-47.54],'Buscar Figón sin tilde')
            key('v');t=foto('Picota')
            exige(t['modo']=='pie' and t['pie']==[254.96,-37.924] and a.evaluate('visita.v.libre(visita.e.pie)'),'Ver el alzado del Figón desde la calle baja')
        if any('Pena_ensayo' in q['lote']for q in territorio.get('alzados',[])):
            def sitio(q,i,nombre):
                key('l');a.locator('#avBuscar').fill(q);key('Enter')
                t=foto(nombre+'Vuelo')
                exige(t['modo']=='aire' and t['lugar']==i,'Buscar '+q+' desde el panel de lugares')
                key('v')
                p=foto(nombre+'Pie')
                exige(p['modo']=='pie' and a.evaluate('visita.v.libre(visita.e.pie)'),'Estación a pie de '+q+' libre de obstáculos')
                return p
            p=sitio('la pena',10,'LaPena')
            exige(p['zona']=='Campo de la Virgen' and abs(p['utm'][2]-976.299)<.01,'Entrada al paseo del santuario')
            a.keyboard.down('w')
            a.wait_for_function('(p)=>Math.hypot(visita.e.pie[0]-p[0],visita.e.pie[1]-p[1])>1.8',arg=p['pie'],timeout=60000)
            a.keyboard.up('w')
            t=foto('Paseo')
            exige(t['pie'][1]>p['pie'][1]+1.6 and t['zona']==p['zona'],'Avanzar con W hacia la portada')
            p=sitio('torre de la peña',15,'Campanas')
            exige(abs(p['utm'][2]-977.75)<.02,'Cota del punto de observación de la torre')
            for n,q,i,distancia in [('Escalera','campo de la virgen',16,8.17),('Rampa','rampa',17,9.97)]:
                p=sitio(q,i,n)
                a.keyboard.down('Shift');a.keyboard.down('w')
                a.wait_for_function('t=>Math.hypot(visita.e.pie[0]-t[0],visita.e.pie[1]-t[1])>t[2]',arg=[*p['pie'],distancia],timeout=85000)
                a.keyboard.up('w');a.keyboard.up('Shift')
                s=foto(n+'Final')
                exige(s['utm'][2]>p['utm'][2]+1 and a.evaluate('visita.v.libre(visita.e.pie)'),n+' en sentido ascendente con Mayús y W')
                key('v');t=registro()
                exige(t['modo']=='aire' and math.dist(t['centro'],s['pie'])<.001,'Regreso al vuelo desde '+n)
            if any(q['lote']=='Castron_ensayo'for q in territorio.get('alzados',[])):
                p=sitio('castron',18,'Castron')
                exige(p['zona']=='Plaza del Castrón' and p['pie']==[-85.33,534.01],'Extremo sur del eje OSM del Castrón')
                a.keyboard.down('Shift');a.keyboard.down('w')
                a.wait_for_function('()=>visita.e.pie[1]>564.01',timeout=135000)
                a.keyboard.up('w');a.keyboard.up('Shift')
                s=foto('CastronNorte')
                exige(s['utm'][2]>p['utm'][2]+.35 and a.evaluate('visita.v.libre(visita.e.pie)'),'30 m de recorrido en ascenso por la calzada')
                key('m');t=foto('PlanoCastron')
                exige(datos()['activo'] and t['pie']==s['pie'],'Abrir el mapa al norte del Castrón')
                key('Escape');espera()
                exige(not datos()['activo'],'Volver a la calle desde el mapa del Castrón')
                for i,q in [(19,'portales 1'),(20,'portales 2')]:
                    sitio(q,i,'Castron'+str(i))
            if 'ortigales' in territorio:
                def avance_pie(p,metros,tecla):
                    # En el regreso caminar en vez de correr. A 4,2 m/s sólo la
                    # frenada (a=9,6 m/s²) supera 90 cm antes de soltar Mayús.
                    carrera=tecla=='w'
                    if carrera:a.keyboard.down('Shift')
                    a.keyboard.down(tecla)
                    try:
                        a.wait_for_function('t=>Math.hypot(visita.e.pie[0]-t[0],visita.e.pie[1]-t[1])>=t[2]',
                                arg=[*p['pie'],metros],timeout=130000)
                    finally:
                        a.keyboard.up(tecla)
                        if carrera:a.keyboard.up('Shift')
                    a.wait_for_function('()=>visita.lista&&Math.hypot(...visita.e.velocidad)<.00001',timeout=20000)
                exige(len(territorio['ortigales']['pasos'])==11,'Once tableros en el paquete entregado')
                for i,q in [(21,'plaza de ortigales'),(22,'pasarelas'),(23,'paso inferior'),(24,'ortigales rampa'),
                            (25,'acceso 23'),(26,'acceso 7'),(27,'acceso 3'),(28,'el vado')]:
                    n='Ortigales'+str(i)
                    p=sitio(q,i,n)
                    if i==23:
                        avance_pie(p,9.1,'w')
                        s=foto(n+'Inferior')
                        exige(s['zona']=='Ortigales'and not s['apoyo']['id']and abs(s['utm'][2]-p['utm'][2])<.17,
                              'Pasar por debajo de dos accesos sin saltar de rasante')
                    if i==24:
                        avance_pie(p,7.2,'w')
                        s=foto(n+'Rampa')
                        exige(not s['apoyo']['id']and s['utm'][2]>p['utm'][2]+.57,'Rampa de Ortigales en ascenso')
                    if i in (25,26,27):
                        punto={25:('AV23',3.24),26:('AV07',2.62),27:('AV03',7.23)}[i]
                        avance_pie(p,punto[1],'w')
                        s=foto(n+'Pasarela')
                        exige(s['apoyo']['id']==punto[0] and abs(s['apoyo']['z']+900-s['utm'][2])<.00001
                              and 'paso a' in a.locator('#avCota').inner_text().lower() and 'Acceso'in s['zona'],
                              'Cota y nombre correctos sobre '+q)
                        key('m');t=registro()
                        exige(datos()['activo']and t['pie']==s['pie']and t['apoyo']==s['apoyo'],'Mapa sin cambiar la altura de '+q)
                        key('Escape');espera()
                        key('v');t=registro()
                        exige(t['modo']=='aire'and not t['apoyo'] and math.dist(t['centro'],s['pie'])<.001,'Volar desde '+q)
                        key('v');t=registro()
                        exige(t['modo']=='pie'and t['pie']==s['pie']and t['apoyo']==s['apoyo'],'Volver al mismo paso en '+q)
                        avance_pie(s,math.dist(p['pie'],s['pie'])-.148,'s')
                        r=registro()
                        print('Fin del regreso',q,r['apoyo'],math.dist(r['pie'],p['pie']),flush=True)
                        exige(not r['apoyo']['id']and math.dist(r['pie'],p['pie'])<.8,'Retroceder a la vía sin atravesar el tablero en '+q)
                if 'pares' in territorio:
                    exige(territorio['pares']['cierres']==92 and territorio['casco']['retirados']==[580,581,787],
                          'Colisiones del frente par y cubiertas sustituidas')
                    cotas={str(k):l['cimas'][str(k)]for l in territorio['alzados']for k in l['partes']}
                    exige(a.evaluate('d=>Object.entries(d).every(([i,c])=>visita.carta.bloques[i].cima===c)',cotas),
                          'El contorno de selección usa la cota de cubierta de cada parte')
                    for i,q in [(29,'arcos'),(30,'vi 4 escalera'),(31,'taller'),(32,'acceso 4'),(33,'porton 6'),
                                (34,'costado'),(35,'vi 2 garaje')]:
                        n='Alfonso'+str(i)
                        p=sitio(q,i,n)
                        if i<32:continue
                        avance_pie(p,{32:3.72,33:2.791,34:6.183,35:4.2}[i],'w')
                        s=foto(n+'Acceso')
                        exige(abs(s['apoyo']['z']+900-s['utm'][2])<.00001 and math.dist(s['pie'],p['pie'])>2.65,
                              'Cambio de cota coherente en '+q)
                        if i==32:
                            exige(s['apoyo']['id']=='AV04'and s['utm'][2]>p['utm'][2]+.266 and s['zona']=='Alfonso VI · Acceso 4'
                                  and 'paso a' in a.locator('#avCota').inner_text().lower(),'Subir al 4 por encima del patio')
                        else:
                            exige(not s['apoyo']['id'] and 'Alfonso VI'in s['zona'],'Pisar el terreno en '+q)
                        key('m');t=registro()
                        exige(datos()['activo']and t['pie']==s['pie']and t['apoyo']==s['apoyo'],'Mapa sin cambiar de posición en '+q)
                        key('Escape');espera()
                        key('v');t=registro()
                        exige(t['modo']=='aire'and not t['apoyo'] and math.dist(t['centro'],s['pie'])<.001,'Volar desde '+q)
                        key('v');t=registro()
                        exige(t['modo']=='pie'and t['pie']==s['pie']and t['apoyo']==s['apoyo'],'Volver al mismo punto de '+q)
                        avance_pie(s,math.dist(p['pie'],s['pie'])-.148,'s')
                        r=registro()
                        exige(not r['apoyo']['id']and math.dist(r['pie'],p['pie'])<.8,'Volver desde '+q)
    key('0');lista()
    a.locator('#avLuz').click();a.locator('#avReloj').focus();key('End');a.locator('#avCoches').uncheck();key('Escape')
    r=foto('Tarde')
    exige(r['hora']==17 and not r['coches'],'Reloj solar y vehículos')
    key('x');lista();exige(a.locator('#avBotonera').is_hidden(),'Vista sin marcas');key('x');lista()
    for w,h in [(390,844),(812,375),(320,568)]:
        a.set_viewport_size(dict(width=w,height=h));foto('Pantalla_'+str(w))
        if mapa:
            key('m');foto('Mapa_'+str(w))
            exige(a.evaluate("""()=>['plAcciones','plVer','plMarca'].every(n=>{
              const b=document.getElementById(n).getBoundingClientRect()
              return b.left>=0&&b.top>=0&&b.right<=innerWidth&&b.bottom<=innerHeight})"""),'Botones del mapa dentro de '+str(w)+' × '+str(h))
            key('m');espera()
        exige(a.evaluate("""()=>['avBotonera','avCapas','avGiro'].every(n=>{
          const b=document.getElementById(n).getBoundingClientRect()
          return b.left>=0&&b.top>=0&&b.right<=innerWidth&&b.bottom<=innerHeight})"""),'Controles dentro de '+str(w)+' × '+str(h))
    exige(not informe['fallos'],'Sin errores JavaScript ni WebGL')
    b.close()
(out/'Prueba.json').write_text(json.dumps(informe,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
