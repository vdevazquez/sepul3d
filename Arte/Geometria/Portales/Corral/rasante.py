"""Genera el perfil local de las dos vistas de detalle. Blender 4.3.
No se exporta a GLB, el terreno general se resuelve por separado."""
def base(l,grid,q,rango,nombre='Rasante de contraste',tinte=(.33,.328,.31,1.)):
 import bpy
 reem={tuple(pair)for v in q for pair in v['celdas']}
 vv=[];t=[];ll={}
 def ind(p):
    px=tuple(round(float(a),7)for a in p[:2])
    if px in ll:
        assert abs(vv[ll[px]][2]-p[2])<.0001
        return ll[px]
    ll[px]=len(vv);vv.append(p);return len(vv)-1
 def nodo(i,j):
    return ind([j*.5-152.5,152.5-i*.5,grid[i][j]])
 for i in range(rango[0],rango[1]):
    for j in range(rango[2],rango[3]):
        if(i,j)in reem:continue
        a,b,c1,d=nodo(i,j),nodo(i+1,j),nodo(i,j+1),nodo(i+1,j+1)
        t.extend([[a,b,c1],[c1,b,d]])
 for pieza in q:
    ix=[ind(p)for p in pieza['vertices']]
    for a,b,c1,d in pieza['triangulos']:t.append([ix[a],ix[b],ix[c1]])
 mesh=bpy.data.meshes.new(nombre)
 mesh.from_pydata(vv,[],t);mesh.update()
 ob=bpy.data.objects.new(mesh.name,mesh);l.objects.link(ob)
 mat=bpy.data.materials.new('Control en gris');mat.diffuse_color=tinte;mesh.materials.append(mat)
 for f in mesh.polygons:f.use_smooth=True
 return ob
