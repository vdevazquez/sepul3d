"""Comparación local con fotos aéreas del IGN, dos suelos y perfiles de la calzada."""
from pathlib import Path
import json,base64,hashlib,sys,zipfile
a=Path(__file__).parent.resolve()
datos=a.parent/'Arte/Calzada'
base=datos/'Adoquin'
def leer(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def imagen(p,huella=None):
    f=p.read_bytes()
    if huella:assert hashlib.sha256(f).hexdigest()==huella,p
    return 'data:image/jpeg;base64,'+base64.b64encode(f).decode()
def generar(origen,destino):
    vistas=leer(origen/'prueba.json')
    contraste=leer(datos/'Contraste.json')
    fotos={}
    for n in ['A','B']:
        for toma in vistas['series'][n]['imagenes']:
            f=toma['foto']
            fotos[f[:-4]]=imagen(origen/f,toma['sha'])
    assert len(fotos)==12
    aereas=[a.parent/'Arte/Referencias/IGN/PNOA_2023_07_25cm.jpg',a.parent/'Arte/Subida/PNOA_expedita_2025.jpg']
    ref=[imagen(p,contraste['firmas'][p.name])for p in aereas]
    perfiles=leer(base/'Perfiles.json')
    estimacion=leer(base/'Estimacion.json')['resumen']
    paneles=[leer(datos/(i+'.json'))['puntos']for i in ('BA01','BA02')]
    d=dict(vistas=vistas,perfiles=perfiles,aereas=ref,estimacion=estimacion,formas=paneles,fotos=fotos)
    text=(base/'Comparar.html').read_text(encoding='utf-8')
    data=json.dumps(d,separators=(',',':'),ensure_ascii=False,allow_nan=False).replace('</','<\\/')
    assert text.count('/*BASE*/null')==1
    text=text.replace('/*BASE*/null',data)
    if destino.suffix=='.zip':
        with zipfile.ZipFile(destino,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=8)as z:
            z.writestr('Barbacana.html',text)
    else:destino.write_text(text,encoding='utf-8')
    print(destino,destino.stat().st_size,hashlib.sha256(destino.read_bytes()).hexdigest())
if __name__=='__main__':generar(*map(Path,sys.argv[1:]))
