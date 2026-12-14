"""Contraste de las cubiertas con la segunda cobertura LiDAR del CNIG.
Este vuelo no determina ningún plano ni las familias de ajuste.
"""
from ajuste import *
import laspy
def extraccion(laz):
    info=leer(ruta.parent/'Vegetacion/Historico.json')['files'][1]
    assert info['sha256']==sha(laz)
    parcelas=unary_union([huella(i)for i in ids])
    perimetro=parcelas.buffer(-.2)
    muestras=[]
    with laspy.open(laz)as src:
        for buf in src.chunk_iterator(600000):
            x=np.asarray(buf.x)-437250;y=np.asarray(buf.y)-4572050
            m=(abs(x+81)<33)&(abs(y-517)<20)&(np.asarray(buf.withheld)==0)
            m=m&(np.asarray(buf.classification)==6)
            if not m.any():continue
            pp=np.c_[x[m],y[m],np.asarray(buf.z)[m]-900]
            muestras.append(pp[contains_xy(perimetro,*pp[:,:2].T)])
    return np.concatenate(muestras)
def medir(laz,dst):
    x=extraccion(laz)
    lotes=leer(ruta/'Cubiertas.json')['cuerpos']
    tris=[];vertical=[];controles=[]
    for clave,l in lotes.items():
        d=l['malla']
        g=triangulos(d,70.)
        tris.append(g)
        p=Polygon(aGlobal(l['planta']))
        q=x[contains_xy(p,*x[:,:2].T)]
        v=validation(np.array(d['puntos']),np.array(d['tri']),q) if len(q) else np.array([])
        vertical.extend(v)
        controles.append(dict(superficie=clave,vertical=stats(v),espacial=stats(distancia3d(g,q))if len(q)else None))
    assert len(x)==len(vertical)
    t=np.concatenate(tris)
    e=distancia3d(t,x)
    q=np.argmax(e)
    r=dict(fuente='Segunda cobertura LiDAR-PNOA. Catálogo 2017, tesela 436-4574, clase 6 sin withheld a más de 20 cm dentro de la planta conjunta. Los puntos nunca se han usado para ajustar el santuario.',
       limites='La lámina se compara con otro vuelo. Las fechas, densidades, calidad de alineación y visibilidad son diferentes. La distancia espacial se calcula a una envolvente previa a los huecos y las cornisas. Ver también las distancias verticales, incluidas las fachadas.',
       sha256=sha(laz),puntos=len(x),anterior=original(x,ids),vertical_m=stats(vertical),espacial_m=stats(e),peor_espacial=x[q].round(5).tolist(),partes=controles)
    escribir(dst/'Cobertura_anterior.json',r)
    print(r['puntos'],r['anterior'],r['vertical_m'],r['espacial_m'])
if __name__=='__main__':medir(Path(sys.argv[1]),Path(sys.argv[2])if len(sys.argv)>2 else ruta)
