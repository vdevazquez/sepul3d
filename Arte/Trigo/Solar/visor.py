"""Empaqueta el contraste de retornos con dos tomas y las dos ortofotos."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import json,sys,base64,hashlib
ruta=Path(__file__).resolve().parent
base=ruta.parents[2]
def bytes64(p):
 return 'data:image/jpeg;base64,'+base64.b64encode(p.read_bytes()).decode()
def leer(p):return json.loads(p.read_text(encoding='utf8'))
def grabar(inicial,final,path):
 campos=leer(ruta/'estratos.json')
 P=leer(ruta.parent/'retornos_bajos.json')
 firma=[]
 fotos=[]
 for ensayo in (inicial,final):
  root=base/'Pruebas'/'Web'/'Llegada'/ensayo
  a=leer(root/'prueba.json')
  fr=a['capturas'][0]
  img=root/fr['archivo']
  fotos.append(bytes64(img))
  firma.append(dict(version=ensayo,sha256_html=a['html'],sha256_jpg=hashlib.sha256(img.read_bytes()).hexdigest(),vista=fr))
 for k in ('camara','z','tiempo','brazo','mula','pk'):
  assert firma[0]['vista'][k]==firma[1]['vista'][k],k
 ortos=[bytes64(p)for p in [base/'Arte/Referencias/IGN/PNOA_2023_07_25cm.jpg',base/'Arte/Subida/PNOA_expedita_2025.jpg']]
 d={'informe':campos,'puntos':P['puntos'],'antes':leer(ruta/'bajos.json'),'despues':leer(ruta/'inferior.json'),'huella':leer(ruta/'abierto.json')['local_xy'],
    'juego':fotos,'ortos':ortos,'firmas':firma}
 pagina=(ruta/'estudio.html').read_text(encoding='utf8').replace('/*DATOS_SIN_CONEXION*/null',json.dumps(d,separators=(',',':'),ensure_ascii=False))
 (ruta/'Trigo_5.html').write_text(pagina,encoding='utf8')
 if path:
  with ZipFile(path,'w',compression=ZIP_DEFLATED,compresslevel=8)as z:
   z.writestr('Abrir_Trigo_5.html',pagina)
   for f in ['abierto','pulsos','estratos','inferior','bajos']:
    z.write(ruta/(f+'.json'),'Datos/'+f+'.json')
   z.write(ruta.parent/'retornos_bajos.json','Datos/retornos_bajos.json')
   z.writestr('Datos/Camaras.json',json.dumps(firma,indent=1,ensure_ascii=False))
   z.write(ruta/'LEEME.md','LEEME.md')
  print(path,path.stat().st_size,hashlib.sha256(path.read_bytes()).hexdigest())
if __name__=='__main__':grabar(sys.argv[1],sys.argv[2],Path(sys.argv[3])if len(sys.argv)>3 else None)
