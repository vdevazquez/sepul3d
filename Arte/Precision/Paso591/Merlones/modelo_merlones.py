"""Una sola envolvente de los dos niveles de coronamiento de Barbacana."""
from pathlib import Path
import sys,os,json,math,random
D=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(D.parents[2]/'Geometria'))
import taller as t
from mathutils import Vector
import bpy,bmesh
t.root=D
os.environ.pop('RENDER',None)
v=t.read(D/'Alzado.json')
g=t.read(D/'Grupos.json')
s,c,l=t.setup('Barbacana · comprobación del perfil alto')
ref='Alzado provisional. Banda LiDAR PNOA 2025, huella y terreno de estudio. 75 ecos altos y 56 bajos. Sin asumir uniformidad, material preciso ni remate de los extremos.'
M=t.Model('Merlones_ensayo',(18,36,86),ref)
base=v['base'];u=v['u'];j=v['tramos'];H=[q['altura']for q in j]
arr=[[],[],[]];M.mesh['Mampostería']=arr
verts,faces,colores=arr
indices={}
color=t.col('b4ad9f')
def p(i,h,nivel=None):
    x,y,z=base[i][h]
    if nivel!=None:z=nivel
    key=(i,h,z)
    if key not in indices:
        indices[key]=len(verts)
        verts.append(Vector([x,y,z])-M.center)
        tint=.985+.032*math.sin(u[i]*1.413)+.015*math.sin(3.695*u[i])
        if nivel==None:tint*=.899
        colores.append(t.scale(color,tint))
    return indices[key]
def lateral(i,h):
    nivel=H[i]
    cara=[p(i,h),p(i+1,h)]
    if i+1<len(j)and H[i+1]<nivel:cara.append(p(i+1,h,H[i+1]))
    cara.extend((p(i+1,h,nivel),p(i,h,nivel)))
    if i>0 and H[i-1]<nivel:cara.append(p(i,h,H[i-1]))
    # Triangulación sin aristas colineales ni cortes internos solapados.
    # El abanico se centra en un punto interior, situado a media altura.
    center=Vector((0,0,0))
    for k in cara:center+=verts[k]
    center/=len(cara)
    m=len(verts)
    verts.append(center)
    colores.append(tuple(sum(colores[k][i]for k in cara)/len(cara)for i in range(4)))
    for q,r in zip(cara,cara[1:]+[cara[0]]):faces.append([q,r,m])
for i,a in enumerate(j):
    assert i==a['x0'] and i+1==a['x1']
    l0=H[i]
    for h in (0,1):lateral(i,h)
    for h in (None,l0):faces.append([p(i,0,h),p(i+1,0,h),p(i+1,1,h),p(i,1,h)])
    if i>0 and H[i]!=H[i-1]:
        faces.append([p(i,0,H[i-1]),p(i,0,H[i]),p(i,1,H[i]),p(i,1,H[i-1])])
for i,h in [(0,H[0]),(len(j),H[-1])]:
    faces.append([p(i,0),p(i,1),p(i,1,h),p(i,0,h)])
M.finish(c)
obj=M.objs[0]
mesh=obj.data
uv=mesh.uv_layers.active
T=Vector((*g['T'],0))
N=Vector((*g['N'],0))
O=Vector((*g['O'],0))
for f in mesh.polygons:
    n=f.normal
    for j0 in f.loop_indices:
        punto=mesh.vertices[mesh.loops[j0].vertex_index].co+obj.location-O
        if abs(n.z)>.5:coord=(punto.dot(T),punto.dot(N))
        else:coord=(punto.dot(T)if abs(n.dot(N))>.5 else punto.dot(N),punto.z)
        uv.data[j0].uv=coord
geom=bmesh.new()
geom.from_mesh(mesh)
assert all(e.is_manifold for e in geom.edges)
assert len(geom.verts)-len(geom.edges)+len(geom.faces)==2
volumen=geom.calc_volume(signed=True)
assert volumen>0
geom.free()
obj['estado']='Prueba provisional, U=0,5–21,5 m. Dos cortes de estudio. No extrapolar al resto de la muralla.'
t.camera(s,l,(22.98,38.77,83.593),(17.92,36.68,86.89),30)
res=M.export()
info={'sobre_parte':[],'sustituye_visual':[],'origen':'EPSG:25830, metros locales E−437250 N−4572050 H−900','referencia':ref,'mobiliario':'mobiliario_merlones.json','creditos':g['creditos'],'malla':res,'control':{'volumen_m3':round(volumen,5),'euler':2,'cerrada':True,'testeros':'Dos cortes de estudio, U 0,5 y 21,5'},'tramos':v['segmentos'],'ancho_transversal':'Variable, borde exterior según el terreno y cara posterior limitada por los apoyos interiores de suelo. Aristas y aparejo pendientes de medición.'}
(D/'Merlones_ensayo.json').write_text(json.dumps(info,ensure_ascii=False,indent=1)+'\n')
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=str(D/'Merlones_ensayo.blend'),compress=True)
print(info['control'])
