"""Faja de la Casa Consistorial. Una sola rasante, sin inventar aristas de escalones.
Después de medir.py ejecutar este script. Salida de trabajo en la carpeta local.
"""
from medir import leer,carpeta,piso,xy,A,T,N,modelo,np,hashlib,arte,json
from collections import Counter
import csv
original=leer(carpeta/'Resultados.json')
assert original['fuente_malla']==hashlib.sha256((arte/'Nube/suelo2025.json').read_bytes()).hexdigest()
control=np.loadtxt(carpeta/'Control.csv',delimiter=';',skiprows=1)
ajuste=original['frente_ayuntamiento']['modelos']['continuo']
P=ajuste['coeficientes']
def paso(x):
    t=np.clip(x,0,1)
    return t*t*(3-2*t)
def local(xy):
    q=np.asarray(xy)-A
    return q@T,q@N
def peso(s,d):
    return paso((s-.55)/1.07)*paso((13.70-s)/.96)*paso((d-2.55)/.79)*paso((5.39-d)/.45)
def proyectar(v,p,fraccion):
    s,d=local(v)
    z=piso(*v.T)
    w=fraccion*peso(s,d)
    return z*(1-w)+(modelo(p,(s-7.)/7.,d,0)+77.2)*w
def geometria():
    # 25 cm en interior, vértices exactamente iguales al MDT de 50 cm en el borde.
    filas=np.arange(370,420)
    cols=np.arange(344,405)
    ii,jj=np.meshgrid(filas,cols)
    s,d=local(np.c_[jj.ravel()/2-152.25,152.25-ii.ravel()/2])
    filtro=(s>=.55-.355)&(s<=13.70+.355)&(d>=2.55-.355)&(d<=5.39+.355)
    celdas=set(zip(map(int,ii.ravel()[filtro]),map(int,jj.ravel()[filtro])))
    V={};F=[]
    def clave(pt):
        return V.setdefault(pt,len(V))
    for i,j in sorted(celdas):
        x=j/2-152.25;y=152.25-i/2
        n=clave((x,y))
        esquinas=[]
        for a,b in [(0,-1),(1,0),(0,1),(-1,0)]:
            esquinas.append(clave((x+.25*(a+b),y+.25*(b-a))))
            if (i-b,j+a) in celdas:
                esquinas.append(clave((x+.25*a,y+.25*b)))
        for k,r in enumerate(esquinas):F.append([n,esquinas[k-1],r])
    return np.array(sorted(celdas)),np.array(list(V)),np.array(F)
def validador(C,V,F):
    K=V[F]
    d1=K[:,1]-K[:,0];d2=K[:,2]-K[:,0]
    D=d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]
    assert np.min(D)>0 and abs(.5*D.sum()-.25*len(C))<1e-8
    aristas=Counter(tuple(sorted((a,b)))for t in F for a,b in zip(t,np.roll(t,-1)))
    assert max(aristas.values())==2
    b=np.asarray([e for e,w in aristas.items() if w==1])
    assert np.allclose(np.linalg.norm(V[b][:,0]-V[b][:,1],axis=1),.5)
    assert peso(*local(V[b.ravel()])).max()==0
    base=(control[:,:2,None]-K[:,0,:].T[None,...]).transpose(0,2,1)
    u=(base[:,:,0]*d2[:,1]-base[:,:,1]*d2[:,0])/D
    v=(d1[:,0]*base[:,:,1]-d1[:,1]*base[:,:,0])/D
    valid=(u>=-1e-5)&(v>=-1e-5)&(u+v<=1.00001)
    assert valid.any(axis=1).all()
    indices=np.arange(len(control)),valid.argmax(axis=1)
    a=u[indices];c=v[indices];t=indices[1]
    def medir(z):
        puntos=z[F]
        dz1=puntos[:,1]-puntos[:,0];dz2=puntos[:,2]-puntos[:,0]
        residual=puntos[t,0]+dz1[t]*a+dz2[t]*c-control[:,2]
        gx=(dz1*d2[:,1]-dz2*d1[:,1])/D
        gy=(d1[:,0]*dz2-d2[:,0]*dz1)/D
        return residual,np.hypot(gx,gy)
    return len(b),medir
def cifras(r):
    return dict(n=len(r),rms_mm=round(1000*np.mean(r*r)**.5,2),
        mediana_mm=round(1000*np.median(abs(r)),2),p95_mm=round(1000*np.percentile(abs(r),95),2),
        max_mm=round(1000*np.max(abs(r)),2))
def cuantiles(z):
    return np.round(np.percentile(z,[0,50,95,100]),5).tolist()

def main():
    C,V,F=geometria()
    b,medir=validador(C,V,F)
    origen=piso(*V.T)
    # La retícula interior no cambia la diagonal activa si no se altera z.
    r0,g0=medir(origen)
    assert np.abs((control[:,2]+r0)-control[:,6]).max()<.0001
    def obtener(p,w=.86):
        z=proyectar(V,p,w)
        r,g=medir(z)
        return z,r,g
    pcentral=peso(*local(control[:,:2]))>.95
    z,r,g=obtener(P)
    detalle={}
    for m in [.5,.65,.8,.86,.92,1.]:
        zz,rr,gg=obtener(P,m)
        detalle[str(m)]=dict(error=cifras(rr),pendientes=cuantiles(gg),correccion=cuantiles(zz-origen))
    assert np.max(abs(z-origen))<.122
    d=dict(celdas=C.tolist(),vertices=np.c_[V,z.round(7)].tolist(),triangulos=np.c_[F,np.zeros(len(F),dtype=int)].tolist())
    salida=carpeta/'Pie0551.json'
    salida.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
    informe=dict(sha256=hashlib.sha256(salida.read_bytes()).hexdigest(),
        uso='Estudio de altura. Se conserva la incertidumbre entre superficie continua y saltos pequeños. No asigna peldaños.',
        n_celdas=len(C),area_m2=.25*len(C),n_vertices=len(V),n_triangulos=len(F),aristas_con_malla=b,
        antes=cifras(r0),despues=cifras(r),antes_central=cifras(r0[pcentral]),despues_central=cifras(r[pcentral]),
        cuantiles='mínimo, mediana, percentil 95 y máximo',pendiente_original=cuantiles(g0),pendiente_propuesta=cuantiles(g),
        correccion_m=cuantiles(z-origen),peso_interior=.86,sensibilidad=detalle)
    print(informe['antes'],informe['despues'],informe['pendiente_propuesta'],informe['correccion_m'])
    (carpeta/'Malla.json').write_text(json.dumps(informe,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    with open(carpeta/'Ensayo.csv','w',encoding='utf8',newline='') as f:
        writer=csv.writer(f,delimiter=';')
        writer.writerow(['s','d','h_observada_m','h_inicial_m','h_propuesta_m','inicial_mm','propuesta_mm'])
        for a,b,c in zip(control,r,r0):
            writer.writerow([a[3],a[4],a[2],round(a[2]+c,5),round(a[2]+b,5),round(1000*c,2),round(1000*b,2)])
if __name__=='__main__':main()
