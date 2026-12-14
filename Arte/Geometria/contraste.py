"""Contraste numérico del HTML y la copia de Blender. -- CARPETA_ORIGINAL"""
import bpy,json,math,base64,hashlib,sys,csv,collections
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent
S=bpy.context.scene
base=Path(sys.argv[sys.argv.index('--')+1]).resolve() if '--' in sys.argv else root.parents[1]/'BaseOriginal'
src=base/'Base_Sepulveda'
def digest(b):return hashlib.sha256(b).hexdigest()
raw=(base/'Mapa_Sepulveda.html').read_text(encoding='utf-8')
D=json.JSONDecoder().raw_decode(raw.split('const data=')[1])[0]
img=base64.b64decode(raw.split("im.src='data:image/jpeg;base64,")[1].split("'")[0])
def height(x,y):
    i,j=[min(298.9999,max(0,t)) for t in ((747.5-y)/5,(747.5+x)/5)]
    a,b=int(i),int(j)
    u,v=i-a,j-b
    m=D["dem"]
    return (1-u)*((1-v)*m[a][b]+v*m[a][b+1])+u*((1-v)*m[a+1][b]+v*m[a+1][b+1])-900
M={'version':bpy.app.version_string,'origen':S['origen_E_N_Z'],'unidad':S.unit_settings.system,'m_por_unidad':S.unit_settings.scale_length,'copia_sha256':digest(Path(bpy.data.filepath).read_bytes()),'visor_sha256':digest(raw.encode('utf-8')),'PNOA_sha256':digest(img)}
assert M['copia_sha256']==digest((src/'Sepulveda.blend').read_bytes())
for k,t in [('parts','Volumenes_Catastro'),('roads','Calles_OSM'),('dem','MDT05'),('hits','Hitos_OSM')]:
    M[t+'_visor_igual_json']=json.loads((src/(t+'.json')).read_text())==D[k]
    assert M[t+'_visor_igual_json']
assert img==(src/'PNOA.jpg').read_bytes()==bpy.data.images['PNOA.jpg'].packed_file.data
M['PNOA_identica_en_3_fuentes']=True
terrain=S.objects['Relieve 5 m'].data
assert len(terrain.vertices)==90000
M['MDT05_vertices']=len(terrain.vertices)
M['MDT05_error_max_xyz_m']=max(math.dist(v.co,(5*(i%300)-747.5,747.5-5*(i//300),D['dem'][i//300][i%300]-900)) for i,v in enumerate(terrain.vertices))
M['PNOA_uv_error_max_m']=max(math.dist((u.uv.x*1500-750,u.uv.y*1500-750),terrain.vertices[l.vertex_index].co[:2]) for l,u in zip(terrain.loops,terrain.uv_layers.active.data))
def orient(r,i):
    q=[p for j,p in enumerate(r) if p!=r[j-1]]
    if (sum(x*b-a*y for (x,y),(a,b) in zip(q,q[1:]+q[:1]))<0)==(i==0):q.reverse()
    return q
objs=sorted((o for o in S.objects if 'plantas' in o),key=lambda o:o.name)
assert len(objs)==len(D['parts'])==1123
res=[]
for idx,(o,(floors,rings)) in enumerate(zip(objs,D['parts'])):
    assert o.name.startswith(f'Parte_{idx:04d} ') and o['plantas']==floors
    pts=sum([orient(r,i) for i,r in enumerate(rings)],[])
    vv=[o.matrix_world@v.co for v in o.data.vertices]
    N=len(pts)
    assert len(vv)==2*N
    err=max(math.dist(a[:2],b) for a,b in zip(vv,pts*2))
    Z=[height(x,y) for x,y in pts]
    top=max(max(Z)+1,sum(Z)/N+3*floors)
    bottom=min(Z)-1
    ze=max(abs(v.z-z) for v,z in zip(vv,[bottom]*N+[top]*N))
    pairs=collections.Counter(tuple(e) for f in o.data.polygons for e in f.edge_keys)
    open_count=sum(q!=2 for q in pairs.values())
    wrong_normals=sum(1 for f in o.data.polygons if (all(i<N for i in f.vertices) and f.normal.z>0) or (all(i>=N for i in f.vertices) and f.normal.z<0))
    res.append([o.name[:10],floors,N,len(rings),round(err,9),round(ze,9),open_count,wrong_normals,round(min(v.z for v in vv)+900,4),round(max(v.z for v in vv)+900,4)])
with (root/'control_partes.csv').open('w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f,delimiter=';')
    w.writerow(['parte','plantas_estimadas','vertices_xy','anillos','max_error_xy_m','max_error_z_estimado_m','aristas_sin_pareja_o_multiples','tapas_normales_invertidas','base_absoluta_m','techo_estimado_absoluto_m'])
    w.writerows(res)
M.update(partes=len(res),vertices_xy=sum(a[2] for a in res),max_error_xy_m=max(a[4] for a in res),max_error_altura_estimada_m=max(a[5] for a in res),partes_con_aristas_sin_pareja_o_multiples=[a[0] for a in res if a[6]],partes_con_tapas_invertidas=[a[0] for a in res if a[7]])
roads={o['OSM']:o for o in S.objects if 'OSM' in o}
assert len(roads)==186
M['OSM_visor']=len(D['roads'])
M['OSM_curvas_blend']=len(roads)
M['OSM_puntos']=0
M['OSM_error_max_xyz_m']=0
M['OSM_no_representados']=[]
for n,t,p,B,T,id in D['roads']:
    pts=[]
    for a,b in zip(p,p[1:]):
        nn=max(1,math.ceil(math.dist(a,b)/2))
        for i in range(nn):
            x,y=[u+(v-u)*i/nn for u,v in zip(a,b)]
            if max(abs(x),abs(y))<747:pts.append((x,y,height(x,y)+.35))
    if max(map(abs,p[-1]))<747:pts.append((*p[-1],height(*p[-1])+.35))
    if B or T or len(pts)<2:
        assert id not in roads
        M['OSM_no_representados'].append([n,id,'puente' if B else 'túnel' if T else 'línea sin dos muestras interiores'])
        continue
    o=roads[id]
    line=o.data.splines[0]
    assert len(pts)==len(line.points)
    M['OSM_puntos']+=len(pts)
    M['OSM_error_max_xyz_m']=max(M['OSM_error_max_xyz_m'],max(math.dist(o.matrix_world@q.co.to_3d(),p) for q,p in zip(line.points,pts)))
markers=[o for o in S.objects if o.type=='EMPTY']
M['Hitos']=len(markers)
assert M['Hitos']==len(D['hits'])
M['Hitos_error_max_xyz_m']=max(min(math.dist(o.location,(x,y,z-880)) for o in markers if o.name.startswith(n)) for n,x,y,z in D['hits'])
assert max(M['Hitos_error_max_xyz_m'],M['OSM_error_max_xyz_m'],M['MDT05_error_max_xyz_m'],M['PNOA_uv_error_max_m'],M['max_error_xy_m'],M['max_error_altura_estimada_m'])<.001
M['tolerancia_de_transferencia_m']=.001
M['aviso']='Misma fuente. Comprueba transferencia entre ficheros, sin determinar exactitud frente a la calle.'
print(json.dumps(M,ensure_ascii=False,indent=2))
(root/'control_blender.json').write_text(json.dumps(M,ensure_ascii=False,indent=2),encoding='utf-8')
