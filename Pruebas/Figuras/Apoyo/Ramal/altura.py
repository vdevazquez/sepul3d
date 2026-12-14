"""Comprueba la proximidad de la oreja y la recuperación del ramal en WebGL."""
from pathlib import Path
import base64, hashlib, json, os, sys, tempfile, shutil, zipfile
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[2]))
from browser import abrir,sync_playwright
salida=Path(os.environ.get('DESTINO',D/'Altura'))
salida.mkdir(exist_ok=True,parents=True)
partida=D.parents[2]/'Mision/Partidas/05_Camino_del_Trigo.json'
pendientes=json.loads((D/'pendientes.json').read_text(encoding='utf-8'))
altura=next(q for q in pendientes['casos']['casos'] if q['id']=='292739207' and abs(q['pk']-63.30)<.01)
hash256=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
estado=partida.read_bytes()
informe={'archivo':None,'partida':hashlib.sha256(estado).hexdigest(),'sol':540,'resolucion':[1280,720]}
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
    p.wait_for_function('typeof window.game!=="undefined"')
    datos=p.evaluate((D/'altura.js').read_text(encoding='utf-8'),dict(partida=json.loads(estado),altura=altura))
    b.close()
    assert not errores,errores
    informe['medidas']=datos['medidas']
    for toma,foto in zip(informe['medidas'],datos['fotos'],strict=True):
        assert toma['id']==foto['id']
        img=salida/(toma['id']+'.jpg')
        img.write_bytes(base64.b64decode(foto.pop('img')))
        toma.update(imagen=img.name,sha256=hash256(img))
    (salida/'datos.json').write_text(json.dumps(informe,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    cerca,libre,abierta,vuelta,ida=informe['medidas']
    print(json.dumps(informe['medidas'],indent=2))
    assert max(abs(x-y) for x,y in zip(cerca['camara'],altura['peor']['camara']))<1e-5
    assert not cerca['visible'] and cerca['altura']>2.12 and cerca['cabeza']<.74
    assert libre['visible'] and libre['cabeza']>.74
    assert abierta['cabezaEnPlano'] and abierta['horizontal']<1.28 and abierta['cabeza']>.74
    assert all(v['visible'] and v['ramal'] for v in [ida,vuelta])
