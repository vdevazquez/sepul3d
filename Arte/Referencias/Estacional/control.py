"""Verifica los exportados y la relación de las cuatro cubiertas con bancos, eje y personajes."""
from estudiar import *
from geometria_control import triangulos,corte_vertical,distancia_superficie
from shapely import contains_xy,LineString,Point,MultiPoint,union_all
from shapely.ops import substring
def indicadores(q):return [round(float(z),4)for z in np.percentile(q,[50,90,100])]
if __name__=='__main__':
 a,dz,c,G=grupos(Path(sys.argv[1]))
 piezas=[r for r in leer(aqui/'Lectura.json')['piezas']if r['seleccion']]
 base=Path(sys.argv[2])/'Base_Sepulveda'
 cat=leer(base/'Volumenes_Catastro.json')
 edificacion=union_all([Polygon(r[0],r[1:]) for i,(_,r)in enumerate(cat)if any(55<x<90 and -31<y<0 for x,y in r[0])])
 rostros=leer(raiz.parents[1]/'PrototipoWeb/lugares.json')
 actores=MultiPoint(list(rostros.values()))
 vias=leer(base/'Calles_OSM.json')
 ruta=substring(LineString([xy for id in (292739224,32451203,32451172)for d in vias if int(d[5])==id for xy in d[2]]),0,65)
 bancos=[Polygon(g['puntos'])for g in leer(raiz/'mobiliario_moviles.json')[:7]]
 lonas=[Polygon(q['esquinas_xy_m'])for q in piezas]
 T,sha=triangulos(aqui/'Lonas_2025.glb')
 H,sha2=triangulos(aqui/'Apoyos_hipotesis.glb')
 m=leer(aqui/'Mallas.json')
 assert len(T)==m['Lonas_2025']['triangulos'] and len(H)==m['Apoyos_hipotesis']['triangulos']
 nt=nh=0
 resumen=[]
 for i,(q,l)in enumerate(zip(piezas,lonas)):
    pie=Point(*q['cuspide_xyz_m'][:2]).buffer(.205,quad_segs=32)
    assert l.is_valid and not l.intersects(edificacion)
    assert all(not pie.intersects(b)for b in bancos)
    assert all(not l.intersects(o)for o in lonas if o is not l)
    caras=T[contains_xy(l.buffer(.0001),*T.mean(axis=1)[:,:2].T)]
    apoyos=H[contains_xy(l.buffer(.0001),*H.mean(axis=1)[:,:2].T)]
    nt+=len(caras);nh+=len(apoyos)
    assert len(caras)>0 and len(apoyos)>0
    banco_cercano=min(range(7),key=lambda j:bancos[j].distance(pie))
    proyeccion_bancos=[j+1 for j,g in enumerate(bancos)if g.intersects(l)]
    dist=distancia_superficie(caras,G[i])
    z=corte_vertical(caras,G[i][:,:2])
    puntos=caras.reshape(-1,3)
    soportes=apoyos.reshape(-1,3)
    libres=puntos[:,2]-piso(*puntos[:,:2].T)
    pie_h=soportes[:,2]-piso(*soportes[:,:2].T)
    resumen.append(dict(id=q['id'],muestras=len(G[i]),bajo_lona=int(np.isfinite(z).sum()),
     diferencia_vertical_bajo_lona_m=indicadores(abs(z[np.isfinite(z)]-G[i][:,2][np.isfinite(z)])),
     distancia_a_triangulo_m=indicadores(dist),separacion_menor_entre_lonas_m=round(min(l.distance(o)for o in lonas if o is not l),4),
     area_planta_m2=round(l.area,3),menor_cota_libre_tela_m=round(min(libres),4),
     altura_menor_mastil_sobre_suelo_m=round(min(pie_h),4),cercano='E'+str(banco_cercano+1),
     bancos_interceptados_en_planta=proyeccion_bancos,distancia_pie_al_banco_m=round(pie.distance(bancos[banco_cercano]),4),
     distancia_lona_huella_dgc_m=round(l.distance(edificacion),4),
     distancia_lona_ruta_m=round(l.distance(ruta),3),distancia_lona_personaje_m=round(l.distance(actores),3),
     distancia_pie_ruta_m=round(pie.distance(ruta),3),distancia_pie_personajes_m=round(pie.distance(actores),3)))
 assert nt==len(T)and nh==len(H)
 resultado=dict(sha256_lonas=sha,sha256_apoyos=sha2,
   advertencia='Ensayo separado del juego. Comprobación estática. Apoyo supuesto de radio 0,205 m, sin colisión en los motores. Las proyecciones verticales no garantizan la movilidad de una cámara real.',
   distancias='Mediana, p90 y máximo. La distancia al triángulo cubre también los puntos fuera de la planta ensayada.',
   n_bajo_lona=sum(r['bajo_lona']for r in resumen),n_retornos=sum(r['muestras']for r in resumen),controles=resumen)
 (aqui/'Control.json').write_text(json.dumps(resultado,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 for r in resumen:print(r['id'],r['menor_cota_libre_tela_m'],r['distancia_pie_al_banco_m'],r['bajo_lona'],r['distancia_a_triangulo_m'])
