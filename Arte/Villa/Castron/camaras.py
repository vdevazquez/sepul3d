"""Anclajes leídos sobre las dos vistas públicas del Catastro.
Las posiciones de ventanas y puertas se ajustan a las fotos y se conservan
los residuos de imagen. Sin publicar fotos ni identificar ocupantes.
"""
from ajuste import *
from math import sin,cos
def ejes(k,c):
    x,y,z,t,h,s,f=c[:7]
    v=np.array([sin(t)*cos(h),-cos(t)*cos(h),sin(h)])
    r=np.array([cos(t),sin(t),0])
    u=np.cross(v,r)
    r*=1 if k=='Impares'else -1
    return np.array([x,y,z]),v,r*cos(s)+u*sin(s),u*cos(s)-r*sin(s),f
def proyectar(k,c,p):
    o,v,r,u,f=ejes(k,c)
    a=np.asarray(p)-o
    return np.array([400+f*(a@r)/(a@v),225-f*(a@u)/(a@v)]).T
def recuperar(k,c,x,y):
    o,v,r,u,f=ejes(k,c)
    d=v+r*(x-400)/f+u*(225-y)/f
    return o-d*(o[1]/d[1])
# Anclajes fijos en la planta. Las medidas verticales del arranque del zócalo
# y la puerta se constriñen con el vuelo sobre el terreno.
lectura={
 'Impares':dict(sha256='46993e56604509c8e37ea8a97b2261e28b57179a1ceb64c08deb232f2c4aaa2c',
   pos=[-4.297,9.041,79.981,.711,.207,.01,578.],
   base=79.05,
   puntos=[
     ['zócalo',0,0,0,216,408,3],['zócalo',0,-7.87,0,18,383,5],
     ['cable',0,0,1.58,225,249,21],['zócalo',16.584,0,0,688,379,11],
     ['puerta',0,-1,0,528,274,3.8],['puerta',0,1,0,563,277,3.8],['umbral',0,-1,0,529,374,4],['umbral',0,1,0,563,373,4],
     ['puerta',1,-1,0,755,311,6],['puerta',1,1,0,770,313,6],['umbral',1,1,0,769,364,4.6]],
   huecos=[ # centro aproximado sur-norte, planta, vértices en orden
     [0,0,[(317,242),(436,254),(436,325),(316,321)]],
     [0,1,[(320,68),(433,113),(433,175),(318,142)]],
     [1,1,[(504,141),(571,163),(572,212),(505,197)]],
     [2,0,[(622,287),(666,294),(666,336),(624,334)]],
     [3,0,[(700,300),(728,302),(729,340),(701,337)]],
     [4,1,[(744,236),(765,243),(765,271),(744,265)]],
     [5,0,[(786,314),(807,316),(807,343),(787,342)]]]),
 'Pares':dict(sha256='0b603ef787408c5e31b37318cae65da50299de6d30b185e87330b740913034e3',
   pos=[-5.22,10.76,80.011,.722,.211,.0,585.],
   base=79.343,
   puntos=[
     ['zócalo',0,0,0,726,413,3],['zócalo',32.41,0,0,55,339,5],
     ['alero',32.41,.148,87.745,74,172,3],
     ['zócalo',16.364,0,0,235,352,6],
     ['puerta',0,-1,0,423,287,3.8],['puerta',0,1,0,384,287,5],['umbral',0,-1,0,422,365,3.8],['umbral',0,1,0,385,365,5],
     ['puerta',1,-1,0,138,289,3.5],['puerta',1,1,0,123,290,3.5],['umbral',1,1,0,119,337,3.5]],
   huecos=[
      [0,0,[(639,282),(524,284),(524,341),(641,346)]],
      [0,1,[(637,149),(527,167),(526,215),(638,208)]],
      [0,2,[(635,29),(533,55),(532,101),(637,79)]],
      [1,1,[(447,178),(378,186),(380,232),(448,225)]],
      [1,2,[(451,81),(381,100),(382,139),(451,124)]],
      [2,0,[(314,286),(268,287),(266,325),(312,327)]],
      [3,0,[(214,288),(176,288),(173,320),(212,322)]],
      [5,0,[(96,288),(70,289),(66,317),(93,317)]]])
}
def anclas(k,c):
    l=lectura[k]
    z0,h,d,w,zh,alto,*e=c[7:]
    p=[]
    for tipo,x,y,z,i,j,s in l['puntos']:
        if tipo=='zócalo':a=x,y,z0
        elif tipo=='alero':a=x,y,z
        elif tipo=='cable':continue
        else:a=e[x*3+1]+.5*zh*y,0,z0+(0 if tipo=='umbral' else alto)
        p.append((a,(i,j),s,tipo))
    for n,r,a in l['huecos']:
        z=z0+h+r*d
        for (u,v),(x,y) in zip([(-1,1),(1,1),(1,0),(-1,0)],a):
            if x>800:continue
            p.append(((e[n]+w*u*.5,0,z+1.414*v),(x,y),4.6 if n<2 else 6.7,'ventana'))
    return p
def calibrar(k):
    l=lectura[k]
    # Posición y orientación, inclinación, giro, focal, nivel de acceso,
    # alféizar, piso, luz de ventana, hueco de puerta y ejes de reparto.
    x0=np.array(l['pos']+[l['base'],1.061,2.823,2.464,1.054,2.198,3.022,8.314,13.553,19.37,24.576,29.89])
    sigma=np.array([3,3,.435,.39,.273,.045,132,.138 if k=='Impares'else .026,.136,.112,.184,.128,.112,.45,.32,.45,.45,.31,.405])
    def res(c):
        q=anclas(k,c)
        a,b,s,t=zip(*q)
        return proyectar(k,c,a)-b,np.array(s),q
    def error(c):
        r,s,q=res(c)
        y=np.r_[(r/s[:,None]).ravel(),(c-x0)/sigma]
        # El vuelo sitúa el rellano de la única entrada en rampa a 979,32 m.
        # El canto superior del último hueco ha de quedar bajo el alero.
        if k=='Pares':
            y=np.r_[y,(c[7]-79.336)/.023,max(0,c[7]+c[8]+2*c[9]+1.414-87.344)/.043]
        return y
    sol=least_squares(error,x0,x_scale='jac',loss='soft_l1',bounds=(x0-2.85*sigma,x0+2.85*sigma))
    assert sol.success
    c=sol.x
    r,s,q=res(c);e=np.linalg.norm(r,axis=1)
    ids,p,uv,en,(a,b,fin)=marco(k)
    origen,frente,derecha,arriba,f=ejes(k,c)
    ojo=np.r_[en(origen),origen[2]]
    def vec(p):return np.r_[en(origen+p)-ojo[:2],p[2]].round(9).tolist()
    return dict(local=c.round(8).tolist(),ojo=ojo.round(8).tolist(),frente=vec(frente),derecha=vec(derecha),arriba=vec(arriba),focal_px=round(f,6),lienzo_px=[800,450],
        archivo_sha256=l['sha256'],referencia='Dirección General del Catastro. Fotografía exterior vinculada a los portales 1 y 3.' if k=='Impares'else 'Dirección General del Catastro. Fotografía exterior vinculada a los portales 2 y 4.',
        residuo_en_imagen_px=stats(e),anclas=[[t,list(np.round(a,4)),b,round(float(z),3),y]for (a,b,y,t),z in zip(q,e)])
if __name__=='__main__':
    d={k:calibrar(k)for k in grupos}
    for k,i in d.items():
        print(k,i['local'],i['residuo_en_imagen_px'],i['ojo'])
        print([[z[0],z[2],z[3]]for z in i['anclas']if z[3]>8])
    escribir(ruta/'Camaras.json',d)

