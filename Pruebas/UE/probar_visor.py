"""Prueba opcional de Visibilidad.html. Requiere Playwright para Python y Chromium."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright

raiz=Path(__file__).resolve().parent
parser=argparse.ArgumentParser()
parser.add_argument('--registrar',action='store_true',help='Escribe PruebaVisor.json con el resultado')
parser.add_argument('--capturas',type=Path,help='Carpeta para conservar los controles de aspecto')
parser.add_argument('--chromium',default=shutil.which('chromium'))
args=parser.parse_args()
if args.capturas:args.capturas.mkdir(parents=True,exist_ok=True)
html=(raiz/'Visibilidad.html').read_bytes()
registro=json.loads((raiz/'Visibilidad.json').read_text(encoding='utf-8'))
plaza=registro['comprobaciones_plaza']
giro=registro['comprobaciones_tapia']
acabados=registro['comprobaciones_acabados']
vuelos=registro['comprobaciones_vuelo']
assert [q['camara'] for q in vuelos]==['C16','C30','C82','C83','C105','C106','C107']
assert len(acabados)==101
estaciones_control={m["camara"] for m in plaza+giro+vuelos+acabados}|{"C77"}
ejes={e['camara']:e for e in registro['ejes']}
leidos=[]
assert [m['tramo'] for m in giro]==[39,47,46]
assert [m['codigo'] for m in plaza]==['P02','P01','E3','P05']
with (raiz/'Visibilidad.csv').open(encoding='utf-8',newline='') as f:
    filas=list(csv.DictReader(f,delimiter=';'))
def foto(nombre):
    if args.capturas:pagina.screenshot(path=str(args.capturas/nombre),full_page=True)
def esperar(identificador):
    pagina.wait_for_function('id=>document.body.dataset.toma===id',arg=identificador,timeout=8000)
def texto(id):return pagina.locator('#'+id).text_content()
def avanzar(i):
    pagina.select_option('#estacion',index=i)
    esperar(filas[i]['id'])
def ancho(w,h):
    pagina.set_viewport_size(dict(width=w,height=h))
    assert pagina.evaluate("document.documentElement.scrollWidth<=innerWidth")
errores=[]
url='http://127.0.0.1:7766/Visibilidad.html'
with sync_playwright() as pw:
    navegador=pw.chromium.launch(executable_path=args.chromium or None,args=['--disable-dev-shm-usage'])
    pagina=navegador.new_page(viewport=dict(width=1366,height=893))
    pagina.on('pageerror',lambda e:errores.append(str(e)))
    # El documento se entrega desde memoria. Se cancelan las otras peticiones.
    pagina.route('**/*',lambda peticion:peticion.fulfill(status=200,body=html,content_type='text/html;charset=utf-8')
                 if peticion.request.url.split('#')[0]==url else peticion.abort())
    pagina.goto(url+'#C08')
    esperar('C08')
    assert pagina.locator('#estacion option').count()==len(filas)
    foto('Estacion_C08.png')
    for num,fila in enumerate(filas):
        avanzar(num)
        assert texto('nombre')==fila['nombre']
        assert texto('lente').split(' ')[0]==fila['focal_mm'].removesuffix('.0').replace('.',',')
        assert texto('muestra')=='160 · 90'
        eje=ejes.get(fila['id'])
        assert pagina.locator('#eje').is_visible()==bool(eje)
        if eje:
            assert texto('contacto').split(' · B')[0]==eje['superficie']
            for control,campo in [('axial','distancia_m'),('blender','distancia_blender_m')]:
                assert texto(control)==f"{eje[campo]:.3f}".replace('.',',')+' m'
            if eje['camara']=='C19':assert 'Sin las copas' in texto('motivo')
            if eje['camara']=='C107':assert '722' in texto('motivo') and '32,928 m' in texto('motivo')
            if eje['correccion_vertical_de_control_mm']:assert 'vertical' in texto('motivo')
        for letra in 'AB':
            assert texto('pieza'+letra)==fila['muestra_160_90_'+letra]
            d=fila['profundidad_'+letra+'_m']
            assert texto('cota'+letra)==('—' if not d else ('≥ ' if float(d)==655.35 else '')+f'{float(d):.2f}'.replace('.',',')+' m')
        if fila['id'] in ('C02','C06','C29','C49','C65','C73','C74','C75','C78','C79','C80','C81','C82','C83','C84','C85','C90','C91','C92','C93','C94','C95','C96','C97','C98','C99','C100','C101','C102','C103','C104','C105','C106','C107','C108','C109','C110','C111','C112','C113','C114'):
            foto('Estacion_'+fila['id']+'.png')
        if fila['id'] in estaciones_control:
            area=pagina.locator('#vista').bounding_box()
            def mover(x,y):
                pagina.mouse.move(area['x']+(x+.5)*area['width']/320,area['y']+(y+.5)*area['height']/180)
                assert texto('muestra')==f'{x} · {y}'
            # Ver la superficie señalada, aunque quede a la izquierda de la división inicial.
            pagina.eval_on_selector('#corte','slider=>{slider.value=0;slider.dispatchEvent(new Event("input"))}')
            for q in (m for m in vuelos if m['camara']==fila['id']):
                mover(*q['muestra'])
                for perfil in (1,2,0,1):
                    if int(pagina.locator('body').get_attribute('data-perfil'))!=perfil:
                        if perfil==0:pagina.click('#perfil')
                        else:pagina.keyboard.press('p')
                    assert int(pagina.locator('body').get_attribute('data-perfil'))==perfil
                    assert texto('piezaB')==q['superficies'][perfil]
                    distancia=q['profundidades_m'][perfil]
                    assert texto('cotaB')==('—' if not distancia else f"{distancia:.2f}".replace('.',',')+' m')
                    if q['grupos'][perfil]==3:assert texto('acabado')=='Adoquín P05'
                    else:assert texto('acabado')==''
                    foto('Estacion_'+fila['id']+'_P'+str(perfil)+'.png')
            if fila['id']=='C77':
                mover(149,60)
                assert texto('piezaA')=='Sin contacto'
                assert texto('piezaB')=='Fernán González 4' and texto('cotaB')=='11,88 m'
                foto('Estacion_C77.png')
            for muestra in (m for m in plaza+giro if m['camara']==fila['id']):
                mover(*muestra['muestra'])
                assert texto('piezaB')==muestra['superficie']
                assert texto('cotaB')==f"{muestra['profundidad_m']:.2f}".replace('.',',')+' m'
                foto('Estacion_'+fila['id']+'_'+muestra['codigo']+'.png')
            controles=[m for m in acabados if m['camara']==fila['id']]
            if controles:
                pagina.click('[data-modo="3"]')
                assert not pagina.locator('#linea').is_visible()
                for muestra in controles:
                    mover(*muestra['muestra'])
                    assert texto('piezaB')==muestra['superficie']
                    assert texto('acabado')==muestra['acabado']
                    leidos.append(muestra)
                    assert texto('cotaB')==f"{muestra['profundidad_m']:.2f}".replace('.',',')+' m'
                    foto('Estacion_'+fila['id']+'_'+muestra['codigo']+'.png')
                pagina.click('[data-modo="0"]')
            mover(160,90)
            pagina.eval_on_selector('#corte','slider=>{slider.value=116;slider.dispatchEvent(new Event("input"))}')
    pagina.click('#siguiente')
    esperar('C01')
    pagina.click('#anterior')
    esperar(filas[-1]['id'])
    avanzar(14)
    foto('Estacion_C15.png')
    for modo in (1,2,3,0):
        pagina.click(f'[data-modo="{modo}"]')
        assert pagina.locator(f'[data-modo="{modo}"]').get_attribute('aria-pressed')=='true'
    for k in (0,320,135):
        pagina.eval_on_selector('#corte','(slider,k)=>{slider.value=k;slider.dispatchEvent(new Event("input"))}',k)
        assert pagina.locator('#linea').is_visible()==(k==135)
    pagina.locator('#vista').press('ArrowDown')
    pagina.locator('#vista').press('ArrowRight')
    assert texto('muestra')=='161 · 91'
    pagina.locator('#vista').click(position={'x':61,'y':20})
    assert texto('muestra')!='161 · 91'
    for w,h in [(1920,1080),(1024,768),(820,1180),(390,844),(360,800)]:
        ancho(w,h)
        if w==390:foto('Estacion_C15_movil.png')
    for camara in ('C100','C107'):
        avanzar(next(i for i,fila in enumerate(filas) if fila['id']==camara))
        ancho(360,800)
        assert pagina.locator('#eje').is_visible()
        foto('Estacion_'+camara+'_movil.png')
    assert leidos==acabados
    assert not errores and pagina.locator('#error').is_hidden(),errores
    informe=dict(navegador='Chromium '+navegador.version,
        sha256=hashlib.sha256(html).hexdigest(),vistas=len(filas),controles_acabados=len(leidos),
        verificaciones=['Apertura directa en C08 y vuelta a C01','Códigos, títulos, distancias focales y profundidades A/B de la muestra 160 por 90 en todas las estaciones',
            f'{len(ejes)} comprobaciones del eje óptico. Retirar las copas en C19, identificar el punto transparente de C107 y comparar diez vistas de pavimento',
            'C77, paño de 0537 en la muestra 149 por 60',
            'C47, C78 y C79, cara del cierre en la Subida El Salvador',
            'C81 y C82, paños P02, P01 y P05 y banco E3 mediante el puntero',
            'C90 a C92, Ladera de Los Fueros y Bajada. C93, pórtico, rasante y pretil',
            'C94 a C98, cubierta, fachada y pretil de Fernán 12, portal del Vado, poniente del Salvador y rasantes',
            'C99, hastial de Alfonso VI y Azogue. C100, C101 y C102, fachada del Castillo y plaza',
            'C103 y C104, pretil, peana y acceso desde Alfonso VI',
            'C105 a C107, murete, tabicas y dos conjuntos de frondas en la Subida',
            'C108 y C109, puerta de la Casa del Regidor y placa de la Plaza del Trigo',
            'C110 a C113, losas de T02 e hiladas en Barbacana',
            'C114, bajo el soporte de España 18',
            'P y botón de vegetación y vehículos en C16, C30, C82, C83 y C105 a C107',
            f'Cuatro modos de visualización y {len(acabados)} puntos de control de acabados y superficies','Límites y posición intermedia de la división',
            'Flechas y selección con puntero','Anchuras de 360, 390, 820, 1024 y 1920 px','C100 y C107 en pantalla de 360 px'],
        errores=errores,alcance='HTML de control de geometrías del cliente. Sin Unreal ni medición en la calle.')
    navegador.close()
if args.registrar:(raiz/'PruebaVisor.json').write_text(json.dumps(informe,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(informe,ensure_ascii=False))
