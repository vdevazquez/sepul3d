"""Conserva las tres imágenes JPEG tal como están codificadas en el PDF de la UVa."""
from pathlib import Path
import sys,hashlib,subprocess,tempfile,json
from PIL import Image
D=Path(__file__).resolve().parent
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
FOLIOS={17:['07r',48],25:['11r',72],44:['20v',129]}
def extraer(ruta):
 assert sha(ruta)=='20676ffa435c583832479ba87c5d181298ea4c9f5705c815c334a655bfa1505f'
 assert hashlib.md5(ruta.read_bytes()).hexdigest()=='77a511d68f1d96be40ae83c7c3724f48'
 info=dict(obra='[Fuero de Sepúlveda y otros papeles] [Manuscrito]',signatura='U/Bc Ms 158',entidad='Universidad de Valladolid · Biblioteca Histórica de Santa Cruz',autor='Sin autor individual identificado en la ficha consultada',datacion='Letra de principios del siglo XVI, según la catalogación de la UVa',contenido='Primera obra de este volumen compuesto, folios 1–41',referencias=['Alonso-Cortés 158','Rivera 127, 128','Olim. 242','b1513582'],consulta='2026-12-14',derechos='Public Domain Mark 1.0',aviso='La marca identifica material de dominio público. No equivale a una licencia de las notas del cuaderno.',marca='https://creativecommons.org/publicdomain/mark/1.0/',ficha='https://uvadoc.uva.es/handle/10324/316',metadatos='https://uvadoc.uva.es/server/api/core/items/28ef86ea-5ed6-45c3-81dc-d736743a20e9',cervantes='https://www.cervantesvirtual.com/obra/fuero-de-sepulveda-y-otros-papeles-manuscrito/',pdf='https://uvadoc.uva.es/server/api/core/bitstreams/5adce5b7-170e-4cf2-b1ca-85e52450cd9c/content',archivo='Rms158.pdf',paginas=228,bytes=ruta.stat().st_size,md5_publicado='77a511d68f1d96be40ae83c7c3724f48',sha256=sha(ruta),proceso='pdfimages -j sobre cada página. JPEG de página entera, sin recortar ni recodificar. Los recuadros del lector son independientes.',folios=[])
 for n,(f,obj) in FOLIOS.items():
  with tempfile.TemporaryDirectory(dir=D) as tmp:
   cmd=['pdfimages','-j','-f',str(n),'-l',str(n),str(ruta),str(Path(tmp)/'folio')]
   subprocess.run(cmd,check=True)
   img,=Path(tmp).glob('*.jpg')
   ancho,alto=Image.open(img).size
   nombre=f'Ms158_{f}.jpg'
   dest=D/nombre
   dest.write_bytes(img.read_bytes())
   info['folios'].append(dict(folio=f,pagina=n,objeto_pdf=obj,archivo=nombre,ancho=ancho,alto=alto,sha256=sha(dest),bytes=dest.stat().st_size))
   print(n,nombre,ancho,alto,sha(dest))
 (D/'Procedencia.json').write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':extraer(Path(sys.argv[1]))
