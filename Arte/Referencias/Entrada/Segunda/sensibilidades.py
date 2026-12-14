"""Otros anchos de transición frente al observado en Ensayo.json. No se actualizan los vértices de la propuesta."""
from ensayo import *
def comparar(q,n):
    a,e=reaccion(q)
    b=bloquear(n)
    base=leer(carpeta/'Ensayo.json')
    dx=base['parametros']['ajuste_vertical_m']
    salida=dict(credito=base['credito'],control=base['control'],variantes=[])
    for ancho in (.85,1.15,1.4,1.6,1.9,2.2,None):
        s=resolver(a,b,dx,taper=ancho)
        hh,p=retirar(a,b,dx,taper=ancho)
        ij=np.argwhere(abs(s-suelo)>1.e-7)
        c=pendientes_reales(ij)
        d=sh.distance(sh.points(xy(ij)),sh.MultiPoint(a[:,:2]).convex_hull)
        z=(s-suelo)[tuple(ij.T)]
        w=relieve(vial(-53,-35),s)
        w2=relieve(vial(-49.6,-37.25),s)
        dato=dict(ancho_m=ancho,nodos=len(ij),maximo_fuera_m=red(z[d>0].max()),porcentaje_volumen_fuera=red(100*sum(z[d>0])/sum(z)),
            ajuste=balance(tri(a,s)-a[:,2]-dx),retirada=balance(hh-a[:,2]-dx),vial=w,central=w2,
            otras_clases=balance(tri(e,s)-e[:,2]-dx),todas_las_caras=campo(c,s))
        if ancho is None:
            assert dato['retirada']==base['muestra']['retirada_en_bloques']
            dato['distancias_al_perimetro']=[]
            for i,j in zip([0,.25,.5,.75,1,1.25,1.5,2],[.25,.5,.75,1,1.25,1.5,2,3]):
                t=(d>i)&(d<=j)
                if t.any():
                    dato['distancias_al_perimetro'].append(dict(d_min_max_m=[i,j],n=int(t.sum()),
                     p05_p50_p95_m=percentiles(z[t]),maximo_m=red(max(z[t]))))
        salida['variantes'].append(dato)
    return salida
if __name__=='__main__':
    r=comparar(leerq(sys.argv[1:]),n25())
    (carpeta/'Transiciones.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
