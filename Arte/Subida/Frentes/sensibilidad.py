"""Escenarios alternativos. No altera terreno, modelo activo, colisiones ni el resto de propuestas."""
from cubiertas import *
def sensibilidad(v):
    q=v[:,:2];x,y,z,c=v[:,:4].T
    usar,bruto,vecino,_=datos(v,506)
    f6=Ajuste(506,q[usar],z[usar])
    p=M.huella(506);ext=Polygon(p);corto=Polygon(dom(506))
    dentro=contains_xy(ext,x,y)
    talon=dentro&~contains_xy(corto,x,y)
    alto=talon&(c==6)&(v[:,6]==1)
    bajo=talon&(c==2)
    s,e=se(504,2,q)
    total=contains_xy(ext.buffer(-.095),x,y)&(c==6)&(v[:,6]==1)&(z>98)&~((s>-.04)&(s<9.36)&(e>0)&(e<1.10))
    f6b=Ajuste(506,q[total],z[total])
    lugar=M.leer(R/'Formas.json')
    nodos=np.array(lugar['506']['puntos'])
    r=dict(saliente_NO_0506=dict(ensayo='Cierre de la cubierta en el perímetro completo, con la misma máscara y ajuste. Comparación de la altura extrapolada con los ecos de terreno y de la esquina vecina. Los casos con vuelo superior no implican acceso.',
           n_suelo=int(bajo.sum()),n_suelo_primer_retorno=int((bajo&(v[:,6]==1)).sum()),n_suelo_unico_retorno=int((bajo&(v[:,7]==1)).sum()),
           cubierta_si_se_incluye_m=np.quantile(f6b(q[bajo]),[0,.5,1.]).round(4),
           altura_sobre_suelo_observado_m=np.quantile(f6b(q[bajo])-z[bajo],[0,.5,1.]).round(4),
           variacion_sobre_nodos_comunes_m=stats(f6b(nodos[:,:2])-nodos[:,2]),n_eco_nuevo_ajuste=int(total.sum()-usar.sum()),
           n_primero_clase6=int(alto.sum()),exceso_primero_cota_103=int((alto&(z>103)).sum()),
           retornos_primero_clase6_xyzc=v[alto,:4].round(4),
           areas=[]))
    for delta in [-.20,-.10,.0,.10,.20]:
        a,b=p[10],p[0];t=(b-a)/np.linalg.norm(b-a);u=np.array([-t[1],t[0]])
        # Sensibilidad del corte a un desplazamiento horizontal de 10 y 20 cm.
        en=talon|((q[:,0]<-35.80)&dentro&(q[:,1]>=21.39))
        franja=en&(((q-a)@u)>delta)
        r['saliente_NO_0506']['areas'].append(dict(desplazamiento_oeste_m=delta,suelo_en_franja=int((franja&(c==2)).sum()),cubierta_superior_103_primer_retorno=int((franja&(v[:,6]==1)&(c==6)&(z>103)).sum())))
    usar,bruto,vecino,ctrl=datos(v,507)
    f7=Ajuste(507,q[usar],z[usar])
    nodos=np.array(lugar['507']['puntos'])
    ds,dt=se(507,0,q)
    sobre=bruto&(v[:,6]>1)
    idx=np.where(sobre)[0];primeros=[];pares=[]
    for i in idx:
        a=np.where((v[:,5]==v[i,5])&(v[:,6]==1))[0]
        if len(a)==1:primeros.append(int(a[0]));pares.append(i)
    assert len(primeros)==len(pares)
    delta=z[vecino]-f7(q[vecino])
    w=dict(**ctrl,medicion='Ecos de la clase 6 por encima de 98 m en la huella contraída 9,5 cm. Distancia perpendicular al encuentro con 0506 desde la arista F0507-00-000.',
           segundos_residuo_absoluto=stats(f7(q[sobre])-z[sobre]),pulsos_pareados=len(primeros),sin_primero_en_recorte_depurado=len(idx)-len(pares),
           segundos_50cm_por_debajo=int((f7(q[sobre])-z[sobre]>.50).sum()),
           diferencia_altura_primero_menos_segundo_m=(z[primeros]-z[pares]).round(3),
           franja_contacto_mas_de_30cm_por_encima=int((delta>.3).sum()),franja_contacto_mas_de_30cm_por_debajo=int((delta<-.3).sum()),
           sobre_faldon_0507=stats(delta),
           sobre_prolongacion_0506=stats(z[vecino]-f6(q[vecino])),
           compatible_con_0506_a_20cm=int((abs(z[vecino]-f6(q[vecino]))<.20).sum()),cortes=[])
    for d in [0,.45,.60,.72,.82,.95,1.10,1.3]:
        k=bruto&(v[:,6]==1)&~((ds>=0)&(dt> -d))
        f=Ajuste(507,q[k],z[k])
        w['cortes'].append(dict(distancia_m=d,n=int(k.sum()),residuo_ajuste=stats(f(q[k])-z[k]),variacion_nodos=stats(f(nodos[:,:2])-nodos[:,2])))
    r['reparto_0507']=w
    return r
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('nube',type=Path);p.add_argument('--guardar',action='store_true')
    a=p.parse_args()
    res=sensibilidad(np.load(a.nube))
    if a.guardar:write(R/'Sensibilidad.json',res)
    print(json.dumps(res,default=lambda v:v.tolist(),ensure_ascii=False))
