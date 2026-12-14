"""Variante independiente. Límites leídos del GLB y del modelo Sur19 de referencia."""
from pies import *
def generar():
    p=np.array(lector[759][1][0][2])
    xx=np.array(lector[758][1][0][1])-p
    W=np.linalg.norm(xx);e=xx/W;n=np.array([e[1],-e[0]])
    p0=lambda x,d:(p+e*x+n*d).round(6).tolist()
    db=[]
    def rect(c,x,l,d,D,z,Z):
        db.append({'elemento':'España 19 · '+c,'puntos':[p0(x,d),p0(l,d),p0(l,D),p0(x,D)],'alto':round(Z-z,5),'Zinferior':round(z,5),'Zsuperior':round(Z,5)})
    rect('plano del muro',.002,W-.003,.004,.146,76.130,81.394)
    for i,(x,l,z,Z) in enumerate([(.198,1.218,77.247,80.973),(1.541,4.35,77.367,80.975),(4.836,6.253,77.452,80.915),(6.51,7.19,79.027,80.144)],1):
        rect('cerco '+str(i),x-.066,l+.066,.146,.248,z,Z+.106)
        if i==2:rect('reja',x-.017,l+.017,.248,.289,z,Z)
        if i==3:rect('cierre',x+.033,l-.033,.248,.269,z+.062,Z-.039)
        if i==4:rect('vidrio',x+.099,l-.099,.248,.267,Z-1.10,Z-.124)
    for i,z in enumerate([79.808,80.702],1):rect('travesaño '+str(i),1.541,4.35,.289,.318,z,z+.059)
    original=leer(D/'mobiliario_sur19.json')
    lim=sh.union_all([sh.Polygon(p['puntos'])for p in db])
    apoyo=sh.union_all([sh.Polygon(p['puntos'])for p in original[:3]])
    huellas=sh.union_all([edificios[i]for i in (758,759)])
    piezas=leer(D/'Sur19_ensayo.json')
    v=np.vstack([p for _,p,*_ in primitivas(D/'Sur19_ensayo.glb')])
    x=(v[:,:2]-p)@e;d=(v[:,:2]-p)@n;z=v[:,2]
    mask=(d>.01)&(d<.9)&(z<81.24)
    a=np.stack([x[mask],d[mask],z[mask]],axis=1)
    puntos=v[mask]
    libres=np.full(len(puntos),np.inf)
    for o in db:
        r=sh.Polygon(o['puntos'])
        dz=np.maximum(np.maximum(o['Zinferior']-puntos[:,2],puntos[:,2]-o['Zsuperior']),0)
        dr=sh.distance(sh.points(puntos[:,:2]),r)
        libres=np.minimum(libres,np.sqrt(dr**2+dz**2))
    assert max(libres)<1e-5,(max(libres),a[np.argmax(libres)])
    guardar('Cierre19.json',db)
    guardar('Medida19.json',dict(origen=p,direccion=e,exterior=n,ancho_m=round(W,6),fuente='Dimensiones del ensayo Sur19. Se preservan los tres pilares y la huella catastral. Los diez contornos adicionales envuelven la pared y sus huecos cerrados por carpintería o reja.',
        sha256_glb=sha(D/'Sur19_ensayo.glb'),sha256_geometria=sha(D/'modelo_sur19.py'),sha256_variante=sha(P/'Cierre19.json'),
        n_vertices_de_fondo=len(a),error_max_m=float(max(libres)),saliente_max_m=float(max(d[mask])),
        area_xy_m2=lim.area,cruce_0758_y_0759_m2=lim.intersection(huellas).area,distancia_a_tres_soportes_m=apoyo.distance(lim),
        proposito='Propuesta de colisión para la variante de ensayo. Cara de fondo y alturas estimadas, no validadas en campo. Para el cerramiento de reja se usa la envolvente, sus calados no son transitables.'))
    print(len(a),max(libres),lim.area,apoyo.distance(lim))
if __name__=='__main__':generar()
