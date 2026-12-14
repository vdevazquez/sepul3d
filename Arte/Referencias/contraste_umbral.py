"""Límites de lectura de la entrada de la Cárcel del Concejo.
Uso: python contraste_umbral.py PNOA_2025_437_4573.laz
"""
from lectura_moviles import *
import csv
if __name__=='__main__':
    nube=vuelo(Path(sys.argv[1]))
    puntos=leer(geom/'control_carcel.json')['control_xy_por_indice']
    with (geom/'Carcel.csv').open(encoding='utf-8-sig')as f:
        arco=next(row for row in csv.DictReader(f,delimiter=';')if row['id']=='F_PB_portal')
    origen=np.array(puntos[int(arco['inicio'])])
    t=np.array(puntos[int(arco['fin'])])-origen
    t/=np.linalg.norm(t);n=np.array([t[1],-t[0]])
    abscisa=np.mean([float(arco[x])for x in ['d0_m_est','d1_m_est']])
    altura=float(arco['z0_local_m_est'])
    z0=origen+t*abscisa
    delta=nube[:,:2]-origen;u=delta@t;v=delta@n
    grupo=(u>2.4)&(u<5.6)&(v>-.2)&(v<1.8)&(nube[:,4]>-.25)&(nube[:,4]<1.6)
    secciones=[]
    for d in [0,.25,.5,.75,1,1.25,1.5]:
        q=np.array([origen+t*x+n*d for x in [2.8,abscisa,5.25]])
        secciones.append(dict(d_m=d,z_terreno_estimada_izq_centro_der_m=piso(*q.T).round(3).tolist(),
            altura_hasta_umbral_centro_m=round(altura-piso(*q[1]),3)))
    r=dict(fachada='F0542 · entrada principal de la antigua Cárcel del Concejo',origen_arista=origen.tolist(),t=t.round(9).tolist(),n=n.round(9).tolist(),
      referencia_xy=z0.round(4).tolist(),umbral_z_m=altura,sensibilidad_camara_m=float(arco['sensibilidad_m']),
      fuente='Geometria/Carcel.csv F_PB_portal, control_carcel.json y vuelo PNOA 437-4573 del 13/09/2025. Créditos en Espacio_publico.md.',
      ventana='u entre 2,40 y 5,60 m, d entre −0,20 y 1,80 m. Altura sobre el terreno estimado de −0,25 a 1,60 m.',
      reflejos=int(sum(grupo)),distancia_minima_a_fachada_m=round(min(abs(v[grupo])),3),
      secciones=secciones,
      decision='En la imagen de 2016 se leen hasta tres contrahuellas. La vista consultada de 2015 permite reconocer el conjunto. La falta de ecos en el acceso impide determinar las aristas con fiabilidad. Conservar el umbral indicativo de Geometria y no añadir obstáculos hasta medir cada huella y contrahuella.')
    (raiz/'Control_umbral.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(r['reflejos'],r['distancia_minima_a_fachada_m'],r['secciones'][0])
