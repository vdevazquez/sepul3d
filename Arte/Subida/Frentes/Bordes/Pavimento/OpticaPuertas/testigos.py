"""Contraste de bandas con ecos pendientes de interpretación. Sin construir escalones."""
from lateral import extremos,restituir
from optica import ROOT,np,json
from geometria import plano,Nube,local
import sys
def cifras(x):
    x=np.asarray(x)
    if x.size==0:return None
    return np.quantile(x,[0,.5,1],axis=0).round(5).tolist()
def eco(w):
    b=plano('E');s,e=local(w.xy,*b)
    k=(s>-1.85)&(s<.51)&(e>0)&(e<2.71)&(w.z<110.5)
    a=np.column_stack([s,e,w.z,w.c,w.h,w.r,w.m,w.pulso])[k]
    a=a[np.argsort(a[:,1])]
    return a
def base(a,nombre):
    """Agrupación por vecindad espacial, cota y tipo de pulso."""
    t,e,z,c,h,r,m,p=a.T
    return a[{'A':(c==2)&(e>2.39)&(t>-.85),
              'B':(e>1.85)&(e<2.01)&(c==3),
              'C':(e>1.56)&(e<1.75)&(c==3),
              'reserva_2':(e>1.76)&(e<1.83)&(c==2),
              'reserva_3':(e>.99)&(e<1.18)&(c==3)}[nombre]]
def comprobar(a,v,ib,ic,grupos=('A','B','C')):
    """Intervalos de traslación para las tres ventanas de ecos y dos filas fotográficas.
    Únicamente se ensaya si dos cotas de nube podrían caer entre bordes visibles.
    La base A precede el primer borde. No se prolonga por el pavimento lateral.
    """
    p=np.array([f['ez']for f in v['bordes']])
    delta=[]
    for k,idx in zip(('A','B','C'),(0,ib,ic)):
        if k not in grupos:continue
        se=base(a,k)
        for s,e,z,*_ in se:
            delta.append([-99. if idx==0 else e-p[idx,0],99. if idx==6 else e-p[idx+1,0],z-p[idx,1]])
    m,b,d=np.array(delta).T
    intervalo=[float(np.max(m)),float(np.min(b))]
    error=float((d.max()-d.min())/2.)
    return dict(delta_e_admisible=intervalo,falta_e_por_extremo=max(0.,(intervalo[0]-intervalo[1])/2),
        delta_z_minimax=float((d.max()+d.min())/2),error_z=error)
def control(a,datos):
    grupos=['A','B','C','reserva_2','reserva_3']
    d={'columnas':['s','e','z','clase','intensidad','retorno','n_retornos','pulso_local'],
       'testigos':{n:base(a,n).round(5).tolist()for n in grupos}}
    vs=list(datos.values())
    tabla=[]
    for i in range(1,6):
      for j in range(i+1,7):
        filas=[comprobar(a,v,i,j)for v in vs]
        tabla.append(dict(ordinales=[i,j],error_z=cifras([r['error_z']for r in filas]),
            error_e=cifras([r['falta_e_por_extremo']for r in filas]),
            n_e_0_z_05=sum(int(r['error_z']<=.05 and r['falta_e_por_extremo']<1.e-8)for r in filas),
            n_e_05_z_05=sum(int(r['error_z']<=.05 and r['falta_e_por_extremo']<.05)for r in filas),
            n_e_10_z_10=sum(int(r['error_z']<=.10 and r['falta_e_por_extremo']<.10)for r in filas)))
    d['emparejamientos']=tabla
    detalle={}
    for nombre,v in datos.items():
        p=np.array([f['ez']for f in v['bordes']])
        r=comprobar(a,v,2,3)
        de=np.mean(r['delta_e_admisible'])
        dz=r['delta_z_minimax']
        q=p+[de,dz]
        ancho=extremos(v,de)
        cabe=[]
        for i,n in [(2,'B'),(3,'C')]:
            smin=base(a,n)[:,0].min()
            cabe.append(float(smin-ancho[i,0,0]))
        c2=base(a,'reserva_2')[0]
        porver=[dict(dist_s=s-ancho[4,0,0],delta_z=z-q[4,1])for s,e,z,*_ in base(a,'reserva_3')]
        detalle[nombre]=dict(**r,delta_e_central=de,comprobacion_e1=q[1,0],comprobacion_e6=q[6,0],
           z6=q[6,1],margen_sur=cabe,centro_alto=ancho[6,:,0].mean(),z_cerca=q[7,1],
           fuera_z2=c2[2]-q[2,1],fuera_e3=c2[1]-q[3,0],fuera_cuarta=porver,
           sin_A=comprobar(a,v,2,3,('B','C')),sin_B=comprobar(a,v,2,3,('A','C')),sin_C=comprobar(a,v,2,3,('A','B')))
    d['pareja_2_3']=detalle
    d['resumen_2_3']={k:cifras([r[k]for r in detalle.values()])for k in
       ['delta_e_central','delta_z_minimax','falta_e_por_extremo','error_z','comprobacion_e1','comprobacion_e6','z6','z_cerca','margen_sur','centro_alto','fuera_z2','fuera_e3']}
    d['sin_ajuste']={k:cifras([r[k]for r in datos.values()])for k in ['altura','fondo']}
    d['sin_ajuste']['centro_canto_alto']=cifras([extremos(v)[6,:,0].mean()for v in vs])
    d['sin_ajuste']['z_canto_alto']=cifras([v['bordes'][6]['ez'][1]for v in vs])
    return d
if __name__=='__main__':
    a=eco(Nube(sys.argv[1]))
    d=control(a,json.loads((ROOT/'Ajustes.json').read_text())['E'])
    for k in d['emparejamientos']:
        if k['n_e_10_z_10']:print(k)
    print(d['resumen_2_3'])
    if '--guardar'in sys.argv:(ROOT/'Contraste.json').write_text(json.dumps(d,indent=1)+'\n')
