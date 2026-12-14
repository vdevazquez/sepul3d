"""Paquete de consulta del estudio independiente en Blender."""
from pathlib import Path
import sys,hashlib,json,zipfile
raiz=Path(__file__).resolve().parents[1]
villa=raiz/'Arte/Villa'
datos=villa/'SanBartolome'
pruebas=raiz/'Pruebas/Visita/Picota'
def preparar(destino):
    f=json.loads((pruebas/'Reapertura.json').read_text(encoding='utf-8'))
    assert f['archivo']=='Figon_ensayo.blend'
    entradas={f['archivo']:(villa/f['archivo']).read_bytes()}
    for p,s in f['texturas']:
        v=(villa/p[2:]).read_bytes()
        assert hashlib.sha256(v).hexdigest()==s
        entradas[p[2:]]=v
    for p in [datos/'Figon.json',datos/'Parapeto.json',villa/'Figon_ensayo.json',pruebas/'Reapertura.json',pruebas/'Picota.json']:
        entradas['Mediciones/'+p.name]=p.read_bytes()
    entradas['LEEME.txt']="""SEPÚLVEDA · SAN BARTOLOMÉ Y LA PICOTA
Extrae todo el ZIP antes de abrir Figon_ensayo.blend en Blender 4.3.2.
Mantén la carpeta Texturas junto al archivo. La vista de trabajo enseña
el color de vértice. En Z, Renderizado, se ven los materiales de muestra.
Selecciona Lectura · O, N o E en el listado y pulsa Ctrl + 0 del teclado numérico.
Con F12 se calcula la vista activa. Se ha probado en CPU.

Los números 19, 21 y 23 de San Bartolomé comparten la cubierta estudiada.
Los 22 huecos y los rótulos son interpretaciones de vistas de consulta
sin garantía de vigencia. No se presupone que el negocio esté abierto.
El alzado sur y los materiales siguen pendientes de comprobar en calle.
El suelo gris es una sección de la superficie geográfica del juego.
No modifiques la traslación de cada objeto si lo llevas al modelo completo.

Sistema ETRS89 / UTM 30N E 437250, N 4572050, cota 900 m más las coordenadas
X, Y, Z del archivo en metros. Las cámaras no forman parte del GLB.

Dirección General del Catastro, Edificios y Direcciones INSPIRE 40227.
Datos derivados sin carácter oficial. Las fotos externas no se redistribuyen.
Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es IGN / SCNE.
© Junta de Castilla y León · ITACyL. Cartografía disponible gratuitamente en
www.jcyl.es. Obra derivada de MDT05 CC BY 4.0 scne.es.
https://creativecommons.org/licenses/by/4.0/
© colaboradores de OpenStreetMap ODbL 1.0, en la prueba de calle.
https://www.openstreetmap.org/copyright
Patrones originales de cal, teja y mampostería. Sin fotografías incrustadas.
""".encode()
    entradas['CONTENIDO.sha256']=''.join(hashlib.sha256(v).hexdigest()+'  '+k+'\n'for k,v in entradas.items()).encode()
    destino.parent.mkdir(exist_ok=True,parents=True)
    with zipfile.ZipFile(destino,'w')as z:
        for p,v in entradas.items():
            zi=zipfile.ZipInfo(p,(2026,12,14,0,0,0))
            zi.create_system=3;zi.external_attr=0o100644<<16
            z.writestr(zi,v,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    with zipfile.ZipFile(destino)as z:assert z.testzip()is None and all(z.read(p)==v for p,v in entradas.items())
    print(len(entradas),destino.stat().st_size,hashlib.sha256(destino.read_bytes()).hexdigest())
if __name__=='__main__':preparar(Path(sys.argv[1]))
