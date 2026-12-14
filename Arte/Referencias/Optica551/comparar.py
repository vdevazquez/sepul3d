"""Comprobación de las dos mallas mediante áreas invariables y proyección F05."""
import sys
sys.dont_write_bytecode=True
from poses import *
from collections import Counter
from geometria_control import triangulos,distancia_superficie
def clave(t):
    return [x.tobytes()for x in t]
def eliminar(t,otras):
    bolsa=Counter(clave(otras))
    def quitar(q):
        if bolsa[q]==0:return True
        bolsa[q]-=1
        return False
    return t[list(map(quitar,clave(t)))]
def comparar():
    anterior,sha=triangulos(aqui/'Anterior.glb')
    nuevo,hash_nuevo=triangulos(aqui/'Casa_contraste.glb')
    assert sha==leer(aqui/'Consenso.json')['sha256_glb']
    cambio=[]
    for t,t2 in [(anterior,nuevo),(nuevo,anterior)]:
        diferencia=eliminar(t,t2)
        data=sdz(diferencia.reshape((-1,3)))
        assert np.min(data[:,2])>77.94 and np.max(data[:,2])<84.2
        a,d,z=data.T
        # Ningún cambio en rasante, fachada lisa, huecos, carpinterías, cubierta o exterior de la fachada.
        assert np.min(a)>.85 and np.max(a)<13.7
        # Solo los dos filetes de arranque de las coronas penetran por detrás de los 37 mm.
        zonas_corona=(abs(abs(a-7.358)-1.472)<.21)&(z>83.00)&(z<83.40)
        assert np.min(d[~zonas_corona])>-.037 and np.min(d)>-.082
        assert np.min(z[d>.226])>79.70
        cambio.append(dict(triangulos=len(t),triangulos_sin_correspondencia=len(diferencia),
            region_s_d_z_ajustada_min=dec(np.min(data,axis=0),4),region_s_d_z_ajustada_max=dec(np.max(data,axis=0),4),
            min_z_mas_alla_de_226_mm=round(np.min(z[d>.226]),4)))
    pos=s.copy()
    def poner(n,a,d,h):
        i=next(i for i,t in enumerate(registros) if t['nombre']==n)
        pos[i]=[a,d,77.2+h]
    for j,(k,x0,x,x1,x2,x3,u1,h)in enumerate([('I',3.307,3.25,5.978,-1,6.17,6.015,6.475),('D',11.452,11.507,8.802,1,8.55,8.692,6.6)]):
        C=P.ejes[2]
        poner('coronacion_'+k,x,.563,3.93)
        poner('centro_cubierta_'+k,x,.563,3.671)
        poner('apoyo_inferior_'+k,x0,.084,2.836)
        poner('pasamanos_'+k,x1,.757,4.738)
        poner('borde_superior_'+k,C+x2*1.487,.84,3.730)
        poner('borde_inferior_'+k,C+x2*1.461,.805,3.416)
        poner('pie_mensula_'+k,C+x2*1.295,.16,2.558)
        poner('sup_escudo_'+k,C+x2*1.472,.052,6.022)
        poner('inf_escudo_'+k,C+x2*1.472,.052,5.015)
        poner('maceta_'+k,x3,.523,4.012)
        poner('asta_'+k,u1,.959,h+.004)
    poner('asta_C',6.975,.959,6.721)
    k=np.any(abs(pos-s)>.0005,axis=1)
    assert sum(k)==23
    distancias=[distancia_superficie(t,u3[k])for t,u3 in [(anterior,m),(nuevo,xyz(pos))]]
    assert max(np.max(d)for d in distancias)<.025
    p=np.r_[p0,f0]
    a=uv(p)
    b=uv(p,xyz(pos))
    err=dist(a-u)
    err2=dist(b-u)
    def resumen(sel):
        return dict(anterior=res(err[sel]),propuesta=res(err2[sel]))
    obs=dict(atribucion='Rastrojo, 11/10/2025, Casa consistorial de Sepúlveda. Interpretación exterior y controles CC BY-SA 4.0.',
      aviso='Los 23 puntos modificados se miden contra la misma vista que orientó el diseño. Es un ajuste interno del encuadre. F05 usa 1280 × 721 y el modelo de cámara sin distorsión.',
      sha256_anterior=sha,sha256_propuesta=hash_nuevo,sha256_mobiliario=digest(ref/'mobiliario_trigo.json'),
      alcance=cambio,distancia_mayor_de_ancla_al_glb_mm=[round(np.max(d)*1000,3)for d in distancias],
      diez_huecos_sin_cambios=np.array_equal(m[~externo],xyz(pos[~externo])),
      todos_exteriores=resumen(externo),modificados=resumen(k),sin_cambio=resumen(externo&~k),
      grupos={j:resumen(g==j) for j in familias if np.any(k&(g==j))},
      anclas=[dict(nombre=registros[i]['nombre'],medido_px=dec(u[i],2),anterior_px=dec(a[i],2),propuesta_px=dec(b[i],2),
            posicion_previa=dec(s[i],4),posicion_propuesta=dec(pos[i],4),errores_px=dec([err[i],err2[i]],3)) for i in np.flatnonzero(k)])
    guardar('Comparacion.json',obs)
    print(cambio,obs['distancia_mayor_de_ancla_al_glb_mm'])
    print(obs['todos_exteriores'],obs['modificados'])
    for j,cc in obs['grupos'].items():print(j,cc)
if __name__=='__main__':comparar()
