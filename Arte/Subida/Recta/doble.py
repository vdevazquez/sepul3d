"""Triangulación libre de cantos casi paralelos. Indicador de sensibilidad geométrica."""
from perspectiva import *
def plano(cam,lect,dy=0.):
    x,y,_,_,sel,_=lect
    px=np.c_[x,y+dy][sel]
    if cam.numero==30:px=(px+.5)*15./16.-.5
    V=cam.inversa(px,10)
    r=np.c_[V,np.ones(len(V))]
    _,_,norm=np.linalg.svd(r,full_matrices=False)
    n=norm[-1]
    origen=sez(xyzse(90.,0.,107.))
    orient=sez(xyzse(90.+np.array([1.,0.,0.]),np.array([0.,1.,0.]),107.+np.array([0.,0.,1.])))-origen
    coef=orient@cam.R.T@n
    return coef,np.dot((origen-cam.o)@cam.R.T,n),rm(r@n)*cam.f
def pares(f30,f4,base=0,dy30=0.,dy4=0.):
    out=[]
    for i,xi in enumerate(cerca4):
        a,b,ep=plano(f30,lejos30[base+i],dy30);c,d,ew=plano(f4,xi,dy4)
        v=np.vstack([a,c])
        medidas=v[:,[0,2]]
        ceros,pend=-np.linalg.solve(medidas,np.c_[[b,d],v[:,1]]).T
        ang=np.degrees(np.arccos(min(1.,abs(a@c))))
        out.append([i,90.+ceros[0],107.+ceros[1],*pend,ang,np.linalg.cond(medidas),ep,ew])
    return np.array(out)
def matriz_optica(q):
    p=xyz(q.o)
    ejes=xyz(q.o+q.R)-p
    base=ejes.T*np.array([1.,-1.,-1.])
    assert abs(np.linalg.det(base)-1.)<1.e-6
    factor=16/15 if q.numero==30 else 1.
    centro=(q.c+.5)*factor-.5
    tam=[1024,1536]if q.numero==30 else [960,638]
    puntos=np.array([CIMA,*xyzse(np.array([91.,91.,90.56]),np.array([0.,1.4,1.9]),np.array([107.35,107.35,106.95])),[-60.766,52.423,109.836]])
    u=(sez(puntos)-q.o)@q.R.T
    h=u[:,:2]/u[:,2,None]
    ideal=centro+q.f*factor*h
    en_foto=proy(q,puntos)
    return dict(posicion=red(p,8),rotacion_blender=red(base,10),proyeccion='Pinhole sin distorsión radial. Los cálculos de medida sí incluyen la deformación.',
        escala=red(factor,9),tamano=tam,f_px=red(q.f*factor,7),f_mm_36_horizontal=red(q.f*factor*36./tam[0],8),radial=red(q.k,8),centro=red(centro,7),
        prueba_xyz=red(puntos,7),prueba_pinhole=red(ideal,6),prueba_distorsion=red(en_foto,6))
def principal():
    opt=leer(fuente('Perspectiva.json'))
    k=opt['lente_F4']['k']
    nominal=camara(perfiles['todos']['parametros'])
    lista={}
    for modo in ('comun','separadas','sin_2010','sin_2017'):
        cam,control=ajuste4(k,modo=modo,with_eje=True)
        if modo=='comun':c4=cam
        lista[modo]={}
        for base in (0,1):
            v=pares(nominal,cam,base)
            p=pares(nominal,cam,base,dy30=1.)-v
            q=pares(nominal,cam,base,dy4=1.)-v
            lista[modo][str(base)]=dict(resultados=red(v,6),intervalos=red(-np.diff(v[:,1:3],axis=0),6),
              cambio_s_z_1px_en_F30=red(p[:,1:3],6),cambio_s_z_1px_en_F4=red(q[:,1:3],6))
    def control(base,n):
        c30=opt['comparacion_F30'][str(n)]['offset']
        cerca4_c=opt['comparacion_F4'][str(n)]['offset']
        v=pares(nominal,c4,base,c30,cerca4_c)
        return dict(desplaza=[c30,cerca4_c],resultados=red(v,6),intervalos=red(-np.diff(v[:,1:3],axis=0),6))
    r=entorno()
    r.update(planteamiento='Ajuste de un plano de rayos por cada canto en cada foto. Se cruzan por parejas sin imponer paralelismo entre cantos, pendiente, altura, módulo ni emplazamiento de la escalera. Hipótesis 0 asocia la primera arista de 2010 a la banda clara de 2002. La 1 la asocia a la primera línea oscura.',
         columnas='Índice, S sobre el eje, Z, términos por metro de E de S y de Z, ángulo entre planos en grados, número de condición de la resolución en S y Z, errores ortogonales aproximados F30 y F4 expresados en la base de las respectivas cámaras. La cuarta arista es una extrapolación desde un tramo corto.',
         interpretacion='El cruce tiene poco ángulo. El desplazamiento de un píxel ya altera la posición de la cabecera en una fracción importante de la propia huella. Los ajustes que utilizan el desfase del modelo vuelven a introducir sus hipótesis y no son una medida independiente.',
         sin_corregir=lista,con_desplazamiento_dependiente={'9':control(1,9),'10':control(0,10)},
         camaras=dict(K30=matriz_optica(nominal),K04=matriz_optica(c4)),licencia=serie['licencia'],fotos=serie['fuentes'])
    r['fuentes']['perspectiva']=sha(fuente('Perspectiva.json'))
    escribir('Cruce.json',r)
    print(lista['comun'])
if __name__=='__main__':principal()
