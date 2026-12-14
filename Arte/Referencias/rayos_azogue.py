"""Comparación discreta a 1,65 m en Blender. Construye el árbol de triángulos de cada escenario.
Se mantienen la rasante y los edificios al comparar las dos sustituciones visuales de Cruce.
Se omiten dinámicos, vegetación, coches y capas decorativas de firme. Alcance limitado a 38 m.
"""
import bpy,json,math,sys,itertools,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from eje_azogue import *

anch,alto=144,81
control=leer(raiz.parents[1]/'PrototipoWeb/control.json')
fov=control['fovVertical'];ojo=control['ojo'];rango=38.
partes=leer(base/'Volumenes_Catastro.json');cotas=leer(geom/'volumenes.json');apoyos=leer(geom/'apoyos_2025.json')
retiro={591,586,566,570,540,551,*leer(geom/'Techos/partes.json')}
bpy.ops.wm.read_factory_settings(use_empty=True)
class Escenario:
    def __init__(self):self.p=[];self.t=[];self.clases=[]
    def poner(self,V,F,C):
        inicio=len(self.p)
        self.p.extend(V)
        self.t.extend((x+inicio,y+inicio,z+inicio)for x,y,z in F)
        self.clases.extend(C)
        assert len(self.t)==len(self.clases)
    def cerrar(self):
        self.bvh=BVHTree.FromPolygons(self.p,self.t,all_triangles=True)
        self.p.clear();self.t.clear()
fijo=Escenario();antes=Escenario();despues=Escenario();hashes={}
def clasificar(T,nombre):
    if nombre=='Cruce':return np.where(T[:,:,1].mean(axis=1)>94.,'U','C')
    if nombre=='Santos':
        c=T.mean(axis=1)
        return np.where((c[:,0]<-4.1)&(c[:,1]<82)&(c[:,1]>72)&(c[:,2]<83.25),'J','S')
    if nombre=='Casco':
        cod=np.full(len(T),'O')
        a=partes[582][1][0]
        for j,k in [(0,'Y'),(1,'X')]:
            A,B=np.asarray(a[j]),np.asarray(a[j+1]);v=(B-A)/np.linalg.norm(B-A)
            u=(T[:,:,:2]-A)@v;d=(T[:,:,:2]-A)@np.array([-v[1],v[0]])
            cod[(u.mean(axis=1)>=0)&(u.mean(axis=1)<np.linalg.norm(B-A))&(abs(d).max(axis=1)<.01)]=k
        return cod
    return ['A' if nombre=='Azogue' else 'M' if nombre=='Museo' else 'B']*len(T)
for nombre,ruta in [('Casco',geom/'Techos/Casco_2025.glb'),('Santos',geom/'Santos_ensayo.glb'),
    ('Azogue',geom/'Azogue_ensayo.glb'),('Barbacana',geom/'Barbacana_ensayo.glb'),
    ('Museo',raiz/'Museo_ensayo.glb'),('Cruce',raiz/'Cruce_ensayo.glb')]:
    hashes[nombre]=hashlib.sha256(ruta.read_bytes()).hexdigest()
    if nombre in ['Santos','Barbacana']:
        retiro.update(leer(ruta.with_suffix('.json'))['sustituye_visual'])
    bpy.ops.import_scene.gltf(filepath=str(ruta))
    bpy.context.view_layer.update()
    for ob in bpy.context.scene.objects:
        if ob.type!='MESH':continue
        L=ob.data
        L.calc_loop_triangles()
        vertices=np.empty(len(L.vertices)*3,dtype=np.float32);L.vertices.foreach_get('co',vertices)
        v=np.c_[vertices.reshape((-1,3)),np.ones(len(L.vertices))]@np.asarray(ob.matrix_world).T
        f=np.empty(len(L.loop_triangles)*3,dtype=np.int32);L.loop_triangles.foreach_get('vertices',f)
        f=f.reshape((-1,3));v=v[:,:3]
        clases=clasificar(v[f],nombre)
        (despues if nombre=='Cruce' else fijo).poner(v.tolist(),f.tolist(),clases)
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def volumen(i,esc,k):
    lo,hi=cotas[i];lo=min(lo,apoyos.get(str(i),lo))
    pol=[[Vector(xy)for xy in anillo] for anillo in partes[i][1]]
    puntos=[(*xy,hi) for anillo in pol for xy in anillo];n=len(puntos)
    puntos.extend([(*xy,lo)for anillo in pol for xy in anillo])
    caras=list(tessellate_polygon(pol));inicio=0
    for anillo in pol:
        for j in range(len(anillo)):
            a=inicio+j;b=inicio+(j+1)%len(anillo)
            caras.extend([(a,b,b+n),(a,b+n,a+n)])
        inicio+=len(anillo)
    esc.poner(puntos,caras,[k]*len(caras))
for i,(_n,anillos) in enumerate(partes):
    if i in retiro:continue
    xy=np.asarray(anillos[0])
    if (xy.max(axis=0)<marcas.min(axis=0)-rango).any() or (xy.min(axis=0)>marcas.max(axis=0)+rango).any():continue
    volumen(i,fijo,'D')
for i,codigo in [(566,'U'),(570,'C')]:volumen(i,antes,codigo)
x,y=np.meshgrid(np.arange(-65.,45.1,.5),np.arange(35.,147.1,.5))
z=suelo[((152.5-y)*2).astype(int),((152.5+x)*2).astype(int)]
v=np.c_[x.ravel(),y.ravel(),z.ravel()]
n=x.shape[1];m=x.shape[0]
caras=[f for k in range(n*(m-1)) if k%n!=n-1 for f in [(k+n,k,k+n+1),(k,k+1,k+n+1)]]
fijo.poner(v.tolist(),caras,['T']*len(caras))
sin_jardin=Escenario()
sin_jardin.p=fijo.p.copy()
for tri,clase in zip(fijo.t,fijo.clases):
    if clase!='J':
        sin_jardin.t.append(tri)
        sin_jardin.clases.append(clase)
for esc in [antes,despues,fijo,sin_jardin]:esc.cerrar()
def compactar(seq):
    return ''.join(k+str(len(list(g)))for k,g in itertools.groupby(seq))
def medir(m,direccion):
    centro=ubicacion(m)
    dx,dy=direccion*(ubicacion(m+.90)-ubicacion(m-.90))
    az=math.atan2(dy,dx)
    O=Vector((*centro,float(piso(*centro))+ojo))
    H=Vector((math.cos(az),math.sin(az),0))
    V=Vector((H.y,-H.x,0))
    f=.5*alto/math.tan(math.radians(fov/2))
    vistos=[[],[]];tapado={'X':0,'Y':0}
    for j in range(alto):
        fila=f*H+Vector((0,0,(alto-1)*.5-j))
        for i in range(anch):
            w=(fila+(i-(anch-1)*.5)*V).normalized()
            a,b,k,d=fijo.bvh.ray_cast(O,w,rango)
            cod=fijo.clases[k] if k is not None else 'L'
            if cod=='J':
                _,_,i2,d2=sin_jardin.bvh.ray_cast(O,w,rango)
                if i2 is not None and sin_jardin.clases[i2] in tapado:
                    _,_,i3,d3=despues.bvh.ray_cast(O,w,d2)
                    if i3 is None:tapado[sin_jardin.clases[i2]]+=1
            for salida,esc in zip(vistos,[antes,despues]):
                _,_,idx,dist=esc.bvh.ray_cast(O,w,d if d is not None else rango)
                salida.append(esc.clases[idx] if idx is not None else cod)
    return dict(p=[round(t,3)for t in O],tapado=tapado,az=round((90-math.degrees(az))%360,2),
        antes=compactar(vistos[0]),despues=compactar(vistos[1]))
salida={'ancho':anch,'alto':alto,'fov':fov,'ojo':ojo,'rango':rango,'hashes':hashes,'vistas':[]}
for tramo,estaciones in estaciones_de_paso():
    for m in estaciones:
        salida['vistas'].append(dict(m=round(float(m),3),tramo=tramo,ida=medir(m,1),vuelta=medir(m,-1)))
print('Estaciones y rayos en cada escenario',len(salida['vistas']),len(salida['vistas'])*anch*alto*2)
(raiz/'Paso_azogue.js').write_text('// Generado por rayos_azogue.py en Blender.\nconst datos='+json.dumps(salida,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8')
