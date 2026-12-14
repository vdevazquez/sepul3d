"""Superficies continuas apoyadas sobre una triangulación ya existente.
Las intersecciones conservan las aristas que definen el relieve. El origen,
los ejes locales y el resguardo gráfico los elige quien llama al método.
"""
import numpy as np
from shapely import STRtree,Polygon,constrained_delaunay_triangles
from collections import Counter

def proyeccion(T,aLocal):

    q=np.asarray(T['puntos']);Q=np.c_[aLocal(q),q[:,2]]
    t=Q[np.asarray(T['caras'])]
    T=[Polygon(r[:,:2])for r in t]
    I=STRtree(T)
    def proj(P,z):
        vertices={};caras=[]
        def indice(x,y,c):
            k=tuple(np.round([x,y],6))
            v=c[0]*x+c[1]*y+c[2]+z
            if k not in vertices:vertices[k]=[len(vertices),float(v)]
            j,h=vertices[k]
            assert abs(v-h)<.00001
            return j
        area=0
        for id in sorted(I.query(P)):
            cut=P.intersection(T[id])
            if cut.area<1e-8:continue
            u=t[id]
            c=np.linalg.solve(np.c_[u[:,:2],np.ones(3)],u[:,2])
            for tri in constrained_delaunay_triangles(cut).geoms:
                if tri.area<1e-8:continue
                l=[indice(*p,c)for p in list(tri.exterior.coords)[:3]]
                assert len(set(l))==3
                caras.append(l if tri.exterior.is_ccw else l[::-1])
                area+=tri.area
        assert abs(area-P.area)<1.e-5,(area,P.area)
        E=Counter((a,b)for f in caras for a,b in zip(f,f[1:]+f[:1]))
        assert max(E.values())==1
        borde=[(a,b)for a,b in E if (b,a)not in E]
        assert len(set(a for a,b in borde))==len(borde)
        pts=np.array([(*k,v[1])for k,v in vertices.items()])
        longitud=sum(np.linalg.norm(pts[a,:2]-pts[b,:2])for a,b in borde)
        assert abs(longitud-P.length)<.001
        print(len(pts),len(caras),len(borde),area,flush=True)
        return dict(puntos=pts.round(6).tolist(),caras=caras,borde=borde,superficie_en_planta=round(area,5))
    return proj
