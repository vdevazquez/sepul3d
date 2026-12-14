"""Comprobación de cobertura de suelo junto al vano oriental del modelo actual.
python portal_este.py [ruta_a_la_tesela_437_4573.laz]
"""
from datos_subida import *
G=np.array(leer(ROOT/'BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json')[396][1][0])
# El vano de modelo_salvador.py está centrado a 0,515 del paño entre 5 y 4.
centro=G[5]+.515*(G[4]-G[5])
u=G[4]-G[5]
u/=np.linalg.norm(u)
n=np.array([u[1],-u[0]])

def extraer(archivo):
    import laspy
    assert sha(archivo)==leer(R/'Procedencia.json')['suelo']['sha256']
    datos=[]
    with laspy.open(archivo)as f:
        for q in f.chunk_iterator(600000):
            x=np.asarray(q.x)-437250
            y=np.asarray(q.y)-4572050
            k=(abs(x-centro[0])<6)&(abs(y-centro[1])<6)&(np.asarray(q.withheld)==0)
            k &= np.isin(q.classification,[2,3,4,5])
            v=q[k]
            datos.append(np.c_[x[k],y[k],np.asarray(v.z)-900,v.classification])
    v=np.vstack(datos).round(5)
    d,h=(v[:,:2]-centro)@n,(v[:,:2]-centro)@u
    k=(d>=0)&(d<=5)&(abs(h)<=1.80)&(v[:,2]>106)&(v[:,2]<112)
    return v[k]

def evaluar(v):
    d,h=(v[:,:2]-centro)@n,(v[:,:2]-centro)@u
    assert (d>=0).all() and (abs(h)<=1.8).all() and (d<=5).all()
    sel=v[:,3]==2
    return dict(punto_modelo_m=centro.round(6),normal_exterior=n.round(8),eje_del_pano=u.round(8),
        distancia_planta_a_F_m=round(np.linalg.norm(centro-EJE[-1]),6),
        suelo_a_menos_de_180cm=int(np.sum(sel&(d<1.8))),
        suelo_180_a_240cm=int(np.sum(sel&(d>=1.8)&(d<2.4))),
        distancia_minima_normal_a_suelo_m=round(np.min(d[sel]),6),n_total_suelo=int(sel.sum()),
        observaciones_XYZ_clase=v)

if __name__=='__main__':
    if len(sys.argv)>1:
        v=extraer(sys.argv[1])
        out=evaluar(v)
        guardar('Portal_este.json',dict(aviso='Comprobación de cobertura sobre un punto del modelo de pórtico, sin atribuir al vano precisión de levantamiento.',
            base='../../Referencias/modelo_salvador.py',pieza=396,fuente=leer(R/'Procedencia.json')['suelo'],
            ventana='De 0 a 5 m hacia afuera, a 1,80 m a cada lado. Cotas locales de 106 a 112 m. Clases 2 a 5.',
            **out))
    else:
        datos=leer(R/'Portal_este.json')
        out=evaluar(np.array(datos['observaciones_XYZ_clase']))
        for k,r in out.items():assert np.array_equal(datos[k],r),k
    print({k:v for k,v in out.items()if k!='observaciones_XYZ_clase'})
