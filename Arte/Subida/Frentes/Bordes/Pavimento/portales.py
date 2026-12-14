"""Discontinuidades a comprobar ante las dos entradas del pórtico de El Salvador.
El ajuste usa ecos de la pasada 7531. Las dimensiones de las rejas se leen del modelo.
No crea escalones, rellanos ni nuevas rutas.
"""
from canal import *
from hashlib import sha256
import subprocess
ARCHIVO=R/'../../../../Referencias/Salvador_ensayo.glb'
def metal():
    b=ARCHIVO.read_bytes()
    assert b[:4]==b'glTF' and len(b)==int.from_bytes(b[8:12],'little')
    fin=20+int.from_bytes(b[12:16],'little');g=json.loads(b[20:fin]);assert b[fin+4:fin+8]==b'BIN\x00'
    n=next(n for n in g['nodes']if n['name'].endswith(' · Metal'))
    assert all(k not in n for k in ['scale','rotation','matrix'])
    p=g['meshes'][n['mesh']]['primitives'];assert len(p)==1
    a=g['accessors'][p[0]['attributes']['POSITION']]
    assert a['type']=='VEC3' and a['componentType']==5126
    v=g['bufferViews'][a['bufferView']]
    arr=np.ndarray((a['count'],3),'<f4',buffer=b,offset=fin+8+v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',12),4))+n['translation']
    return arr[:,[0,2,1]]*[1,-1,1]
def control_suelo(puntos):
    test="""import {height,wall} from '../../../../../PrototipoWeb/geo.js'
    const data=JSON.parse((await import('node:fs')).readFileSync(0,'utf8'))
    console.log(JSON.stringify(data.map(p=>[height(p),wall(p,.275,true)?.id??null])))
    """
    a=json.loads(subprocess.run(['node','--input-type=module','-e',test],input=json.dumps(puntos.tolist()),text=True,cwd=R,check=True,capture_output=True).stdout)
    z=np.array([q[0]for q in a])
    return z,[q[1]for q in a],abs(z-M.suelo(puntos)).max()
def base(a,b,f):
    G=M.huella(396)
    t=G[b]-G[a];t/=norma(t)
    return G[a]+f*(G[b]-G[a]),t,t[::-1]*[1.,-1.]
def local(xy,o,t,n):
    return (xy-o)@t,(xy-o)@n
def q(x):return round(float(x),5)
def xyz(w,k,s,e):
    i=np.where(k)[0];i=i[np.argsort(s[i])]
    return np.column_stack([s[i],e[i],w.z[i],w.c[i],w.h[i],w.pulso[i],w.r[i],w.m[i]]).round(5)
def fuera(X,y,s):
    # La reserva es una banda longitudinal completa, no un punto aislado.
    saltos=[];errores=[];n=0
    for a in np.arange(-2.,2.5,.50):
        excluye=(s>=a)&(s<a+.50)
        if not excluye.any() or np.linalg.matrix_rank(X[~excluye])<X.shape[1]:continue
        p=minimo(X[~excluye],y[~excluye])
        n+=1;errores.extend(y[excluye]-X[excluye]@p);saltos.append(p[-1])
    return dict(reservas=n,error=errors(np.array(errores)),delta_borde=qs(saltos)if X.shape[1]>6 else None)
def ajustes(w,s,e):
    sem=(abs(s-.25)<2.2)&(e>=-.65)&(e<1.75)&(w.c==2)
    k=sem&(e>.12)
    X=np.column_stack([np.ones(len(e)),s,e,s*s,s*e,e*e])
    p=minimo(X[k],w.z[k])
    fondo=sem&(e<=.12)
    base=dict(campo=['1','s','e','s²','se','e²'],coeficientes=p.round(6),exterior_error=errors(w.z[k]-X[k]@p),
        ecos_exteriores=xyz(w,k,s,e),ecos_cercanos=xyz(w,fondo,s,e))
    ventana=[]
    for r0,r1 in [(-1.8,2.2),(-1.55,1.75),(-1.0,1.50),(-.7,.86)]:
        for unico in [False,True]:
            ok=sem&(s>r0)&(s<r1)&((w.m==1)if unico else True)
            xs=X[ok];ys=w.z[ok];ss=s[ok]
            pruebas=[]
            for u in [None,-.32,-.21,-.12,-.06,.03,.18,.30]:
                Z=xs if u is None else np.column_stack([xs,e[ok]<u])
                if np.linalg.matrix_rank(Z)<Z.shape[1]:continue
                a=minimo(Z,ys)
                pruebas.append(dict(hipotesis_e=u,n_interior=None if u is None else int((ok&(e<u)).sum()),
                    salto_m=None if u is None else q(a[-1]),error=errors(ys-Z@a),omitir_medio_metro=fuera(Z,ys,ss)))
            ventana.append(dict(rango_s=[r0,r1],solo_simples=unico,n=len(xs),pruebas=pruebas))
    return dict(superficie_exterior=base,ventanas=ventana)
def estudio(w,nombre,b,r):
    o,t,n=b
    s,e=local(w.xy,o,t,n)
    V=metal();a,u=local(V[:,:2],o,t,n)
    J=(abs(a)<r+.05)&(abs(u+.32)<.08)&(V[:,2]<115)
    z=V[J,2]
    assert len(z)>70
    cortes=[]
    for v in [-.32,0,.30,.55,1.80,2.40,3.2]:
        dd=np.linspace(-r,r,51)
        p=o+v*n+dd[:,None]*t
        zz,ids,err=control_suelo(p)
        cortes.append(dict(e=v,z_malla=qs(zz),z_eje=q(zz[25]),z_arranque_reja_menos_suelo=qs(z.min()-zz),
              obstaculo_en_eje=ids[25],delta_malla_regular_max_m=q(err)))
    k=(abs(s)<1.80)&(e>=0)&(e<5)&(w.c==2)
    centro=(abs(s)<r)&(e>=0)&(e<5)&(w.c==2)
    sal=dict(centro_teorico=o,tangente=t.round(8),normal_exterior=n.round(8),semivano_teorico=r,
        metal_glb=dict(vertices=len(z),rango_s=qs(a[J])[[0,-1]],rango_e=qs(u[J])[[0,-1]],z_min_max=qs(z)[[0,-1]]),
        cortes_medidos_desde_modelo=cortes,apoyos_terreno_1_8=w.clase(k),primer_eco_en_anchura_3_60=q(e[k].min()),
        primer_eco_en_hueco_glb=q(e[centro].min()))
    if nombre=='poniente':
        sal.update(ajustes(w,s,e))
        z0=(s>=.20)&(s<1.70)&(e>-.55)&(e<-.12)&(w.z>110)&(w.z<112)&np.isin(w.c,[1,2])
        z1=z0&(w.m==1)
        j=np.isin(w.pulso,w.pulso[z0&(w.m>1)])
        sal['franja_retrasada']=dict(ventana_se=[.20,1.70,-.55,-.12],todas=w.clase(z0),simples=w.clase(z1),detalle=xyz(w,z0,s,e),otros_retornos_mismo_pulso=xyz(w,j&~z0,s,e))
        sal['criterio']='La pendiente delante del vano es estable. La pequeña zona retrasada a cota casi constante y la superficie exterior no localizan una contrahuella continua. El signo del salto depende del corte.'
    else:
        v=(abs(s)<1.8)&(e>=0)&(e<2.4)&(w.z<112)
        sal['lectura_bajo_alero']=dict(observaciones=w.clase(v),detalle=xyz(w,v,s,e))
        sal['criterio']='El desnivel junto a la reja procede de comparar dos modelos. La clase 2 deja un vacío al pie. Las fotografías prueban una escalera, sin cotas actuales de cada borde.'
    print(nombre,sal['metal_glb'],sal['primer_eco_en_hueco_glb'])
    print(cortes[1])
    return sal
def generar(w):
    f=dict(origen='EPSG:25830, E 437250 y N 4572050. Cota absoluta = 900 m + Z.',sha256_glb=sha256(ARCHIVO.read_bytes()).hexdigest(),
        referencia='s crece al sur en poniente y al norte en levante. e es positiva al exterior. Orígenes reconstruidos a partir del modelo provisional de 0396, sin replantear las jambas.',
        muestras=['s','e','z','clase','intensidad','pulso_local','retorno','n_retornos'],serie_cuantiles=[0,.05,.50,.95,1])
    for nombre,info,r in [('poniente',(1,0,.281),.862),('levante',(5,4,.515),1.145)]:
        f[nombre]=estudio(w,nombre,base(*info),r)
    print(f['poniente']['franja_retrasada'])
    return f
if __name__=='__main__':
    datos=generar(Nube(sys.argv[1]))
    if '--guardar'in sys.argv:guardar('Portales.json',datos)
