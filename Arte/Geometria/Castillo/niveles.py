"""Compara la banda exterior con el percentil de la planta entera, sin mezclar aleros con interiores."""
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
import sys,json,hashlib
root=Path(__file__).parent.resolve()
read=lambda p:json.loads(Path(p).read_text(encoding="utf-8"))
data=read(root/'Control.json')
z0=data['fachada']['z_local_m']
P,Q=np.array([47.35,-20.64]),np.array([50.69,-11.28])
t=(Q-P)/np.linalg.norm(Q-P);n=t[::-1]*[1,-1]
src=Path(sys.argv[1])
raw=np.load(src)
x,y,z,c=[raw[k]for k in 'xyzc']
sel=(x>31)&(x<54)&(y>-32)&(y<-3)&(z>85)
x,y,z,c=[v[sel]for v in [x,y,z,c]]
u,v=(np.c_[x,y]-P)@t,(np.c_[x,y]-P)@n
def stats(v):
    return {'n':len(v),**{k:round(float(q),5)for k,q in zip(['min','mediana','p95','max'],np.percentile(v,[0,50,95,100]))}}
def rec(m):
    return dict(z_local_m=stats(z[m]),clases={str(i):int(np.count_nonzero(c[m]==i))for i in np.unique(c[m])},uvzc=np.c_[u[m],v[m],z[m],c[m]].round(4).tolist())
before=[];after=[];arc=[]
for tower,(a,b,lower,h)in zip(data['torreones'],[(46,154,94,94.54),(8,158,96.32,96.84),(107,154,93.94,94.07)]):
    du,dv=(np.c_[x,y]-tower['XY_centro'])@t,(np.c_[x,y]-tower['XY_centro'])@n
    alpha=np.degrees(np.arctan2(dv,du))
    dr=np.hypot(du,dv)-tower['radio_m']
    broad=(alpha>=a)&(alpha<=b)&(abs(dr)<.38)
    high=broad&(z>lower)&(z<97.55)
    orig=tower['altura_ensayo_m']+z0
    q=dict(sector_grados=[a,b],ancho_a_cada_lado_m=.38,intervalo_Z_local_m=[lower,97.55],muestra=rec(broad),banda=rec(high),
           corte_previo_m=round(orig,4),cota_base_exterior_m=h,diferencia_respecto_a_corte_previo_m=stats(abs(z[high]-orig)),diferencia_respecto_a_cota_base_m=stats(abs(z[high]-h)))
    before.extend(abs(z[high]-orig));after.extend(abs(z[high]-h));arc.append(q)
    print(q['banda']['z_local_m'],q['muestra']['z_local_m'])
# Sección alta en el testero a la derecha del tambor visto desde plaza.
rise=(u>11.8)&(u<12.8)&(v>-5.88)&(v<-4.09)&(z>94.65)
print('quiebro',rec(rise))
def roof(m):
    raw=np.c_[np.ones(m.sum()),u[m],v[m]]
    fn=lambda a:(raw@a-z[m])
    model=least_squares(fn,[95.,0,0],loss='cauchy',f_scale=.06)
    return dict(plano_uv_m=model.x.round(5).tolist(),z=stats(z[m]),residuos_m=stats(abs(fn(model.x))))
left=(u> -7.3)&(u< -1.32)&(v> -6.76)&(v< -3.58)&(z>94.31)&(z<95.82)
right=(u>5.28)&(u<10.69)&(v> -8.13)&(v< -5.0)&(z>95)&(z<97)
clock=(u>4.22)&(u<6.87)&(v> -4.4)&(v< -.22)&(z>90.11)&(z<91.8)
bells=(u> -.5)&(u<3.6)&(v> -6.1)&(v< -3.8)&(z>100.3)
peaks=(u>11.6)&(u<12.95)&(v> -5.91)&(v< -4.1)&(z>95.47)
out={'credito':read(root.parent/'Techos/singulares.json')['credito'],'nube_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),
     'criterio':'Ángulos en el marco del frente. Vértices de DGC sin mover. Se toma una banda angular alrededor de cada arcada y se separan ecos de la coronación de los del tejado, cuerpo superior y bordes por su altura. Las medianas acotan la forma exterior de ensayo. No se infieren huecos nuevos.',
     'arcos':arc,'absoluto_sobre_alturas_de_referencia_m':{'p98_inicial':stats(before),'bases_ensayadas':stats(after)},
     'resalte_derecho':rec(rise),'picos_del_resalte':rec(peaks),'reloj':rec(clock),'remate_y_nido':rec(bells),'faldon_izquierdo':roof(left),'faldon_derecho':roof(right)}
print(out['faldon_izquierdo'],out['faldon_derecho'],out['absoluto_sobre_alturas_de_referencia_m'])
(root/'control_niveles.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
