"""Separa la banda de remate antes del camino de servicio y los controles de apoyo de las dos caras."""
from contacto_oeste import *
def numeros(v):return np.asarray(v).round(6).tolist()
def relieve():
    rangos=np.arange(-149.5,-20.5,.5)
    base=(np.interp(rangos,P[:,0],P[:,1])-.00002)*2.
    j=305+(rangos*2).astype(int)
    i=305-np.floor(base).astype(int)
    R=np.tile(j,(11,1)).ravel();Q=(i+np.arange(-5,6)[:,None]).ravel()
    def g(i,j):return np.c_[(j-305)*.5,(305-i)*.5,dem[i,j]]
    a,b,c,d=g(Q,R),g(Q+1,R),g(Q,R+1),g(Q+1,R+1)
    return np.concatenate([np.stack([a,b,c],axis=1),np.stack([b,d,c],axis=1)])
def intersectar():
    geo=relieve()
    pol=sh.polygons(geo[:,:,:2])
    caras=sh.polygons(np.stack([L[:-1],L[1:],B[1:],B[:-1]],axis=1))
    i,j=sh.STRtree(pol).query(caras,predicate='intersects')
    frag=sh.intersection(caras[i],pol[j])
    q,k=sh.get_coordinates(frag,return_index=True)
    assert abs(sum(sh.area(frag))-ext.area)<1.e-7
    h=tri(q,dem)
    bajos=np.array([min(h[i[k]==t])for t in range(len(caras))])
    zbase=np.minimum(np.r_[bajos[0],bajos],np.r_[bajos,bajos[-1]])-.11
    zbase[-1]=Datos['z_base'][0]
    suma=np.sum(sh.area(frag))
    pie=h-np.maximum(zbase[i[k]],zbase[i[k]+1])
    alzado=np.minimum(H[i[k]],H[i[k]+1])-h
    return zbase,dict(area=red(suma),n=len(k),minimo=red(h.min()),maximo=red(h.max()),insercion_min=red(pie.min()),saliente_min=red(alzado.min()))
def colision(zs):
    piezas=[]
    for inicio in range(0,len(P)-1,7):
        f=min(inicio+8,len(P))
        xy0=np.vstack([L[inicio:f],B[inicio:f][::-1]])
        superior=max(H[inicio:f])
        piezas.append(dict(id='FuerosOeste',puntos=numeros(xy0),alto=red(superior-min(zed[inicio:f])),Zsuperior=red(superior),Zinferior=red(min(zs[inicio:f])),elemento='Los Fueros · sector occidental '+str(len(piezas)+1).zfill(2)))
    v=sh.union_all([sh.Polygon(q['puntos'])for q in piezas])
    assert v.is_valid and (v.symmetric_difference(ext).area<.00019)
    assert not sh.covers(v,pt[c==2]).any()
    return piezas
def escribir():
    zs,anclaje=intersectar()
    piezas=colision(zs)
    alto_m=dict(version=1,crs='EPSG:25830',origen=[437250,4572050,900],sentido='Oeste a este. La abscisa aumenta desde la unión oriental hacia el camino.',eje=numeros(P),calle=numeros(L),exterior=numeros(B),pk=numeros(pks),z_remate=numeros(H),z_calle=numeros(Z),z_original=numeros(zed),z_base=numeros(zs))
    assert alto_m['calle'][-1]==Datos['calle'][0]and alto_m['exterior'][-1]==Datos['exterior'][0] and alto_m['z_remate'][-1]==Datos['z_remate'][0]
    guardado=sh.Polygon(np.vstack([Datos['calle'],Datos['esquina'],Datos['exterior'][::-1]]))
    assert guardado.intersection(ext).area<1.e-8
    assert abs(guardado.intersection(ext).length-math.dist(L[-1],B[-1]))<1.e-6
    distancia=sh.distance(ext,pt[cima])
    linea=sh.LineString(P)
    seccion=sh.distance(linea,pt[cima])
    urb=sh.union_all([sh.Polygon(p[1][0]).buffer(0)for p in parts if -175<p[1][0][0][0]<0 and -115<p[1][0][0][1]<-25])
    puntos_2=m&(u>=0)&(u<=pks[0])
    ok=[dict(osm=q['id'],tipo=q['etiquetas']['highway'],distancia=red(sh.LineString(q['xy']).distance(ext)))for q in leer(A/'Calles/Atributos_OSM.json')['vias']if q['id']in[1080409808,1080409809,292739206,35913295,292739255,1080409812]]
    sig=(pk>135.)&(pk<=169.)&(sep>1.7)&(sep<4.8)&(r>.28)&(r<.74)&(c>=1)&(c<=5)
    l2=np.flatnonzero(sig)[np.argmin(pk[sig])]
    l1=cima[np.argmax(pk[cima])]
    corte=dict(ultimo=numeros([x[l1],y[l1],z[l1],pk[l1]]),primero=numeros([x[l2],y[l2],z[l2],pk[l2]]),distancia_entre_ecos=red(np.linalg.norm(xy[l1]-xy[l2])),en_eje=red(pk[l2]-pk[l1]))
    assert corte['en_eje']>6.
    ab=sh.line_locate_point(linea,pt[cima])
    osml=sh.LineString(alineacion[2:])
    yosm=sh.get_coordinates(sh.segmentize(osml,.05))
    datos=dict(n=len(P),longitud=red(linea.length),interior=red(ala.length),abertura=corte,anchos_estimados=[ancho_E,ancho_W],ancho=stats(np.linalg.norm(L-B,axis=1)),altura_aparente=stats(H-zed),altura_observada=stats(H-Z),alturas_coronacion=stats(H),respaldo=stats(control[:,4]),mas_cercano=stats(control[:,3]),cota_actual_menos_ajuste=stats(zed-Z),franja_alta=dict(n=len(cima),puntos_dentro=int(sum(distancia<1.e-7)),desvio_exterior=stats(distancia),desvio_z=stats(r0[cima]),mayor_intervalo=red(max(np.diff(np.sort(ab))))),
         clases_en_coronacion={str(i):int(sum(c[cima]==i))for i in np.unique(c[cima]).astype(int)},c2_analizados=int(sum(c==2)),c2_distancia_menor=red(min(sh.distance(ext,pt[c==2]))),c2_apoyo=int(puntos_2.sum()),c2_interior=int(sum(sh.covers(ext,pt[c==2]))),anclaje=anclaje,osm=ok,osm_muro_a_centro=stats(sh.distance(linea,sh.points(yosm))),distancia_dgc=red(ext.distance(urb)),union=red(ext.intersection(guardado).length),piezas=len(piezas))
    guardar(D1/'Perfil.json',alto_m)
    guardar(D1/'mobiliario_fuerosoeste.json',piezas)
    guardar(D1/'Contraste.json',datos)
    tabla(D1/'Banda.csv',[['x','y','z','clase','pk_osm','residuo_z','distancia_fuera']]+[[x[l],y[l],z[l],int(c[l]),red(pk[l]),red(r0[l]),red(distancia[k])]for k,l in enumerate(cima)])
    tabla(D1/'Secciones.csv',[['pk','x','y','corona','calle_ajuste','calle_dem','min_distancia','n_ecos']]+[[red(pks[k]),*numeros(L[k]),red(H[k]),red(Z[k]),red(zed[k]),red(control[k,3]),int(control[k,4])]for k in range(len(H))])
    print(datos['franja_alta'],datos['osm'],datos['anclaje'],datos['distancia_dgc'],datos['abertura'])
if __name__=='__main__':escribir()
