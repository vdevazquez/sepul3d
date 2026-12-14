"""Anchos estimados mediante la cámara del Catastro, el perfil transversal
y la ortofoto. Los recortes son de material, no modifican las celdas del suelo.
"""
from ajuste import *
from proyeccion import proyeccion
from camaras import ejes
from relieve import evaluar
from shapely import box,Polygon
def bordillo(g):
    # Línea común de la hierba y la calle, visible en la foto de los pares.
    _,_,uv,en,_=marco('Pares')
    cam=leer(ruta/'Camaras.json')['Pares']['local']
    a,v,r,u,f=ejes('Pares',cam)
    pts=np.array([(3,364),(16,366),(63,375),(99,386),(156,401),(213,417),(262,431),(294,440),(334,449)])
    d=v+r*(pts[:,0,None]-400)/f+u*(225-pts[:,1,None])/f
    q=a+d*12
    for _ in range(25):
        h=evaluar(g,en(q))
        q+=.78*(h-q[:,2])[:,None]/d[:,2,None]*d
    return dict(pixeles=pts.tolist(),suelo_cota_uvz=q.round(4).tolist(),
        mediana_v=round(float(np.median(q[:,1])),4),dispersión_v=stats(abs(q[:,1]-np.median(q[:,1]))))
def construir(base,out=ruta):
    _,_,U,E,_=marco('Impares');_,_,V,A,_=marco('Pares')
    medir=bordillo(np.load(base/'Cotas.npy')*.01)
    g=leer(ruta/'Barrio.json')
    # Local XY único. El mismo soporte sirve para las dos fachadas.
    # Proyectar en coordenadas ENU evita cambiar el sentido del plano al alternar lado.
    proyectar=proyeccion(g,lambda q:q[:,:2])
    def lado(F):
        def rect(a,b,c,d):
            return Polygon(F([(a,b),(c,b),(c,d),(a,d)]))
        return rect
    O=lado(E);P=lado(A)
    pasos=[];jardines=[];bordes=[]
    entradas=leer(ruta/'Casas.json')['cuerpos']
    for k,H,en,ancho in [('Pares',P,A,32.36),('Impares',O,E,32.48)]:
        par=k=='Pares'
        limite=medir['mediana_v']if par else 6.07
        a,b=[entradas[k]['ejes'][i]for i in [1,4]]
        x0,x1=(1.265,1.103)if par else(1.165,1.023)
        t=.064 if par else 1.554
        if not par:pasos.append(H(.039,.057,ancho,t))
        for x,y in [(a,x0),(b,x1)]:
            pasos.append(H(x-y,t,x+y,limite))
        for i,(l,r)in enumerate([(.039,a-x0),(a+x0,b-x1),(b+x1,ancho)]):
            jardines.append(H(l,t,r,limite-.167))
            bordes.append(H(l,limite-.167,r,limite))
    calle=Polygon(np.r_[E([[-1.42,6.07],[32.427,6.07]]),A([[32.779,medir['mediana_v']],[-1.074,medir['mediana_v']]])])
    # La atribución del suelo varía bajo las copas. El acceso de piedra a las
    # puertas se mantiene continuo y el bordillo se interrumpe en cada paso.
    acera=unary_union(pasos)
    todo=[calle,acera,unary_union(jardines),unary_union(bordes)]
    for i,p in enumerate(todo):
        assert p.is_valid
        for q in todo[i+1:]:assert p.intersection(q).area<.00001
    traza=[]
    for p in [calle,acera]+jardines+bordes:
        for i in ([p]if p.geom_type=='Polygon'else p.geoms):
            traza.append(np.asarray(i.exterior.coords).round(6).tolist())
    info=dict(bordillo=medir,criterio='Se proyecta la línea del parterre de los pares en la cámara ajustada sobre el suelo de 1,25 m. Se usa una anchura semejante al otro lado por la señal de los perfiles de suelo, la ortofoto de 2023 y los claros de las copas, con menor confianza. Se estiman vías de acceso a los cuatro portales y una senda en el lado impar. Pintura, materiales y bordes, provisionales.',
         alcance='No incluye enlaces transversales ni la prolongación de la calzada más allá del recorte.',
         poligonos=traza)
    escribir(out/'Calle.json',info)
    d={}
    for nombre,m,z in zip(['calzada','pasos','jardines','bordes'],todo,[.008,.009,.012,.034]):
        d[nombre]=proyectar(m,z)
        d[nombre]['separacion']=z
    (out/'Pavimento.json').write_text(json.dumps(d,separators=(',',':'),ensure_ascii=False)+'\n',encoding='utf-8')
if __name__=='__main__':construir(Path(sys.argv[1]))
