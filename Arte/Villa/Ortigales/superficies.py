"""Despiece del armazón y pavimentos. La triangulación de contacto es común a Blender y al navegador."""
from medidas import *
from collections import Counter
from vistas import k,camara
from pasos import interp
from scipy.optimize import least_squares
def tramo(c):
    coords=np.array(c['vertices'])
    t=np.array(c['triangulos'])[:,:3]
    fr=np.array(c['franjas'])
    # Los tipos de la tira se cuentan desde el primer segmento de cada columna.
    tabla=[('acera',[6,7,8]),('rampa',[10,11,12]),('trasdos',[9]),('interior',[13]),
            ('talud',[27]),('plataforma',[41,42,43,44,45]),('planoVado',[46])]
    piezas={}
    for nombre,grupos in tabla:
        ids=t[np.isin(fr,grupos)]
        vert,num=np.unique(ids,return_inverse=True)
        tri=num.reshape((-1,3)).tolist()
        anillo=Counter((i,j)for f in tri for i,j in zip(f,f[1:]+f[:1]))
        borde=[p for p in anillo if p[::-1]not in anillo]
        assert max(anillo.values())==1
        assert len({i for i,j in borde})==len(borde)
        piezas[nombre]=dict(puntos=coords[vert].tolist(),caras=tri,borde=borde)
    return piezas
def terreno(c):
    vertices={};caras=[]
    def k(x,y,z):
        clave=(x,y,z)
        if clave not in vertices:vertices[clave]=len(vertices)
        return vertices[clave]
    def cuad(i,j):return k(.50*j-152.5,152.5-.50*i,float(casco[i,j]))
    excepciones=set(tuple(t)for t in c['celdas'])
    z,y=np.meshgrid(np.arange(311,555),np.arange(52,281))
    U,V=uv(np.stack((z.ravel()*.5-152.25,152.25-.5*y.ravel()),1)).T
    for i,j in zip(y.ravel()[(-14<U)&(U<110)&(-29<V)&(V<22)],z.ravel()[(-14<U)&(U<110)&(-29<V)&(V<22)]):
        if (i,j)in excepciones:continue
        i,j=int(i),int(j)
        a,b,d,e=cuad(i,j),cuad(i+1,j),cuad(i+1,j+1),cuad(i,j+1)
        caras.extend([[a,b,e],[b,d,e]])
    l=[k(*v)for v in c['vertices']]
    caras.extend([[l[i],l[j],l[q]]for i,j,q,_ in c['triangulos']])
    return dict(puntos=list(vertices),caras=caras)
def linternas():
    s=leer(aqui/'Perfiles.json')
    res=[]
    # Lectura manual de los pies y remates en la perspectiva de Alfonso VI.
    for j,(x,y,t)in enumerate([(206,436,45),(678,339,164),(755,298,210)]):
        def residual(X):
            u,v=X
            nivel=interp(s,u,'acera')
            frente='talud'if j==0 else 'paso'
            return np.r_[camara(k,[[u,v,nivel]])[0]-[x,y],(v-interp(s,u,frente)+.14)*14]
        sol=least_squares(residual,[[65,-14.4],[55,-15.8],[43,-15.85]][j])
        u,v=sol.x;z=interp(s,u,'acera')
        dh=least_squares(lambda dh:camara(k,[[u,v,z+dh[0]]])[0,1]-t,[3.2]).x[0]
        res.append(dict(pie_px=[x,y],remate_y_px=t,uvz=np.round([u,v,z],5).tolist(),alto=round(dh,5),
                  desplazamiento_px=sol.fun[:2].round(2).tolist()))
    return res
def coronaciones(r):
    # La clasificación en el borde de la huella no cubre todos los remates.
    e=np.load(r/'eco3.npy');a=np.load(r/'eco18.npy')
    cub=leer(aqui/'Casas.json')['cuerpos']
    items=[]
    for etiqueta,u,v,t,w,b,d in [
        ('Ort4',62.06,-6.69,80.34,.78,1.19,1),('Ort4',50.84,-6.85,80.36,1.49,1.26,2),
        ('Ort3',39.48,-6.72,79.98,.83,1.18,1),('Ort2',35.,-7.19,77.69,.75,1.18,1),
        ('Ort2',23.68,-7.29,77.72,1.27,1.12,2),('Ort1',11.68,-7.07,77.42,1.28,1.22,2),
        ('Ort1',.29,-6.99,77.33,.75,1.15,1)]:
        def muestra(q):
            x=q[abs(q[:,0]-u)<w*.5+.17]
            x=x[(abs(x[:,1]-v)<b*.5+.17)&(abs(x[:,2]-t)<.436)]
            return dict(n=len(x),mediana_de_altura=round(float(np.median(x[:,2])),4)if len(x)else None)
        i=leer(aqui/'Casas.json')['cuerpos'][etiqueta]
        h=min(np.array(i['planos'])@[u,v,1.])
        items.append(dict(cuerpo=etiqueta,u=u,v=v,cima=t,ancho=w,fondo=b,grupos=d,apoyo=round(h,5),
                      ecos2025=muestra(e),ecos2018=muestra(a)))
    return items
def hacer(r):
    d=leer(aqui/'Calzada.json')
    s=tramo(d)
    def grabar(p,q):
        (aqui/(p+'.json')).write_text(json.dumps(q,separators=(',',':'),ensure_ascii=False)+'\n',encoding='utf-8')
    grabar('Pavimentos',s)
    # El estudio conserva el mismo suelo en Blender. Se vuelve a generar al preparar la pieza.
    grabar('Barrio',terreno(d))
    l=linternas()
    b=coronaciones(r)
    escribir(aqui/'Remates.json',dict(farolas=l,chimeneas=b,
        caracter='Farolas de la vista del Catastro con base interpretada. Los remates de cubierta se apoyan en la nube y la foto. Medidas y detalles provisionales.'))
    print('Luces',[q['uvz']for q in l])
    print('Cuerpos',[(g['ecos2025']['n'],g['ecos2018']['n'])for g in b])
if __name__=='__main__':hacer(Path(sys.argv[1]))
