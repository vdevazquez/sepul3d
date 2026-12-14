"""Genera recorte de relieve, perfiles y colisión. No altera el visor ni el suelo de trabajo."""
from suelo import *
def nums(v):
    return np.round(np.asarray(v),6).tolist()
def inicial():
    i,j=np.meshgrid(np.arange(381,422),np.arange(260,349),indexing='ij')
    a,b=np.array([i,j]).reshape(2,-1)
    def grid(i,j):return np.c_[(j-305)*.5,(305-i)*.5,dem[i,j]]
    v,w,g,h=grid(a,b),grid(a+1,b),grid(a,b+1),grid(a+1,b+1)
    return np.concatenate([np.stack([v,w,g],axis=1),np.stack([w,h,g],axis=1)])
def cotas_frontera(par,aux):
    F0=inicial()
    original=F0[~sh.contains(aux['region'],sh.points(F0[:,:,:2].mean(1)))]
    F=np.concatenate([original,geometrias(par)])
    pol=sh.polygons(F[:,:,:2])
    franjas=[]
    for i in range(len(P)-1):
        a=[L[i],L[i+1]]
        if i==len(P)-2:a.extend(esquina)
        franjas.append(sh.Polygon(a+[B[i+1],B[i]]))
    idx=sh.STRtree(pol)
    a,b=idx.query(franjas,predicate='intersects')
    intersect=sh.intersection(pol[b],np.asarray(franjas)[a])
    xy,k=sh.get_coordinates(intersect,return_index=True)
    t=F[b[k]]
    u=t[:,0];p=t[:,1]-u;q=t[:,2]-u;r=xy-u[:,:2]
    def det(a,b):return a[:,0]*b[:,1]-b[:,0]*a[:,1]
    val=u[:,2]+(p[:,2]*det(r,q)+q[:,2]*det(p,r))/det(p,q)
    sect=a[k]
    minimos=np.array([min(val[sect==i]) for i in range(len(franjas))])
    zs=np.minimum(np.r_[minimos[0],minimos],np.r_[minimos,minimos[-1]])-.102
    assert abs(ext.area-sum(v.area for v in franjas))<1.e-8
    assert abs(ext.area-np.sum(sh.area(intersect)))<1.e-7
    return zs,dict(intersecciones=len(k),cobertura=red(np.sum(sh.area(intersect))),minimo=red(val.min()),maximo=red(val.max()),insercion_minima=red(min(val-np.maximum(zs[sect],zs[sect+1]))),saliente_minimo=red(min(np.minimum(H[sect],H[sect+1])-val)))
def colision(zs):
    piezas=[]
    for start in range(0,len(P)-1,7):
        b=min(len(P),start+8)
        pol=np.vstack([L[start:b],esquina if b==len(P)else np.zeros((0,2)),B[start:b][::-1]])
        assert sh.Polygon(pol).is_valid
        piezas.append(dict(id='Fueros',puntos=nums(pol),Zsuperior=red(max(H[start:b])),alto=red(max(H[start:b])-min(Z[start:b])),elemento=f'Pretil · Los Fueros y Trigo · {len(piezas)+1:02d}'))
    v=sh.union_all([sh.Polygon(q['puntos'])for q in piezas])
    assert ext.symmetric_difference(v).area<.0001
    assert not sh.covers(v,pt[C2]).any()
    return piezas
def pendientes(fig,libre):
    a,b,c=fig.transpose(1,0,2)
    n=np.cross(b-a,c-a)
    assert min(n[:,2])>1e-8
    slope=np.linalg.norm(n[:,:2],axis=1)/n[:,2]
    pol=sh.polygons(fig[:,:,:2])
    k=sh.intersects(pol,libre)
    areas=np.zeros(len(pol))
    areas[k]=sh.area(sh.intersection(pol[k],libre))
    g=areas>1e-7
    return dict(area=red(areas.sum()),caras=stats(slope[g]),supera_33_m2=red(areas[slope>.33].sum()),supera_50_m2=red(areas[slope>.5].sum()),supera_100_m2=red(areas[slope>1].sum()),peor=nums(fig[(areas>1e-7)&(slope==slope[g].max())][0]))
def analisis(par,aux):
    V=geometrias(par)
    cells=par['celdas'];cont=aux['contorno']
    pols=sh.polygons(V[:,:,:2]);S=aux['region'];union=sh.union_all(pols)
    assert S.symmetric_difference(union).area<1e-7
    assert abs(S.area-sum(sh.area(pols)))<1e-7
    err=max(abs(elevacion(cont,par,True)-tri(cont,dem)))
    assert err<1e-7
    metros=sh.union_all([ext,sh.Polygon(parts[548][1][0]),sh.Polygon(parts[549][1][0])])
    obs={}
    for r in (.275,.57):
        libre=aux['calzada'].difference(metros.buffer(r))
        obs[str(r)]=dict(antes=pendientes(inicial(),libre),ensayo=pendientes(V,libre))
        assert obs[str(r)]['ensayo']['supera_33_m2']==0
    eco0=tri(XYZ[:,:2],dem)
    eco1=elevacion(XYZ[:,:2],par,True)
    assert np.max(np.abs(eco1[aux['c2']]-z[aux['c2']]))<1.e-7
    assert np.max(np.abs(eco1[C2&~aux['c2']]-eco0[C2&~aux['c2']]))==0
    residuos={}
    for nombre,mask in [('c2_recorte',aux['c2']),('calle_c2',aux['calzada_c2']),('inferior_c2',aux['fondo_c2']),('firme',apoyo),('firme_recorte',apoyo&sh.contains(S,pt)),('superiores_3_4',apoyo&sh.contains(S,pt)&~C2),('continuidad',(c==4)&apoyo&(x>5)&(x<6.5))]:
        residuos[nombre]=dict(antes=stats(eco0[mask]-z[mask]),ensayo=stats(eco1[mask]-z[mask]))
    obs['apoyo']=dict(antes=stats(tri(L,dem)-Z),ensayo=stats(elevacion(L,par)-Z))
    assert obs['apoyo']['ensayo']['minimo']>-.021
    return dict(celdas=len(cells),area=red(S.area),vertices=len(par['vertices']),caras=len(par['triangulos']),rotura=sum(t[3]for t in par['triangulos']),borde=len(cont),error_de_union=red(err),alejamiento_eje=red(S.distance(eje)),residuos=residuos,gradientes=obs)
def almacenamiento():
    par,aux=malla()
    dat=resumen()
    control=analisis(par,aux)
    zs,anclaje=cotas_frontera(par,aux)
    piezas=colision(zs)
    info=dict(version=1,crs='EPSG:25830',origen=[437250,4572050,900],sentido='Oeste a este',eje=nums(P),calle=nums(L),exterior=nums(B),esquina=nums(esquina),pk=nums(pk),z_remate=nums(H),z_calle=nums(Z),z_recorte=nums(elevacion(L,par)),z_base=nums(zs),z_original=nums(tri(L,dem)))
    agua=sh.LineString(P)
    tabla(D/'Apoyos.csv',[list(soportes[0].keys())]+[list(q.values())for q in soportes])
    tabla(D/'Pulsos.csv',[['n','x','y','z','clase','cima','frente','apoyo_calle','inferior','c2_recorte','d_cara','residuo_z_cima','suelo_original','suelo_recorte']]+[[int(i),x[i],y[i],z[i],int(c[i]),int(cima[i]),int(frente[i]),int(apoyo[i]),int(fondo[i]),int(aux['c2'][i]),red(dist[i]),red(R0[i]),red(a0),red(b0)]for i,a0,b0 in zip(range(len(eco)),tri(eco[:,:2],dem),elevacion(eco[:,:2],par))if marco[i]and(abs(e[i])<2.25 or aux['c2'][i])])
    for archivo,valor in [('PieFueros.json',par),('mobiliario_fueros.json',piezas),('Perfil.json',info)]:guardar(D/archivo,valor)
    ficheros=[D/k for k in ('base.py','vista.py','perfil.py','ajustar.py','contacto.py','perimetro.py','suelo.py','emitir.py','4573.csv','4572.csv','Perfil.json','PieFueros.json','mobiliario_fueros.json')]+[S/'Volumenes_Catastro.json',S/'Calles_OSM.json',A/'Calles/Atributos_OSM.json',N/'suelo2025.json']
    guardar(D/'Contraste.json',dict(referencias={str(p.relative_to(R)):sha(p)for p in ficheros},perfil=dat,superficie=control,anclaje=anclaje,piezas=len(piezas)))
    print(control['celdas'],control['vertices'],control['caras'],control['residuos']['firme_recorte'],anclaje,len(piezas))
if __name__=='__main__':almacenamiento()
