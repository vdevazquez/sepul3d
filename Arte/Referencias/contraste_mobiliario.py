"""Intersección de rayos de tres vistas históricas. Las posiciones no acreditan permanencia.
Las vistas de 2016 y 2018 no se vuelven a publicar. Referencias y atribuciones en LEEME.md.
"""
from lectura_moviles import *
from silueta import vistas,puntos,cam,orig,t,n

def solve(i,factor=1):
 nombre,h,f0,obs,alto=vistas[i]
 f=f0*factor
 def residuo(p):
  x,y,z,a,b,c=p
  return np.r_[((cam(p,f,h)(puntos)-obs)/5).flatten(),(z-1.6)/.3,c/.035]
 r=least_squares(residuo,[7,-23,1.6,.1,.25,.0],bounds=([-50,-80,.5,-1.2,-1,-.2],[50,-8,3,1.2,1,.2]))
 pos=orig+r.x[0]*t+r.x[1]*n
 return np.r_[pos,r.x[2]+78.88,r.x[3]+np.arctan2(t[1],t[0]),r.x[4:]],f,[480,h/2]
def resolver(pose,uv):
 def residuo(u):
  return np.ravel([proyectar(p,[u],f,c)[0]-px for(p,f,c),px in zip(pose,uv)])
 r=least_squares(residuo,[51,-20,84.6])
 return r.x,residuo(r.x)
def cruzar(pose,px,delta=0):
 p,f,c=pose
 X,Y,Z,az,el,bank=p
 R=Rotation.from_euler('ZYX',[az,bank,el]).as_matrix()
 a,b=(np.array(px)-c)/f
 r=np.array([a,1,-b])@R.T
 m=79.25
 for j in range(10):
  x,y,_=np.array([X,Y,Z])+r*(m-Z)/r[2]
  m=piso(x,y)+delta
 return np.array([x,y,m])
K=leer(raiz/'Camaras_moviles.json')['castillo']
alto=[(177,325),(171,255)]
bajo=[(278,426),(347,339),(55,683)]
derecha=[(702,427),(814,335),(903,671)]
poses=[solve(0),solve(1),(K[0]['pose'],K[0]['focal_px'],[480,621])]
def modelo(parte,i,j,u,h):
    q=np.array(edificios[parte][1][0])
    t=(q[i]-q[j])/np.linalg.norm(q[i]-q[j])
    return np.r_[q[j]+u*t+.66*np.array([t[1],-t[0]]),h]
def foto(k):
    return K[k]['pose'],K[k]['focal_px'],[480,621]
def aplique(uv,xyz):
    pr=np.array([proyectar(p,[xyz],f,c)[0]for p,f,c in poses[:len(uv)]])
    orig,err=resolver(poses[:len(uv)],uv)
    pruebas=[]
    for a in range(3):
        for b in range(3):
            for c in (range(3)if len(uv)==3 else [0]):
                v=[mat[0][a],mat[1][b],foto(c)]
                u,r=resolver(v[:len(uv)],uv)
                pruebas.append(np.linalg.norm(u-orig))
    return dict(observaciones_px=uv,xyz_modelo_m=np.round(xyz,5).tolist(),xyz_interseccion_m=orig.round(5).tolist(),
        separacion_3d_m=round(np.linalg.norm(orig-xyz),4),proyeccion_modelo_px=pr.round(2).tolist(),
        error_imagen_modelo_px=np.linalg.norm(pr-uv,axis=1).round(2).tolist(),error_interseccion_px=np.linalg.norm(err.reshape(-1,2),axis=1).round(2).tolist(),
        variantes=len(pruebas),desplazamiento_interseccion_mediana_max_m=np.percentile(pruebas,[50,100]).round(4).tolist())
def movil(toma,px,identificacion):
    r=[]
    for a in mat[toma]:r.append(cruzar(a,px))
    xy=r[1][:2]
    en_planta=np.linalg.norm(nube[:,:2]-xy,axis=1)
    altos=(nube[:,4]>.18)&(nube[:,4]<1.80)
    cerca=nube[altos&(en_planta<.60)]
    return dict(tipo=identificacion,toma=['2016','2018','Trigo_2016'][toma],pie_estimado_px=px,xyz_candidato_m=r[1].round(4).tolist(),
        variacion_foco_m=round(np.linalg.norm(np.array(r)-r[1],axis=1).max(),4),
        retornos_altos_a_060_m=len(cerca),alturas_min_max_relativas_m=np.percentile(cerca[:,4],[0,100]).round(3).tolist()if len(cerca)else[],
        distancia_retorno_alto_m=round(en_planta[altos].min(),4))
if __name__=='__main__':
    nube=vuelo(Path(sys.argv[1]))
    edificios=leer(Path(sys.argv[2])/'Base_Sepulveda/Volumenes_Catastro.json')
    mat=[[solve(j,k)for k in [.95,1.,1.05]]for j in range(2)]
    mat.append([(q['pose'],q['focal_px'],[640,480])for q in leer(geom/'control_carcel.json')['variantes']])
    luces={
        'sur24_0751':aplique(alto,modelo(751,4,6,math.dist(edificios[751][1][0][4],edificios[751][1][0][6])-.537,84.891)),
        'esquina25_0750':aplique(bajo,modelo(750,2,3,4.461,84.907)),
        'norte_0817':aplique(derecha,leer(geom/'control_aplique.json')['propuesta']['centro_XYZ_m'])}
    no_fijar=[movil(0,[519,665],'bolardo'),movil(0,[543,719],'bolardo con pie fuera de campo'),
        movil(0,[483,640],'banco de madera central'),movil(1,[838,561],'poste junto a terraza'),
        movil(1,[914,562],'poste junto a terraza')]
    no_fijar+=[movil(2,px,'jardinera '+str(i+1))for i,px in enumerate([[331,905],[607,875],[813,845],[949,821],[1023,803]])]
    res=dict(fuentes='Vistas de Castillo en 2016, 2018 y 2025 según Silueta.csv, LEEME.md y Camaras_moviles.json. Control de Cámara de la Cárcel de 2016 en Geometria/control_carcel.json. PNOA LiDAR 437-4573 de 13/09/2025.',
        lecturas='Coordenadas de píxel desde izquierda y arriba a 960 × 720, 960 × 620 y 960 × 1242 en las vistas del Castillo. Cárcel de 2016 a 1280 × 960.',
        metodo='Intersección según error cuadrático en píxeles. En 2016 y 2018 se varía la focal aparente un 5 %. En 2025 se alternan tres parejas de bancos de control. Las posiciones estimadas no sustituyen las declaradas en cada modelo.',
        luces=luces,no_fijar=no_fijar,
        reserva='Intersección de los pies aparentes con la rasante de 2025, no nivelada en campo. Se consideran altos los retornos de 18 cm a 1,80 m sobre la rasante. No encontrar puntos compatibles no demuestra la ausencia de elementos delgados o retirados temporalmente.')
    (raiz/'Contraste_mobiliario.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    for k,v in luces.items():print(k,v)
    for k in no_fijar:print(k['tipo'],k['xyz_candidato_m'],k['variacion_foco_m'],k['retornos_altos_a_060_m'],k['distancia_retorno_alto_m'])
