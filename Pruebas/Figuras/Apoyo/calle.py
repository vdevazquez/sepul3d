"""Revisión de los apoyos de Stage con el pavimento dibujado en la partida."""
from pathlib import Path
import base64,hashlib,json,sys,tempfile,os,zipfile,shutil
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[1]))
from browser import abrir,sync_playwright
salida=Path(os.environ.get('DESTINO',D/'Partida'))
salida.mkdir(exist_ok=True,parents=True)
rutas=sys.argv[1:] or ['teclas','subida','ruta']
vistas={
 'teclas':{131:'apoyo_anterior',132:'apoyo',133:'apoyo_posterior',235:'desnivel_giro',
           236:'media_vuelta',451:'encuadre_giro',508:'recoger'},
 'subida':{176:'arranque',190:'desnivel_arranque',4116:'desnivel_subida',
           4650:'cumbre',4845:'desembarco',4989:'descenso',8900:'bajada'},
 'ruta':{901:'ramal',2830:'soltar',4510:'curva',5513:'desnivel_azogue',5550:'azogue',
         5685:'desnivel_ruta',5816:'encuadre_ruta'}
}
encuadres=json.loads((D/'encuadre.json').read_text(encoding='utf-8'))['casos']
for tipo in rutas:
    minimo=encuadres[tipo]['indices']['margenBota_px']['j']
    vistas[tipo].setdefault(minimo,'margen_'+tipo)
def guardar(fotos):
    for nombre,contenido in fotos['fotosCapturadas']:
        (salida/(nombre+'.jpg')).write_bytes(base64.b64decode(contenido))
with tempfile.TemporaryDirectory() as carpeta,sync_playwright() as pw:
    ruta=Path(carpeta)/'Juego.html'
    if 'JUEGO' in os.environ:shutil.copyfile(Path(os.environ['JUEGO']),ruta)
    elif (D.parents[2]/'PrototipoWeb/Jugar.html').exists():shutil.copyfile(D.parents[2]/'PrototipoWeb/Jugar.html',ruta)
    else:
        with zipfile.ZipFile(D.parents[2]/'Jugar/Sepulveda.zip') as paquete:
            fuente=next(s for s in paquete.namelist()if s.endswith('Jugar.html'))
            ruta.write_bytes(paquete.read(fuente))
    huella=hashlib.sha256(ruta.read_bytes()).hexdigest()
    b,p=abrir(pw,width=1280,height=720,game=ruta)
    p.set_default_timeout(120000)
    error=[]
    p.on('pageerror',lambda e:error.append(str(e)))
    p.on('console',lambda a:error.append(a.text)if a.type=='error'else None)
    for k,tipo in enumerate(rutas):
        if k:p.reload()
        p.wait_for_function('typeof window.game!=="undefined"')
        print(tipo,huella[:10],flush=True)
        if tipo!='teclas':
            p.evaluate((D.parents[1]/'reproducir.js').read_text(encoding='utf-8'),{'kind':tipo})
        p.evaluate((D/'calle.js').read_text(encoding='utf-8'),{'tipo':tipo,'fotos':{str(i):s for i,s in vistas[tipo].items()}})
        if tipo=='teclas':
            fin=0
            for n,tecla in [(20,''),(98,'w'),(71,'s'),(53,'w'),(5,''),(38,'w'),(77,'s'),(32,''),(71,'w'),(8,''),(22,'s'),(5,''),(19,'w'),(46,'')]:
                if tecla:p.keyboard.down(tecla)
                fin+=n
                guardar(p.evaluate('n=>ensayoApoyo.ejecutar(n)',fin))
                if tecla:p.keyboard.up(tecla)
        else:
            for i in range(1,151):
                r=p.evaluate('n=>ensayoApoyo.ejecutar(n)',i*72)
                guardar(r)
                if i%20==0:print(tipo,r['i'],flush=True)
                if r['fin']:break
            assert r['fin']
        rep=p.evaluate('ensayoApoyo.terminar()')
        meta={'sha256Html':huella,'chromium':b.version,'vista':[1280,720],
              'metodo':'Partida QA a 60 Hz. Se actualizan el controlador, la cámara, la postura y las matrices en cada paso. Solo se envían a WebGL los cuadros guardados. Las sondas usan los triángulos del terreno y los firmes en Stage.','errores':error}
        rep.update(meta)
        (salida/(tipo+'.json')).write_text(json.dumps(rep,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
        print({k:v for k,v in rep.items() if isinstance(v,(int,float))},rep['marcas'],rep['tramosOcultos'][:3],rep['picos'],flush=True)
        assert not error,error
        assert rep['cuadros'] and rep['apoyosCompletos']>100
        assert rep['sinRelieve']==0 and rep['ambosFueraDelEncuadre']==0
        extremos=encuadres[tipo]
        assert rep['cuadros']==extremos['cuadros']
        assert rep['picos']['margenInferior_px']['j']==extremos['indices']['margenBota_px']['j']
        assert abs(rep['margenInferior_px']-extremos['margenBota_px'])<.001
        assert rep['contornoFuera']==0
        assert rep['giro_grados']<.01
        for campo in ['deriva_mm','desfase_mm','relieve_mm','perforacionRelieve_mm',
                      'penetracion_mm','separacion_mm','entreSuperficies_mm']:
            assert rep[campo]<.01,(tipo,campo,rep[campo])
        if tipo!='ruta':assert rep['apoyosCompletos']==rep['apoyos']
        if tipo=='ruta':
            piezas=rep['pistas']['filas']
            assert len(piezas)==26
            for nombre,medida in piezas.items():
                assert abs(medida['menorCota_mm'])<.01,(nombre,medida)
                if medida['testigosPavimento']==medida['vertices']:
                    assert abs(medida['menorPavimento_mm'])<.01,(nombre,medida)
        if tipo=='teclas':
            assert rep['cuadros']==565
            for nombre,id in [('apoyo','retroceso'),('media_vuelta','giro')]:
                v=rep['capturas'][nombre]
                ref=json.loads((D/'navegador.json').read_text())['tomas'][id]
                assert [q['enSuelo'] for q in v['pies']]==['apoyo' in s for s in ref['planos'][1]['estado']]
                assert v['indice']==ref['i']
    b.close()
