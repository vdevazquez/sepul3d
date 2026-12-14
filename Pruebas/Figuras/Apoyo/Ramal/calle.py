"""Captura de la cámara del Azogue en la versión web, sin interfaz HTML."""
from pathlib import Path
import base64, hashlib, json, os, sys, tempfile, shutil, zipfile
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[2]))
from browser import abrir,sync_playwright
salida=Path(os.environ.get('DESTINO',D/'Partida'))
salida.mkdir(exist_ok=True,parents=True)
partida=D.parents[2]/'Mision/Partidas/05_Camino_del_Trigo.json'
lista=[('ida',1,False,[690,791,834]),('vuelta',-1,False,[311,483,588,656]),('suave',-1,True,[496]),('retomar',1,False,[750]),('reunir',-1,False,[750])]
hash256=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
estado=partida.read_bytes()
informe={'archivo':None,'partida':hashlib.sha256(estado).hexdigest(),'sol':540,'resolucion':[1280,720],'casos':[]}
with tempfile.TemporaryDirectory() as carpeta,sync_playwright() as pw:
    ruta=Path(carpeta)/'Juego.html'
    if 'JUEGO' in os.environ:shutil.copyfile(Path(os.environ['JUEGO']),ruta)
    elif (D.parents[3]/'PrototipoWeb/Jugar.html').exists():shutil.copyfile(D.parents[3]/'PrototipoWeb/Jugar.html',ruta)
    else:
        with zipfile.ZipFile(D.parents[3]/'Jugar/Sepulveda.zip') as paquete:
            fuente=next(s for s in paquete.namelist()if s.endswith('Jugar.html'))
            ruta.write_bytes(paquete.read(fuente))
    informe['archivo']=hash256(ruta)
    b,p=abrir(pw,width=1280,height=720,game=ruta)
    p.set_default_timeout(120000)
    errores=[]
    p.on('pageerror',lambda e:errores.append(str(e)))
    p.on('console',lambda a:errores.append(a.text)if a.type=='error'else None)
    for k,(nombre,sentido,suave,fotos) in enumerate(lista):
        if k:p.reload()
        p.wait_for_function('typeof window.game!=="undefined"')
        print(nombre,informe['archivo'][:12],flush=True)
        args=dict(partida=json.loads(estado),sentido=sentido,cuadros=fotos,suave=suave,retomar=nombre in ('retomar','reunir'))
        p.evaluate((D/'calle.js').read_text(encoding='utf-8'),args)
        tomas=[]
        for _ in range(24):
            datos=p.evaluate('()=>controlAzogue()')
            for toma in datos.pop('tomas'):
                img=salida/(nombre+'_'+str(toma['i'])+'.jpg')
                img.write_bytes(base64.b64decode(toma.pop('img')))
                toma.update(imagen=img.name,sha256=hash256(img))
                assert toma['pixels']==[1280,720]
                assert toma['sacos']=={'S1':'horno','S2':'mula'}
                tomas.append(toma)
            if not datos['camina']:break
        assert [x['i'] for x in tomas]==fotos
        assert not datos['camina'] and abs(datos['fin']-(182 if sentido>0 else 154))<.13
        print(datos,flush=True)
        datos.update(nombre=nombre,sentido=sentido,suave=suave,fotos=tomas)
        informe['casos'].append(datos)
    b.close()
    assert not errores,errores
(salida/'datos.json').write_text(json.dumps(informe,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
