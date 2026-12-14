"""Pasar las vistas peatonales del estudio de Blender al cuaderno de la web."""
import csv,json,math,hashlib
from pathlib import Path
src=Path(__file__).resolve().parents[1]
geo=src/'Arte'/'Geometria'
views={}
# Leer las cámaras de la escena guardada evita depender de cómo se generó
# cada cámara y permite verificar la proyección contra la de Blender.
opticas=json.loads((geo/'Opticas.json').read_text(encoding='utf8'))
for k,c in sorted(opticas.items()):
 if k in ('C17','C48','C76'):continue
 nombre,sep,label=c['nombre'].partition(' · ')
 assert nombre==k and sep and len(c['frente'])==3 and c['focal_mm']>0
 assert abs(c['altura_m']-1.65)<.0002,(k,c['altura_m'])
 assert abs(math.hypot(*c['frente'])-1)<.00001
 # La cámara del juego construye de nuevo z sobre la muestra local y
 # apunta a un punto a 20 m sobre el eje de la lente del archivo Blender.
 f=round(c['focal_mm'],6)
 p=[round(x,6) for x in c['xyz'][:2]]
 q=[round(x+20*y,6) for x,y in zip(c['xyz'],c['frente'])]
 views[k]=dict(id=k,nombre=label,p=p,objetivo=q,focal=f)
assert len(views)==len(opticas)-2 and len(views)>=90
dest=src/'PrototipoWeb'/'vistas.json'
dest.write_text('[\n'+',\n'.join(' '+json.dumps(views[k],ensure_ascii=False) for k in sorted(views,key=lambda k:int(k[1:])))+'\n]\n',encoding='utf8')
print(len(views), 'vistas. Se omiten la aérea y los encuadres propios de las fotografías.')
# Vistas por fotografías abiertas. Los encuadres son ajustados, su altura es propia.
ref=src/'Arte'/'Referencias'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
with (ref/'Fotografias.csv').open(encoding='utf-8-sig',newline='') as h:
 fotos={Path(r['archivo']).stem:r for r in csv.DictReader(h,delimiter=';')}
cam=read(ref/'Camaras_moviles.json')
album=[]
def placa(k,nombre,r,w,h,origen_y=None):
 b=fotos[k]
 assert hashlib.sha256((ref/b['archivo']).read_bytes()).hexdigest()==b['sha256']
 x,y,z,a,beta,roll=r['pose']
 album.append(dict(id='F%02d'%(len(album)+1),nombre=nombre,archivo=k,p=[x,y],z=z,orden_yzx=[a,-roll,beta],focal_px=r['focal_px'],W=w,H=h,cy=h*.5 if origen_y==None else origen_y,
                   autor=b['autor'],fecha=b['fecha_ficha'],titulo=b['titulo'],origen=b['origen'],licencia=b['licencia'],condiciones=b['condiciones']))
placa('castillo','Castillo y Casa del Regidor',cam['castillo'][0],960,1242)
placa('norte','Frente norte de la Plaza de España',cam['norte'][0],960,720)
placa('carcel','Cárcel de la Villa',read(geo/'control_carcel.json')['variantes'][1],1280,960)
x,y,z,f,th,v=read(geo/'control_restitucion.json')['camara_local_xyz_fpx_azimutrad_centrov_px']
placa('azogue2025','Puerta del Azogue',dict(pose=(x,y,z,th-math.pi/2,0,0),focal_px=f),960,1280,v)
placa('casa','Casa consistorial',read(src/'Arte/Trigo/Firme/Optica.json')['nominal'],1280,721)
(src/'PrototipoWeb'/'vistasFoto.json').write_text(json.dumps(album,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
from frentes import crear
crear()
