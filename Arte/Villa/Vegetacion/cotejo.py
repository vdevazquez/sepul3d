"""Contraste de la huella elíptica de los grupos de vegetación.
Se cuantifica la diferencia con el vuelo anterior sin calificar cada cambio
como error. La clase y el color del propio vuelo no son una visita de campo.
"""
from dosel import *
from PIL import Image,ImageDraw
def apoyo(d,pts,radio):
    t=cKDTree(pts)
    return t.query(d,k=1)[0]<=radio
def cotejo(origen,out):
    base=np.load(origen/'Muestras.npy',mmap_mode='r')
    test=base[base['reservado']==1]
    sel=(test['multiple']>0)&(test['espectro']>.25)&(test['h']>2)&(test['h']<39)
    pts=np.column_stack([test[t]for t in ('x','y')])
    ago=np.load(origen/'Historico.npy')
    previo=np.column_stack(np.where(ago)[::-1])+.5-R
    formas=np.load(origen/'Mascaras.npz')
    t=np.load(out/'Copas.npy')
    j=(t[:,1]+R).astype(int);i=(t[:,0]+R).astype(int)
    centro=t[:,:2]
    en17=apoyo(centro,previo,2.01)
    en25=apoyo(centro,pts[sel],2.01)
    fuera=~(formas['casas'][j,i]|formas['calles'][j,i]|formas['existente'][j,i])
    sombras=np.zeros_like(ago)
    copa=np.zeros((N,N),np.float32)
    for x,y,z,H,A,B,ang,f,iv,l,*resto in t:
        X=int(x+R);Y=int(y+R);r=int(np.ceil(max(A,B)+.5))
        sy,sx=slice(max(0,Y-r),min(N,Y+r+1)),slice(max(0,X-r),min(N,X+r+1))
        a=np.arange(sx.start,sx.stop)[None]+.5-R-x
        b=np.arange(sy.start,sy.stop)[:,None]+.5-R-y
        u=(a*np.cos(ang)+b*np.sin(ang))/A;v=(-a*np.sin(ang)+b*np.cos(ang))/B
        D=u*u+v*v
        sombras[sy,sx]|=D<=1.
        borde=np.floor(np.arctan2(v,u)*2/np.pi+.5).astype(int)%4
        apice=z-(H-f)*(.39*(1-np.sqrt(np.clip(1.-D,0,1)))+np.array(resto[:4])[borde]*D*.31)
        copa[sy,sx]=np.maximum(copa[sy,sx],np.where(D>1.,0.,apice))
    filas=np.where(sombras)
    centros=np.column_stack(filas[::-1])+.5-R
    vecinos=apoyo(centros,previo,2.01)
    nuevos=apoyo(centros,pts[sel],2.01)
    k=(np.abs(pts).max(axis=1)<749.99)
    val=pts[k];ii,jj=(val+R).astype(int).T
    m=sel[k]
    sup=sombras[jj,ii]
    xyz=test[k]
    porcentaje=lambda q:round(float(q.mean()*100),2)
    senal=xyz['uno']>0
    excedente=xyz['z']-copa[jj,ii]
    a=m&senal&sup
    ocup=formas['casas']|formas['calles']|formas['existente']
    disponible=m&~ocup[jj,ii]
    areas=[]
    for nombre,x,y,r in [('Recorrido',0,29,92),('La Peña',-86,511,84),('La Picota',282,-41,68),('Ribera',-510,278,132)]:
        zona=(abs(centro[:,0]-x)<r)&(abs(centro[:,1]-y)<r)
        if zona.any():areas.append(dict(zona=nombre,grupos=int(zona.sum()),con_testigo_en_2m=porcentaje(en25[zona]),con_eco_2017_en_2m=porcentaje(en17[zona])))
    info=dict(unidad='Grupos probables de copa. Las formas y troncos son aproximaciones sin identificación individual de especie ni inventario de pies.',
       semilla=128211,reserva=len(test),reserva_con_contraste_y_retorno_multiple=int(sel.sum()),grupos=len(t),choques_centro_mascara=int((~fuera).sum()),superficie_aparente_m2=int(sombras.sum()),
       centro_con_retorno_anterior_en_2m_pct=porcentaje(en17),centro_con_testigo_en_2m_pct=porcentaje(en25),area_con_retorno_anterior_en_2m_pct=porcentaje(vecinos),area_con_testigo_en_2m_pct=porcentaje(nuevos),
       cobertura_toda_reserva_pct=porcentaje(sup),cobertura_con_indicios_pct=porcentaje(sup[m]),cobertura_disponible_pct=porcentaje(sup[disponible]),
       altura_aproximada_de_grupo_m=stats(t[:,3]),retornos_iniciales_con_indicio=int(a.sum()),
       distancia_vertical_primer_eco_al_envolvente_m=stats(abs(excedente[a])),
       por_encima_del_envolvente_m=stats(np.maximum(excedente[a],0)),zonas=areas)
    escribir(out/'Cotejo.json',info)
    print(info)
    # Lámina de diagnóstico, sin ortoimagen de fondo.
    viz=np.full((N,N,3),[241,237,226],dtype='u1')
    viz[formas['calles']]=[145,119,107]
    viz[formas['casas']]=[77,70,62]
    viz[formas['existente']]=[76,194,225]
    viz[filas]=np.where(nuevos[:,None],np.where(vecinos[:,None],[44,102,72],[154,183,83]),[224,155,62])
    Image.fromarray(viz[::-1]).save(out/'Planta.png')
    np.save(out/'Sombras.npy',sombras)
if __name__=='__main__':cotejo(*map(Path,sys.argv[1:3]))
