"""Controles independientes de brillo digital e intensidad en el eje recuperado por altura."""
from pathlib import Path
import numpy as np,json,sys,hashlib,gzip
from scipy.spatial import cKDTree
R=Path(__file__).resolve().parent
P=R.parents[2]/'Planeamiento'
def leer(p):return json.loads(p.read_text())
def guardar(d):(R/'Optica.json').write_text(json.dumps(d,ensure_ascii=False,indent=1,default=lambda x:x.tolist())+'\n')
def resumir(v):
    if not len(v):return dict(n=0)
    return dict(n=len(v),cuartiles=np.quantile(v,[.25,.50,.75]).round(3))
A=np.array(leer(R/'Bandas_estudio.json')['datos'])
def proyectar(xy):
    # Mismas estaciones que recoge el material. Proyección ortogonal al tramo más próximo.
    mejor=np.full(len(xy),1.e6)
    F=np.zeros((len(xy),5))
    for a,b in zip(A[:-1],A[1:]):
        v=b[1:3]-a[1:3]
        h=np.clip(((xy-a[1:3])@v)/(v@v),0,1)
        d=xy-a[1:3]-v*h[:,None]
        l=(d*d).sum(axis=1)
        k=l<mejor
        mejor[k]=l[k]
        if not k.any():continue
        p=a+(b-a)*h[k,None]
        N=p[:,6:]
        e=(d[k]*N).sum(axis=1)/np.linalg.norm(N,axis=1)
        F[k]=np.column_stack([p[:,0],p[:,5],e,p[:,3],p[:,4]])
    return F.T
def evaluar(xy,v):
    keep=(xy[:,0]>-56)&(xy[:,0]<-19)&(xy[:,1]>24.50)&(xy[:,1]<41.50)
    s,u,e,r,l=proyectar(xy[keep]);v=v[keep]
    datos={}
    for n,a,b in [('A',53.2,64.6),('G',64.6,76.4),('B',76.4,85.8)]:
        k=(s>=a)&(s<b)&(u>0)&(u<A[-1,5])
        cortes={
            'banda_central':abs(e)<.18,
            'flanco_derecho':(e>=r+.14)&(e<-.32),
            'flanco_izquierdo':(e<l-.14)&(e>.32),
            'costado_der':(e<r-.10)&(e>=r-.65),
            'costado_izq':(e>l+.10)&(e<=l+.76),
            'fuera_der':(e<r-.85)&(e>r-1.62),
            'fuera_izq':(e>l+.96)&(e<l+1.65)}
        cv=[resumir(v[k&(e>m-.09)&(e<=m+.09)])for m in np.arange(-1.08,1.081,.18)]
        # Comparación interna por metro, para controlar las variaciones de exposición longitudinales.
        diff=[]
        for m in np.arange(a,b-.25):
            j=k&(s>=m)&(s<m+1)
            p=v[j&cortes['banda_central']];f=v[j&(cortes['flanco_derecho']|cortes['flanco_izquierdo'])]
            if len(p)and len(f):diff.append([round(float(m),2),int(len(p)),int(len(f)),round(float(np.median(p)-np.median(f)),2)])
        d=np.array(diff)[:,-1]
        datos[n]=dict(s=[a,b],selecciones={j:resumir(v[k&cond])for j,cond in cortes.items()},seccion_central=cv,
            diferencia_banda_menos_flancos_por_metro=diff,resumen_diferencia=resumir(d),metros_mas_claros=int((d>0).sum()))
    return datos
def coef(w,p):
    k=(p[:,0]>-84)&(p[:,0]<-51)&(p[:,1]>38)&(p[:,1]<87)
    p=p[k]
    data=leer(R/'Terraza.json')
    cp=np.array(data['referencia']);h=np.array(data['abscisas'])
    l=np.full(len(p),1.e7);s=np.zeros(len(p));e=np.zeros(len(p))
    for j,(a,b) in enumerate(zip(cp[:-1],cp[1:])):
        v=b-a;v/=np.linalg.norm(v)
        t=np.clip((p-a)@v,0,h[j+1]-h[j]);d=p-a-v*t[:,None]
        r=np.linalg.norm(d,axis=1);mejor=r<l
        l[mejor]=r[mejor];s[mejor]=t[mejor]+h[j]
        e[mejor]=np.copysign(r[mejor],d[mejor]@[v[1],-v[0]])
    return k,s,e
def terraza(w):
    from scipy.interpolate import CubicSpline
    k,s,e=coef(w,w[:,:2]);w=w[k]
    h=leer(R/'Terraza.json')['plataforma']
    p=h['coeficientes_z_y_pendiente_transversal']
    d=w[:,2]-CubicSpline(h['nudos_s_m'],p[:-1],bc_type='natural')(s)-p[-1]*e
    r,g,b=w[:,10:13].T/256
    verde=(g-r)/(g+r+.01);brillo=.2126*r+.7152*g+.0722*b
    c,h,ret,num=w[:,[3,4,6,7]].T
    def panel(mask):
        return dict(n=int(mask.sum()),simples=int((mask&(num==1)).sum()),intensidad=resumir(h[mask]),indice_verde=resumir(verde[mask]),brillo=resumir(brillo[mask]))
    base=(s>.1)&(s<47.6)
    casos=dict(plataforma=panel(base&(e>-1.55)&(e<-.62)&(c==2)&(num==1)),copas=panel(base&(e>.7)&(e<3.5)&(d>1)&(ret==1)&(num>1)),remate=panel(base&(e>=-.06)&(e<=.35)&(d>.32)&(d<=.93)&(num==1)&(h>=3500)))
    for a,b in [(1,10),(10,16.7),(16.7,19.8),(20,30),(33,36),(36,41),(42,47)]:
        casos[str(a)+'_'+str(b)]=panel(base&(s>a)&(s<b)&(e>.6)&(e<3.5)&(d<.4)&(d>-2.3)&(c>2)&(ret==1))
    return casos
def generar(src):
    w=np.load(src)
    origen=leer(P/'Procedencia.json')
    g=P/origen['producto_orto']
    assert hashlib.sha256(g.read_bytes()).hexdigest()==origen['producto_orto_sha256']
    a,f,c,v=np.loadtxt(g,delimiter=';').T
    resultados={}
    for orto in origen['ortos']:
        k=a==orto['año'];x,y,l=orto['esquina_y_paso_m']
        p=np.column_stack([x+(c[k]+.5)*l,y-(f[k]+.5)*l])
        resultados[orto['año']]=evaluar(p,v[k]/3.)
    for modo,sel in [('intensidad_suelo',w[:,3]==2),('intensidad_suelo_simple',(w[:,3]==2)&(w[:,7]==1))]:
        resultados[modo]=evaluar(w[sel,:2],w[sel,4])
    return dict(criterio='Suma de los tres canales RGB de la orto dividida entre tres, sin compensación radiométrica. Comparación de medianas a igual estación de una ventana central de 36 cm con las dos franjas de empedrado. La intensidad de la pasada 7531 se contrasta aparte. Su valor depende también de inclinación, oclusión y multiplicidad del retorno. La comparación de brillo no mide la anchura de las losas.',
        centro_de_bandas_m=np.arange(-1.08,1.081,.18).round(3),ancho_bandas_m=.18,series=resultados,
        terraza=terraza(w),fuente='Obra derivada de PNOA histórico, PNOA MA 2023, PNOA LiDAR ortoimagen expedita 2025 y LiDAR-PNOA-cob3 2022–2025, CC BY 4.0 scne.es. IGN y Sistema Cartográfico Nacional de España. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es.')
if __name__=='__main__':
    res=generar(sys.argv[1])
    for n,k in res['series'].items():
        print(n,[(j,a['metros_mas_claros'],a['resumen_diferencia']['n'],a['resumen_diferencia']['cuartiles'][1])for j,a in k.items()])
    if '--guardar'in sys.argv:guardar(res)
