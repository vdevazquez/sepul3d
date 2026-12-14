"""Prueba de intersección entre las superficies del estudio de la espadaña."""
import bpy,bmesh,sys,os,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
aqui=Path(__file__).resolve().parent
p=Path(bpy.data.filepath)
D=Vector((43.0066719,-17.8510627))
datos=[];todos=[]
for m in ('Piedra','Madera','Metal'):
    o=bpy.data.objects['Castillo_ensayo · '+m]
    mesh=o.data
    bm=bmesh.new();bm.from_mesh(mesh)
    pend=set(bm.verts)
    while pend:
        a=pend.pop();cuerpo={a};cola=[a]
        while cola:
            e=cola.pop()
            for arista in e.link_edges:
                k=arista.other_vert(e)
                if k in pend:pend.remove(k);cuerpo.add(k);cola.append(k)
        coords={v.index:v.co+o.location for v in cuerpo}
        if not all(v.z>96.34 and (v.xy-D).length<2 for v in coords.values()):continue
        ids={k:j for j,k in enumerate(sorted(coords))}
        polys=[[ids[v.index]for v in f.verts]for f in set(f for q in cuerpo for f in q.link_faces)]
        puntos=[coords[k]for k in sorted(ids)]
        tree=BVHTree.FromPolygons(puntos,polys,epsilon=.0000001)
        low=[min(v[i]for v in puntos)for i in range(3)]
        high=[max(v[i]for v in puntos)for i in range(3)]
        centro=sum(puntos,Vector())/len(puntos)
        datos.append((m,low,high,tree,centro))
    bm.free()
datos.sort(key=lambda q:(q[0],q[1],q[2]))
links={i:set()for i in range(len(datos))}
for i,(_,a,b,M,x)in enumerate(datos):
    for j,(_,c,d,K,y)in enumerate(datos[:i]):
        if any(a[k]>d[k]or c[k]>b[k] for k in range(3)):continue
        if len(M.overlap(K))>0:links[i].add(j);links[j].add(i)
piso=next(i for i,(_,a,b,_,_)in enumerate(datos) if a[2]<96.6 and b[2]>97.80)
conectado={piso}
carga=[piso]
while carga:
    i=carga.pop()
    for j in links[i]-conectado:carga.append(j);conectado.add(j)
nuevos=[dict(i=i,material=m,centro_xyz_m=list(x),z=[a[2],b[2]],enlaces=sorted(links[i]))for i,(m,a,b,_,x)in enumerate(datos)if i not in conectado]
info=dict(fichero=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),componentes=len(datos),unidos_por_caras=len(conectado),posibles_aislados=nuevos,
    criterio='Intersección de caras entre sólidos con origen en el cuerpo central de apoyo. No acredita resistencia ni estabilidad constructiva. Tolerancia numérica de 0,1 micras en BVH.')
(p.with_name('Apoyo_'+p.stem+'.json')).write_text(json.dumps(info,ensure_ascii=False,indent=1)+'\n')
print('AISLADOS',len(nuevos),'de',len(datos))
for q in nuevos[:8]:print(q)
