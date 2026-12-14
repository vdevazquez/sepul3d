"""Mide la placa de la portada y contrasta dos escalas de referencia de las fotografías.
Python con NumPy. Las fotos a resolución completa se consultan aparte.
"""
from pathlib import Path
import numpy as np
import csv, json, hashlib, sys, itertools
D=Path(__file__).resolve().parent
G=D.parents[1]
R=G.parent/'Referencias'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def leer(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def rect(a):
    x,y,j,k=a
    return np.array([[x,y],[j,y],[j,k],[x,k]],float)
def H(de,a):
    # Homografía exacta con cuatro vértices, centrada en los datos.
    q=de-de.mean(0)
    t=a-a.mean(0)
    u=np.c_[q,np.ones(len(q))]
    z=np.zeros_like(u)
    b=np.r_[t[:,0],t[:,1]]
    mat=np.c_[np.r_[np.c_[u,z],np.c_[z,u]],-np.r_[q,q]*b[:,None]]
    h=np.r_[np.linalg.solve(mat,b),1].reshape(3,3)
    p,r=np.eye(3),np.eye(3)
    p[:2,2]=-de.mean(0);r[:2,2]=a.mean(0)
    return r@h@p
def reproyectar(h,r):
    r=np.asarray(r)
    q=np.c_[r,np.ones(len(r))]@h.T
    return q[:,:2]/q[:,2:]
def centro(h,r):
    q=reproyectar(h,rect(r))
    w=np.linalg.norm(q[[1,2]]-q[[0,3]],axis=1).mean()
    z=np.linalg.norm(q[[0,1]]-q[[3,2]],axis=1).mean()
    return np.r_[q.mean(0),w,z]
def n(v):return np.array(v).round(6).tolist()
fotos={
 'regidor':dict(origen='https://upload.wikimedia.org/wikipedia/commons/5/53/Fachada_de_la_Casa_del_Regidor%2C_Sep%C3%BAlveda.jpg',
  original_px=[2672,2809],original_sha256='95de3a5438a77c93f744bcc5ee331f38a60115ef3da2cf45f6ba683aa19ad698',miniatura_px=[960,1009],
  borde_portal=[[1145,1918],[1519,1918],[1521,2420],[1148,2418]],
  numero=[1049,1884,1082,1917],placa2=[911,2092,1033,2193],placa=[1637,1980,1757,2059],
  lector_2_centro_miniatura=[382,683],esfera=[1184,579,1412,785],
  varios={'cartel_izquierdo':[121,1863,166,1952],'esfera_marca_IV':[1354,699,1386,732]}),
 'castillo':dict(origen='https://commons.wikimedia.org/wiki/File:Castillo_de_Fern%C3%A1n_Gonz%C3%A1lez,_Sep%C3%BAlveda.jpg',
  original_px=[2386,3086],original_sha256='9afefbb83282f0da42e7d767c979a14e3e97745642e3d72beea05665e90da43b',miniatura_px=[960,1242],
  borde_portal=[[1218,2114],[1424,2110],[1426,2427],[1217,2427]],
  numero=[1165,2091,1181,2110],placa2=[1093,2222,1156,2284],placa=[1487,2147,1554,2197],
  lector_2_centro_miniatura=[474,846],esfera=[1263,1145,1402,1303],
  varios={'cartel_izquierdo':[691,2086,714,2145]})}
def medidas():
    censo=R/'Direcciones.csv'
    with censo.open(encoding='utf-8-sig',newline='')as f:
        direccion,=[r for r in csv.DictReader(f,delimiter=';')if r['via_DGC']=='PZ ESPAÑA'and r['numero']=='1']
    pDGC=np.r_[float(direccion['X_local']),float(direccion['Y_local'])]
    assert direccion['segmento_mas_cercano']=='F0540-00-010'
    E=G/'Castillo/Mirada/Corona/Reloj_E.json'
    j=leer(E)
    fr=j['fachada'];z=fr['z_local_m']
    P=np.array(fr['inicio'] if 'inicio'in fr else fr['origen']);Q=np.array(fr['fin'])
    T=(Q-P)/np.linalg.norm(Q-P);N=T[::-1]*[1,-1]
    with (R/'Castillo.csv').open(encoding='utf-8-sig',newline='')as f:
        original={r['id']:rect([float(r[k])for k in ('d0_m_est','z1_m_est','d1_m_est','z0_m_est')])+[0,z]for r in csv.DictReader(f,delimiter=';')}
    plano=original['PB_portal']
    frente=original['frente'][[3,2,1,0]]
    anterior=leer(R/'Contraste_F01.json')['plano_0540']
    controles={};medias=[];f01=[]
    for i,(tag,r) in enumerate(fotos.items()):
        r['miniatura_sha256']=sha(R/'Fotografias'/(tag+'.jpg'))
        if len(sys.argv)>1:assert sha(sys.argv[1+i])==r['original_sha256']
        escala=np.array(r['miniatura_px'])/r['original_px']
        puertas=np.array(r['borde_portal'])
        r0=np.array(r['numero'])
        fc=np.array(anterior['esquinas_'+tag+'_px'])/escala
        A=H(fc,frente)
        M=H(puertas,plano)
        M1=H(plano,puertas)
        lectura=centro(M,r0)
        global1=centro(A,r0)
        medias.append(lectura);f01.append(global1)
        ocupacion=rect(r0).mean(0)*escala
        variantes=[]
        for dx1,dx2,dy1,dy2,sx,sy in itertools.product([-2.,0.,2.],repeat=6):
            ds=np.array([[dx1,dy1],[dx2,dy1],[dx2,dy2],[dx1,dy2]])
            variantes.append(centro(H(puertas+ds,plano),r0+[sx,sy,sx,sy]))
        variantes=np.array(variantes)
        delta={}
        for q in ('placa','placa2'):
            c=original[q].mean(0)
            delta[q]={'previo_m':n(c),'local_m':n(centro(M,r[q])[:2]),
               'desvio_m':n(centro(M,r[q])[:2]-c)}
        controles[tag]={'centro_en_miniatura_px':n(ocupacion),
           'distancia_a_segunda_lectura_px':round(float(np.linalg.norm(ocupacion-r['lector_2_centro_miniatura'])),4),
           'u_z_ancho_alto_segun_frente_m':n(global1),'u_z_ancho_alto_segun_portal_m':n(lectura),
           'control_placas_previas':delta,
           'sensibilidad_n':len(variantes),'minimo_u_z_m':n(variantes[:,:2].min(0)),'maximo_u_z_m':n(variantes[:,:2].max(0))}
    propuesta=np.mean(medias,0)
    u,z0=np.round(propuesta[:2],3)
    ancho=float(np.round(propuesta[2:].mean(),3))
    # Se conservan el color de ensayo y el trazo de los números 1 ya documentados.
    d=.027
    O=np.r_[P+T*u+N*d,z0]
    for k,j in controles.items():
        r=fotos[k]
        M=H(plano,np.array(r['borde_portal']))
        pred=reproyectar(M,[[u,z0]])[0]
        real=rect(r['numero']).mean(0)
        j.update(observado_px=n(real),predicho_px=n(pred),error_px=n(pred-real),
          distancia_centro_px=round(float(np.linalg.norm(pred-real)),5))
    return dict(credito='Fotografías de Jl FilpoC, 18/02/2025. CC BY-SA 4.0. Coordenadas anotadas sobre los originales. Solo se incluyen las miniaturas publicadas en Referencias.',
        sha256={k.relative_to(G.parent).as_posix():sha(k) for k in [R/'Castillo.csv',R/'Contraste_F01.json',censo,E]},
        fotos=fotos,
        observacion='Placa clara a la izquierda exterior del dintel, un 1 oscuro. Segundo lector sobre miniaturas sin consultar la malla, los demás puntos ni la estimación de la dirección.',
        sistema='U en metros desde la esquina izquierda de 0540, Z igual a cota menos 900. Distancia D por la normal positiva hacia la plaza.',
        traza='Dos homografías por imagen. Una utiliza los vértices de fachada del control F01. La otra utiliza el contorno inmediato del vano, común a ambas fotos y al modelo. La variación de perspectiva se controla con las dos placas laterales. El tamaño y la separación a la fábrica requieren medida en calle.',
        sensibilidad='Se ensayan 729 combinaciones por foto moviendo cada lado del contorno del vano ±2 px y el centro de placa ±2 px en la imagen original. El efecto de un posible retranqueo del plano de carpintería queda fuera de este intervalo.',
        caras_0540_u_z_m=n(frente),contorno_vano_u_z_m=n(plano),controles=controles,
        diferencia_entre_fotos_frente_m=n(np.abs(f01[0]-f01[1])),diferencia_entre_fotos_local_m=n(np.abs(medias[0]-medias[1])),
        placa=dict(numero=1,u_m=float(u),z_m=float(z0),d_m=d,ancho_m=ancho,alto_m=ancho,
           centro_xyz_m=n(O),eje_xy=n(T),normal_xy=n(N),distancia_xy_DGC_m=round(float(np.linalg.norm(pDGC-O[:2])),6),
           direccion_dgc='PZ ESPAÑA 1',direccion_xy_m=n(pDGC),arista='F0540-00-010'),
        limites='Hipótesis de placa cuadrada, anclaje, relieve y tipografía. El soporte de calle de F0542/29 dice PLAZA DEL TRIGO. Su posición no autoriza a cambiar la dirección catastral de 0540.')
if __name__=='__main__':
    d=medidas()
    (D/'Lectura.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    for k,t in d['controles'].items():print(k,t['u_z_ancho_alto_segun_portal_m'],t['distancia_centro_px'])
    print(d['diferencia_entre_fotos_frente_m'],d['diferencia_entre_fotos_local_m'],d['placa'])
