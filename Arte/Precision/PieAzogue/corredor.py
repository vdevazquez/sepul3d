"""Cribado geométrico del corredor. Distingue caras de terreno, huellas y caras de transición."""
from proponer import *
roads={str(v[-1]):v[2]for v in leer(B/'Calles_OSM.json')}
ruta=roads['292739224']+roads['32451203'][1:]+roads['32451172'][1:]+roads['31729919'][1:6]
eje=sh.LineString(ruta)
via=sh.LineString(roads['32451172']+roads['31729919'][1:6])
banda=via.buffer(8)
plecas=[('borde',N/'Borde.json'),('0584',N/'Pie0584.json'),('0817',D.parent/'Terraza/Pie0817.json')]
talud=sh.LineString([p['pie'][:2]for p in leer(D.parent/'Barbacana/roturas.json')['secciones']if p['integrar']])
huellas={i:sh.make_valid(sh.Polygon(q[0],q[1:]))for i,(_,q) in enumerate(parts)if i!=591 and any(-65<x<100 and -80<y<150 for x,y in q[0])}
pies=[sh.Polygon(e)for e in leer(G/'azogue_pies.json')]
muros=sh.union_all([*huellas.values(),*pies]).buffer(.003)
piezas=leer(A.parent/'PrototipoWeb/contornos.json')
obstaculos=[sh.Polygon(g['puntos'])for g in piezas if 'Zinferior'not in g]+[sh.Polygon(p)for p in leer(A/'Referencias/mobiliario_museo.json')]
obstaculos.extend(sh.Polygon(g['puntos'])for g in leer(A/'Referencias/mobiliario_trigo.json'))
libre=sh.union_all([muros,talud,*obstaculos]).buffer(.275)
def caras(nuevo=False):
    xx,yy=np.meshgrid(np.arange(-22.,61.5,.5),np.arange(-21.,98.,.5))
    ij=np.stack([np.rint(305-2*yy),np.rint(305+2*xx)],-1).reshape(-1,2).astype(int)
    piezas=plecas+([('0583',D/'Pie0583.json')]if nuevo else [])
    parches={t:leer(f)for t,f in piezas}
    quitar={tuple(i)for k in parches.values()for i in k['celdas']}
    celdas=np.array([p for p in ij if tuple(p)not in quitar])
    i,j=celdas.T
    nd=lambda i,j:np.stack([(j-305)*.5,(305-i)*.5,dem[i,j]],1)
    a,b,c,d=nd(i,j),nd(i+1,j),nd(i,j+1),nd(i+1,j+1)
    tr=[np.stack([a,b,c],1),np.stack([b,d,c],1)]
    nombres=['malla']*(2*len(i));material=[0]*(2*len(i))
    for k,obj in parches.items():
        caras=np.array(obj['triangulos'])
        tr.append(np.array(obj['vertices'])[caras[:,:3]])
        nombres+=[k]*len(caras);material.extend(caras[:,3])
    return np.vstack(tr),np.array(nombres),np.array(material)
def examen(nuevo=False):
    v,n,m=caras(nuevo)
    norm=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]);assert np.min(norm[:,2])>0
    sl=np.linalg.norm(norm[:,:2],axis=1)/norm[:,2]
    filtrar=(sl>.60)
    # Radio de escrutinio. Las pendientes se calculan sobre cada cara de suelo, sin suavizar normales.
    q=sh.polygons(v[filtrar,:,:2])
    s=sl[filtrar];nom=n[filtrar];mat=m[filtrar]
    idx=np.flatnonzero(sh.intersects(q,banda))
    z=sh.intersection(q[idx],banda)
    vi=sh.difference(z,muros)
    accesible=sh.difference(vi,libre)
    area=sh.area(vi)
    conservar=(area>.000001)&(mat[idx]==0)
    pt=vi[conservar];a=accesible[conservar]
    ps=s[idx][conservar];pn=nom[idx][conservar]
    grupos=list(sh.get_parts(sh.union_all(sh.buffer(pt,.095))))
    items=[]
    for grupo in grupos:
        ids=sh.intersects(pt,grupo)
        pl=pt[ids];pac=a[ids];tr=ps[ids];nombre=pn[ids]
        total=sh.union_all(pl)
        if total.area<.002:continue
        peaton=sh.union_all(pac)
        x,y=total.centroid.coords[0]
        pk=eje.project(sh.Point(x,y));dist=via.distance(total)
        assert not peaton.is_empty or peaton.area==0
        h=sh.point_on_surface(pl[tr.argmax()])
        edificios=[k for k,g in huellas.items()if total.distance(g)<.52]
        if min(g.distance(total)for g in pies)<.52:edificios.append(591)
        items.append([red(pk),red(x),red(y),','.join(map(str,sorted(edificios))),','.join(sorted(set(nombre))),red(dist),
                      red(total.area),red(peaton.area),red(sum(sh.area(pl[tr>1.15]))),red(sum(sh.area(pac[tr>1.15]))),red(max(tr)),red(h.x),red(h.y)])
    items.sort()
    tabla('Corredor_'+('ensayo'if nuevo else 'actual')+'.csv',[['pk','x','y','proximas','malla','d_eje','area60','libre60','area115','libre115','maximo','x_cara_max','y_cara_max'],*items])
    print('ensayo',nuevo,'grupos',len(items))
    for k in items:
        if k[6]>.025:print(*k)
    return dict(pk_inicial=red(eje.length-via.length),pk_final=red(eje.length),radio_m=8,area_m2=red(banda.area),
                triangulos_por_encima_60=len(idx),caras_tipo1_excluidas=int(sum(mat[idx]!=0)),grupos=len(items),
                area_exterior_mayor60_m2=red(sum(sh.area(pt))),area_libre_mayor60_m2=red(sum(sh.area(a))),
                area_exterior_mayor115_m2=red(sum(sh.area(pt[ps>1.15]))),area_libre_mayor115_m2=red(sum(sh.area(a[ps>1.15]))))
if __name__=='__main__':guardar('Corredor.json',{'actual':examen(),'ensayo':examen(True)})
