"""Solamente una pieza separable, con la malla de contexto del tramo de paseo.
Ejecutar con Blender 4.3.2. La variable SALIDA debe apuntar al directorio de trabajo si se desea conservar el ensayo anterior.
"""
import sys,os,json,hashlib,bisect
from pathlib import Path
R=Path(__file__).resolve().parent
S=R.parent
sys.path.insert(0,str(S.parent/'Geometria'))
import taller
assert Path(taller.__file__).resolve().parent==(S.parent/'Geometria').resolve()
taller.root=Path(os.getenv('SALIDA',R)).resolve()
taller.root.mkdir(exist_ok=True,parents=True)
from taller import *
from mathutils.bvhtree import BVHTree
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
datos=read(R/'Alineacion.json')
obra=datos['propuesta'];cols=obra['secciones'];pk=[a[0]for a in cols];ini,fin=pk[0],pk[-1];half=obra['anchura_estudio_m']/2
s,c,l=setup('El Salvador · tramo de murete bajo el jardín oriental')
s['créditos_LiDAR']=datos['fuente']
s['referencia_exterior']='https://commons.wikimedia.org/wiki/File:SepIglSalvador_21.8.2002.jpg · Pelayo2 CC BY-SA 3.0. Consulta de aspecto de la obra en 2002. Sin reproducir la fotografía.'
s['nota']='Sección provisional cortada en dos puntos de control. No son finales de muro comprobados.'
s.render.resolution_x=1440;s.render.resolution_y=810
def contexto():
    gris=bpy.data.materials.new('Control · rasante de fondo mate')
    gris.diffuse_color=col('aba295')
    grid=read(S.parent/'Nube'/'suelo2025.json')
    patches=[read(S/'Tabicas'/'Visible.json'),read(S/'Desembarco.json'),read(S/'PiePretil.json')]
    taken={tuple(i)for m in patches for i in m['celdas']}
    key={};vert=[];fac=[]
    def ident(q):
        k=tuple(round(x,5)for x in q)
        if k not in key:key[k]=len(vert);vert.append(q)
        else:assert abs(vert[key[k]][2]-q[2])<.0001
        return key[k]
    for m in patches:
        ids=[ident(p)for p in m['vertices']]
        for a,b,c0,_ in m['triangulos']:fac.append((ids[a],ids[b],ids[c0]))
    def row(i,j):return ident([.5*j-152.5,152.5-.5*i,grid[i][j]])
    for i in range(188,266):
        for j in range(164,255):
            if (i,j)in taken:continue
            a,b,c0,d=row(i,j),row(i+1,j),row(i+1,j+1),row(i,j+1)
            fac.extend([(a,b,d),(b,c0,d)])
    g=bpy.data.meshes.new('Contexto · terreno y cinco tabicas')
    g.from_pydata(vert,[],fac);g.update()
    ob=bpy.data.objects.new(g.name,g);l.objects.link(ob);g.materials.append(gris)
    return BVHTree.FromPolygons(vert,fac,all_triangles=True)
terr=contexto()
def suelo(p):
    h=terr.ray_cast(Vector((*p[:2],150.)),Vector((0,0,-1)),80)[0]
    return h.z
def muestra(at):
    j=min(len(pk)-2,max(0,bisect.bisect_right(pk,at)-1))
    a,b=cols[j:j+2];t=(at-a[0])/(b[0]-a[0])
    return [(1-t)*x+y*t for x,y in zip(a,b)]
def trans(local):
    at,d,h=local
    _,x,y,nx,ny,z,_=muestra(at)
    return Vector((x+nx*d,y+ny*d,z+h))
def enterrado(t):
    a=muestra(t)
    return a[-1]-a[-2]
ref='Apoyo bajo el jardín de El Salvador. Dos vuelos de PNOA LiDAR y vista de Pelayo2 en 2002. Sección, despiece y extremos de interpretación. Ver Alineacion.json.'
name='Margen_ensayo'
M=Model(name,(-46.,35.,104.),ref)
M.map=trans;r=M.r
medidas=[];capt=[]
for j in range((len(pk)-1)*10+1):
    t=ini+(fin-ini)*j/((len(pk)-1)*10)
    for d in (-half,-.204,0.,.204,half):
        m=trans((t,d,0));a=suelo(m);medidas.append(m.z-a)
        if abs(d)<.21:capt.append(a-m.z-enterrado(t))
assert min(capt)>.05 and min(medidas)>.33
def core(t):
    return [(t,-.201,enterrado(t)),(t,.201,enterrado(t)),(t,.201,-.107),(t,-.201,-.107)]
for a,b in zip(pk,pk[1:]):M.prism(core(a),core(b),col('877e6b'))
def losa(t):
    return [(t,-half+.012,-.127),(t,half-.012,-.127),(t,half,-.108),(t,half,-.066),(t,half-.012,-.038),(t,half-.039,-.016),(t,half-.090,.002),(t,.074,.011),(t,0,.012),(t,-.074,.011),(t,-half+.090,.002),(t,-half+.039,-.016),(t,-half+.012,-.038),(t,-half,-.066),(t,-half,-.108)]
def limites(lo,hi,a,b):
    t=lo
    while t<hi-.0001:
        end=min(hi,t+r.uniform(a,b))
        if hi-end<.53*a:end=hi
        yield t,end
        t=end
for a,b in limites(ini,fin,.68,1.05):
    tono=scale(col(r.choice(['b2a999','b1a893','a29989','ada797','b9ac98'])),r.uniform(.94,1.06))
    m=[a+.003]+[p for p in pk if a+.006<p<b-.006]+[b-.003]
    for u,v in zip(m,m[1:]):M.prism(losa(u),losa(v),tono)
def piedra(a,b,z0,z1,sig):
    mat=r.choice(['b9ac95','a49a88','b9aa91','9a9182','b8aa98','9e9284','b4a48e','aca089','c2b699','a99883'])
    co=scale(col(mat),r.uniform(.88,1.13))
    y=.006;x=.006
    des=min((b-a)*.17,.054)
    dz=min((z1-z0)*.21,.039)
    p=[(a+des*r.uniform(.45,1.4),z0+y),(b-des*.51,z0+1.45*y),(b-x,z0+dz*r.uniform(.8,1.6)),(b-x*1.37,z1-dz*.64),(b-des*.88,z1-y),(a+des*r.uniform(.4,1.8),z1-y*1.28),(a+x*1.35,z1-dz*r.uniform(.8,1.55)),(a+x,z0+dz*.72)]
    d0,d1=sig*.174,sig*r.uniform(.205,.227)
    M.plate(p,min(d0,d1),max(d0,d1),co)
for sig in [-1,1]:
    z=-.119
    while z>-.98:
        alto=r.uniform(.147,.210)
        for a,b in limites(ini,fin,.209,.494):
            if z<max(enterrado(t)for t in (a,b))+.032:continue
            if b-a>.39 and r.random()<.125:
                z2=z-.5*alto
                piedra(a,b,z2,z,sig);piedra(a,b,z-alto,z2,sig)
            else:piedra(a,b,z-alto,z,sig)
        z-=alto
vistas=read(R/'Vistas.json')
for v in reversed(vistas):
    p=v['origen']
    assert abs(p[2]-suelo(p)-1.65)<.002
    cam=camera(s,l,p,v['mira'],v['focal'])
    cam.name=v['id']+' · '+v['nombre']+' · ojo a 1,65 m'
    cam.data.clip_start=.052
    cam.data.clip_end=740.
    cam['hora_ensayo']=v['hora']
    cam['puesto_ensayo']=v['clave']
info=dict(vistas=vistas,proyecto=s.name,sustituye_visual=[],sobre_parte=[],mobiliario='Ladera/prismas_ladera.json',control='Ladera/Alineacion.json',escala_m=1,lectura_pie_camara_m=1.65,lectura_obra=ref,
    creditos=datos['fuente'],sha_control=sha(R/'Alineacion.json'),sha_prismas=sha(R/'prismas_ladera.json'),sha_acabado=sha(R/'ES01_ladera.json'),ancho_m=2*half,altura_sobre_suelo_regular_y_tabicas_m=[min(medidas),max(medidas)],pruebas=len(medidas),cierre_enterrado_min_m=min(capt),
    provisional='Solo los 14,53 m en planta respaldados en el estudio. Las dos caras de corte del tramo son límites de documentación. El terreno de contexto y sus cámaras no se exportan. No acredita paso por el jardín ni a lo largo del muro.')
write(s,M,info)
