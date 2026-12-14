"""Revisión geométrica de C, independiente de la evaluación a ojo de sus imágenes."""
from pathlib import Path
import math,sys,numpy as np,hashlib,json
import shapely as sh
from scipy.spatial import cKDTree
sys.dont_write_bytecode=True
from control import geom,aqui,leer,archivo,rango,triangulos,corte_vertical,distancia_superficie,geometricos,anterior
import faldones as F
def revisar(nube,detalle=False,laterales='C'):
    j=geometricos(nube,True,detalle,laterales)
    torre='D'if laterales=='E'else laterales
    nombre='Esquina_clara' if laterales=='F'else('Esquina_caliza' if detalle else 'Esquina_cubierta')
    base,bsha=triangulos(aqui/(nombre+'.glb'))
    assert bsha==leer(aqui/(nombre+'.json'))['sha256']
    prev,h=triangulos(geom/'Techos/Casco_2025.glb')
    if h!=leer(aqui/'Ajuste_542.json')['sha256_casco']:
        assert np.allclose(F.valores541()[0],leer(aqui/'Ajuste_542.json')['limite_541'],rtol=0.,atol=.00005)
    z=base[:,:,2]
    tri=base[z.min(axis=1)>87.25]
    grilla=np.meshgrid(np.arange(16.,48.,.125),np.arange(-33.5,-19.,.125))
    x,y=grilla
    i=sh.contains_xy(F.V,x,y)
    xy=np.c_[x[i],y[i]]
    sup=corte_vertical(tri,xy)
    assert np.all(np.isfinite(sup)),xy[~np.isfinite(sup)][:5]
    assert np.min(sup)>87.62598
    c,s=F.muestra(nube)
    assert len(c)==762 and len(s)==613,(len(c),len(s))
    rayos=corte_vertical(tri,s[:,:2])
    assert np.isfinite(rayos).all()
    err=rayos-s[:,2]
    d3=distancia_superficie(tri,s[:,:3])
    pos=F.D
    a,b=pos[0],pos[34];t=(b-a)/np.linalg.norm(b-a);n=np.r_[-t[1],t[0]]
    q=np.linspace(a,b,690)[1:-1]
    # Avanzar cinco milímetros por el interior de cada vuelo junto al perímetro compartido.
    CAS=corte_vertical(prev,q-n*.005)
    NUE=corte_vertical(tri,q+n*.005)
    ok=np.isfinite(CAS)&np.isfinite(NUE)
    assert ok.all(),(len(q),np.sum(ok))
    comparacion=[]
    for titulo,id,t,zz in [('Cárcel',31,0,87.961),('Cárcel',31,1,87.961),('Castillo',29,0,87.800),('Castillo',29,1,87.851)]:
        a,b=pos[id+1],pos[id];v=b-a
        u=v/np.linalg.norm(v);n=np.r_[u[1],-u[0]]
        d=.18 if id==29 else .217
        xyz=np.r_[a+t*v+d*n,zz]
        auxiliar=F.P/(('Castillo29'+torre if id==29 else 'Carcel31'+laterales)+'.glb')
        q0,h0=triangulos(auxiliar)
        radio=.06 if id==29 else .051
        # Buscar el anillo de vértices exactamente en torno al eje del canalón.
        def cara(g):
            v=g.reshape((-1,3))
            return v[np.linalg.norm(v-xyz,axis=1)<.064]
        tmp=cara(q0)
        anillo=tmp[(abs((tmp[:,:2]-xyz[:2])@u)<.00025)&(abs(np.linalg.norm(tmp-xyz,axis=1)-radio)<.00025)]
        assert len(anillo)>=6 or id==31,(id,t,len(anillo))
        comparacion.append(dict(edificio=titulo,arista=id,extremo=t,xyz_m=xyz.round(5).tolist(),vertices_anillo=int(len(anillo)),
            control_cercania_a_cubierta_m=round(float(distancia_superficie(tri,xyz[None])[0]),5)))
    techo=dict(interior_DGC=dict(paso_m=.125,rayos=len(xy),sin_superficie=int(np.sum(~np.isfinite(sup))),rango_z_m=rango(sup),altura_min_sobre_masa_base_m=round(float(np.min(sup)-87.62598),4)),
       cota_base_m=87.62598,muestras_lidar=len(s),sin_corte=int(np.sum(~np.isfinite(rayos))),error_vertical_m=rango(abs(err)),sesgo_vertical_m=round(float(np.median(err)),5),
       error_vertical_anterior_solo_masa_original_m=rango(abs(s[:,2]-87.62598)),distancia_3d_m=rango(d3),
       mayores_025_m=s[abs(err)>.25,:3].round(4).tolist(),limite_541=dict(paso_m=.01,rayos_por_lado=len(q),sin_corte=int(np.sum(~ok)),discrepancia_vertical_m=rango(abs(CAS-NUE))),
       ejes_extremos_del_canalon=comparacion)
    # La comparación de partida incluye las bandas de teja, volúmenes del
    # Castillo y la galería. Usar idéntica selección de retornos para ambos.
    resultados=[]
    zbase=leer(geom/'volumenes.json')[542][1]
    assert abs(zbase-87.62598)<.00001
    for titulo,lote in [('A',[anterior(k)for k in ['Encuentro','Carcel','Castillo']]),
         (laterales if detalle else 'C',[aqui/(nombre+'.glb'),F.P/('Carcel31'+laterales+'.glb'),F.P/('Castillo29'+torre+'.glb')])]:
        R=[]
        for obj in lote:
            p=triangulos(obj)[0]
            i=(p[:,:,2].max(axis=1)>zbase)&(p[:,:,1].min(axis=1)<-19.)&(p[:,:,0].min(axis=1)<48.)
            R.append(corte_vertical(p[i],s[:,:2]))
        visible=np.maximum(zbase,np.max(R,axis=0))
        desv=visible-s[:,2]
        resultados.append(dict(variante=titulo,observaciones=len(visible),tapa_base_expuesta=int((abs(visible-zbase)<.00001).sum()),
            queda_ante_cuerpo_alto=int((visible>=90.).sum()),error_vertical_m=rango(abs(desv)),sesgo_vertical_m=round(float(np.median(desv)),5),
            mayores_025_m=int((abs(desv)>.25).sum())))
    techo['comparacion_con_cuerpos_altos']=resultados
    return dict(esquina=j,techo=techo)
if __name__=='__main__':
    k=sys.argv[2]if len(sys.argv)>2 else 'C'
    laterales=sys.argv[3]if len(sys.argv)>3 else k
    d=revisar(archivo(Path(sys.argv[1])),k in 'DEF',laterales)
    (aqui/('Control_'+k+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(d['techo'])
    print(d['esquina']['distancias_alero'])
