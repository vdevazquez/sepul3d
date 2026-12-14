"""Efecto de los filtros de altura, intensidad y ventana sobre la anchura de ambas inflexiones."""
from bordes import *
def comparar(d,segmento):
    casos=[]
    for i,c in enumerate([(-.2,.35),(.0,.0),(.1,-.15),(-.35,.8)]):
        a=segmento.copy();a[2]+=c[0];a[3]+=c[1]
        for h in [0,5200,8500]:
            q=Franjas(d,a,filtrar=(d.w.c==2)&(d.w.h>=h)&(abs(d.dh)<.4))
            pp=q.ajustar();p,t0,err=q.radial(pp,.25,bordes=True)
            casos.append(dict(e_min=a[2],e_max=a[3],intensidad_min=h,n=len(err),promedio_centro_cambios_m=round(float(np.mean(t0)),4),
                centro_v_m=qs(q.curva(pp)),alturas_cm=(p[-4:-2]*100).round(3),radios_m=p[-2:].round(4),anchura_m=round(float(sum(p[-2:])),5),
                residuo=errors(err),limites_medianos_e_m=[round(float(np.median(t0)-p[-2]),4),round(float(np.median(t0)+p[-1]),4)]))
    return dict(casos=casos,anchuras_m=qs([p['anchura_m']for p in casos]),limites_medianos_e_m=np.quantile([p['limites_medianos_e_m']for p in casos],[0,.05,.5,.95,1],axis=0).round(4))
def explorar(d):
    sectores={
      'partida':[2.9,12.5,-1.7,1.88,.0],'teatro':[11.5,20.5,-1.20,2.4,.48],'arco':[18.,27.,-1.10,2.85,1.15],
      'llegada_plaza':[25.,32.9,-.85,3.8,1.43],'acera':[33.,39.5,-1.6,2.35,.20],'pretil':[39.,47.,-2.25,1.22,-.62],
      'primer_cambio':[46.,53.,-1.85,2.18,.16],'enlace':[66.,77.,-1.53,3.0,.62],
      'final':[85.,91.,-1.35,3.4,1.15]}
    resumen={}
    for n,z in sectores.items():
        t=Franjas(d,z,dc=3.0)
        p=t.ajustar()
        b,er=t.cuadratica();ce=t.curva(p)
        pb,ct,ebr=t.radial(p,.25,bordes=True)
        ens=[]
        for i in np.arange(z[0],z[1]-.1,1.):
            k=(t.s>=i)&(t.s<i+1)
            p0=t.ajustar(k)
            ens.append(abs(t.curva(p0)-ce))
        resumen[n]=dict(tramo=z,n=len(er),centro_v_m=qs(ce),pendientes_propuestas_pct=((p[-2]+np.array([-1.,1.])*p[-1])*100).round(2),
              ajuste=errors(t.residuos(p)),plano=errors(t.plano(1)),cuadratica=errors(er),diferencia_cuadratica_m=qs(b-ce),
              mayor_desplazamiento_sin_un_metro_m=round(float(np.max(ens)),4),cambios_cm=(pb[-4:-2]*100).round(2),
              limites_m=pb[-2:].round(3),distancia_limites_m=round(float(sum(pb[-2:])),3))
        print(n,len(er),qs(ce)[2],resumen[n]['pendientes_propuestas_pct'],np.max(abs(b-ce)).round(2),np.max(ens).round(2),resumen[n]['cambios_cm'],resumen[n]['distancia_limites_m'])
    return resumen
if __name__=='__main__':
    d=Datos(Nube(sys.argv[1]));partes={k:comparar(d,v)for k,v in TRAMOS.items()}
    for n,a in partes.items():print(n,a['anchuras_m'],a['limites_medianos_e_m'])
    res=dict(filtros=partes,exploracion=explorar(d))
    if '--guardar'in sys.argv:guardar('Robustez.json',res)
