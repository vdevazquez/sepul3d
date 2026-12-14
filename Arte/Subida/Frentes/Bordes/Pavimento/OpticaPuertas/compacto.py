"""Cambio de contenedor de los catorce renders propios. La composición se mantiene a 960 px.
FFmpeg codifica WebP sin pérdidas y se exige el mismo SHA-256 de RGB24 decodificado.
Las cinco fotos con licencia se mantienen byte por byte como fueron distribuidas.
"""
from comprimir_visor import R,portatil,uri
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile,ZIP_DEFLATED
import sys,subprocess,json
def firma(c):
    return subprocess.run(['ffmpeg','-nostdin','-v','error','-threads','1','-i',str(c),'-f','hash','-pix_fmt','rgb24','-hash','sha256','-'],check=True,capture_output=True,text=True).stdout.strip()
def crear(salida):
    salida.mkdir(exist_ok=True,parents=True)
    wit={};datos={}
    for f in sorted((R/'Lecturas').glob('*.png')):
        g=salida/(f.stem+'.webp')
        if not g.exists():
            subprocess.run(['ffmpeg','-nostdin','-v','error','-threads','1','-i',str(f),'-threads','1','-c:v','libwebp','-lossless','1','-compression_level','6','-pix_fmt','bgra',str(g)],check=True)
        a=firma(f);b=firma(g)
        assert a==b,(a,b)
        datos[f.name]=dict(sha_rgb24=a,bytes_png=f.stat().st_size,bytes_webp=g.stat().st_size)
        print(f.name,datos[f.name]['bytes_webp'],flush=True)
        wit[f.name]=uri(g)
    assert len(wit)==14
    hh=portatil(wit).replace('Las cuatro láminas PNG del ZIP se pueden abrir directamente.','Abre el archivo con el navegador del teléfono o del ordenador.')
    h=salida/'Abrir_Puertas.html';h.write_text(hh)
    caja=salida/'Sepulveda_Puertas.zip'
    ayuda='''SEPÚLVEDA — EL PESO DEL AGUA
Las puertas de El Salvador · Comparación gráfica autónoma

Descomprime y abre Abrir_Puertas.html con un navegador moderno.
Contiene las 19 imágenes y todos los controles sin conexión a Internet.
Toca una imagen para ampliarla o usa las flechas para cambiar de prueba.
Las puertas están en estudio. El juego conserva la geometría anterior.

14 vistas de Blender en WebP sin pérdidas, con la misma resolución y los mismos
píxeles RGB que los PNG del taller. Cinco fotografías originales de Commons sin
retoques. Las adaptaciones gráficas del estudio son CC BY-SA 4.0.
Rowanwindwhistler, 2012, CC BY-SA 3.0, y Borjaanimal, 2017, CC BY-SA 4.0.
https://creativecommons.org/licenses/by-sa/4.0/
https://creativecommons.org/licenses/by-sa/3.0/
La ficha desplegable del visor contiene los créditos y enlaces a los originales.
'''
    with ZipFile(caja,'w',compression=ZIP_DEFLATED,compresslevel=9)as z:
        z.write(h,h.name);z.writestr('LEEME.txt',ayuda)
        for f in ['Fuentes.csv','Referencias/Créditos.csv']:z.write(R/f,Path(f).name)
    with ZipFile(caja)as z:assert z.testzip()is None
    resumen=dict(archivos=datos,zip_bytes=caja.stat().st_size,html_bytes=h.stat().st_size,zip_sha256=sha256(caja.read_bytes()).hexdigest(),html_sha256=sha256(h.read_bytes()).hexdigest())
    print({k:v for k,v in resumen.items()if k!='archivos'})
    assert resumen['zip_bytes']<=9900000
    (R/'WebP.json').write_text(json.dumps(resumen,ensure_ascii=False,indent=1)+'\n')
if __name__=='__main__':crear(Path(sys.argv[1]))
