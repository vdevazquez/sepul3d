"""Pretil de Alfonso VI. El sólido cerrado se obtiene solo de Prismas.json.
Ejecutar en Blender sobre un archivo limpio con SALIDA_CURVA apuntando al directorio de prueba.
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
from Castillo.mamposteria import aplicar
piezas=read(D/'Prismas.json')
origen=read(D/'Curva.json')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(D/'Prismas.json')==origen['sha256_prismas']
sal=Path(os.getenv('SALIDA_CURVA',str(D/'Control')))
sal.mkdir(exist_ok=True,parents=True)
taller.root=sal
serie='Curva_ensayo'
ref='Alfonso VI. Posición y cota en LiDAR de 2025, contraste con agosto y septiembre de 2018, PNOA, ficha 572 del PECH. Sin fotografías ni textura fotográfica.'
s,c,l=setup('Pretil de la curva de Alfonso VI')
m=Model(serie,(26,74,75),ref)
# Cada par de aristas vecinas comparte el mismo vértice, incluida la cota superior.
for k,q in enumerate(piezas):
    assert q['id']=='Curva'
    if k:
        assert piezas[k-1]['puntos'][3:1:-1]==q['puntos'][:2]
        assert piezas[k-1]['Zcorona'][3:1:-1]==q['Zcorona'][:2]
anclas=[(q['puntos'][0],q['puntos'][1],q['Zcorona'][0])for q in piezas]
anclas.append((piezas[-1]['puntos'][3],piezas[-1]['puntos'][2],piezas[-1]['Zcorona'][2]))
base=min(q['Zinferior']for q in piezas)
seccion=[(1,None),(1,-.078),(.962,-.037),(.91,-.017),(.75,0),(.25,0),(.09,-.017),(.038,-.037),(0,-.078),(0,None)]
# Una sola pieza estanca, no catorce tapias que se superponen en las uniones.
verts,faces,colors=[],[],[]
u=[];v=[]
n=len(seccion)
apoyo=0
acabado=os.getenv('ACABADO_CURVA','C')
assert acabado in ('A','B','C')
tono=col(dict(A='ad9987',B='908071',C='766a66')[acabado])
for j,(norte,sur,z) in enumerate(anclas):
    iz,dcha=[Vector((x-m.center.x,y-m.center.y)) for x,y in (norte,sur)]
    p=.5*(iz+dcha)
    if j:apoyo+=(p-ultimo).length
    ultimo=p
    nudo=len(verts)
    if acabado=='C':tono=col(['716662','776964','776963','716761','726a64'][j%5])
    for i,(a,h)in enumerate(seccion):
        xy=iz.lerp(dcha,a)
        H=base if h is None else z+h
        verts.append(Vector((*xy,H-m.center.z)))
        u.append(apoyo)
        # Desarrollo métrico de ambos paños, sin cambios de orientación en las juntas de control.
        v.append(a)
        factor=1.18 if i in (4,5) else 1.055 if i in (3,6) else .97 if i in (2,7) else .82 if i in (1,8) else .51
        colors.append(scale(tono,factor*m.r.uniform(.949,1.05)))
    if j:
        for i in range(n):
            a=nudo+i;b=nudo+(i+1)%n
            faces.append([a-n,b-n,b,a])
faces.extend([list(range(n-1,-1,-1)),list(range(len(verts)-n,len(verts)))])
m.mesh['Mampostería' if acabado=='A' else 'Mampostería clara']=(verts,faces,colors)
m.finish(c)
o=m.objs[0];maya=o.data
uv=maya.uv_layers.active
for cara in maya.polygons:
    lateral=len(cara.vertices)!=n
    tapa=abs(cara.normal.z)>.895
    for j in cara.loop_indices:
        i=maya.loops[j].vertex_index
        p=maya.vertices[i].co
        if not lateral:coord=(v[i]*.65,p.z)
        elif tapa:coord=(u[i],1.22+v[i]*.65)
        else:coord=(u[i],p.z)
        uv.data[j].uv=coord
o['desarrollo']='U sigue la línea central en metros y V la altura sobre 75 m en los dos lados. Corte en la coronación.'
o['huella']=sha(D/'Prismas.json')
dato=dict(origen='ETRS89 UTM 30N. Coordenadas relativas a E 437250, N 4572050 y H 900 m. Blender XYZ en metros, glTF (x,z,−y).',
          referencia=ref,sustituye_visual=[],sobre_parte=[],tramos=[],mobiliario='mobiliario_curva.json',
          colision='Catorce cuadriláteros sin hueco a lo largo del pretil. Prisma con cota máxima por tramo. Los vértices Zcorona conservan las cotas de los extremos.',
          limites='Cara superior, sección, tono y textura provisionales. La cota inferior se entierra. Sin nuevos peldaños, barandilla, cierres temporales, vegetación ni accesos.',
          longitud_m=origen['verificacion']['longitud_m'],espesor_m=origen['geometria']['espesor_m'],
          sha256_prismas=sha(D/'Prismas.json'),malla=m.export())
dato['sha256']=sha(sal/(serie+'.glb'))
aplicar(o)
floor2025(s,l,(26,74),13)
vistas=read(G/'Opticas.json')
a=vistas['C99']
for titulo,origen,objetivo,f in [('C99',a['xyz'],Vector(a['xyz'])+Vector(a['frente'])*11.,a['focal_mm']),
        ('C103 · Pretil de Alfonso VI',(18.7,71.45,77.06),(25.,74.55,75.2),27.5),
        ('Vista lateral de inspección',(32.15,66.1,79.7),(27.1,74.2,75.),20.),
        ('Curva desde arriba',(26.4,72.7,90.2),(26.4,73.8,75.3),35.)]:
    cam=camera(s,l,origen,objetivo,f)
    cam.name=titulo
s.camera=bpy.data.objects['C103 · Pretil de Alfonso VI']
s.render.resolution_x=1024
s.render.resolution_y=640
s.render.threads=1
s.cycles.samples=6
s.cycles.max_bounces=2
(sal/(serie+'.json')).write_text(json.dumps(dato,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(sal/'mobiliario_curva.json').write_bytes((D/'Prismas.json').read_bytes())
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=str(sal/(serie+'.blend')),compress=True)
if os.getenv('RENDER'):
    s.render.filepath=str(sal/'Curva.png')
    bpy.ops.render.render(write_still=True)
