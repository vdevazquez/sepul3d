"""Restituir la pendiente ya modelada en las caras que afloran al pie de la bóveda visual."""
from diagnostico import *
def generar():
    p=candidatas()
    ajustes=mezcla(p)
    assert np.max(abs(tri(p,dem)-ajustes['actual']))<.0055
    # Solo nudos que afectan al lado visible, alejados del corredor físico, en sombra
    # para el vuelo y con una aportación de la ladera alta de al menos tres centímetros.
    select=[]
    for i,pt in enumerate(p):
        t=dominio(*pt)
        if t.intersection(vis).area<=0 or t.intersection(fis).area>0:continue
        if t.difference(huella.buffer(.275)).area>1e-10:continue
        if ajustes['actual'][i]-ajustes['extension'][i] <=.03:continue
        select.append(i)
    xyz=[];cuadro=dem.copy()
    for i in select:
        x,y=p[i];a,b=indice(x,y);h0=dem[a,b]
        t=dominio(x,y)
        h1=round(ajustes['extension'][i],5)
        cuadro[a,b]=h1
        xyz.append(dict(i=a,j=b,x=x,y=y,antes=h0,propuesta=h1,cambio=red(h1-h0),
            **{k:red(w[i])for k,w in ajustes.items()},soporte_exterior_m2=red(t.difference(vol).area),d_paso_m=red(t.distance(fis))))
    return cuadro,xyz
def zona(cuadro):
    mod=np.argwhere(abs(cuadro-dem)>.000001)
    cells=sorted({(int(i+a),int(j+b)) for i,j in mod for a in (-1,0)for b in (-1,0)})
    for p in (N/'Pie0584.json',N/'Borde.json',D.parent/'PieAzogue/Pie0583.json'):
        assert not set(cells)&{tuple(k) for k in leer(p)['celdas']}
    union=sh.union_all([sh.box(*xy(i+1,j),*xy(i,j+1))for i,j in cells])
    assert union.geom_type=='Polygon' and union.area==.25*len(cells)
    interior=sh.covers(union,sh.points(datos[:,:2]))
    assert not np.any(interior&(datos[:,3]==2))
    assert np.max(abs(tri(c2[:,:2],cuadro)-tri(c2[:,:2],dem)))==0
    idx={};vertices=[];caras=[];aportes=[]
    def num(i,j):
        if (i,j)not in idx:
            idx[i,j]=len(vertices)
            vertices.append([*xy(i,j),cuadro[i,j]])
        return idx[i,j]
    for i,j in cells:
        a,b,c,d=num(i,j),num(i+1,j),num(i,j+1),num(i+1,j+1)
        for t in ((a,b,c),(b,d,c)):
            formas=np.array([vertices[k]for k in t]);g=sh.Polygon(formas[:,:2])
            assert abs(g.area-.125)<1.e-10
            if np.any(np.abs(tri(formas[:,:2],dem)-formas[:,2])>.000001):aportes.append(g)
            # Cortar la continuidad de normales en el interior de la edificación.
            oculto=(g.difference(vol).area<1e-8 and np.ptp(formas[:,2])>.22)
            caras.append([*t,int(oculto)])
    externos=[]
    for k,(x,y,z)in enumerate(vertices):
        if sh.distance(sh.Point(x,y),union.boundary)==0:
            assert dem[indice(x,y)]==z
            externos.append(k)
    assert len(externos)+len(mod)==len(vertices)
    afectado=sh.union_all(aportes);paso=afectado.intersection(fis)
    assert paso.is_empty
    cambio_visible=afectado.difference(vol)
    coords=sh.get_coordinates(sh.difference(aportes,vol));z=tri(coords,cuadro-dem)
    def area_libre(r):return red(afectado.difference(huella.buffer(r)).area)
    parche=dict(version=1,crs='EPSG:25830',origen=[437250,4572050,900],celdas=cells,vertices=vertices,triangulos=caras)
    info=dict(celdas=len(cells),area_m2=union.area,vertices=len(vertices),contorno=externos,caras=len(caras),ocultas=sum(t[3]for t in caras),
             nudos_interiores=int(len(mod)),clases_en_celdas={str(int(k)):int(sum(interior&(datos[:,3]==k)))for k in np.unique(datos[interior,3])},
             clase2_sin_cambio=len(c2),apoyo_mas_proximo_al_parche_m=red(sh.distance(union,sh.points(c2[:,:2])).min()),
             superficie_con_cambio_m2=red(afectado.area),superficie_visible_m2=red(cambio_visible.area),
             d_min_paso_m=red(afectado.distance(fis)),dentro_paso_m2=red(paso.area),cambio_en_centro_275_m2=area_libre(.275),
             cambio_en_centro_570_m2=area_libre(.57),max_cambio_visible_m=red(-min(z)),xy_max=coords[z.argmin()].round(6).tolist())
    return parche,info
def pavimento():
    a=leer(D/'Referencia_A01.json')
    # Los dos puntos de cada borde de colisión pasan a tres vértices visuales.
    # Se respetan los otros 16 puntos, los dos quiebros reales en la maqueta y el azimut.
    a['puntos']=a['puntos'][:6]+der.tolist()+a['puntos'][8:18]+izq[::-1].tolist()
    a['fuente']+=' Interior hasta las caras visuales de ensayo de 0591, conservando el corredor físico.'
    pol=sh.Polygon(a['puntos'])
    assert pol.is_valid and pol.exterior.is_ccw
    assert vis.difference(pol).area<1e-8 and fis.difference(pol).area<1e-8
    for b in firmes:
        if b['id']!='A01':assert sh.Polygon(b['puntos']).intersection(pol).area<1e-8
    old=sh.Polygon(leer(D/'Referencia_A01.json')['puntos'])
    return a,dict(anterior_m2=red(old.area),propuesta_m2=red(pol.area),luz_modelada_m2=red(vis.area),
        hueco_sin_acabado_antes_m2=red(vis.difference(old).area),hueco_sin_acabado_ahora_m2=red(vis.difference(pol).area),
        solape_parte_visible_m2=red(vol.intersection(pol).area),area_anterior_retirada_m2=red(old.difference(pol).area),
        area_sobre_franja_de_colision_m2=red(huella.intersection(pol).area))
def check(cuadro,parche):
    # Sección de la cara izquierda, de la entrada al museo.
    line=sh.LineString(izq);n=int(np.ceil(line.length/.002))
    l=np.linspace(0,line.length,n+1)
    pts=sh.get_coordinates(sh.line_interpolate_point(line,l))
    cols=[tri(pts,q)for q in (dem,cuadro)]
    vecinos=sh.LineString(fi)
    ref=sh.get_coordinates(sh.line_interpolate_point(vecinos,sh.line_locate_point(vecinos,sh.points(pts))))
    centro=tri(ref,dem)
    tabla(D/'Seccion.csv',[['s','x','y','referencia','ensayo','borde_colision'],*[[red(x)for x in r]for r in zip(l,pts[:,0],pts[:,1],*cols,centro)]])
    caras=np.array(parche['triangulos']);xyz=np.array(parche['vertices'])[caras[:,:3]]
    exterior=sh.difference(sh.polygons(xyz[:,:,:2]),vol)
    areas=sh.area(exterior);clas=areas>.0000001
    assert np.all(caras[clas,-1]==0)
    salida={}
    for key,h,md in zip(('referencia','ensayo'),cols,(dem,cuadro)):
        z=tri(xyz[:,:,:2].reshape(-1,2),md).reshape(-1,3)
        vv=xyz.copy();vv[:,:,2]=z
        norm=np.cross(vv[:,1]-vv[:,0],vv[:,2]-vv[:,0])
        sl=np.linalg.norm(norm[:,:2],axis=1)/norm[:,2]
        slp=np.diff(h)/np.diff(l)
        salida[key]=dict(pendiente_izquierda=stats(slp),descenso_acumulado_m=red(-sum(np.diff(h)[np.diff(h)<0])),
             max_dif_borde_m=red(np.max(abs(h-centro))),max_pendiente_triangulo_exterior=red(max(sl[clas])),
             area_sobre_60pct_m2=red(sum(areas[sl>.6])),area_sobre_115pct_m2=red(sum(areas[sl>1.15])),
             minimo_Z_izquierda_m=red(min(h)),maximo_Z_izquierda_m=red(max(h)))
    return salida
def resumen():
    cuadro,ficha=generar();parche,info=zona(cuadro);a,pav=pavimento()
    tabla(D/'Nudos.csv',[list(ficha[0]),*[list(v.values())for v in ficha]])
    guardar(D/'Pie0591.json',parche);guardar(D/'A01.json',a)
    fuentes=[D/'Pie0591.json',D/'Referencia_A01.json',D/'A01.json',D/'Boca.csv',D/'Jardin.csv',G/'azogue_pies_visuales.json',G/'azogue_pies.json',
         S/'MDT05.json',S/'Volumenes_Catastro.json',N/'suelo2025.json',N/'superficie.py']
    resumen=dict(fecha='2026-12-14',crs=parche['crs'],origen=parche['origen'],pieza=info,paño=pav,seccion=check(cuadro,parche),
         nudos=stats(np.array([r['cambio']for r in ficha])),apoyo_mas_proximo_a_nudo=red(min(r['d2']for r in ficha)),
         fuentes={str(p.relative_to(R)):sha(p)for p in fuentes})
    print(json.dumps(resumen,ensure_ascii=False,indent=1))
    guardar(D/'Contraste.json',resumen)
if __name__=='__main__':resumen()
