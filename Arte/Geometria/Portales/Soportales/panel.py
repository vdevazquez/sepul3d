"""Compone Comparar.html con la cartografía local derivada y los controles numéricos de los seis soportales.
Ejecutar al final del ensayo. El NPZ de la cubierta contiene las matrices x, y, z y c en el origen local.
"""
from pies import *
import re
from shapely.affinity import affine_transform
def generar(camino):
    datos={}
    leerj=lambda s:leer(P/(s+'.json'))
    info=leerj('Luces')
    pilares=leerj('Pilares')['pilares']
    trazas=leerj('Pasos19')['traza']
    boca={q['boca']:q for q in leerj('Visibilidad')['bocas']}
    d=np.load(camino)
    zona=(d['x']>62)&(d['x']<110)&(d['y']<0)&(d['y']> -65)&(d['c']==2)
    eco=np.array([d['x'][zona],d['y'][zona]]).T
    for nombre,limites in [('Norte',(5,6,7)),('Sur',(18,19,20))]:
        lista=[q for q in pilares if q['portal']in limites]
        a,b=np.asarray([lista[0]['pos'],lista[-1]['pos']])
        t=(b-a)/np.linalg.norm(b-a);ab=np.linalg.norm(b-a)
        # Y de la pantalla hacia la calzada, perpendicular a la alineación.
        matriz=np.stack([t,[t[1],-t[0]]],axis=1)
        mat=[*matriz.T.ravel(),*(-a@matriz)]
        def tramo(x):return ((np.asarray(x)-a)@matriz).round(4).tolist()
        ext=sh.box(-1.25,-4.5,ab+1.25,2.2)
        recortes=[]
        for num,geometria in edificios.items():
            cruce=affine_transform(geometria,mat).intersection(ext)
            for pol in sh.get_parts(cruce):
                if pol.area>.0001:
                    recortes.append([num,sh.get_coordinates(pol.exterior).round(4).tolist()])
        relativo=(eco-a)@matriz
        luces=[]
        for q in info['bocas']:
            if q['numero']not in limites:continue
            nro=q['boca'];vision=boca[nro]
            valor={k:q[k]for k in ('boca','numero','izq','der','pie_m','colision_m','galibo_cuerpo_centro_m','frente_fisico_m','desnivel_centro_m','cruza_dgc','niveles_centro')}
            valor['visual']={k:((v['maximo']['vista'],v['maximo']['pixeles'])if v['maximo'] else None)for k,v in vision.items() if k!='boca'}
            valor['ensayos']=sum(bool(v.get('llego'))for v in trazas if v['boca']==nro)
            valor['centro']=tramo(q['centro'])
            valor['eje']=tramo(np.asarray(q['centro'])+np.asarray(q['N'])*np.asarray([[-.75],[.8]]))
            luces.append(valor)
        datos[nombre]=dict(largo=round(float(ab),4),casas=recortes,ecos=relativo[sh.contains_xy(ext,*relativo.T)].round(3).tolist(),
            n=matriz[1].round(6).tolist(),
            piezas=[dict(clave=q['clave'],pie=tramo(q['pie_xy']),col=tramo(q['origen']),centro=tramo(q['pos']),exp=q['expuesto_max_mm'])for q in lista],
            galerias=[dict(numero=q['numero'],puntos=tramo(q['puntos']),area=q['area_m2'],eco=q['clase_2_dentro'])for q in info['franjas']if q['numero']in limites],
            puertas=luces,cierre=[tramo(f['puntos'])for f in leerj('Cierre19')]if nombre=='Sur'else[])
    datos['sensibilidad']=leerj('Sensibilidad')['resultados']
    datos['antes']=leerj('Pasos')['totales']
    datos['ahora']=leerj('Pasos19')['totales']
    datos['larga']=leerj('Largos19')['totales']
    plano=re.search(r'export const PLANO=(\d+)',(W/'continuidad.js').read_text(encoding='utf8'))[1]
    datos['plano']=int(plano)
    datos['salvar']=[leerj(s+'_'+plano)['totales']for s in ['Extremos','Sueltos','Testera']]
    datos['capturas']=leerj('Encuadres')['tomas']
    assert all(q['sha256']==sha(P/'Vistas'/q['archivo'])for q in datos['capturas'])
    assert len(datos['Norte']['piezas'])+len(datos['Sur']['piezas'])==16
    assert sum(q['ensayos']for d in ['Norte','Sur']for q in datos[d]['puertas'])==datos['ahora']['completos']
    assert not any(f['invade']or f['reabrir']or f['excepcion']for f in datos['salvar'])
    html=(P/'comparar.tmpl').read_text(encoding='utf8')
    (P/'Comparar.html').write_text(html.replace('__DATOS__',json.dumps(datos,separators=(',',':'),ensure_ascii=False)),encoding='utf8')
if __name__=='__main__':generar(sys.argv[1])
