"""Línea de apoyo en la calzada y respaldo de observación. Sin deducir la forma de la cara oculta."""
from ajustar import *
P,L,B,H=preparado()
esquina=np.array(parts[549][1][0][1::-1])
ala=sh.LineString(L);fondoL=sh.LineString(B)
ext=sh.Polygon(np.vstack([L,esquina,B[::-1]]))
C2=c==2
XYZ=eco[:,:3]
pt=sh.points(x,y)
dist=sh.distance(pt,ala)
u=sh.line_locate_point(ala,pt)
v=dist*np.where(D0>=ancho(x),1,-1)
pk=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))]
proy=np.interp(u,pk,H)
apoyo=calzada&(v>0)&(v<1.95)&(proy-z>.696)&(proy-z<1.018)&(c>=2)&(c<=4)&(x<=L[-1,0])
def estimar(a,d=.0,sel=apoyo,calcular=False):
    m=sel&(abs(u-a)<2.26)
    assert m.sum()>2,(a,m.sum())
    X=np.c_[np.ones(sum(m)),u[m]-a,v[m]-d]
    wt=np.exp(-.5*((u[m]-a)/.89)**2-.5*((v[m]-d)/.795)**2)*np.where(C2[m],1.,.65)
    wt=wt/np.sum(wt)
    w1=wt.copy()
    for _ in range(5):
        q=np.linalg.solve(X.T@(w1[:,None]*X)+np.diag([0.,.003,.033]),(w1*z[m])@X)
        w1=wt/np.sqrt(1.+((X@q-z[m])/.029)**2)
    if calcular:
      return dict(z=red(q[0]),s=red(a),n=int(sum(m)),n2=int(sum(m&C2)),clases={str(int(k)):int(sum(m&(c==k)))for k in np.unique(c[m])},longitudinal=red(q[1]),trasversal=red(q[2]),varianza=red(np.average((X@q-z[m])**2,weights=wt)),distancia_min=red(min(np.linalg.norm(X[:,1:],axis=1))),s_min=red(np.min(u[m])),s_max=red(np.max(u[m])))
    return q[0]
soportes=[estimar(a,calcular=True)for a in pk]
Z=np.array([a['z']for a in soportes])
def resumen():
    h=tri(L,dem)
    mask=(D0>0)&(~sh.contains(ext,pt))&calzada
    apoyos2=np.array([estimar(a,sel=apoyo&C2)if s['n2']>3 else np.nan for a,s in zip(pk,soportes)])
    ejes=np.array(osm['xy'][:3]);l=sh.LineString(ejes)
    seg=P[(P[:,0]<=ejes[0,0])&(P[:,0]>=ejes[-1,0])]
    xy=[*sh.get_coordinates(sh.segmentize(l,.05))]
    urb=sh.Polygon(parts[548][1][0]).union(sh.Polygon(parts[549][1][0]))
    return dict(longitud_eje=red(sh.LineString(P).length),longitud_interior=red(pk[-1]),distancia_via_m=red(ext.distance(eje)),distancia_Elvira_AN1_m=red(ext.distance(sh.Point(13.25,-45.59))),distancia_mula_AN1_m=red(ext.distance(sh.Point(2.07,-41.4))),distancia_pk0_m=red(ext.distance(sh.Point(8.72,-44.08))),
        espesor_aparente=contraste(),espesor_nominal=espesor,ancho_ajustado=stats(np.linalg.norm(L-B,axis=1)),area=red(ext.area),invasion_DGC=red(ext.intersection(urb).area),contacto_DGC=red(ext.intersection(urb).length),
        coronacion=stats(H),altura=stats(H-Z),cima_ecos=int(cima.sum()),en_banda=int(sh.covers(ext,pt[cima]).sum()),cima_distancia=stats(sh.distance(ext,pt[cima])),cima_z_residuo=stats(R0[cima]),cima_clases={str(int(k)):int(sum(cima&(c==k)))for k in np.unique(c[cima])},c2_total=int(C2.sum()),c2_dentro=int(sh.contains(ext,pt[C2]).sum()),c2_distancia_min=red(sh.distance(ext,pt[C2]).min()),c2_3_4_apoyo={str(k):int(sum(apoyo&(c==k)))for k in (2,3,4)},
        cara_intermedia=stats(dist[frente]),osm_958658351=stats(sh.distance(sh.points(xy),sh.LineString(P))),calzada_mezcla_en_planta=int(sh.covers(ext,pt[calzada]).sum()),
        cota_sobre_modelo=stats(Z-h),mayor_salto=L[(Z-h).argmax()].round(5).tolist(),cota_vs_c2_solo=stats((Z-apoyos2)[np.isfinite(apoyos2)]),respaldo_2=stats(np.array([q['n2']for q in soportes])),respaldo_total=stats(np.array([q['n']for q in soportes])),distancia_eco=stats(np.array([q['distancia_min']for q in soportes])))
if __name__=='__main__':
    res=resumen()
    print(json.dumps(res,ensure_ascii=False))
