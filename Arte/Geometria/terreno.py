"""Malla única del estudio. Usa el relieve de 2025 y conecta su borde al MDT05 sin recortar el ámbito."""
from pathlib import Path
import numpy as np,json,hashlib
root=Path(__file__).parent.resolve()
def read(p):return json.loads(Path(p).read_text(encoding="utf-8"))
from recortes import stairs as steps
def terrain(edgefile=None):
    path=root.parent/'Nube'/'suelo2025.json'
    high=np.asarray(read(path))
    low=np.asarray(read(root.parents[1]/'BaseOriginal'/'Base_Sepulveda'/'MDT05.json'))-900
    assert high.shape==(611,611) and low.shape==(300,300)
    index=np.full((300,300),-1,dtype=np.int32)
    I,J=np.indices(index.shape)
    valid=(I<119)|(I>180)|(J<119)|(J>180)
    index[valid]=np.arange(valid.sum())+high.size
    fine=np.arange(high.size,dtype=np.int32).reshape(high.shape)
    index[119:181,119:181]=fine[::10,::10]
    outer=np.stack((J[valid]*5-747.5,747.5-I[valid]*5,low[valid]),axis=1)
    i,j=np.indices(fine.shape)
    inner=np.stack((j.ravel()*.5-152.5,152.5-i.ravel()*.5,high.ravel()),axis=1)
    vertices=np.concatenate((inner,outer),axis=0).astype(np.float32)
    def quadgrid(M,filter0):
        a,b,c,d=M[:-1,:-1][filter0],M[1:,:-1][filter0],M[1:,1:][filter0],M[:-1,1:][filter0]
        return np.vstack([np.c_[a,b,d],np.c_[b,c,d]])
    finekeep=np.ones((610,610),dtype=bool)
    edgefile=edgefile or root.parent/'Nube'/'Borde.json'
    patch=read(edgefile) if edgefile.exists() else None
    if patch:
        a,b=np.array(patch['celdas'],dtype=int).T
        finekeep[a,b]=False
    doorsteps=[(tag,path,read(path))for tag,path in steps.items()if path.exists()]
    for _,_,doorstep in doorsteps:
        a,b=np.array(doorstep['celdas'],dtype=int).T
        assert np.all(finekeep[a,b])
        finekeep[a,b]=False
    finefaces=quadgrid(fine,finekeep)
    I,J=I[:-1,:-1],J[:-1,:-1]
    sel=(J<119)|(J>=180)|(I<119)|(I>=180)
    sel[118,119:180]=False;sel[180,119:180]=False
    sel[119:180,118]=False;sel[119:180,180]=False
    coarsefaces=quadgrid(index,sel)
    seam=[]
    def fan(edge,a,b):
        seam.extend((a,u,v) for u,v in zip(edge,edge[1:]))
        seam.append((a,edge[-1],b))
    for k in range(61):
        l=119+k;s=slice(k*10,k*10+11)
        fan(fine[0,s],index[118,l],index[118,l+1])
        fan(fine[-1,s][::-1],index[181,l+1],index[181,l])
        fan(fine[s,0][::-1],index[l+1,118],index[l,118])
        fan(fine[s,-1],index[l,181],index[l+1,181])
    faces=np.vstack([finefaces,coarsefaces,np.asarray(seam,dtype=np.int32)])
    mats=np.zeros(len(faces),dtype=np.int32)
    stepchecks={}
    for tag,stepfile,doorstep in doorsteps:
        extra=[];mapping=[];shared=[];changed=[]
        cells=set(tuple(k)for k in doorstep['celdas'])
        for x,y,z in doorstep['vertices']:
            i=round((152.5-y)*2);j=round((x+152.5)*2)
            v=fine[i,j]
            if max(abs(x-vertices[v,0]),abs(y-vertices[v,1]))<1e-7:
                if abs(float(vertices[v,2])-z)>=1.e-5:
                    # Solo se permite cambiar una cota original si las cuatro
                    # celdas que la comparten pertenecen a la misma pieza.
                    limites={'desembarco':(-.027,.056),'pretil':(-.405,1.132),
                             '0551':(-.069,.096),'perfil_2':(-.040,.036),'0583':(-1.32,-.193),'0591':(-1.537,-.035),
                             'levante':(-.804,-.001),'0571':(-1.135,1.734),'0556':(-.991,-.182),
                             '0762':(0.,.519)}
                    assert tag in limites and all((i+u,j+w) in cells for u in (-1,0)for w in (-1,0))
                    dz=z-float(high[i,j])
                    assert limites[tag][0]<dz<limites[tag][1],(tag,i,j,dz)
                    vertices[v,2]=z
                    changed.append(dz)
                mapping.append(v);shared.append(v)
            else:
                mapping.append(len(vertices)+len(extra));extra.append((x,y,z))
        triangles=np.array(doorstep['triangulos'],dtype=np.int32)
        new=np.array(mapping,dtype=np.int32)[triangles[:,:3]]
        vertices=np.vstack([vertices,np.asarray(extra,dtype=np.float32).reshape(-1,3)])
        faces=np.vstack([faces,new])
        mats=np.r_[mats,triangles[:,3]]
        q=vertices[new].astype(float)
        cross=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
        assert np.all(cross[:,2]>0)
        stepchecks["pie_"+tag]={'sha256':hashlib.sha256(stepfile.read_bytes()).hexdigest(),
            'celdas_excluidas':len(doorstep['celdas']),'vertices_reutilizados':len(shared),
            'vertices_añadidos':len(extra),'triangulos':len(new),'actualizados_solo_interiores':len(changed),
            'intervalo_diferencias_m':[round(min(changed,default=0),7),round(max(changed,default=0),7)],
            'minimo_componente_Z_normalizada':round(float((cross[:,2]/np.linalg.norm(cross,axis=1)).min()),8),
            'area_horizontal_m2':round(float(cross[:,2].sum()*.5),6)}
    checks=None
    if patch:
        # Conservar una sola copia de cada vértice de borde. Descartar los vértices
        # de la rejilla sustituida que han quedado sin incidencia en la superficie.
        used=np.zeros(len(vertices),dtype=bool);used[faces.ravel()]=True
        extra=[];mapping=[];shared=[]
        for x,y,z in patch['vertices']:
            i=round((152.5-y)*2);j=round((x+152.5)*2)
            v=fine[i,j]
            if used[v] and max(abs(x-vertices[v,0]),abs(y-vertices[v,1]))<1e-5:
                assert abs(float(vertices[v,2])-z)<1e-5
                mapping.append(v);shared.append(v)
            else:
                mapping.append(len(vertices)+len(extra));extra.append((x,y,z))
        assert len(shared)==patch['control']['borde_compartido']
        triangles=np.array(patch['triangulos'],dtype=np.int32)
        new=np.array(mapping,dtype=np.int32)[triangles[:,:3]]
        vertices=np.vstack([vertices,np.asarray(extra,dtype=np.float32).reshape(-1,3)])
        faces=np.vstack([faces,new])
        mats=np.r_[mats,triangles[:,3]]
        keep=np.r_[used,np.ones(len(extra),dtype=bool)]
        newIDs=np.cumsum(keep,dtype=np.int32)-1
        faces=newIDs[faces];vertices=vertices[keep]
        q=vertices[faces[-len(new):]].astype(float)
        cross=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
        assert np.all(cross[:,2]>0)
        # Comprobar la separación horizontal de la huella vecina tras convertir a float32.
        # Distancia entre dos polilíneas cerradas a partir de las perpendicularidades válidas.
        P=vertices[newIDs[shared],:2].astype(float)
        h=read(root.parents[1]/'BaseOriginal'/'Base_Sepulveda'/'Volumenes_Catastro.json')[585]
        Q=np.array(h[1][0],dtype=float)
        def minimum(p,q):
            a=p[:,None,:]-q[None,:,:]
            b=np.roll(q,-1,axis=0)-q
            frac=np.clip((a*b[None,:,:]).sum(axis=2)/(b*b).sum(axis=1),0,1)
            return float(np.linalg.norm(a-frac[:,:,None]*b[None,:,:],axis=2).min())
        d585=min(minimum(P,Q),minimum(Q,P))
        assert abs(d585-patch['control']['minimo_distancia_recorte_0585_m'])<1e-4
        checks={'sha256_borde':hashlib.sha256(edgefile.read_bytes()).hexdigest(),'celdas_excluidas':len(patch['celdas']),
            'vertices_reutilizados':len(shared),'triangulos':len(new),'caras_por_material':np.bincount(triangles[:,3]).tolist(),
            'minimo_componente_Z_normalizada':round(float((cross[:,2]/np.linalg.norm(cross,axis=1)).min()),8),
            'area_horizontal_m2':round(float(cross[:,2].sum()*.5),6),'distancia_pieza_0585_m':round(d585,6)}
    assert faces.min()==0 and faces.max()==len(vertices)-1 and len(faces)==2*len(vertices)-2-4*299
    # Verificación de bordes compartidos, orientación y área proyectada.
    n=len(vertices)
    ids=np.concatenate([faces[:,k].astype(np.int64)*n+faces[:,(k+1)%3] for k in range(3)])
    assert np.unique(ids).size==len(ids)
    missing=np.setdiff1d(ids,(ids%n)*n+(ids//n),assume_unique=True)
    assert len(missing)==4*299 and np.all(abs(vertices[missing//n,:2]).max(axis=1)==747.5)
    z=vertices[faces,:2].astype(float);h=z[:,1]-z[:,0];v=z[:,2]-z[:,0]
    area=.5*(h[:,0]*v[:,1]-h[:,1]*v[:,0]);assert np.min(area)>0 and abs(area.sum(dtype=np.float64)-1495**2)<1e-5
    i,j=np.indices(high.shape);edge=(i==0)|(j==0)|(i==610)|(j==610)
    x,y=j[edge]/10+119,i[edge]/10+119
    a,b=y.astype(int),x.astype(int);u,v=y-a,x-b
    test=(1-u)*((1-v)*low[a,b]+v*low[a,b+1])+u*((1-v)*low[a+1,b]+v*low[a+1,b+1])
    maximum=float(np.max(abs(test-high[edge])))
    assert maximum<.006
    meta={'sha256_suelo_2025':hashlib.sha256(path.read_bytes()).hexdigest(),'vertices':len(vertices),'triangulos':len(faces),
        'interior_2025':len(finefaces),'exterior_MDT05':len(coarsefaces),'enlace':len(seam),
        'aristas_sin_pareja_exclusivamente_perimetro_externo':len(missing),'desviacion_maxima_borde_m':round(maximum,7),'area_proyectada_m2':float(area.sum(dtype=np.float64))}
    meta['rotura_barbacana']=checks
    meta.update(stepchecks)
    return vertices,faces,meta,mats
def presentacion(V,F,meta,labels):
    """Separa las caras en conflicto después de controlar la superficie completa."""
    jobs=[]
    for tag,study in [('0566',root.parent/'Referencias'/'Cruce_ensayo.glb'),('0585',root/'Remate_ensayo.glb')]:
        path=root.parent/'Nube'/('bajo'+tag+'.json')
        if path.exists() and study.exists():
            jobs.append((tag,path,read(path)))
    if not jobs:return V,F,labels,None
    original=[i for _,_,data in jobs for i in list(data['indices'])+[q['indice']for q in data['cortes']]]
    assert len(set(original))==len(original)
    # La ordenación interna agrupa por lado y después por celda. La tabla
    # de entrada intercala los lados y cuenta todas las celdas del parche.
    exists=np.ones((610,610),dtype=bool)
    for r,c in read(root.parent/'Nube'/'Borde.json')['celdas']:exists[r,c]=False
    for tag,path in steps.items():
        if meta.get('pie_'+tag):
            for r,c in read(path)['celdas']:exists[r,c]=False
    cells=np.flatnonzero(exists)
    ids=np.r_[2*cells,2*cells+1]
    assert len(ids)==meta['interior_2025']
    src=np.full(2*610*610,-1,dtype=int)
    src[ids]=np.arange(len(ids))
    removed=src[original]
    assert np.min(removed)>=0 and not np.any(labels[removed])
    backup_ids,local=np.unique(F[removed].ravel(),return_inverse=True)
    backup=(V[backup_ids],local.reshape((-1,3)))
    matched={tuple(V[k]):int(k)for k in backup_ids}
    extra=[];pieces=[];err=[]
    def index(point):
        key=tuple(np.array(point,dtype=np.float32))
        if key not in matched:
            matched[key]=len(V)+len(extra)
            extra.append(key)
        return matched[key]
    for tag,path,data in jobs:
        start=len(pieces);area=0
        for cut in data['cortes']:
            origin=V[F[src[cut['indice']]]].astype(float)
            normal=np.cross(origin[1]-origin[0],origin[2]-origin[0])
            assert abs(normal[2]-.25)<1.e-6
            for tri in cut['triangulos']:
                q=np.array(tri,dtype=np.float32).astype(float)
                err.append(float(np.abs((q-origin[0])@normal).max()/normal[2]))
                face=[index(p)for p in tri]
                sign=np.cross(q[1]-q[0],q[2]-q[0])[2]
                assert abs(sign)>0
                area+=abs(float(sign))*.5
                pieces.append(face if sign>0 else face[::-1])
        meta['presentacion_'+tag]={'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
            'caras_enteras_ocultas':len(data['indices']),'caras_recortadas':len(data['cortes']),
            'porciones_exteriores':len(pieces)-start,'area_exterior_repuesta_m2':round(area,6),
            'area_oculta_dentro_huella_m2':round((len(data['indices'])+len(data['cortes']))*.125-area,6),
            'maximo_error_plano_exterior_m':round(max(err[start:],default=0),8)}
    assert max(err)<.00015
    keep=np.ones(len(F),dtype=bool);keep[removed]=False
    faces=np.vstack([F[keep],np.asarray(pieces,dtype=np.int32)])
    colors=np.r_[labels[keep],np.zeros(len(pieces),dtype=np.int32)]
    allpoints=np.vstack([V,np.array(extra,dtype=np.float32)])
    used=np.zeros(len(allpoints),dtype=bool);used[faces.ravel()]=True
    mapping=np.cumsum(used,dtype=np.int32)-1
    visible=allpoints[used]
    faces=mapping[faces]
    q=visible[faces[-len(pieces):],:2].astype(float)
    ref=np.linalg.det(q[:,1:,:]-q[:,0:1,:])*.5
    assert min(ref)>0
    area=float(len(removed)*.125-ref.sum())
    meta['presentacion']={'partes':[tag for tag,_,_ in jobs],'area_oculta_total_m2':round(area,6),
        'triangulos_visibles':len(faces),'triangulos_de_respaldo':len(backup[1]),
        'respaldo':'Objeto oculto con los triángulos completos de la malla física. La visual añade las porciones exteriores.'}
    return visible,faces,colors,backup
def build(bpy,target,edgefile=None,output=None):
    V,F,meta,labels=terrain(edgefile)
    V,F,labels,backup=presentacion(V,F,meta,labels)
    m=bpy.data.meshes.new('Rasante de ensayo · 2025 y MDT05')
    m.vertices.add(len(V));m.vertices.foreach_set('co',V.ravel())
    m.loops.add(3*len(F));m.loops.foreach_set('vertex_index',F.ravel())
    m.polygons.add(len(F));m.polygons.foreach_set('loop_start',np.arange(0,3*len(F),3,dtype=np.int32))
    m.polygons.foreach_set('use_smooth',np.ones(len(F),dtype=bool))
    m.update(calc_edges=True)
    assert not m.validate() and len(m.loop_triangles)==len(F)
    o=bpy.data.objects.new(m.name,m);target.objects.link(o)
    m.materials.append(bpy.data.materials['Arcilla gris · MDT05'])
    if meta['rotura_barbacana']:
        for name,color in [('Arranque estimado',(.415,.38,.34,1)),('Frente de Barbacana · material pendiente',(.448,.401,.358,1))]:
            mat=bpy.data.materials.new(name);mat.diffuse_color=color
            m.materials.append(mat)
        m.polygons.foreach_set('material_index',labels)
        # La interpolación visual de normales no altera cotas. Conservar aristas duras
        # al llegar a la calle y a la plataforma para separar los planos medidos.
        ridge=set()
        for faceid in np.flatnonzero(labels):
            for j in m.polygons[int(faceid)].loop_indices:
                k=m.loops[j].edge_index
                if k in ridge:ridge.remove(k)
                else:ridge.add(k)
        for k in ridge:m.edges[k].use_edge_sharp=True
        meta['rotura_barbacana']['aristas_de_sombreado_separadas']=len(ridge)
        m.update()
        from Barbacana.Muro.material import asignar
        meta['rotura_barbacana']['material']=asignar(o)
    o['fuente']='Suelo clase 2, vuelo 13/09/2025 y MDT05 fuera del área central. Tramo oculto bajo arco interpolado.'
    o['aviso']='No hay conteo de peldaños. La malla no delimita por sí misma calzadas o aceras.'
    if backup is not None:
        p,t=backup
        b=bpy.data.meshes.new('Rasante de control · bajo '+' y '.join(meta['presentacion']['partes']))
        b.from_pydata(p.tolist(),[],t.tolist());b.update()
        assert not b.validate() and len(b.polygons)==len(t)
        support=bpy.data.objects.new(b.name,b);target.objects.link(support)
        support.hide_render=True;support.hide_set(True)
        support['aviso']='Solo referencia interna y apoyo de pruebas de rasante. Las caras de borde se solapan parcialmente con los cortes gráficos exteriores.'
        o['máscara']='La presentación oculta solo las zonas de interferencia con las cubiertas. Se conservan patio y rasantes junto a la calle.'
    (output or root/'control_terreno.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
    return o
if __name__=='__main__':print(terrain()[2])
