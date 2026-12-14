"""Comparación de parejas PNG sin redibujado ni remuestreo."""
from pathlib import Path
import hashlib,json
import numpy as np
from PIL import Image
D=Path(__file__).resolve().parent
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 d=json.loads((D/'Vistas_apoyo.json').read_text())
 assert d['sha256_estudio']==digest(D/'Visible.json')
 a,b=[d['variantes'][k]['imagenes'] for k in ('Perfil','Prueba')]
 assert set(a)==set(b)
 result={}
 for k in a:
  items=[a[k],b[k]]
  for field in ('pasos','camara','p','progresiva','rumbo','sol','fov','escena','hora_solar','modo'):
   assert items[0][field]==items[1][field],(k,field)
  pixels=[]
  for f in items:
   p=D/'Apoyo'/f['nombre']
   assert f['sha256']==digest(p)
   img=Image.open(p)
   assert list(img.size)==d['resolucion']
   pixels.append(np.asarray(img,dtype='i2')[:,:,:3])
  err=np.max(np.abs(pixels[0]-pixels[1]),axis=-1)
  result[k]={'modo':a[k]['modo'],'progresiva':a[k]['progresiva'],'pares_exactos_en_pose_y_luz':True,
             'pixeles_cambio_rgb_mayor_8':int((err>8).sum()),'total':int(err.size),
             'triangulos':[p['triangulos'] for p in items],'llamadas_dibujo':[p['dibujos'] for p in items]}
  print(k,result[k])
 (D/'Pares.json').write_text(json.dumps(result,ensure_ascii=False,indent=1)+'\n')
if __name__=='__main__':main()
