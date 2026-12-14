"""Contraste de mobiliario de las dos plazas, en metros locales. No incluye los puntos brutos.
Uso: python lectura_moviles.py PNOA_2025_437_4573.laz
"""
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
import json,sys,hashlib,math
raiz=Path(__file__).resolve().parent
geom=raiz.parent/'Geometria'
leer=lambda r:json.loads(r.read_text(encoding='utf-8'))
suelo=np.asarray(leer(raiz.parent/'Nube'/'suelo2025.json'))
def piso(x,y):
    i,j=(152.5-y)*2,(152.5+x)*2
    a,b=np.floor(i).astype(int),np.floor(j).astype(int)
    u,v=i-a,j-b
    return np.where(u+v<=1,(1-u-v)*suelo[a,b]+u*suelo[a+1,b]+v*suelo[a,b+1],
        (u+v-1)*suelo[a+1,b+1]+(1-u)*suelo[a,b+1]+(1-v)*suelo[a+1,b])
def vuelo(path):
    if path.suffix=='.npz':
        q=np.load(path)
        v=q['p'][:,:4] if 'p' in q else np.c_[q['x'],q['y'],q['z'],q['c']]
        v=v[(v[:,0]>0)&(v[:,0]<105)&(v[:,1]>-62)&(v[:,1]<28)]
    else:
        import laspy
        d=laspy.read(path)
        x,y,z=(np.asarray(a)-k for a,k in zip([d.x,d.y,d.z],[437250,4572050,900]))
        m=(x>0)&(x<105)&(y>-62)&(y<28)
        v=np.c_[x[m],y[m],z[m],np.asarray(d.classification)[m]]
    return np.c_[v,v[:,2]-piso(*v[:,:2].T)]
def bandas(data):
    # La luz de la cámara de 2012 distingue siete asientos, dos de ellos parcialmente tapados.
    # Ventanas de inspección independientes de la clasificación automática de vegetación.
    o=np.array([61.76,-13.18]);t=np.array([.914,-.405]);n=np.array([.405,.914])
    u=(data[:,:2]-o)@t;v=(data[:,:2]-o)@n
    return [data[(abs(u-k*4.136)<1.02)&(abs(v)<.48)&(data[:,4]>.17)&(data[:,4]<.61)]for k in range(7)]
def ajustar(grupos,omitir=-1,min_h=.17):
    # Modelo de separación regular. La nube no determina las cuatro esquinas de cada pieza.
    grupos=[q[q[:,4]>min_h]for q in grupos]
    a=np.vstack([q[:,:2]for i,q in enumerate(grupos)if len(q) and i!=omitir])
    b=np.concatenate([[j]*len(q)for j,q in enumerate(grupos)if len(q) and j!=omitir])
    def error(params):
        o=params[:2];d=params[2:];t=d/np.linalg.norm(d);n=np.array([-t[1],t[0]])
        x=a-o-d*b[:,None]
        # El borde se pondera con una tolerancia de trabajo de 9 cm. Términos débiles de centrado.
        return np.r_[np.maximum(0,(abs(x@t)-.695))/.09,np.maximum(0,(abs(x@n)-.25))/.09,(x@t)/1.44,(x@n)/.57]
    p=least_squares(error,[61.76,-13.18,3.8,-1.685]).x
    return p[:2]+np.arange(7)[:,None]*p[2:],p[2:]
def proyectar(p,puntos,f,centro):
    x,y,z,az,el,bank=p
    u,v,w=((np.array(puntos)-[x,y,z])@Rotation.from_euler('ZYX',[az,bank,el]).as_matrix()).T
    return np.array([u/v,-w/v]).T*f+centro
def norte(asientos,t,n):
    # Puntos de control del frente norte (Norte, Plaza821, Plaza834), quiosco y testero del reloj.
    # Los bancos quedan fuera del ajuste de cámara. Píxeles de Fotografias/norte.jpg de 960×720.
    pts=[(52.46,-7.77,92.58),(63.83,-9.81,92.58),(63.83,-9.81,78.90),(52.46,-7.77,78.90),
         (71.36,-10.84,91.54),(77.21,-11.64,92.9),(84.01,-18.84,82.12),
         (47.35,-20.64,87.79),(50.69,-11.28,87.79),(47.35,-20.64,78.87),(50.69,-11.28,78.87),(49.25,-15.27,79.48)]
    uv=[(298,308),(422,275),(424,505),(293,506),(539,251),(647,202),(808,414),(73,356),(233,376),(76,511),(236,510),(160,502)]
    bancos=np.array([(356,496),(397,496),(450,497),(519,498),(596,498),(711,498),(861,500)])
    anchos=np.array([22,22,31,32,36,54,69])
    poses=[]
    for factor in [.95,1.,1.05]:
        f=24*1200/np.hypot(36,24)*factor
        def foto(p,q):return proyectar(p,q,f,[480,360])
        res=least_squares(lambda p:(foto(p,pts)-uv).ravel(),[85.,-43.,80.5,.48,.16,.03],loss='soft_l1',f_scale=3.)
        p=res.x
        controles=np.linalg.norm(foto(p,pts)-uv,axis=1)
        medidos=np.array([a['asiento_xyz_m']for a in asientos])
        limites=np.array([[*(o[:2]+t*i*.695+n*j*.25),o[2]]for o in medidos for i in [-1,1]for j in [-1,1]])
        L=np.ptp(foto(p,limites)[:,0].reshape((-1,4)),axis=1)
        err=np.linalg.norm(foto(p,medidos)-bancos,axis=1)
        poses.append(dict(focal_px=round(f,4),pose=p.round(8).tolist(),control_mediana_max_px=np.percentile(controles,[50,100]).round(3).tolist(),
            asientos_xy_px=foto(p,medidos).round(2).tolist(),asientos_mediana_max_px=np.percentile(err,[50,100]).round(3).tolist(),
            anchos_px=L.round(2).tolist(),ancho_mediana_max_px=np.percentile(abs(L-anchos),[50,100]).round(3).tolist()))
    return dict(control_xyz_m=pts,control_xy_px=uv,asientos_xy_px=bancos.tolist(),anchos_px=anchos.tolist(),
        poses=poses,focal='24 mm equivalentes EXIF sobre diagonal, ±5 %. Sin corrección de objetivo. La posición aparente de los asientos no interviene en la pose.')
def carcel():
    g=leer(geom/'control_carcel.json')
    xy=np.array(g['control_xy_por_indice'])
    def xyz(i,j,u,v):
        t=(xy[j]-xy[i])/np.linalg.norm(xy[j]-xy[i])
        q=xy[i]+u*t+v*np.array([t[1],-t[0]])
        return q,t
    def mueble(cod,i,j,u,v,L,A,H):
        o,t=xyz(i,j,u,v);z=piso(*o)
        pt=[[*(o+t*d),z+h]for d,h in [(-L/2,H),(0,0),(0,H),(L/2,H)]]
        vista=[proyectar(k['pose'],pt,k['focal_px'],[640,480])for k in g['variantes']]
        return dict(id=cod,centro_xy_m=o.round(6).tolist(),t=t.round(9).tolist(),ancho_m=L,fondo_m=A,alto_m=H,
            pie_z_m=round(float(z),4),proyeccion_px=vista[1].round(1).tolist(),
            rango_focal_5pct_max_px=round(np.linalg.norm(np.array(vista)-vista[1],axis=2).max(),2))
    # Banco bajo la reja. La papelera izquierda y la central ya están en Carcel_ensayo.
    return dict(fuente='Control de Cámara de Geometria/control_carcel.json. 1280 × 960 px. Benjamín Núñez González, 02/07/2016, CC BY-SA 4.0.',
        orden='Proyección del extremo izquierdo alto, pie central, centro alto, extremo derecho alto. Figura sentada y cochecito ocultan parte del banco.',
        muebles=[mueble('T1',0,2,11.58,.493,1.882,.702,.888),mueble('T2',3,4,7.492,.387,.414,.414,1.194)])
def estudiar(datos):
    grupos=bandas(datos);centros,d=ajustar(grupos)
    t=d/np.linalg.norm(d);n=np.array([-t[1],t[0]])
    solo_altos,_=ajustar(grupos,min_h=.4)
    h_asiento=round(np.percentile(np.concatenate([g[:,4]for g in grupos]),83),3)
    asientos=[]
    for i,(q,centro)in enumerate(zip(grupos,centros)):
        alterno,_=ajustar(grupos,omitir=i)
        altura=piso(*centro)+h_asiento
        fuera=np.maximum(abs((q[:,:2]-centro)@np.column_stack([t,n]))-[.695,.25],0)
        asientos.append(dict(id='E'+str(i+1),asiento_xyz_m=[*centro.round(6),round(altura,5)],n=len(q),
            h_min_mediana_max_m=np.percentile(q[:,4],[0,50,100]).round(4).tolist(),
            distancia_max_rectangulo_m=round(np.linalg.norm(fuera,axis=1).max(),4),
            variacion_omitir_banco_m=round(np.linalg.norm(alterno[i]-centro),4),
            variacion_solo_altos_m=round(np.linalg.norm(solo_altos[i]-centro),4)))
    return dict(origen='EPSG:25830 trasladado. E − 437250, N − 4572050, H − 900. Cotas locales en metros.',
        vuelo='13/09/2025 · 437-4573 · consultar Arte/Precision/Teselas_2025.json',
        credito='Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es.',
        hipotesis='Posición por ajuste de paso común a siete conjuntos de retornos. En E4 solo hay un punto. Anchura y fondo de los asientos se estiman con las fotos de 2012 y 2025. Cara superior según P83 de alturas sobre la rasante. No se ha medido la sección.',
        ancho_m=1.39,fondo_m=.50,alto_m=h_asiento,separacion_m=round(np.linalg.norm(d),5),
        angulo_desde_E_grados=round(np.rad2deg(np.arctan2(*t[::-1])),5),t=t.round(9).tolist(),
        bancos=asientos,norte=norte(asientos,t,n),trigo=carcel())
if __name__=='__main__':
    resultado=estudiar(vuelo(Path(sys.argv[1])))
    (raiz/'Lectura_moviles.json').write_text(json.dumps(resultado,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Bancos, retornos y altura',len(resultado['bancos']),sum(g['n']for g in resultado['bancos']),resultado['alto_m'])
