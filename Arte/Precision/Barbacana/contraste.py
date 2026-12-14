"""Contraste de la malla regular y del frente con los retornos de la Barbacana."""
from pathlib import Path
import csv, json, hashlib
import numpy as np
from scipy.optimize import least_squares
D=Path(__file__).resolve().parent
def leer(path):return json.loads(Path(path).read_text(encoding='utf-8'))
def guardar(name,v):(D/name).write_text(json.dumps(v,ensure_ascii=False,allow_nan=False,indent=2)+'\n',encoding='utf-8')
ficha=leer(D/'roturas.json')
O,T,N=[np.array(ficha[q]) for q in ['O_local','T','N']]
L=[p for p in ficha['secciones'] if p['integrar']]
u,w,z,c,ndvi=np.loadtxt(D/'Observaciones.csv',delimiter=';',skiprows=1).T
xy=O+u[:,None]*T+w[:,None]*N
ruta=D.parents[1]/'Nube'/'suelo2025.json'
dem=np.asarray(leer(ruta))
sha=hashlib.sha256(ruta.read_bytes()).hexdigest()
def terreno(xy):
    x,y=xy.T
    f=2*(152.5+x)
    g=2*(152.5-y)
    i,j=f.astype(int),g.astype(int)
    a,b=f-i,g-j
    return np.where(a+b<=1,dem[j,i]*(1-a-b)+dem[j,i+1]*a+dem[j+1,i]*b,
        dem[j+1,i+1]*(a+b-1)+dem[j+1,i]*(1-a)+dem[j,i+1]*(1-b))
def resumen(v):
    r=np.abs(v)
    return dict(n=len(r),mediana_m=round(float(np.median(r)),3),
        p95_m=round(float(np.quantile(r,.95)),3),max_m=round(float(max(r)),3),
        dentro_025_m=int((r<=.25).sum()),sobre_05_m=int((r>.5).sum()))
def dist_3d(puntos,triangulos):
    # Proyección ortogonal. Fuera del triángulo se conserva el mínimo
    # de las distancias a los tres segmentos, incluidos sus extremos.
    a,b,d=triangulos.transpose(1,0,2)
    def prod(x,y):return np.einsum('ij,ij->i',x,y)
    e,f=b-a,d-a
    ee,ef,ff=prod(e,e),prod(e,f),prod(f,f)
    det=ee*ff-ef*ef
    assert min(det)>1e-12
    aristas=[(i,j-i,prod(j-i,j-i)) for i,j in [(a,b),(b,d),(d,a)]]
    salida=[]
    for p in puntos:
        h=p-a
        eh,fh=prod(e,h),prod(f,h)
        t=(eh*ff-fh*ef)/det
        v=(fh*ee-eh*ef)/det
        q=h-t[:,None]*e-v[:,None]*f
        delta=np.where((t>=0)&(v>=0)&(t+v<=1),prod(q,q),np.inf)
        for base,l,ll in aristas:
            h=p-base
            r=np.clip(prod(h,l)/ll,0,1)
            q=h-r[:,None]*l
            delta=np.minimum(delta,prod(q,q))
        salida.append(np.sqrt(min(delta)))
    return np.array(salida)
def analizar():
    f=(u>=L[0]['u'])&(u<=L[-1]['u'])&(np.abs(w)<1.50)&(z>=80.40)&(z<85.80)
    pts=np.column_stack((xy[f],z[f]))
    x,y=np.meshgrid(np.arange(4,31.01,.5),np.arange(57,17.99,-.5))
    p=np.stack((x,y,terreno(np.stack((x.ravel(),y.ravel()),axis=1)).reshape(x.shape)),axis=-1)
    a,b,c0,d=p[:-1,:-1],p[:-1,1:],p[1:,:-1],p[1:,1:]
    m0=np.concatenate([np.stack((a,c0,b),axis=2),np.stack((b,c0,d),axis=2)]).reshape(-1,3,3)
    m1=[]
    for a,b in zip(L,L[1:]):
        m1.extend([[a['arranque'],a['coronacion'],b['arranque']],[a['coronacion'],b['coronacion'],b['arranque']]])
    m1=np.asarray(m1)
    d0=dist_3d(pts,m0)
    d1=dist_3d(pts,m1)
    # Las distancias a los límites del parche son mucho mayores que d0.
    assert min(pts[:,0])>4+max(d0) and max(pts[:,0])<31-max(d0)
    assert min(pts[:,1])>18+max(d0) and max(pts[:,1])<57-max(d0)
    A=np.column_stack((np.ones(f.sum()),u[f]-11.25,z[f]-83.2))
    grupos=np.floor((u[f]-.5)/3).astype(int).clip(0,6)
    dcv=np.zeros(len(A))
    for k in range(7):
        prueba=(grupos==k)
        coef=least_squares(lambda v:(A@v-w[f])[~prueba],np.zeros(3),loss='soft_l1',f_scale=.10).x
        dcv[prueba]=np.abs(A@coef-w[f])[prueba]/np.sqrt(1+coef[1]**2+coef[2]**2)
    cotas={}
    for nivel in ['eje','pie','arranque','coronacion','banda']:
        m=np.asarray([s[nivel] for s in L])
        cotas[nivel]=resumen(terreno(m[:,:2])-m[:,2])
    # Ensayo de enlace posicional en trazas interpoladas cada 5 cm.
    U=np.linspace(.5,21.5,421)
    us=np.array([p['u'] for p in L])
    def linea(k):
        return np.array([np.interp(U,us,g) for g in np.array([p[k] for p in L]).T]).T
    pie,alto,eje=[linea(k) for k in ['pie','coronacion','eje']]
    encuentros={}
    for titulo,pos,ref in [('eje',eje[:,:2],eje[:,2]),('pie',pie[:,:2],pie[:,2]),
            ('pie_menos_025',pie[:,:2]-N*.25,pie[:,2]),
            ('W_240',O+T*U[:,None]+N*2.4,alto[:,2]),('W_250',O+T*U[:,None]+N*2.5,alto[:,2])]:
        des=terreno(pos)-ref
        encuentros[titulo]=resumen(des)
        encuentros[titulo].update(u_maximo_abs=round(float(U[np.argmax(abs(des))]),2),
            maximo_con_signo_m=round(float(des.max()),3),minimo_con_signo_m=round(float(des.min()),3))
    with (D/'Distancias.csv').open('w',encoding='utf-8-sig',newline='') as h:
        out=csv.writer(h,delimiter=';')
        out.writerow('u_m w_m z_local_m clase d3_malla_regular_m d3_frente_m d3_plano_excluyendo_tramo_m'.split())
        for fila in np.column_stack((u[f],w[f],z[f],c[f],d0,d1,dcv)):
            out.writerow(np.round(fila,4).tolist())
    informe=dict(sha256_suelo2025=sha,triangulos_recorte=len(m0),triangulos_frente=len(m1),
        distancia_3d_malla_regular=resumen(d0),distancia_3d_frente_ajustado=resumen(d1),
        distancia_3d_plano_excluyendo_tramo=resumen(dcv),
        discrepancia_vertical_malla_regular_en_cada_nivel=cotas,enlaces_cada_5cm=encuentros)
    guardar('Contraste.json',informe)
    print(json.dumps(informe,ensure_ascii=False))
if __name__=='__main__':analizar()
