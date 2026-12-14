"""Estudio del tramo junto a España 5, sin integrar en el terreno ni en el juego.
Usar python medir.py /ruta/PNOA-LIDAR-2025-CyL_H05-0431_3-2_437-4573_NPC01.laz
Información obtenida de la web de la Asociación Cultural “Arco de la Villa” de Sepúlveda.
La referencia P26p se consulta solo para observaciones. No se distribuye la imagen.
"""
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
import sys, hashlib, json
aqui=Path(__file__).parent.resolve()
sys.dont_write_bytecode=True
sys.path.insert(0,str(aqui.parent))
from lectura_moviles import raiz,geom,leer,piso,proyectar,vuelo

# España 5. u crece hacia el portal 6, v se adentra en la plaza.
origen=np.array([78.01,-9.22])
fin=np.array([88.14,-12.43])
t=(fin-origen)/np.linalg.norm(fin-origen)
n=np.array([t[1],-t[0]])
def local(xy):
    return np.stack(((np.array(xy)-origen)@t,(np.array(xy)-origen)@n),axis=-1)
def planta(u,v):
    return origen+np.asarray(u)[...,None]*t+np.asarray(v)[...,None]*n
def suelo(u,v):
    return piso(*np.moveaxis(planta(u,v),-1,0))
envolventes=np.array([d['puntos']for d in leer(raiz/'mobiliario_soportales.json')])
ejes=local(envolventes.mean(axis=1))
pilares=local(envolventes)
bancos=leer(raiz/'Lectura_moviles.json')
sitios=np.array([d['asiento_xyz_m']for d in bancos['bancos']])[:4]
tb=np.array(bancos['t'])
nb=np.array([-tb[1],tb[0]])
bordes=np.array([[*(o[:2]+tb*i*.695+nb*j*.25),o[2]]for o in sitios for i in [-1,1]for j in [-1,1]])
# Casa del Regidor, anclas aproximadas en el plano delantero y vuelo.
P=np.array([47.35,-20.64])
Q=np.array([50.69,-11.28])
W=np.linalg.norm(P-Q)
T=(Q-P)/W
N=np.array([T[1],-T[0]])
def frente(u,z,v=0): return [*(P+u*T+v*N),z+78.88]
regidor=np.array([frente(0,3.8),frente(W,3.8),frente(2,2.95),frente(2.8,1.83),
          frente(4.723,3.14),frente(6.6,.63),frente(8.37,2.88),frente(9.24,1.74),
          frente(0,4,.72),frente(W,4,.72)])
# Observaciones de trabajo sobre la publicación de 601 por 300. Los extremos del balcón 
# y de su vuelo son correlativos. No son diez comprobaciones independientes.
reg_px=np.array([(146,14),(286,1),(176,27),(187,45),(212,23),(237,52),(257,24),(269,39),(145,14),(288,2)])
asientos_px=np.array([[264,53],[228,52],[176,52],[84,52]])
anchos_px=np.array([22,26,38,61])
arranques=np.array([[325,75],[345,88],[363,99],[380,111]])
# Los cuatro cantos lineales siguen x=pendiente*y+intersección. Se prescinde de extrapolar x<0.
pendiente=np.array([-2.08226,-1.34493,-.77488,-.39006])
interseccion=np.array([490.701,461.082,439.993,423.104])
inicio=np.array([85.9,-14.73,79.7,1.44,-.193,.0344,501.7,1.1,4.2,.30,.15,.003,-.02,79.14,0.])

def nodos(a,desplazamiento=0):
    u0,v0,w,h,d,m,z0,diag=a
    k=np.arange(4)
    u=u0+diag*k+desplazamiento
    return np.c_[planta(u,v0-w*k+d*(u-u0)),z0+m*(u-u0)-h*k]

def perfil(a,u):
    # Tres huellas intermedias, cuatro contrahuellas. El pie cae bajo el cuarto canto.
    u0,v0,w,h,d,m,z0,diag=a
    k=np.arange(4)
    return v0+d*(u-u0)-w*k,z0+m*(u-u0)-h*np.arange(5)

def laser(archivo):
    datos=vuelo(archivo)
    u,v=local(datos[:,:2]).T
    zona=(u>0)&(u<11)&(v>0)&(v<6)
    puntos=np.c_[u[zona],v[zona],datos[zona,2:4]]
    u,v,z,c=puntos.T
    validos=(v>3)&(z>78.5)&(z<79.4)&(c==2)
    a=puntos[validos,:3]
    M=np.c_[a[:,0],a[:,1]-4,np.ones(len(a))]
    plano=least_squares(lambda p:M@p-a[:,2],[-.015,.08,79.12],loss='soft_l1',f_scale=.025).x
    return puntos,a,plano,M@plano-a[:,2]

def ajustar(eco,plano,peso_pilar=1.,focal=None,sin_banco=0,limitar=True,
            libre=1.,centro=(300.5,150.),sin_anclas=False):
    # La dimensión de cada peldaño se ajusta libremente, sin imponer medidas de una norma.
    def residuos(p,detalle=False):
        cam=p[:7]
        u0,v0,w,h,d,m,z0,diag=p[7:]
        def foto(pts):return proyectar(cam[:6],pts,cam[6],centro)
        a=foto(regidor)-reg_px
        b=foto(sitios)-asientos_px
        anchos=np.ptp(foto(bordes)[:,0].reshape((-1,4)),axis=1)-anchos_px
        cabeza=foto(nodos(p[7:]))
        punta=foto(nodos(p[7:],4.))
        x0=cabeza-arranques
        beta=(punta[:,0]-cabeza[:,0])/(punta[:,1]-cabeza[:,1])
        desvio=[]
        for y in [118,168,220,296]:
            err=(cabeza[:,0]+(y-cabeza[:,1])*beta-(y*pendiente+interseccion))/np.hypot(pendiente,1.)
            desvio.extend(err[1:]if y==296 else err)
        res=(z0-np.dot([u0,v0-4,1],plano))
        pilar=foto([[*envolventes[1].mean(axis=0),z0-4*h+m*(ejes[1,0]-u0)]])[0]-[515,160]
        ue,ve,ze=eco.T
        discrepancia=np.maximum(0,(v0+d*(ue-u0)-ve-.03)-w*np.clip((z0+(ue-u0)*m-ze)/h,0.,1.))
        if detalle:
            def medmax(x):return np.percentile(np.linalg.norm(x,axis=1),[50,100]).round(3).tolist()
            return dict(mediana_maximo_regidor_px=medmax(a),mediana_maximo_bancos_px=medmax(b),
                        mediana_maximo_extremos_px=medmax(x0),
                        mediana_maximo_rectas_px=np.percentile(abs(np.array(desvio)),[50,100]).round(3).tolist(),
                        diferencia_pilar_px=pilar.round(3).tolist(),maximo_rebase_m=round(float(discrepancia.max()),5))
        if sin_banco:
            b[sin_banco-1]=0.
            anchos[sin_banco-1]=0.
        if sin_anclas:
            a[[0,1,8,9]]=0.
        return np.r_[(a/[2,2.7]).ravel(),(b/2.5).ravel(),anchos/3.,(x0/[3.5,3.]).ravel(),
                     np.array(desvio)/np.array([2.,2.,.7,.7]*3+[2.,.7,.7]),
                     res/.045,(m-plano[0])/(.009*libre),d/(.043*libre),diag/.2,cam[5]/.05,
                     (pilar/[18,10])*peso_pilar,cam[6]-focal if focal else 0.,discrepancia*limitar/.09]
    r=least_squares(residuos,inicio,loss='soft_l1',f_scale=1.5,max_nfev=160)
    assert r.success and .12<r.x[9]<.55 and .025<r.x[10]<.4
    return r.x,residuos(r.x,True)

def invertir(p,x,y,k=4):
    # Localizar la línea de losa en el plano inferior, excluida del ajuste.
    X,Y,Z,az,el,bank,f,u0,v0,w,h,d,m,z0,diag=p
    R=Rotation.from_euler('ZYX',[az,bank,el]).as_matrix()
    r=R@np.array([(x-300.5)/f,1.,(150-y)/f])
    s=(z0-k*h+m*(local(p[:2])[0]-u0)-Z)/(r[2]-m*np.dot(r[:2],t))
    return local(p[:2]+r[:2]*s)

def limites(a,cam):
    # Línea calibrada dentro de la foto. Excluir muros y márgenes de encuadre.
    r=[]
    for k in range(4):
        u=np.linspace(.2,8.5,8301)
        v=a[1]+a[4]*(u-a[0])-k*a[2]
        z=a[6]+a[5]*(u-a[0])-k*a[3]
        x,y=proyectar(cam[:6],np.c_[planta(u,v),z],cam[6],[300.5,150]).T
        visible=u[(u>=a[0]+a[7]*k)&(y<299.5)&(x>0)&(x<600.5)&(y>0)]
        r.append([float(visible[0]),float(visible[-1])])
    return np.round(r,3).tolist()

def main(archivo):
    sha=lambda ruta:hashlib.sha256(ruta.read_bytes()).hexdigest()
    info=leer(raiz.parent/'Precision/Teselas_2025.json')[0]
    assert sha(archivo)==info['sha256'],'Se necesita la tesela central indicada en Teselas_2025.json'
    bruto,eco,plano,dz=laser(archivo)
    opciones={'nominal':{},'sin_pilar':dict(peso_pilar=0.),'pilar_triple':dict(peso_pilar=3.),
        'sin_limite':dict(limitar=False),'pendientes_flexibles':dict(libre=3.),'sin_balcon':dict(sin_anclas=True),
        **{f'sin_banco_E{i}':dict(sin_banco=i)for i in range(1,5)},
        **{f'centro_{x}_{y}':dict(centro=(x,y))for x,y in [(290.5,150),(310.5,150),(300.5,140),(300.5,160)]}}
    medidas=[]
    for nombre,kw in opciones.items():
        p,c=ajustar(eco,plano,**kw)
        medidas.append((nombre,p,c))
    for f in [.95,1.05]:
        p,c=ajustar(eco,plano,focal=medidas[0][1][6]*f)
        medidas.append(('focal_'+str(f),p,c))
    p=medidas[0][1]
    a=p[7:]
    u0,v0,w,h,d,m,z0,diag=a
    lin=np.array([invertir(p,*xy)for xy in [(399,113),(411,285)]])
    presentacion=[]
    for nombre,q,c in medidas:
        v,z=perfil(q[7:],5.)
        presentacion.append(dict(id=nombre,camara=q[:7].round(9).tolist(),escalera=q[7:].round(9).tolist(),
            paso_m=round(q[9],5),alto_m=round(q[10],5),salto_m=round(4*q[10],5),
            giro_grados=round(float(np.degrees(np.arctan(q[11]))),5),pie_en_u5_m=round(z[-1],5),
            diferencia_juego_en_u5_m=round(float(suelo(5,v[-1])-z[-1]),5),controles=c))
    arr=np.array([q[7:]for _,q,c in medidas])
    lineas=[]
    u,v,z,c=bruto.T
    zona=(u>=1.2)&(u<=6.2)
    bajo=v0+d*(u-u0)-3*w
    alto=v0+d*(u-u0)
    pasos=zona&(v>=bajo)&(v<=alto)
    rellano=zona&(v>pilares[:4,:,1].max())&(v<bajo)
    def cuenta(mascara):
        return dict(clase2=int(np.sum(mascara&(c==2))),todas_entre_78_y_79_5=int(np.sum(mascara&(z>78)&(z<79.5))))
    def intervalo(v):return np.array([np.min(v),np.median(v),np.max(v)]).round(5).tolist()
    # Termina en la cara exterior de los apoyos. Lo que sucede bajo el vuelo queda sin respaldo.
    borde=round(float(pilares[:4,:,1].max()),5)
    for u in np.linspace(1.2,6.2,51):
        vs,zs=perfil(a,u)
        hip=[perfil(q,u)for q in arr]
        pie=[suelo(u,V[-1])-Z[-1]for V,Z in hip]
        alt=float(suelo(u,vs[0]))
        inf=float(suelo(u,vs[-1]))
        lineas.append(dict(u=round(float(u),2),v=vs.round(6).tolist(),z=zs.round(6).tolist(),
            z_juego_arriba=round(alt,6),z_juego_abajo=round(inf,6),dz_arriba=round(alt-zs[0],6),
            dz_pie=round(inf-zs[-1],6),dz_juego=round(alt-inf,6),ancho_hasta_pilar=round(vs[-1]-borde,6),
            intervalo_dz_pie=intervalo(pie),intervalo_v_pie=intervalo([V[-1]for V,Z in hip]),
            intervalo_z_pie=intervalo([Z[-1]for V,Z in hip])))
    vis=limites(a,p[:7])
    print('Intervalos ópticos',vis)
    print('Ancho pie desde límite de pilares',borde,intervalo([o['ancho_hasta_pilar'] for o in lineas]))
    for o in presentacion:print(o['id'],o['paso_m'],o['alto_m'],o['salto_m'],o['giro_grados'],o['diferencia_juego_en_u5_m'])
    print('Lectura u=5',lineas[38])
    # Redondear y agrupar en celdas, sin copiar coordenadas LAS ni códigos de atributos.
    celdas,recuento=np.unique(np.floor(eco[:,:2]*10).astype(int),axis=0,return_counts=True)
    foto=dict(publicacion='P26p, 13/02/2026. Captura sin fecha acreditada.',
        credito='Información obtenida de la web de la Asociación Cultural “Arco de la Villa” de Sepúlveda.',
        url='https://elpregonerodesepulveda.es/index.php/92-noticias/10751-inicio-de-las-obras-de-pavimentacion-en-la-plaza-de-espana-de-sepulveda',
        fecha_consulta='14/12/2026',ancho=601,alto=300,intervalos_visibles_u_m=vis,
        control_fuera_de_ajuste_linea_losa_uv_m=lin.round(4).tolist(),
        observacion='Línea longitudinal de la acera inferior. La función y la continuidad no constan.')
    suelos=dict(sha256=info['sha256'],fecha='13/09/2025',ventana_uv_m=[[0,11],[3,6]],altura_m=[78.5,79.4],
          clase=2,cuenta=len(eco),min_v_m=round(float(eco[:,1].min()),5),
          formula='z = a · u + b · (v − 4) + c',abc=plano.round(9).tolist(),
          mediana_p95_maxima_abs_m=np.percentile(abs(dz),[50,95,100]).round(5).tolist(),
          celdas_decimetros_uv_cuenta=np.c_[celdas,recuento].tolist(),huellas=cuenta(pasos),abajo=cuenta(rellano))
    print('Suelo',suelos['abc'],suelos['cuenta'],suelos['min_v_m'],suelos['huellas'],suelos['abajo'])
    resumen={campo:intervalo([m[campo]for m in presentacion])for campo in ['paso_m','alto_m','salto_m','giro_grados','diferencia_juego_en_u5_m']}
    resumen.update({campo:intervalo([o[campo]for o in lineas])for campo in ['dz_pie','dz_arriba','ancho_hasta_pilar','dz_juego']})
    salida=dict(estado='Tramo de hipótesis previo a la obra anunciada. Fuera de producción.',
        origen_global=[437250,4572050,900],origen_xy_m=origen.tolist(),t=t.round(12).tolist(),n=n.round(12).tolist(),
        pilares_uv=pilares.round(5).tolist(),cara_exterior_m=borde,foto=foto,laser=suelos,
        parametros_camara='X, Y, Z, acimut desde +Y hacia −X, inclinación, alabeo en radianes y focal en px',
        parametros_escalera='u0, v0, huella, contrahuella, dv/du, dz/du, z0, decalaje inicial por canto',
        alternativas=presentacion,estadisticos='Mínimo, mediana, máximo. Sensibilidad, sin interpretación probabilística.',
        resumen=resumen,secciones=lineas,
        sha256={k:sha(ruta)for k,ruta in [('suelo2025',raiz.parent/'Nube'/'suelo2025.json'),
          ('muebles',raiz/'mobiliario_soportales.json'),('asientos',raiz/'Lectura_moviles.json')]})
    print('Resumen',resumen)
    (aqui/'Ajuste.json').write_text(json.dumps(salida,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':main(Path(sys.argv[1]))
