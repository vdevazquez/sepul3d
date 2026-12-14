"""Firme ante el Ayuntamiento. Entradas de recortar.py, suelo2025 y ajuste_trigo.
Uso  python medir.py /tmp/nube.npz
No presupone que una junta entre materiales sea un desnivel ni la forma de éste.
"""
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
import sys,json,hashlib
carpeta=Path(__file__).resolve().parent
arte=carpeta.parents[1]
sys.path.insert(0,str(arte/'Referencias'))
from lectura_moviles import piso, leer
lineas=leer(arte/'Referencias/Ajuste_Trigo.json')
fachada=np.asarray(leer(arte.parent/'BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json')[551][1][0])
A=fachada[2]
T=fachada[1]-A
W=np.linalg.norm(T)
T/=W
N=np.array([T[1],-T[0]])
def xy(s,d):
    return A+np.asarray(s)[...,None]*T+np.asarray(d)[...,None]*N

def nube(path):
    n=np.load(path)
    x,y,z,c,i=(np.asarray(n[k],float) for k in ('x','y','z','c','i'))
    ventana=(x>5)&(x<61)&(y>-62)&(y<-20)
    x,y,z,c,i=[a[ventana] for a in (x,y,z,c,i)]
    return np.c_[x,y,z,i,c,piso(x,y)]

def cruces(q):
    # Discontinuidad en el límite de material, con pendiente independiente a ambos lados.
    u,v=((q[:,:2]-lineas['A'])@np.array([lineas['u'],lineas['v']]).T).T
    filas=[]
    for signo,lado,lo,hi in [(1,'izquierdo',5,24),(-1,'derecho',15,43)]:
        st=lineas['margen_'+lado]
        for centro in range(lo+1,hi+1,2):
            def estima(k,banda=1.17,h=.35,ancho=3):
                d=signo*(v-np.interp(u,st['u_m'],st[k]))
                g=(abs(u-centro)<ancho)&(abs(d)<banda)&(u>=lo)&(u<=hi)&(abs(q[:,2]-q[:,5])<h)&(q[:,4]==2)
                a,b,z=u[g]-centro,d[g],q[g,2]
                X=np.stack([a*0+1,a,b,a**2,abs(b),1.*(b>0)],axis=1)
                w=np.ones(len(a))
                for _ in range(7):
                    p=np.linalg.lstsq(X*w[:,None],z*w,rcond=None)[0]
                    r=X@p-z
                    w=1/np.sqrt(1+(r/.035)**2)
                return dict(salto_mm=round(p[-1]*1000,1),n=int(sum(g)),exteriores=int(sum(b>0)),residuo_rms_mm=round(np.mean(r*r)**.5*1000,1))
            a=estima('v_m')
            variantes=[a['salto_mm'],estima('v_m',h=.16)['salto_mm'],estima('v_m',banda=.90)['salto_mm'],
                  estima('v_m',ancho=2.5)['salto_mm']]+[estima(k)['salto_mm'] for k in ('v_umbral_5550_m','v_umbral_6350_m')]
            filas.append(dict(lado=lado,u_m=centro,**a,rango_sensibilidad_mm=[min(variantes),max(variantes)]))
    return filas

def modelo(b,s,d,k):
    lo,hi,c=float(b[0]),float(b[4]),float(b[8])
    # En la abscisa central el cambio está en c, con separación w.
    bajo=lo+b[1]*s+b[2]*s*s+b[3]*(d-3.5)
    alto=hi+b[5]*s+b[6]*s*s+b[7]*(d-4.5)
    centro=c+b[9]*s+b[10]*s*s
    w=b[11]+b[12]*s
    if k==0: f=np.clip(.5+(d-centro)/w,0,1)
    else:
        f=0.
        for j in range(k):
            # Ensayo alternativo de tabicas iguales con frente redondeado
            # en 2 cm. La longitud del tramo se reparte entre k módulos.
            f=f+(.5+.5*np.tanh((d-centro+(.5-(j+.5)/k)*w)/.02))/k
    return bajo+(alto-bajo)*f

def cambia(q,escribe=False):
    a=q[:,:2]-A
    s=a@T;d=a@N
    g=(s>.46)&(s<13.75)&(d>=2.52)&(d<=5.4)
    seleccion=g&(q[:,4]==2)&(abs(q[:,2]-q[:,5])<.45)
    s=s[seleccion];d=d[seleccion];h=q[seleccion,2];previa=q[seleccion,5]
    s0=(s-7.)/7.
    # Cotas relativas a 977,2 m. El ajuste no conoce la altura del pavimento de cada punto de prueba.
    p0=np.array([-.05,-.03,.0,-.01,.22,-.13,-.015,-.01,4.0,.38,.09,.75,.03])
    l=np.array([-.21,-.2,-.2,-.13,-.01,-.30,-.20,-.11,3.55,-.10,-.3,.27,-.24])
    r=np.array([ .11, .1, .2, .08, .42, .00, .20, .09,4.48, .81, .4,1.43, .24])
    def ajustar(k,m):
        def dif(b):
            return modelo(b,s0[m],d[m],k)+77.2-h[m]
        p=least_squares(dif,p0,bounds=(l,r),loss='soft_l1',f_scale=.025,max_nfev=70)
        return p.x
    def cifras(r):
        return dict(n=len(r),rms_mm=round(1000*np.mean(r*r)**.5,2),
           sesgo_mm=round(1000*np.median(r),2),mediana_mm=round(1000*np.median(abs(r)),2),
           p95_mm=round(1000*np.percentile(abs(r),95),2),max_mm=round(1000*np.max(abs(r)),2))
    grupos={'frentes_66cm':((s-.46)/.66).astype(int)%5,'fondo_20cm':((d-2.52)/.2).astype(int)%5}
    todos={}
    for k in [0,1,2,3,4,5]:
        p=ajustar(k,s>0)
        z=77.2+modelo(p,s0,d,k)
        control={}
        for clave,b in grupos.items():
            error=np.zeros_like(h)
            for bloque in range(5):
                m=b==bloque
                pp=ajustar(k,~m)
                error[m]=modelo(pp,s0[m],d[m],k)+77.2-h[m]
            control[clave]=cifras(error)
        nombre='continuo' if k==0 else f'{k}_saltos'
        todos[nombre]=dict(coeficientes=p.round(9).tolist(),ajuste=cifras(z-h),apartados=control)
    tabla=[]
    p=todos['continuo']['coeficientes']
    for pos in [1.,2.,3.,4.,5.,6.,7.,8.,9.,10.,11.,12.,13.]:
        u=(pos-7.)/7.
        b=p[8]+p[9]*u+p[10]*u*u
        a=b-(p[11]+p[12]*u)/2
        c=b+(p[11]+p[12]*u)/2
        extremos=np.array([a,c])
        cotas=900+77.2+modelo(p,u,extremos,0)
        pav=900+piso(*xy(pos,extremos).T)
        m=(abs(s-pos)<.5)&(d>=a)&(d<=c)
        tabla.append(dict(s_m=pos,centro_xy=xy(pos,b).round(3).tolist(),d_m=extremos.round(2).tolist(),cotas=cotas.round(3).tolist(),
            paso_cm=round(100*(cotas[1]-cotas[0]),1),modelo_actual_cm=round(100*(pav[1]-pav[0]),1),
            n_frente=int(sum(m)),cotas_medidas_m=sorted((900+h[m]).round(3).tolist())))
    if escribe:
        np.savetxt(carpeta/'Control.csv',np.c_[q[seleccion,:3],s,d,q[seleccion,3],previa],fmt='%.5f;%.5f;%.4f;%.5f;%.5f;%d;%.5f',header='Este_local;Norte_local;H_local;s;d;intensidad;H_malla_actual',comments='',encoding='utf-8')
    return dict(n_area=int(sum(g)),n_suelo=int(sum(seleccion)),n_suelo_descartados=int(sum(g&(q[:,4]==2)&~seleccion)),
        suelo_activo=cifras(previa-h),modelos=todos,perfiles=tabla)

if __name__=='__main__':
    q=nube(sys.argv[1])
    out=dict(titulo='Dos bandas diferentes ante el Ayuntamiento',fuente=lineas['fuente'],vuelo=lineas['vuelo'],
        sistema='EPSG:25830, origen local E 437250 N 4572050 H 900 m. Coordenadas s y d en metros desde A hacia T y N.',
        A=A.tolist(),T=T.tolist(),N=N.tolist(),ancho=W,fuente_malla=hashlib.sha256((arte/'Nube/suelo2025.json').read_bytes()).hexdigest(),
        cambio_de_material=cruces(q),frente_ayuntamiento=cambia(q,True))
    (carpeta/'Resultados.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    for k,v in out['frente_ayuntamiento']['modelos'].items():
        print(k, v['ajuste']['rms_mm'],[c['rms_mm'] for c in v['apartados'].values()])

