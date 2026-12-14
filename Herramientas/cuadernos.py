"""Reparto de dos inspecciones que abren desde disco, sin red ni servidor."""
from pathlib import Path
import sys,zipfile,hashlib
root=Path(__file__).resolve().parents[1]
folder=Path(sys.argv[1]).absolute()
folder.mkdir(exist_ok=True,parents=True)
def preparar(name,base,page,files,transformar):
 dest=folder/(name+'.zip')
 with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  z.writestr(page,transformar((base/page).read_text(encoding='utf-8')))
  for f in files:z.write(f,f.name)
  for p in (root/'Docs/Fuentes.md',root/'Arte/Referencias/Fotografias.csv'):
   z.write(p,p.name)
  z.writestr('ABRIR.txt','SEPÚLVEDA — EL PESO DEL AGUA\n\nExtrae la carpeta completa. Abre '+page+' en Chrome o Edge de escritorio. Los créditos se encuentran en Fuentes.md y Fotografias.csv. Los enlaces a materiales de trabajo en esos documentos son relativos al proyecto completo.\n\nObra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es · IGN · © Junta de Castilla y León / ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. © Dirección General del Catastro. PNOA MA 2023 CC BY 4.0 scne.es · IGN. © OpenStreetMap contributors ODbL 1.0, https://www.openstreetmap.org/copyright\n')
 with zipfile.ZipFile(dest)as z:
  assert not z.testzip()
  print(dest.name,len(z.namelist()),dest.stat().st_size,hashlib.sha256(dest.read_bytes()).hexdigest())
base=root/'Pruebas/Figuras/Apoyo/Partida'
preparar('Camara_y_suelo',base,'Ver.html',sorted(base.glob('*.jpg'))+sorted(base.glob('*.json')),lambda t:t.replace('<a href="../Comparar.html">Comparar la pisada</a> · <a href="../La_pisada.mp4">Ver vídeo</a>','<a href="ABRIR.txt">Créditos</a>'))
base=root/'Arte/Referencias/Estacional'
preparar('Terraza_2025',base,'Terraza.html',sorted(f for f in base.iterdir() if f.suffix in ('.md','.glb','.blend','.json','.png') and f.name!='Comparacion.png'),lambda t:t.replace('../Plazas.html','ABRIR.txt').replace('Volver a las plazas','Cómo abrir el estudio').replace('../../../Docs/Fuentes.md','Fuentes.md'))
