"""Aplicar la diagonal SO–NE únicamente al suelo de estudio de los .blend individuales.
Uso opcional sobre exportaciones antiguas, con rutas .blend tras --. El GLB no incluye el suelo.
"""
from pathlib import Path
import math,bpy,sys,json
root=Path(__file__).parent.resolve()
files=[Path(t).resolve() for t in sys.argv[sys.argv.index('--')+1:]] if '--' in sys.argv else []
grid=json.loads((root.parent/'Nube'/'suelo2025.json').read_text(encoding="utf-8"))
for file in files:
    assert file.name.endswith('_ensayo.blend')
    bpy.ops.wm.open_mainfile(filepath=str(file))
    objs=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith('LiDAR 2025 · interpolación')]
    if len(objs)!=1:
        print(file.name,'sin suelo de 2025')
        continue
    mesh=objs[0].data
    n=math.isqrt(len(mesh.vertices))
    assert n*n==len(mesh.vertices) and n>2 and objs[0].matrix_world.is_identity
    def vertex(v):
        x,y,z=v.co
        assert abs(2*x-round(2*x))<.0001 and abs(2*y-round(2*y))<.0001
        return (x,y,grid[round((152.5-y)*2)][round((152.5+x)*2)])
    coords=[vertex(v)for v in mesh.vertices]
    assert coords[1][0]>coords[0][0] and coords[n][1]>coords[0][1]
    faces=[f for k in range(n*(n-1)) if k%n!=n-1 for f in [(k+n,k,k+n+1),(k,k+1,k+n+1)]]
    if all(tuple(p.vertices)==f for p,f in zip(mesh.polygons,faces)) and all(abs(v.co.z-p[2])<.0001 for v,p in zip(mesh.vertices,coords)):
        print(file.name,'ya actualizado')
        continue
    mesh.clear_geometry()
    mesh.from_pydata(coords,[],faces);mesh.update()
    assert len(mesh.polygons)==len(faces)
    for p in mesh.polygons:
        assert p.normal.z>0
        p.use_smooth=True
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(file),compress=True)
    print(file.name,n,len(faces))
