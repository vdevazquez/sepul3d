"""Contraste de mobiliario de F01 con las propias tomas de febrero y el vuelo de septiembre.
Uso desde esta carpeta: python control_f01.py /ruta/PNOA_2025_437_4573.laz
"""
from lectura_moviles import raiz,geom,leer,np,piso,vuelo,Path,sys,json,math,Rotation
from shapely import Point,Polygon
from scipy.optimize import brentq

def camaras():
    cameras=[(q['pose'],q['focal_px'],[480.,621.])for q in leer(raiz/'Camaras_moviles.json')['castillo']]
    alternativa=leer(geom/'Castillo'/'control_camaras.json')['camaras'][2]
    p=alternativa['pose_foco_descentrado']
    return cameras+[(p[:6],p[6],[480+p[7],621+p[8]])]
def cruce(pose,uv):
    p,f,c=pose
    dx,dy=(np.array(uv)-c)/f
    R=Rotation.from_euler('ZYX',[p[3],p[5],p[4]]).as_matrix()
    r=np.array([dx,1.,-dy])@R.T
    def dist(t):
        x,y,z=p[:3]+r*t
        return float(z-piso(x,y))
    t=next(u for u in np.arange(.25,40.5,.25)if dist(u)<0)
    return p[:3]+r*brentq(dist,t-.25,t)
def cerca(P):
    d=np.linalg.norm(eco[:,:2]-P,axis=1)
    return dict(n_060_m=int(sum(d<.6)),primer_eco_m=round(d.min(),4),
       dist_lonas_1_a_4_m=[round(Point(P).distance(q),4)for q in lonas],
       dist_banco_E3_m=round(Point(P).distance(e3),4))
def pata(uv):
    Q=np.array([cruce(p,uv)for p in poses])
    P=Q.mean(axis=0)[:2]
    return dict(marca_px=uv,estimaciones_xy_m=Q[:,:2].round(5).tolist(),media_xy_m=P.round(5).tolist(),
        dispersion_hasta_media_max_m=round(np.linalg.norm(Q[:,:2]-P,axis=1).max(),4),**cerca(P))
def rectificar(corners,rect):
    w=frente['ancho_m']
    A=[];B=[]
    for (x,y),(u,v)in zip(corners,[(0,0),(w,0),(w,8.949),(0,8.949)]):
        A.extend([[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]])
        B.extend([u,v])
    M=np.r_[np.linalg.solve(A,B),1.].reshape(3,3)
    def plano(x,y):
        u,v,t=M@[x,y,1.]
        return np.array([u/t,v/t+frente['z_local_m']])
    x,y,a,b=rect
    j=(x+a)/2.;k=(y+b)/2.
    return dict(rectangulo_px=rect,centro_u_z_m=plano(j,k).round(4).tolist(),
       ancho_m=round(np.linalg.norm(plano(x,k)-plano(a,k)),4),
       alto_m=round(np.linalg.norm(plano(j,y)-plano(j,b)),4))
if __name__=='__main__':
    path=Path(sys.argv[1])
    if path.suffix=='.npy':
        a=np.load(path)
    else:
        a=vuelo(path)
    x,y,z=a[:,:3].T
    h=z-piso(x,y)
    m=(h>.16)&(h<1.6)&(x>45)&(x<95)&(y>-49)&(y<2)
    eco=a[m,:3]
    frente=leer(geom/'Castillo_ensayo.json')['fachada']
    lonas=[Polygon(q['esquinas_xy_m'])for q in leer(raiz/'Estacional'/'Lectura.json')['piezas']if q['seleccion']]
    e3=Polygon(leer(raiz/'mobiliario_moviles.json')[2]['puntos'])
    poses=camaras()
    assert len(poses)==4
    pie1=[953,1236];pie2=[860,1242];pie3=[855,1260];pie4=[850,1280]
    longitudes=[]
    for b in [pie2,pie3,pie4]:
        d=np.array([np.linalg.norm((cruce(q,pie1)-cruce(q,b))[:2])for q in poses])
        longitudes.append(dict(prolongacion_px=b,distancia_planimetrica_m=d.round(4).tolist()))
    frente_2025=[[55,923],[795,910],[766,304],[86,304]]
    f01_2025=[[290,1014],[752,1009],[748,536],[290,556]]
    cajas=[]
    for nombre,r1,r2 in [('caja alta',[47,501,71,527],[274,716,288,737]),('caja baja parcialmente tapada',[45,540,65,568],[272,741,284,761]),('placa vertical',[44,669,60,705],[275,839,287,861])]:
        a=rectificar(frente_2025,r1);b=rectificar(f01_2025,r2)
        cajas.append(dict(lectura=nombre,regidor=a,castillo=b,
            diferencia_centros_u_z_m=np.abs(np.subtract(a['centro_u_z_m'],b['centro_u_z_m'])).round(4).tolist()))
    res=dict(fotos=['Fotografias/castillo.jpg · 960×1242','Fotografias/regidor.jpg · 960×1009'],
        autor='Jl FilpoC, 18/02/2025, CC BY-SA 4.0, ver Fotografias.csv',
        credito=leer(raiz/'Lectura_moviles.json')['credito'],
        suelo='Malla de 0,50 m Nube/suelo2025.json. Vuelo PNOA de 13/09/2025, tesela 437-4573.',
        sistema='Metros locales. E menos 437250, N menos 4572050, cota menos 900.',
        camaras='Tres ajustes de Camaras_moviles.json para castillo y el de geometría con descentrado en Geometria/Castillo/control_camaras.json. Todos usan la misma imagen. La dispersión es sensibilidad de modelo.',
        tubos='Se prolongan hasta el terreno los rayos desde los extremos inferiores visibles. El recorte de imagen impide verificar dónde tocan el suelo. Se ensayan dos prolongaciones adicionales de la pata izquierda. Los retornos se buscan entre 16 cm y 1,60 m sobre el terreno, dentro de 60 cm de cada centro medio.',
        pie_derecho=pata(pie1),pie_derecho_variantes=[pata([953,h])for h in [1226,1246,1266]],
        pie_izquierdo=[pata(b)for b in [pie2,pie3,pie4]],separaciones=longitudes,
        reserva_asiento='La forma sugiere silla o sillas de terraza. El recorte y la falta de apoyo directo impiden asignar un banco, su cantidad o un lugar permanente. Las superficies L1 a L4 proceden de una fecha diferente.',
        plano_0540=dict(hipotesis='Homografía al plano frontal. Anchura DGC y alto hipotético de Castillo.csv. Origen u en la bajante izquierda, u positiva hacia la derecha. Z local. Valores negativos de u indican que la pieza asoma fuera del plano. El retorno 0542 es oblicuo y los voladizos sin medir.',
            esquinas_regidor_px=frente_2025,esquinas_castillo_px=f01_2025,elementos=cajas),
        alcance='Consulta documental de exterior, sin añadir mallas ni colisiones.')
    (raiz/'Contraste_F01.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(res['pie_derecho'],longitudes,cajas)
