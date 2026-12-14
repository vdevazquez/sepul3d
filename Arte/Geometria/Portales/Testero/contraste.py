"""Comprueba la testera y el borde occidental de Trigo 2 frente a los pulsos de la única pasada de 2025."""
from pathlib import Path
import hashlib,sys,json,csv
import numpy as np,shapely as sh
from scipy.stats import theilslopes
P=Path(__file__).resolve().parent
G=P.parents[1];A=G.parent
src=G.parents[1]/'BaseOriginal'/'Base_Sepulveda'/'Volumenes_Catastro.json'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def leer(f):return json.loads(f.read_text())
def red(a):return round(float(a),6)
def vec(v):return np.round(v,6).tolist()
def estad(t):
    return dict(zip(('min','p05','mediana','p95','max'),vec(np.percentile(t,[0,5,50,95,100]))))
def ajuste(u,w):
    a,b,low,high=theilslopes(w,u,method='joint')
    return dict(inicio=red(b),avance=red(a),intervalo_pendiente_95=[red(low),red(high)],residuo_abs=estad(abs(w-a*u-b)))
def vertical(i):
    a,b=np.array(f[i][1][0][(1 if i==549 else 0):][:2])
    L=np.linalg.norm(b-a);T=(b-a)/L;N=np.array([-T[1],T[0]])
    return a,b,T,N,L,*((XY-a)@np.stack((T,N),axis=1)).T
def cuerpo():
    a,b,T,N,L,u,v=vertical(549)
    perim=(u>=.12)&(u<=4.5)&(abs(v)<.74)&(z>=77.67)&(z<83.75)&(c==6)
    def test(m):
        fit=ajuste(u[m],v[m])
        leave=[]
        for k in np.where(m)[0]:
            r=m.copy();r[k]=False
            tt=ajuste(u[r],v[r])
            leave.append([tt['inicio'],tt['avance']])
        return dict(n=int(m.sum()),primeros=int(m.__and__(n==1).sum()),u=estad(u[m]),v=estad(v[m]),z=estad(z[m]),
          desplazamiento_abs_DGC=estad(abs(v[m])),ajuste=fit,al_omitir_un_eco_inicio=estad(np.array(leave)[:,0]),
          mediana_rgb8=vec(np.median(rgb[m],axis=0)),intensidad=estad(i[m]))
    serie={}
    for nombre,m in [('pared',perim&(z>=78.68)),('solo_primeros',perim&(z>=78.68)&(n==1)),('pared_con_zocalo',perim),
          ('nucleo',perim&(u<=3.42)&(z>=78.68)),('mitad_norte',perim&(u>=1.70)&(z>=78.68))]:
        serie[nombre]=test(m)
    m=perim&(z>=78.68)
    modelo=serie['pared']['ajuste']
    p=a+N*modelo['inicio'];q=b+N*(modelo['inicio']+L*modelo['avance'])
    perfil=leer(A/'Precision/Fueros/Perfil.json')
    hueco=sh.distance(sh.Point(perfil['calle'][-1]),sh.LineString([p,q]))
    return dict(extremos=vec([a,b]),largo_m=red(L),criterio='Clase 6, entre 0,12 y 4,5 m a lo largo del testero de sur a norte. Distancia transversal menor de 74 cm. V positivo hacia el exterior. Franja en Z local de 78,68 a 83,75 m, ampliada hasta 77,67 solo en la prueba con zócalo.',
        pruebas=serie,recta_estimativa=vec([p,q]),separacion_al_remate_calle_del_pretil_m=red(hueco),
        control='La pendiente se estima con Theil-Sen. El intervalo supone medidas independientes, por lo que es exclusivamente descriptivo en esta pasada. El extremo norte se extrapola fuera de las muestras. Las aristas, la colisión y los arranques se conservan.',
        observaciones=vec(np.stack([u[m],v[m],z[m],n[m],nn[m]],axis=1)))
def borde():
    a,b,T,N,L,u,v=vertical(548)
    p=sh.Polygon(f[548][1][0])
    dentro=sh.contains_xy(p,x,y)
    m=(u>-.21)&(u<L+.15)&(abs(v)<.5)&(z>82.26)&(z<82.66)
    k=np.where(m)[0];k=k[np.argsort(u[k])]
    bajo=dentro&(z>81.25)&(z<81.75)
    aZ=ajuste(u[m],z[m]);aV=ajuste(u[m],v[m])
    qp=[]
    for idx in k:
        terc=np.where((t==t[idx])&(n==2))[0]
        eco=dict(u=red(u[idx]),v=red(v[idx]),z=red(z[idx]),c=int(c[idx]),i=int(i[idx]),rgb=vec(rgb[idx]),n_retorno=int(n[idx]),n_total=int(nn[idx]))
        if len(terc):
            r=terc[0];eco['segundo']=dict(u=red(u[r]),v=red(v[r]),z=red(z[r]),c=int(c[r]),i=int(i[r]))
        qp.append(eco)
    assert len(qp)==12 and sum('segundo'in h for h in qp)==10
    return dict(extremos=vec([a,b]),largo_m=red(L),apoyos_interiores=int(sum(dentro)),clase_6_interiores=int(sum(dentro&(c==6))),banda_de_forjado_m=estad(z[bajo]),n_forjado=int(sum(bajo)),
        criterio='Ventana de 0,50 m a cada lado del segmento, rebasando 0,21 m por el sur y 0,15 m por el norte en planta. Se admiten 82,26 < Z < 82,66 m independientemente de la clase. Un segundo retorno se asocia solo cuando comparte tiempo GPS exacto.',
        n=int(sum(m)),dobles=int(sum(m&(nn==2))),tope_m=estad(z[m]),ajuste_vertical=aZ,ajuste_transversal=aV,observaciones=qp,
        cota_ensayo=[aZ['inicio'],red(aZ['inicio']+L*aZ['avance'])],control='Se distinguen dos alineaciones de barrido muy próximas. El estado de la protección, relleno y composición no se identifican a partir de este muestreo. Alternativa fuera de juego.')
def visibilidad():
    filas=list(csv.DictReader((G/'Presencia/Sectores_muestras.csv').read_text(encoding='utf-8-sig').splitlines(),delimiter=';'))
    return [dict(vista=q['vista'],id=q['id'],casco=int(q['muestras_Casco']),estudio=int(q['muestras_estudio']),porcentaje=red(q['porcentaje']))for q in filas if q['vista'] in ('EV098','EV114')and q['id']in ('F0548-00-000','F0549-00-001')]
if __name__=='__main__':
    f=leer(src);data=np.load(sys.argv[1])
    x,y,z,c,t,n,nn,i=[data[k]for k in ('x','y','z','c','t','n','nn','i')]
    XY=np.stack((x,y),1)
    rgb=(np.stack((data['r'],data['g'],data['b']),1)/256).astype(int)
    assert np.array_equal(np.unique(data['p']),[7531])
    archivos=[src,G/'Techos/partes.json',G/'Techos/Casco_2025.glb',G/'Presencia/Sectores_muestras.csv',A/'Trigo/Sur_ensayo.glb',A/'Precision/Fueros/Perfil.json',P/'extraer.py',P/'contraste.py']
    d=dict(sha256={str(q.relative_to(A.parent)):sha(q)for q in archivos},sha256_laz_4572_4573=data['huellas'].tolist(),fecha='2025-09-13',pasada=7531,
      vista='Suma de triángulos de cada tramo proyectado a 320 × 180 con oclusión, en la malla A.',visibilidad=visibilidad(),F0549_00_001=cuerpo(),F0548_00_000=borde())
    assert 548 in leer(G/'Techos/partes.json')
    (P/'Medidas.json').write_text(json.dumps(d,ensure_ascii=False,indent=1)+'\n')
    print(d['F0548_00_000']['cota_ensayo'],d['F0549_00_001']['separacion_al_remate_calle_del_pretil_m'])
