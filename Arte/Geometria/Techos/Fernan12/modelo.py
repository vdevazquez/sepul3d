"""Blender 4.3.2. Prepara la alternativa aislada B y exporta materiales con UV en metros.
No abre ni modifica el montaje activo."""
import sys,os,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from taller import *
import taller
folder=Path(__file__).resolve().parent
geometria=taller.root
opcion='B'
src571=folder/('Malla571_'+opcion+'.json')
malla=read(src571)
nombre='Cubierta571_ensayo'
s,c,l=setup('Fernán González · solo cubierta y apoyo 0571 · '+opcion)
s.render.resolution_x=1152;s.render.resolution_y=720
s.render.threads=1
s.cycles.samples=12
s.cycles.max_bounces=2
bpy.context.preferences.filepaths.save_version=0
ref=('Reconstrucción provisional. Dirección General del Catastro, 40227. Interpretación de la cubierta con LiDAR 2025 y contraste de 2018. '
     'Obra derivada de LiDAR-PNOA-cob2 2017 y LiDAR-PNOA-cob3 2022–2025 CC BY 4.0 scne.es. '
     '© Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. '
     'Contraste de rasgos exteriores con ficha 390 del PECH y vista de calle de 2015. Sin proyección de fotografías. '
     'Cotas orientativas y alero provisional. El soporte no incorpora huecos, instalaciones ni carpinterías.')
M=Model(nombre,(-32.,82.,89.),ref)
teja=col('90624a')
neutro=col('bfb5a2')
espesor=malla['grosor_corona_m']
z=read(geometria/'apoyos_2025.json')
base_m=min(malla['base_m'],z.get('571',malla['base_m']))
def volumen(data,tag,tinte,corona):
    verts,caras,colores=M.mesh.setdefault(tag,([],[],[]))
    tridata=data['tri']
    n=len(data['puntos'])
    start=len(verts)
    for arriba in (False,True):
        for x,y,h in data['puntos']:
            if corona:altura=h if arriba else h-espesor
            else:altura=h-espesor if arriba else base_m
            verts.append(Vector((x,y,altura))-M.center)
            colores.append(tinte)
    for i,j,k in tridata:
        caras.append([start+k,start+j,start+i])
        sup=[start+n+i,start+n+j,start+n+k]
        if corona:caras.append(sup)
        else:
            # El cierre del sólido entra únicamente hacia arriba, dentro del otro.
            # Los extremos coinciden. Evita caras duplicadas de área positiva.
            q=len(verts)
            verts.append(sum([verts[h]for h in sup],Vector())/3+Vector((0,0,.013)))
            colores.append(tinte)
            for a,b in zip(sup,sup[1:]+sup[:1]):caras.append([a,b,q])
    for i,j in data['limite']:
        caras.append([start+i,start+j,start+j+n,start+i+n])
volumen(malla['pared'],'Piedra',neutro,False)
volumen(malla['techo'],'Teja',teja,True)
# El testero tiene una silueta de teja ondulada en ambas referencias.
# Las ondas son una escala visual de prueba, sin atribuirles una medición de obra.
for j,(p,q)in enumerate(malla['canales_de_testero']):
    M.cyl(p,q,.0615,scale(teja,M.r.uniform(.90,1.10)),'Teja',10,.056)
M.finish(c)
for o in M.objs:
    o['ensayo']='Cubierta y apoyo, sin sustituir Modelo Base'
    o['parte']=571
    o['ramal_vista']='Santos Justo y Pastor hacia el Museo'
    o['control']=hashlib.sha256(src571.read_bytes()).hexdigest()
    o['altura_pie_local']=base_m
    o['intervencion']='No habilita pasos. Se conserva la colisión DGC.'
s['origen']='E 437250, N 4572050, H 900 m'
s['fuentes']=ref
s['version']=opcion
s['firma']=hashlib.sha256(src571.read_bytes()).hexdigest()
for tag,position,objetivo,lente in [
    ('Testero y canto',(-19.34,71.4,88.1),(-28.26,78.34,90.48),36.5),
    ('Cuerpo desde el Museo',(-14.,93.,83.22),(-32.15,81.22,91.11),46),
    ('Vuelo oblicuo',(-12.75,71.09,106.65),(-32.88,82.58,92.18),47.5),
]:
    cam=camera(s,l,position,objetivo,lente);cam.name=tag
s.camera=cam
meta={'malla':M.export()}
meta.update(sha256=hashlib.sha256((geometria/(nombre+'.glb')).read_bytes()).hexdigest(),
            estado='Lectura provisional de la cubierta. Base DGC intacta.',version=opcion,
            fuente=malla['parte'],sustituye_visual=[571],sobre_parte=[],
            testero_por_separado='../Referencias/Fernan12_ensayo.glb',
            archivo_malla='Techos/Fernan12/'+src571.name,fichero_control='Techos/Fernan12/Control571.json',
            credito=ref,tramos=[],
            observaciones='La fachada permanece neutra. La teja de la arista 5 y 6 se incluye para coincidir con la viga del testero en estudio. Sin colisión adicional.')
bpy.ops.wm.save_as_mainfile(filepath=str(geometria/(nombre+'.blend')),compress=True)
meta['blend_sha256']=hashlib.sha256((geometria/(nombre+'.blend')).read_bytes()).hexdigest()
(geometria/(nombre+'.json')).write_text(json.dumps(meta,ensure_ascii=False,indent=1)+'\n')
print('BLENDER571',meta)

