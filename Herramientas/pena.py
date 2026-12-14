"""Paquete Blender de La Peña. Las dos partes son ZIP independientes.
Extraer ambos en el mismo directorio. La geometría está en su posición ENU.
"""
from pathlib import Path
import sys,hashlib,json,zipfile
raiz=Path(__file__).resolve().parents[1]
villa=raiz/'Arte/Villa'
datos=villa/'LaPena'
pruebas=raiz/'Pruebas/Visita/LaPena'
def sha(a):return hashlib.sha256(a).hexdigest()
def guardar(destino,entradas):
    destino.parent.mkdir(exist_ok=True,parents=True)
    with zipfile.ZipFile(destino,'w')as z:
        for p,v in entradas.items():
            zi=zipfile.ZipInfo(p,(2026,12,14,0,0,0))
            zi.create_system=3
            zi.external_attr=0o100644<<16
            z.writestr(zi,v,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    with zipfile.ZipFile(destino)as z:assert z.testzip()is None and all(z.read(p)==v for p,v in entradas.items())
    print(destino.name,len(entradas),destino.stat().st_size,sha(destino.read_bytes()))
def preparar(carpeta):
    f=json.loads((pruebas/'Reapertura.json').read_text(encoding='utf-8'))
    assert f['archivo']=='Pena_ensayo.blend'
    entradas={f['archivo']:(villa/f['archivo']).read_bytes()}
    texturas={}
    for p,s in f['texturas']:
        v=(villa/p[2:]).read_bytes()
        assert p.startswith('//Texturas/')and sha(v)==s
        texturas[p[2:]]=v
    for p in (sorted(datos.glob('*.json'))+[villa/'Pena_ensayo.json',pruebas/'Reapertura.json',pruebas/'Campo.json']):
        entradas['Mediciones/'+p.name]=p.read_bytes()
    entradas['Mediciones/reabrir.py']=(datos/'reabrir.py').read_bytes()
    entradas['LEEME.txt']="""SEPÚLVEDA · SANTUARIO DE LA PEÑA Y CAMPO DE LA VIRGEN
1. Descarga Sepulveda_Pena_Blender.zip y Sepulveda_Pena_Texturas.zip.
2. Extrae ambos ZIP en la MISMA carpeta. Comprueba que ves juntos
   Pena_ensayo.blend, Texturas y Mediciones. La carpeta Texturas debe
   contener diez archivos PNG. Si el descompresor crea dos carpetas,
   mueve Texturas junto a Pena_ensayo.blend.
3. Abre Pena_ensayo.blend en Blender 4.3.2. Pulsa Z y elige Renderizado
   para ver los materiales. Con F12 se calcula la vista activa. Se ha
   probado el render con CPU. La vista de trabajo usa colores de vértice.
4. Encontrarás seis cámaras de estudio. Para utilizar una, selecciónala
   en el listado y pulsa Ctrl + 0 del teclado numérico. Sus encuadres y
   dimensiones de imagen están en Mediciones/Camaras.json.
5. Prueba opcional desde la carpeta de extracción, con Blender en PATH
   blender -b Pena_ensayo.blend --python-exit-code 1 --python Mediciones/reabrir.py -- Control
   El informe se escribe en Control/Reapertura.json.

El exterior es una interpretación en desarrollo. Ocho fuentes de error
son el despiece, el espesor de los muros, la ornamentación, los colores,
los herrajes, los huecos no visibles, la vigencia del mobiliario y la
altura de los escalones. Los puntos láser de control miden la envolvente.
No certifican los detalles. El interior queda fuera del modelo.
El suelo gris es un corte de terreno. El arbolado se añade en la visita web.
Conserva las traslaciones al llevar los objetos a otras escenas.
ETRS89 / UTM 30N E 437250, N 4572050, cota 900 m más X, Y, Z en metros.

Dirección General del Catastro, Edificios y Direcciones INSPIRE 40227.
Datos derivados sin carácter oficial. Las fotos externas no se redistribuyen.
Lecturas y procedencia de las fotos en Mediciones/Referencias.json.
Obra derivada de PNOA MA, MDT05, LiDAR-PNOA-cob2 y LiDAR-PNOA-cob3
CC BY 4.0 scne.es IGN / SCNE. © Junta de Castilla y León · ITACyL.
Cartografía disponible gratuitamente en www.jcyl.es.
https://creativecommons.org/licenses/by/4.0/
Patrones originales. Los mapas guardan valores lineales. La altura, la
rugosidad y la oclusión están en los canales rojo, verde y azul del relieve.
""".encode()
    entradas['CONTENIDO.sha256']=''.join(sha(v)+'  '+k+'\n'for k,v in {**entradas,**texturas}.items()).encode()
    guardar(carpeta/'Sepulveda_Pena_Blender.zip',entradas)
    guardar(carpeta/'Sepulveda_Pena_Texturas.zip',texturas)
if __name__=='__main__':preparar(Path(sys.argv[1]))
