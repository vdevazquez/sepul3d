"""Firme, vados y pretil de los números pares. Un único dominio de alturas
para Blender y la marcha. Las tabicas de acceso al 4 se modelan aparte.
"""
from alfonso import *
from rampa import tira,z_via,emitir
from control import localizador
from collections import Counter
import shapely as sh
import zstandard,base64
V0=np.array([-31.13,-30.45,-29.3,-28.61,-28.17,-27.86,-27.65,-27.43,-27.21,-26.985,-26.76,-26.531,
             -26.20,-25.887,-25.601,-25.393,-25.169,-25.064,-24.968,-24.783,-24.51,-24.244,-24.116,-23.99,-23.862,-23.497,-22.75,-21.5,-20.3])
def estaciones():
    j=[4.127,5.824,6.3,6.63,6.824,6.949,7.238,7.382,7.59,7.828,8.019,8.335,8.588,8.889,9.3,9.68,9.942,10.3,10.65,11.027,11.44,12.681,13.773,13.927,14.18,14.44,15.12,16.9,17.41,26,27.56,31,34.4,36.98,37.346,37.445,37.847,
       38.432,38.957,39.064,39.402,40.5,42.473,47.26,51.48,52.724,53.025,53.16,53.32,54.1,56.074,59.86,60.055,60.309,60.53,64.22,66.38,68.527,70.43]
    return np.round(np.r_[np.concatenate([np.linspace(u,v,num=int(np.ceil((v-u)/0.746)),endpoint=False)for u,v in zip(j,j[1:])]),j[-1]],5)
def eje_cuenca(t):
    return np.interp(t,[28.8,30.5,33.6,36.64,40.293],[7.087,7.248,7.583,7.713,7.745])
def muro_de_cuenca(p):
    u,v,z,g,k=p.T
    libre=k.astype(int)%5!=1
    # El retorno de coronación forma una línea continua. Se excluyen
    # el suelo del camino, la cara interior y las copas contiguas.
    s=-v
    pred=72.29+(s-28.8)*.173
    ok=(abs(u-eje_cuenca(s))<.423)&(abs(z-pred)<.144)&libre
    linea=[]
    for a in [28.843,29.442,30.5,31.64,32.694,33.6,34.607,35.6,36.64,37.58,38.67,39.61,40.293]:
        i=ok&(abs(s-a)<.683)
        delta=np.median(z[i]-pred[i]) if sum(i)>2 else 0.
        linea.append([eje_cuenca(a),-a,69.948,72.29+(a-28.8)*.173+delta,.706,sum(i)])
    return np.asarray(linea).round(5).tolist()
def cuenca(d,p):
    # Dos pisos distintos a ambos lados de la contención del nº 6. El
    # replanteo gira con su cara. Las franjas altas forman la otra cuesta.
    x,y,z,g,n=p.T
    ocup=(n.astype(int)%5!=1)&(g==2)&(x>2.91)&(x<14.22)&(y< -26.571)&(y> -42.1)&(z<73.)
    l=x[ocup];t=-y[ocup];h=z[ocup];q=l-eje_cuenca(t)
    def rasante(a,b):
        alto=a<eje_cuenca(b)
        sel=(q<-.208 if alto else q>.207)&(abs(t-b)<.924)&(abs(l-a)<.988)
        if sum(sel)<5:sel=(q<-.17 if alto else q>.17)&(abs(t-b)<1.405)&(abs(l-a)<1.492)
        if sum(sel)<2:return None
        m=h[sel]-(t[sel]-b)*(.184 if alto else .012)
        med=np.median(m)
        val=abs(m-med)<.105
        if sum(val)<3:return med
        s=(t[sel]-b)[val];v=(l[sel]-a)[val]
        w=1/(.156+s*s+v*v)
        return w.dot(m[val])/sum(w)
    perfil=[40.445,38.866,37.198,35.632,34.021,32.317,30.773,29.692,29.25,28.829,28.555,28.22,27.75,27.54,27.239,26.86,26.643,26.413,26.111,25.785,25.426,25.061,24.534,23.99]
    for fila in d:
        u=fila[0,0]
        if u>15.12:break
        w=np.interp(u,[11.44,12.681,13.773,14.18,15.12],[1,.725,.382,.15,0])
        prev=fila[:,2].copy()
        v=-fila[:,1].copy()
        v[:len(perfil)]=(1-w)*v[:len(perfil)]+w*np.array(perfil)
        r=u+(eje_cuenca(v)-7.087)*np.interp(u,[4.127,6.63,7.59,10.36],[0.,1.,1.,0.])
        base=altura(xy(np.c_[r,-v]))
        for i,(a,b,c) in enumerate(zip(r,v,base)):
            if u>13.249 and b<26.83 or i>=23:continue
            mezcla=np.interp(b,[27.48,28.25,28.84,29.638],[0,.27,.87,1.])*np.interp(u,[4.127,5.824,11.44,12.66],[0,1,1,0])
            # Conservar los hombros y los derrubios que aparecen en la malla
            # original. El sesgo de mezcla se corrige solo al pie de la pared.
            lado=a-eje_cuenca(b)
            if lado<0:mezcla*=np.interp(lado,[-.88,-.39,-.205],[0.,.86,.97])
            else:mezcla*=np.interp(lado,[.15,.297,.46,.65],[.97,.41,.035,0.])
            canal=rasante(a,b) if mezcla>0.001 else None
            if canal is not None:c=(1-mezcla)*c+mezcla*canal
            if a>9.6 and b<30.68:
                m=np.interp(a,[9.6,10.8,12.2,14.1],[.12,.52,.87,0.])*np.interp(b,[24.61,26.,27.45,28.28,30.6],[0,.23,.69,.97,1.])
                c=c*(1-m)+m*np.interp(-b,V0,prev)
            fila[i]=[a,-b,c]
    return d
def levantar(p):
    u,v,z,g,k=p.T
    validos=k.astype(np.uint32)%5!=1
    z0=z_via(u)+np.maximum(u-68.,0)*.087
    m=(abs(z-z0)<.31)&(g==2)&validos
    class corredor:
        def __init__(self,pos,ancho):
            self.q=m&(abs(v-pos)<=ancho)
        def __call__(self,x):
            sel=self.q&(abs(u-x)<1.17)
            if sum(sel)<6:sel=self.q&(abs(u-x)<2.21)
            if sum(sel)<3:return altura(xy([x,-23.81]))[0]
            return z_via(x)+max(x-68.,0)*.087+np.median((z-z0)[sel])
    arr=corredor(-23.832,.41)
    asfalto=corredor(-22.546,.63)
    eje=corredor(-21.29,.49)
    def serial(x):
        fondo=altura(xy([[x,y] for y in V0]))
        h0,h1,h2=arr(x),asfalto(x),eje(x)
        margen=np.interp(x,[6.63,13.927,17.41,33,38.4,53.16,60.,70.43],[-.008,.004,.014,.025,.038,.023,.034,.027])
        peaton=h0+margen
        s=fondo.copy()
        s[-5:-1]+=.14*(np.array([h0-.005,h0+.002,h1,h2])-fondo[-5:-1])
        # Se evita interpolar suavemente entre la cara alta y la cara
        # baja de la contención. El ascenso al nº 4 sigue la lectura propia.
        con_muro=(14.18<=x<=53.025 or x>=60.309)
        if con_muro:
            s[17:24]=[peaton+.008,peaton+.006,peaton+.004,peaton+.001,peaton-.004,peaton-.009,h0+.004]
            s[16]=peaton+.009
            s[15]=peaton+.011 if x<60.2 else fondo[15]
            s[14]=fondo[14]
            if x>60.15:
                s[15]=fondo[12]+.035
                s[16]=peaton+.015
            s[19:24]=np.maximum(fondo[19:24],s[19:24]-.014)
        if 13.925<=x<=14.442:
            c=np.interp(-V0, [23.9,25.1,26.8,27.88,28.75,30.], [70.46,70.427,70.42,70.488,70.56,70.55])
            s[2:15]=s[2:15]*(x-13.925)/.517+c[2:15]*(14.442-x)/.517
        if x<=13.93:
            # Portón bajo el voladizo. La foto sí identifica la transición de tierra a hormigón.
            for j,y in enumerate(V0):
                if y>=-24.65 or y< -30.78:continue
                q=np.interp(x,[6.6,8.7,10.4,12.1,13.93],[0,.31,.89,1.,1.])
                t=np.interp(-y,[24.61,26.,27.45,28.28,30.6],[0,.03,.096,.18,.21])
                a=np.interp(x,[7.1,11.6,13.93],[70.01,70.28,70.43])+t*np.interp(x,[11,13.93],[1.,.61])
                s[j]+=q*(a-s[j])
        if 37.346<=x<=39.064:
            # La pasarela de acceso ocupa un segundo nivel. El patio
            # conserva las cotas del suelo que asoma debajo de la escalera.
            s[17:21]=np.interp(-V0[17:21],[24.51,24.78,24.96,25.067],[72.077,72.114,72.151,72.162])+.032*(x-38.2)
        if 53.16<=x<=60.055:
            # Rampa de garaje, bajo el tendido. Solo se corrige el hundimiento
            # en la zona de oclusión del alero, sin mover el pie de la fachada opuesta.
            g=np.interp(x,[53,54,57,60.2],[72.714,72.718,72.66,72.74])
            y=np.interp(-V0,[23.81,24.193,24.82,25.55,26.57,27.072,28.32,29.87,31.13],
               [h0,h0-.004,h0-.006,h0-.081,g+.235,g+.121,g+.015,g-.025,s[0]])
            w=np.clip((x-53.26)/2.,0.,.92)
            s[1:24]=(1-w)*y[1:24]+w*s[1:24]
        return np.c_[np.full(len(V0),x),V0,s]
    return cuenca(np.stack([serial(x)for x in estaciones()]),p)
def armadura(p,d):
    # Rangos visibles del muro, con interrupciones en los accesos 4 y 2.
    tabla=[]
    for a,b in [(14.18,37.346),(39.064,53.025),(60.309,70.43)]:
        def eje(x):return np.interp(x,[14.1,19.,31.,37.,43.,53.,60.,70.5],[-25.51,-25.48,-25.44,-25.415,-25.34,-25.217,-25.177,-25.13])
        m=[]
        for t in d:
            x=t[0,0]
            if not a<=x<=b:continue
            u,v,z,g,k=p.T
            h=t[19,2];val=(k.astype(np.uint32)%5!=1)&(abs(u-x)<1.39)&(abs(v-eje(x))<.356)&(abs(z-h-.825)<.239)
            L=z[val]-(u[val]-x)*.067
            q=np.median(L)if len(L)>2 else h+.841
            m.append([x,eje(x),min(h-.41,t[12,2]-.335),q,.591,len(L)])
        tabla.append(m)
    extremos=[
        [[14.18,-25.51,69.47,71.35,.517,0],[14.18,-27.96,69.41,71.392,.516,0]],
        [[53.025,-25.217,70.87,73.86,.525,0],[53.025,-26.98,71.23,73.268,.521,0]],
        [[37.377,-25.48,70.42,72.497,.176,0],[37.455,-27.721,70.42,73.15,.167,0]],
        [[39.02,-25.48,70.415,72.497,.176,0],[38.962,-27.725,70.415,73.156,.167,0]]]
    return dict(pretiles=[np.array(t).round(5).tolist()for t in tabla]+extremos+[muro_de_cuenca(p)],
        escalones=[[-24.99,-25.173,72.335],[-26.728,-26.991,72.713],[-26.991,-27.254,72.875],[-27.254,-27.517,73.037],[-27.517,-27.742,73.199]],
        comprobacion='Perfil de paso para andar, sobre el plano actual de la entrada. Nº de tabicas y secciones inferidos.')
def escalera():
    # Centro de apoyo de la cápsula. El pie delantero alcanza el último
    # peldaño antes de que el centro toque el plano de la fachada.
    niveles=[[-24.794,72.114],[-24.891,72.145],[-25.161,72.346],[-25.55,72.431],[-26.117,72.506],[-26.531,72.572],
        [-26.757,72.615],[-26.985,72.762],[-27.211,72.929],[-27.433,73.06],[-27.655,73.185],[-27.73,73.20]]
    return dict(id='AV04',u=38.207,ancho=1.496,rasante=niveles,umbral=73.20)
def comparar(d,area,muro):
    f=localizador(area)
    registro={}
    for n,p in zip([2025,2018],d):
        u,v,z,g=p.T[:4]
        sel=(np.isin(g,[2,11]))&(u>6.61)&(u<70.45)&(v> -31.14)&(v< -20.303)
        if n==2025:sel&=p[:,4].astype(np.uint32)%5==1
        pisada=np.array(escalera()['rasante'])
        superior=np.interp(-v,-pisada[:,0],pisada[:,1])
        pre=altura(xy(p));post=f(xy(p),False)
        datos={}
        pared=np.asarray(muro['pretiles'][-1])
        pretil=np.interp(-v,-pared[:,1],pared[:,3])
        cuerpo=(abs(u-eje_cuenca(-v))<.494)&(v<=-28.843)&(v>=-40.22)
        for k,r in [('calzada',sel&(v>-23.89)),('acera',sel&(v<=-23.89)&(v>=-24.919)),
               ('patios',sel&(v<-25.88)),('conjunto',sel),('extension_total',np.isin(g,[2,11])),
               ('muro_6_entorno',cuerpo),('muro_6_frente_alto',cuerpo&(g==4)),
               ('cuesta_6', (g==2)&(u>4.18)&(u<eje_cuenca(-v)-.32)&(v<-28.744)&(v>-39.88)),
               ('rodadas_6',(g==2)&(u>eje_cuenca(-v)+.32)&(u<11.63)&(v<-28.744)&(v>-39.88)),('acceso_4_todas_las_cotas_vs_base',(u>37.445)&(u<38.958)&(v<-24.95)&(v>-27.712)),
               ('escalera',(u>37.445)&(u<38.958)&(v<-24.95)&(v>-27.712)&(z>72.195)&(z<73.7)),
               ('bajo_tablero',sel&(u>37.445)&(u<38.958)&(v<-25.76)&(v>-27.712))]:
            if n==2025:r&=p[:,4].astype(np.uint32)%5==1
            r&=np.isfinite(post)
            propuesta=superior if k=='escalera' else pretil if k.startswith('muro_6_')else post
            datos[k]=dict(anterior=stats(abs(z[r]-pre[r])),ahora=stats(abs(z[r]-propuesta[r])))
        registro[str(n)]=datos
        print(n,[(k,y['ahora'].get('n'),y['anterior'].get('p95'),y['ahora'].get('p95'))for k,y in datos.items()])
    escribir(fuera/'Control.json',registro)
def escribir_rasante(dato):
    datos=fuentes(dato)
    d=levantar(datos[0])
    area,informe=tira(d,3)
    ort=leer(casa/'Ortigales/Calzada.json')
    assert not set(map(tuple,area['celdas'])).intersection(map(tuple,ort['celdas']))
    e=armadura(datos[0],d)
    e['paso']=escalera()
    escribir(fuera/'Obra.json',e)
    comparar(datos,area,e)
    emitir(area,d.round(6).tolist(),informe,fuera)
if __name__=='__main__':escribir_rasante(Path(sys.argv[1]))
