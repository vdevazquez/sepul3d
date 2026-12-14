"""Cuaderno autocontenido del Ayuntamiento. No necesita instalación ni red."""
from pathlib import Path
import sys,hashlib,zipfile,re
raiz=Path(__file__).resolve().parents[1]
ref=raiz/'Arte/Referencias'
base=ref/'Optica551'
suelo=raiz/'Arte/Trigo/Firme'
tomas=raiz/'Pruebas/Web/Fotografias'/sys.argv[1]
archivo=Path(sys.argv[2])
html=(base/'Contraste.html').read_text(encoding='utf-8')
html=html.replace('../Fotografias/casa.jpg','casa.jpg').replace('../Fotografias.csv','Fotografias.csv').replace('../Plazas.html','Ficha_Ayuntamiento.pdf').replace('Volver a las plazas','Abrir la hoja de campo')
html=html.replace('</header>','</header><nav style="padding:0 2.4%"><a href="F05_540.jpg">En el juego · 09:00</a> · <a href="F05_720.jpg">12:00</a> · <a href="F05_906.jpg">15:06</a> · <a href="Rasante.jpg">A pie de calle</a> · <a href="Planta.png">Plano</a></nav>')
instrucciones="""SEPÚLVEDA — EL PESO DEL AGUA

Extrae la carpeta completa. Abre Contraste.html con Chrome, Edge o Firefox.
Arrastra la línea entre la foto y el alzado. Prueba los botones Anterior y Revisión.
El selector permite ver por separado el balcón, los escudos, las luminarias y las rejas.
Sobre el comparador se abren las vistas del juego con tres iluminaciones, el pavimento y la ficha A4.

La fotografía original corresponde al 11 de octubre de 2025 y no se usa como textura.
Casa consistorial de Sepúlveda, de Rastrojo. Miniatura sin retoque, CC BY-SA 4.0.
https://commons.wikimedia.org/wiki/File:Casa_consistorial_de_Sep%C3%BAlveda.jpg
https://creativecommons.org/licenses/by-sa/4.0/
La comparación que incorpora la imagen y la lectura de juntas mantienen esa licencia.
Fotografias.csv conserva las fichas del proyecto completo.

Casa_contraste.blend y Casa_contraste.glb aíslan la fachada estudiada. El terreno de estudio uniforme
se usa solo para leer el alzado. En el juego se emplea el perfil de la ficha. Falta verificación de campo.
Los enlaces de LEEME.md a otras zonas y documentos corresponden al proyecto completo.

Huella de la Dirección General del Catastro.
Obra derivada de LiDAR-PNOA-cob3 2022–2025 CC-BY 4.0 scne.es · IGN · © Junta de Castilla y León / ITACyL
Cartografía disponible gratuitamente en www.jcyl.es.
PNOA MA 2023 CC BY 4.0 scne.es · IGN. © OpenStreetMap contributors ODbL 1.0.
https://www.openstreetmap.org/copyright
"""
with zipfile.ZipFile(archivo,'w',zipfile.ZIP_DEFLATED,compresslevel=9)as z:
    z.writestr('Contraste.html',html)
    z.writestr('ABRIR.txt',instrucciones)
    for f in [*(base/n for n in ('Anterior.png','Propuesta.png','LEEME.md','Casa_contraste.blend','Casa_contraste.glb','Anterior.glb')),
              *sorted(base.glob('*.json')),ref/'Fotografias/casa.jpg',ref/'Fotografias.csv',suelo/'Planta.png',suelo/'Ficha_Ayuntamiento.pdf',
              *(tomas/f'F05_{hora}.jpg'for hora in [540,720,906]),tomas.parents[1]/'T01'/sys.argv[1]/'Rasante.jpg']:
        z.write(f,f.name)
with zipfile.ZipFile(archivo)as z:
    assert not z.testzip()
    assert len(set(z.namelist()))==len(z.namelist())
    for r in re.findall('(?:src|href)="(.*?)"',html):
        if not r.startswith(('https://','http://','#')):assert r in z.namelist(),r
    print(len(z.namelist()),archivo,archivo.stat().st_size,hashlib.sha256(archivo.read_bytes()).hexdigest())
