"""Volumen bajo de ensayo frente a Alfonso VI 1. Dejar libre la parte superior.
La lectura radiométrica no basta para decidir la planta ni el material definitivo.
"""
import json,sys,bpy,os,math,hashlib
from pathlib import Path
from mathutils import Vector
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
G=D.parents[1]/'Geometria'
sys.path.insert(0,str(G))
import taller
from taller import Model,setup,camera,floor2025,col,scale,read
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
raw=D/'PrismasPeana.json'
[pieza]=read(raw)
dato=read(D/'LecturaPeana.json')
assert sha(raw)==dato['vinculos'][raw.name]
assert pieza['id']=='Peana'and len(pieza['puntos'])==8
sal=Path(os.getenv('SALIDA_PEANA',str(D/'Control')))
sal.mkdir(exist_ok=True,parents=True)
taller.root=sal
serie='Peana_ensayo'
ref='Alfonso VI 1. Huella inferior con LiDAR de 2025, comprobación con el vuelo de 2018 y las ortofotos de 2023 y 2025. Sin fotografía ni representación de la escultura.'
s,c,l=setup('Base ante el número 1 de Alfonso VI')
m=Model(serie,(11,76,76),ref)
altura=pieza['Zsuperior']
local=lambda a:Vector((a[0]-m.center.x,a[1]-m.center.y))
centro=local(dato['encaje_xy_m']['centro'])
verts,caras,colors=[],[],[]
# Costados planos entre vértices de control. El pequeño bisel solo afecta a la cara superior.
puntos=[local(v) for v in pieza['puntos']]
n=len(puntos)
tono=col('b3a998')
for j,(rel,h,factor)in enumerate([(0,pieza['Zinferior'],.43),(0,altura-.029,.87),(.008,altura-.009,1.015),(.023,altura,1.16)]):
    start=len(verts)
    for i,a in enumerate(puntos):
        q=a.lerp(centro,rel)
        verts.append(Vector((*q,h-m.center.z)))
        colors.append(scale(tono,factor*m.r.uniform(.958,1.04)))
        if j:
            b=start+i
            e=start+(i+1)%n
            caras.append([b-n,e-n,e,b])
caras.extend([list(range(n-1,-1,-1)),list(range(len(verts)-n,len(verts)))])
m.mesh['Piedra']=(verts,caras,colors)
m.finish(c)
o=m.objs[0];o['huella']=sha(raw)
o['pendiente']='Piedra sin verificar y entorno de la instalación de agosto de 2024. Sin inscripción, escultura ni reserva elevada en colisión.'
informe=dict(origen='ETRS89 UTM 30N. Coordenadas relativas a E 437250, N 4572050 y H 900 m. Blender XYZ en metros, glTF (x,z,−y).',
          referencia=ref,sustituye_visual=[],sobre_parte=[],tramos=[],mobiliario='mobiliario_peana.json',
          colision='Una envolvente convexa baja. La cota absoluta de coronación es el máximo de doce devoluciones de control.',
          limites='Provisional. Contorno exterior intermedio de ocho vértices, aristas, color y material por comprobar. Parte inferior enterrada. No se sugiere subir encima.',
          area_m2=dato['encaje_xy_m']['area_m2'],z_max_m=altura,sha256_prismas=sha(raw),malla=m.export())
informe['sha256']=sha(sal/(serie+'.glb'))
floor2025(s,l,(11,76),10)
a=read(G/'Opticas.json')['C95']
for titulo,origen,objetivo,f in [('C95 · Desde el Vado',a['xyz'],Vector(a['xyz'])+Vector(a['frente'])*6.,a['focal_mm']),
        ('C104 · Base de control',(15.8,73.6,77.226),(10.80,76.4,76.86),23.),
        ('Vista superior',(11.,76.,82.3),(11.,76.,76.),36.),
        ('Inspección',(13.58,74.9,77.25),(10.9,76.4,76.),35.)]:
    cam=camera(s,l,origen,objetivo,f)
    cam.name=titulo
s.render.resolution_x=1024
s.render.resolution_y=640
s.render.threads=1
s.cycles.samples=6
s.cycles.max_bounces=2
(sal/(serie+'.json')).write_text(json.dumps(informe,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(sal/'mobiliario_peana.json').write_bytes(raw.read_bytes())
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=str(sal/(serie+'.blend')),compress=True)
if os.getenv('RENDER'):
    s.render.filepath=str(sal/'Peana.png')
    bpy.ops.render.render(write_still=True)
