"""Resuelve la pauta de huecos de F0542/29 a partir de referencias exteriores.
Las coordenadas de las fotos públicas son lecturas manuales sobre vistas Commons.
No se guardan fotos, calcos ni coordenadas de imágenes sin licencia gráfica.
"""
import json
from pathlib import Path
from math import hypot
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.optimize import least_squares

out=Path(__file__).parent.resolve()
geom=out.parent
def leer(path):return json.loads(Path(path).read_text(encoding='utf-8'))
cam=leer(geom/'Castillo'/'control_camaras.json')['camaras']
A=np.r_[39.53,-28.32];D=np.r_[47.35,-20.64]-A
w=np.linalg.norm(D);T=D/w;N=T[::-1]*[1,-1]
apex=6.330-hypot(39.53-33.98,-28.32+32.56)
# El eje de la bajante del frente /30 se estima a 6,33 m desde el chaflán del reloj.
# La referencia de 2025 muestra el tubo y el de la esquina de 0540.
pts=np.array([[74,1011],[69,646],[287,572],[294,1005]],float)
dests=np.array([[apex,77.82],[apex,87.80],[w,87.851],[w,78.646]])
# Hoja de posiciones aparentes. Coordenadas de las vistas de 2016, 2018, 2025.
# None indica oclusión o lectura insuficiente.
marks={
 '1I':[None,(357,380),(127.5,776)],
 '1C':[None,(394,377),(182,769)],
 '1D':[(324,458),(433,373),(241,757)],
 '2I':[None,(361,325),(128,673)],
 '2C':[(278,407),(398,319),(184,660)],
 '2D':[(326,398),(437,314),(243,642)],
 'arco_I':[None,(374,420),(160,854)],
 'arco_D':[(326,508),(432,415),(247,844)]}
ranges={
 '1I':[(119,758),(136,795)],'1C':[(171,747),(191,790)],'1D':[(229,737),(250,784)],
 '2I':[(120,650),(136,696)],'2C':[(176,639),(194,684)],'2D':[(230,624),(251,668)]}
pb={'vidrio_I':[(134,903),(171,993)],'acceso':[(174,903),(197,996)],'vidrio_D':[(221,901),(278,983)]}
cables=[[(72,679),(130,695),(204,700),(263,691),(287,684)],[(74,850),(152,833),(205,842),(245,839),(287,831)]]

def Hsolve(A,B):
    # Resolver en dos sistemas centrados evita restar dos alturas cercanas a 980 m.
    a=A-A.mean(0);b=B-B.mean(0)
    T=np.c_[a,np.ones(len(A))]
    Z=np.zeros_like(T);X=np.r_[np.c_[T,Z],np.c_[Z,T]]
    P=np.r_[b[:,0],b[:,1]]
    C=np.c_[X,-np.r_[a,a]*P[:,None]]
    h=np.r_[np.linalg.solve(C,P),1].reshape(3,3)
    p,q=np.eye(3),np.eye(3);p[:2,2]=-A.mean(0);q[:2,2]=B.mean(0)
    return q@h@p
def map_h(H,x,y):
    z=H@np.r_[x,y,1]
    return z[:2]/z[2]
def proyecto(i,u,z,d=.105):
    p=cam[i]['pose_foco_descentrado']
    a,b,g,f=p[3:7]
    rot=Rotation.from_euler('ZYX',[a,g,b]).as_matrix()
    x,y,v=(np.r_[A+u*T+d*N,z]-p[:3])@rot
    return np.r_[480+p[7]+f*x/y,cam[i]['alto']/2+p[8]-f*v/y]
def resumen(t):
    return {'min':np.round(np.min(t,0),4).tolist(),'mediana':np.round(np.median(t,0),4).tolist(),'max':np.round(np.max(t,0),4).tolist()}
def ajuste():
    # Primera estimación sobre 2025. En el ajuste final se utilizan los tres años.
    h=Hsolve(pts,dests)
    rev=np.linalg.inv(h)
    leer25=lambda pt:map_h(h,*pt)
    pw={k:leer25(v[2])for k,v in marks.items()}
    uv={k:np.array([leer25(pt)for pt in row])for k,row in ranges.items()}
    ejes=[]
    for j in ('I','C','D'):
        ejes.append(np.mean([pw[l+j][0]for l in ('1','2')]))
    # La media de los dos pisos por eje es menos sensible al desplazamiento de
    # la barra y el marco de una sola ventana.
    alturas=[np.median([pw[k+j][1] for j in 'ICD']) for k in ('1','2')]
    anchuras=[];altos=[]
    for k in ('1','2'):
        anchuras.append(np.median([abs(uv[k+j][1,0]-uv[k+j][0,0])for j in 'ICD']))
        altos.append(np.median([abs(uv[k+j][1,1]-uv[k+j][0,1])for j in 'ICD']))
    areas={k:np.array([leer25(pt)for pt in row]).round(4).tolist()for k,row in pb.items()}
    # Sensibilidad al alero, apoyo de calle, punto de quiebro, paralaje de las
    # bajantes y error de lectura. Son cambios de hipótesis, no un intervalo estadístico.
    ens=[]
    for u0 in [apex-.23,apex,apex+.23,0.]:
        for dx in [-4,0,4]:
            for dy in [-4,0,4]:
                for d0 in [-.10,.10]:
                    for dw in [-.10,.10]:
                        x=pts.copy();x[:2,0]+=dx;x[2:,0]-=dx;x[:2,1]+=dy;x[2:,1]-=dy
                        y=dests.copy();y[:2,0]=u0;y[:2,1]+=d0;y[2:,1]+=dw
                        H=Hsolve(x,y)
                        q=[map_h(H,*row[2])for row in marks.values()]
                        ens.append(q)
    posiciones={k:dict(u_z_m=v.round(4).tolist(),variacion_m=resumen(np.array(ens)[:,n]))for n,(k,v) in enumerate(pw.items())}
    def receptor(cambio):
        rows={}
        for i in [0,1,2]:
            rr=[]
            for j,name in enumerate('ICD'):
                for k,planta in enumerate('12'):
                    pt=marks[planta+name][i]
                    if not pt:continue
                    if cambio:
                        u=ejes[j]
                        z=alturas[k]
                    else:
                        u=[1.93,5.25,8.71][j]
                        z=4.05+2.42*k+.645+78.88-.36*(1-u/w)
                    p=proyecto(i,u,z)
                    rr.append(dict(ventana=planta+name,observado_px=list(pt),modelo_px=p.round(3).tolist(),
                                   distancia_px=round(float(np.linalg.norm(p-pt)),3)))
            rows[str([2016,2018,2025][i])]=dict(controles=rr,distancia_px=resumen([r['distancia_px']for r in rr]))
        return rows
    # Ajuste nominal alternativo con las vistas 2018 y 2016. No modifica la
    # solución principal. Se contrasta el signo del desplazamiento de los ejes.
    sec=[]
    for j,ej in enumerate('ICD'):
        def error(ab):
            u,h1,h2=ab
            return np.concatenate([proyecto(i,u,z)-marks[k+ej][i]for k,z in [('1',h1),('2',h2)] for i in [0,1] if marks[k+ej][i]])
        alt=least_squares(error,[ejes[j],*alturas],loss='soft_l1',f_scale=5.)
        sec.append(alt.x.round(4).tolist())
    # Una segunda propuesta de compromiso reduce el residuo entre años sin
    # mover las esquinas de la maqueta ni imponer la hipótesis de fotos idénticas.
    def perdida(al):
        v=[]
        for j,ej in enumerate('ICD'):
            for k,pl in enumerate('12'):
                for i,sg in [(0,6.),(1,7.5),(2,15.)]:
                    if marks[pl+ej][i]:
                        v.extend((proyecto(i,al[j],al[3+k])-marks[pl+ej][i])/sg)
                v.extend((map_h(rev,al[j],al[3+k])-marks[pl+ej][2])/np.r_[6.,6.])
        return np.array(v)
    ajuste=least_squares(perdida,[*ejes,*alturas],loss='soft_l1',f_scale=1.)
    directo=np.r_[ejes,alturas]
    ejes=ajuste.x[:3]
    alturas=ajuste.x[3:]
    before=receptor(False);after=receptor(True)
    fotos=['Benjamín Núñez González, 02/07/2016, CC BY-SA 4.0','Jose Luis Cernadas Iglesias, 01/04/2018, CC BY 2.0',
           'Jl FilpoC, 18/02/2025, castillo.jpg y regidor.jpg, CC BY-SA 4.0']
    num=sum(len(r['controles']) for r in before.values())
    plan=dict(origen='F0542-00-029, UTM 30N ETRS89 trasladado. Eje u desde (39,53, −28,32) hasta (47,35, −20,64). Altura local en m sobre 900.',
        fuentes=fotos,control_lateral='Información obtenida de la web de la Asociación Cultural “Arco de la Villa” de Sepúlveda. El Pregonero, Reloj de Sol. Solo contraste del quiebro y la bajante.',
        vuelo=leer(geom/'Techos/singulares.json')['credito'],
        eje_bajante_30_m=6.330,anclas_candidatas_XY_2025_px=pts.tolist(),anclas_candidatas_uZ_m=dests.round(5).tolist(),
        sensibilidad='144 hipótesis con abscisa izquierda, posición aparente de las bajantes y cotas de los extremos variables. La vista oblicua limita especialmente el eje horizontal. No es un intervalo de confianza.',
        resultados_iniciales=posiciones,resultado_2025_ejes_y_altos_m=directo.round(4).tolist(),
        ajuste_alternativo_2016_y_2018_u_z1_z2_m=sec,ajuste_conjunto_u_m=ejes.round(4).tolist(),
        ajuste_conjunto_z_m=alturas.round(4).tolist(),anchos_m_por_piso=np.round(anchuras,4).tolist(),
        alturas_m_por_piso=np.round(altos,4).tolist(),planta_baja_extremos_u_z_m=areas,
        cajas=leer(geom.parent/'Referencias/Contraste_F01.json')['plano_0540']['elementos'],
        cableado_u_z_m=[np.stack([leer25(pt)for pt in row]).round(4).tolist()for row in cables],
        anterior=before,estudio=after,
        advertencia=f'Control interno de {num} centros aparentes de hueco. Los seis de 2025 también contribuyen a la homografía nominal y el compromiso final usa todas las vistas. Las coordenadas de fachada se toman como estimaciones. El cable y los dos toldos pueden variar entre fechas.')
    return plan
if __name__=='__main__':
    data=ajuste()
    (out/'Frente29.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    for k in ['resultado_2025_ejes_y_altos_m','ajuste_alternativo_2016_y_2018_u_z1_z2_m','ajuste_conjunto_u_m','ajuste_conjunto_z_m','anchos_m_por_piso','alturas_m_por_piso','planta_baja_extremos_u_z_m','cableado_u_z_m']:
        print(k,data[k])
    for y in data['anterior']:print(y,data['anterior'][y]['distancia_px'],data['estudio'][y]['distancia_px'])
