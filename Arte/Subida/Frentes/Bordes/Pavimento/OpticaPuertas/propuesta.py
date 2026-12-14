"""Construcción numérica para los dos estudios desmontables. No toca los modelos activos."""
import json,hashlib,sys
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon,Point
from optica import ROOT,CAM
from geometria import M,plano
from lateral import extremos,restituir
from portales import control_suelo,metal
def q(x):return np.round(x,6).tolist()
def data(f):return json.loads((ROOT/f).read_text())
def mundial(b,x):
    o,t,n=b;x=np.asarray(x)
    return o+x[...,0:1]*t+x[...,1:2]*n
def comprobar(cara,franjas):
    s=[];xyz=[]
    b=plano(cara)
    for f in franjas:
        xx=np.column_stack([np.linspace(f['sur_izq'],f['norte_der'],121),np.full(121,f['e'])])
        xyz.append(mundial(b,xx))
    puntos=np.vstack(xyz)
    z,idx,error=control_suelo(puntos)
    for j,f in enumerate(franjas):
        k=slice(j*121,(j+1)*121)
        r=z[k];p=puntos[k];obst=idx[k]
        libre=(r<f['z_alto'])
        visible=np.clip((f['z_alto']-r)/(f['z_alto']-f['z_bajo']),0,1)
        s.append(dict(id=f['id'],xys=q(p[[0,60,120]]),z_terreno_extremos_centro=q(r[[0,60,120]]),
           z_terreno_rango=q([r.min(),r.max()]),delta_en_centro=q(f['z_alto']-r[60]),
           superficie_sobre_terreno=q(np.mean(visible)),frente_totalmente_tapado=int((~libre).sum()),
           contacto_con_terreno=int(((r>=f['z_bajo'])&libre).sum()),
           obstaculo_actual_a_275mm={str(key):obst.count(key)for key in set(obst)}))
    return dict(secciones=s,puntos_por_seccion=121,delta_regular_max_m=q(error))
def generar():
    A=data('Ajustes.json');t=data('Contraste.json');initial=data('../Portales.json')
    E=A['E']['comun'];c=t['pareja_2_3']['comun']
    u=extremos(E,c['delta_e_central'])
    h=np.array([r['ez']for r in E['bordes']])+[c['delta_e_central'],c['delta_z_minimax']]
    frentes=[]
    for j in range(1,7):
        s0,s1=u[j,:,0]
        frentes.append(dict(id=j,sur_izq=q(s0),norte_der=q(s1),e=q(h[j,0]),z_bajo=q(h[j-1,1]),z_alto=q(h[j,1])))
    for p in frentes:print(p)
    b=plano('E')
    area=Polygon(mundial(b,[[p['sur_izq'],p['e']]for p in frentes]+[[p['norte_der'],p['e']]for p in frentes[::-1]]))
    test=dict(superficie_hasta_ultimo_borde=q(area.area),intersecciones_BU={k:q(Polygon(M.huella(k)).intersection(area).area)for k in (394,395,396)})
    O=A['O']['comun'];perfil=O['centro'];co=O['cruces']
    s0,s1=(co[k+' umbral']['sez'][0]for k in ('N','S'))
    z0=np.median(np.array(initial['poniente']['franja_retrasada']['detalle'])[:,2])
    h_arco=np.mean([co[k+' arco']['sez'][2]for k in ('N','S')])
    poniente=dict(s_centro=q((s0+s1)/2),ancho=q(s1-s0),z_apoyo=q(z0),z_arranque_arco=q(h_arco),
       e_reja=-.32,radio=q((s1-s0)/2),h_canto_aparente=q(np.mean(O['delta_frente_m'])),
       descripcion='Ancho por jambas y Z de los siete apoyos retrasados. Retranqueo y paño de referencia mantenidos del ensayo de 0396. Retorno interior por comprobar.')
    franjas_o=[dict(id='O',sur_izq=q(s0),norte_der=q(s1),e=.0,z_alto=q(z0),z_bajo=q(z0-poniente['h_canto_aparente']))]
    ctr_e=comprobar('E',frentes);ctr_o=comprobar('O',franjas_o)
    print('controles',test)
    for f in ctr_e['secciones']+ctr_o['secciones']:print(f['id'],f['superficie_sobre_terreno'],f['z_terreno_rango'],f['delta_en_centro'])
    salida=dict(marco='EPSG:25830 menos (437250,4572050,900) m. s derecha, e al exterior. Estudio sin validez para tránsito o modificación del suelo.',
         creditos='Rowanwindwhistler 2012, Wamba Wambez 2010, Borjaanimal 2017, Commons, CC BY-SA. Adaptación de medidas CC BY-SA 4.0. DGC BU 40227. LiDAR-PNOA-cob3 CC BY 4.0 scne.es. © Junta de Castilla y León, ITACyL. Ver LICENCIAS.md.',
         fuente_glb=initial['sha256_glb'],fuentes={f:hashlib.sha256((ROOT/f).read_bytes()).hexdigest()for f in ['Ajustes.json','Contraste.json','Lectura.json','../Portales.json']},
         poniente=poniente,levante=dict(frentes=frentes,e_reserva=q(h[7,0]),z_sombra_superior=q(h[7,1]),control_planta=test),
         controles_terreno={'E':ctr_e,'O':ctr_o},ejes={},camaras={})
    for lado,ids in [('O',[17,19]),('E',[25,28,41])]:
        b=plano(lado);salida['ejes'][lado]=[q(v)for v in b]
        Q=np.array([[*b[1],0.],[*b[2],0.],[0.,0.,1.]])
        for j in ids:
            c=restituir(j,A[lado]['comun'])if lado=='E'else None
            if lado=='O':
                from optica import Camara
                k=A['O']['comun']['camaras'][str(j)]
                c=Camara(np.r_[k['centro_sez'],k['angulos']],[k['f'],k['k']],j)
            R=c.R@Q
            assert abs(np.linalg.det(R)-1.)<1e-5
            salida['camaras'][j]=dict(xyz=q(np.r_[mundial(b,c.o[:2]),c.o[2]]),derecha_abajo_frente=q(R),
                      focal_960=c.f,k1=c.k,alto=CAM[j][1],lado=lado)
    return salida
if __name__=='__main__':
    v=generar()
    if '--guardar'in sys.argv:(ROOT/'Geometria.json').write_text(json.dumps(v,ensure_ascii=False,indent=1)+'\n')
