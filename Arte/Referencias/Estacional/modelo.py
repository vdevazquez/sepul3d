"""Capas estacionales de la plaza de España. Abrir aparte del montaje fijo."""
from pathlib import Path
import sys
carpeta=Path(__file__).parent.resolve()
sys.path.insert(0,str(carpeta.parent))
from taller_plaza import *
taller.root=carpeta
datos=read(carpeta/'Lectura.json')
s,c,l=setup('España 3 y 4 · septiembre de 2025 · aparte del juego')
s.render.resolution_x=1440;s.render.resolution_y=920
s.render.threads=2;s.cycles.samples=10
s.cycles.max_bounces=2
c.name='Lonas inferidas de las cúspides · L4 posterior incompleta'
h=bpy.data.collections.new('Apoyos hipotéticos · sin observación directa')
s.collection.children.link(h)
floor2025(s,l,(73,-16),14)
ref='Estudio estacional, septiembre de 2025. No se integra en la escena jugable. Ver Lectura.json, Control.json y LEEME.md. '+datos['credito']
M=Model('Lonas_2025',(73,-16,80),ref)
H=Model('Apoyos_hipotesis',(73,-16,80),ref)
lonas=[col(v)for v in ['e3e3da','e3e1d8','e8e4de','ddd6c9']]
def lonas_y_mastiles(q,color):
    cod=q['id']
    P=Vector(q['cuspide_xyz_m'])
    z=q['cota_pie_estimada_m']
    borde=P.z-q['semilado_estudio_m']*q['pendiente']
    B=[Vector((x,y,borde))for x,y in q['esquinas_xy_m']]
    abajo=Vector((0,0,-.008))
    for j,(a,b) in enumerate(zip(B,B[1:]+B[:1])):
        # La lectura de cuatro planos gana frente al ajuste cónico.
        # Los paneles tienen un grosor visual de 8 mm y un dobladillo simplificado en el canto.
        p=[P,a,b]
        M.prism([v+abajo for v in p],p,scale(color,[1,.985,1.008,.995][j]),cod)
        u=a.lerp(P,.011);v=b.lerp(P,.011)
        base=[a,b,v,u]
        M.prism([q+Vector((0,0,-.021))for q in base],[q+Vector((0,0,-.007))for q in base],scale(color,.87),cod)
        # Los apoyos se entregan en otra malla. Su geometría es esquemática.
        H.cyl(P+Vector((0,0,-.041)),a.lerp(P,.021)+Vector((0,0,-.023)),.011,col('947e65'),cod,6)
        H.cyl(P+Vector((0,0,-.659)),P.lerp(a,.431)+Vector((0,0,-.023)),.009,col('74634c'),cod,5)
    x,y=P.xy
    H.cyl((x,y,z-.037),(x,y,z+.064),.205,col('4b4c49'),cod,20,.198)
    H.cyl((x,y,z+.052),(x,y,z+.151),.103,col('56534f'),cod,16,.049)
    H.cyl((x,y,z+.061),(x,y,P.z-.024),.0285,col('735e46'),cod,14)
    H.cyl((x,y,P.z-.669),(x,y,P.z-.625),.044,col('645643'),cod,14)
    H.cyl((x,y,P.z-.066),(x,y,P.z+.035),.039,col('857d69'),cod,12,.028)
for q,color in zip(datos['piezas'],lonas):
    assert q['seleccion']
    lonas_y_mastiles(q,color)
info={}
for pieza,coleccion in [(M,c),(H,h)]:
    pieza.finish(coleccion)
    for k,obj in enumerate(pieza.objs):
        obj['integrar']=False
        obj['procedencia']='Cúspide LiDAR y faldones aproximados'if pieza is M else'Apoyo esquemático sin medición'
        obj['cobertura']='Media superficie visible en vuelo' if k==3 else 'Lectura parcial en planta'
    info[pieza.name]=pieza.export()
info['uso']='Dos archivos GLB sin activar en el juego. Cada uno contiene cuatro objetos L1 a L4. El segundo solo muestra el planteamiento hipotético de los soportes. L4 es la cubierta trasera, con media superficie por confirmar.'
(carpeta/'Mallas.json').write_text(json.dumps(info,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
cam=camera(s,l,(66.2,-23.2,86.8),(72.68,-16.55,80.96),43)
cam.name='Vista suroeste · tres cimas y una lectura parcial'
s.camera=cam
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=str(carpeta/'Terraza_2025.blend'),compress=True)
if os.getenv('RENDER'):
    s.render.filepath=str(carpeta/'Estudio.png')
    bpy.ops.render.render(write_still=True)
