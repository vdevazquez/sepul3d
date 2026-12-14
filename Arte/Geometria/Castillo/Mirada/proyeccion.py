"""Comparación espacial de la espadaña en la malla publicada.
Entrada: el control óptico de los tres años y el testigo de ojo de 03.
No se encaja la cámara a ninguna observación nueva.
"""
import sys,json,math,hashlib
import numpy as np
from pathlib import Path
from scipy.spatial.transform import Rotation
from scipy.optimize import least_squares
aqui=Path(__file__).resolve().parent
G=aqui.parents[1]
sys.path.insert(0,str(G))
sys.dont_write_bytecode=True
from leer_glb import primitivas
def leer(p):return json.loads(p.read_text(encoding='utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
ref=leer(aqui.parent/'control_camaras.json')
ojos=leer(aqui/'Ojos.json')
glb=aqui/'Anterior/Castillo_G.glb'
assert sha(glb)==ojos['control']['Castillo_ensayo.glb']
P=np.array([47.35,-20.64])
T=np.array([3.34,9.36])/math.hypot(3.34,9.36)
N=T[::-1]*[1,-1]
a=.196
X=T*math.cos(a)+N*math.sin(a)
Y=-T*math.sin(a)+N*math.cos(a)
Z=leer(G/'Techos/singulares.json')['Castillo']['espadana']['z_m']['mediana']-3.908
mundo=P+1.167*T-5.028*N
def xyz(u,v,z):return np.r_[mundo+u*X+v*Y,z+Z]
def correccion(p,h,q):
    # Convención común de las cámaras de comparación, arriba +Z, óptico +Y.
    d=np.asarray(q)-p[:3]
    a,b,r,f,dx,dy=p[3:]
    v=d@Rotation.from_euler('ZYX',[a,r,b]).as_matrix()
    x,y,z=v.T
    assert np.min(y)>0
    return np.asarray([480+dx+f*x/y,h/2+dy-f*z/y]).T
def adelantar(p,h,zojo,reloj):
    # El reloj es el único punto que se fija, en su propia posición de modelo.
    # Se hace un giro de la cabeza conservando el recorte y la inclinación lateral.
    v=p.copy();v[2]=zojo
    def error(x):
        v[3:5]=x
        return correccion(v,h,reloj)-correccion(p,h,reloj)
    sol=least_squares(error,v[3:5].copy(),gtol=1.e-12,ftol=1.e-13,xtol=1.e-12,max_nfev=100)
    v[3:5]=sol.x
    assert np.max(abs(error(sol.x)))<.00001
    return v
def giro(ojo):
    # Bisección esférica entre punta de la cruz y pie de la puerta,
    # sin desplazar el ojo. Encuadre a 56 grados, relación de aspecto 16/9.
    a=xyz(0,0,6.001)-ojo
    b=np.r_[P+T*5.55,78.89]-ojo
    d=a/np.linalg.norm(a)+b/np.linalg.norm(b)
    return np.r_[ojo,math.atan2(-d[0],d[1]),math.atan2(d[2],math.hypot(d[0],d[1])),0.,270/math.tan(math.radians(28.)),0.,0.]
# Lecturas en píxeles de copias de 960 de ancho. Referencias y licencias en LEEME.
# Los bordes de nido y el remate pétreo son aproximaciones de silueta, no puntos materiales.
lectura={'punta_cruz':[(406,111),(537,13),(420,4)],'centro_cruz':[(406,117),(537,18),(419,20)],
          'arco':[(406,165),(535,66),(416,127)],'perfil_izquierdo':[(391,142),(521,46),(390,84)],
          'campana_alta':[(407,178),(535,81),(415,171)],'campana_baja':[(407,197),(535,101),(415,201)],
          'nido':[(416,127),(546,26),(428,40)],'reloj':[(503,336),(607,242),(536,491)]}
error_lectura={k:[2,2,3] for k in lectura}
error_lectura.update(arco=[3,3,4],campana_alta=[3,3,5],campana_baja=[3,3,4],nido=[3,3,6],perfil_izquierdo=[3,3,4])
def modelo():
    source={n.split(' · ')[0]:np.unique(v,axis=0)for n,v,*_ in primitivas(glb)}
    hierro=source['Metal'];piedra=source['Piedra'];madera=source['Madera']
    esfera=source['Esmalte']
    reloj=np.r_[P+T*5.5105-.019*N,78.88+9.973]
    reloj_obs=esfera[((esfera[:,:2]-P)@N)>-.025].mean(0)
    assert np.linalg.norm(reloj_obs-reloj)<.001
    def metal(h):
        radio=hierro[np.abs(hierro[:,2]-h)<.00003]
        return radio.mean(0)
    def vec(q):return piedra[np.argmin(np.linalg.norm(piedra-q,axis=1))]
    def verificar(q,z):assert np.linalg.norm(q-z)<.00002,(q,z)
    punta=metal(Z+6.001)
    bajo=metal(Z+.31+.056);alto=metal(Z+1.579+.056)
    arco=vec(xyz(0,.34,3.009))
    izq=vec(xyz(-.991,.36,4.033))
    verificar(punta,xyz(0,0,6.001))
    verificar(bajo,xyz(0,0,.366))
    verificar(alto,xyz(0,0,1.635))
    verificar(arco,xyz(0,.34,3.009))
    verificar(izq,xyz(-.991,.36,4.033))
    brazo=hierro[np.abs(hierro[:,2]-Z-5.565)<.06].mean(0)
    verificar(brazo,xyz(0,0,5.565))
    mk={'punta_cruz':punta,'centro_cruz':brazo,'arco':arco,'perfil_izquierdo':izq,
        'campana_alta':alto,'campana_baja':bajo,'reloj':reloj_obs}
    return mk,madera[madera[:,2]>101],piedra[piedra[:,2]>99],hierro[hierro[:,2]>101]
def cuant(a):return np.round(np.quantile(a,[0,.5,.95,1]),4).tolist()
def calcular():
    mk,nido,piedra,hierro=modelo()
    todo={}
    for i,ano in enumerate(('2016','2018','2025')):
        h=ref['camaras'][i]['alto'];p=np.array(ref['camaras'][i]['pose_foco_descentrado'])
        altura=ojos['ojos'][ano]['z_ojo_m']
        v=p.copy();v[2]=altura
        y=adelantar(p,h,altura,mk['reloj'])
        z=giro(y[:3])
        d={'altura_añadida_m':float(altura-p[2]),'fijar_reloj_giro_rad':(y[3:5]-p[3:5]).tolist(),'lecturas':{}}
        for k,t in [('foto',p),('elevar',v),('ocular',y),('giro',z)]:
            A=540 if k=='giro' else h
            sol={clave:correccion(t,A,q)for clave,q in mk.items()}
            nube=correccion(t,A,nido)
            sol['nido']=np.array([np.mean(nube[nube[:,1]<nube[:,1].min()+1,0]),nube[:,1].min()])
            campos={name:dict(xy_uv=np.round(q,4).tolist())for name,q in sol.items()}
            if k!='giro':
                for name,q in sol.items():
                    obs=lectura[name][i];err=q-obs
                    campos[name].update(observada=obs,incertidumbre_lectura_px=error_lectura[name][i],
                        desplazamiento=np.round(err,4).tolist(),distancia=round(float(np.linalg.norm(err)),4))
            fila=dict(ancho=960,alto=A,pose=t.tolist(),yaw_visor_rad=-t[3],pitch_visor_rad=-t[4],
                      fov_vertical_centrada_grados=np.degrees(2*math.atan(A/(2*t[6]))),marcas=campos)
            if k!='giro':
                fila.update(error_agregado_px=cuant([r['distancia']for n,r in campos.items()if n not in ('reloj','nido')]))
            for nombre,capa in [('nido',nido),('fabrica',piedra),('cruz',hierro)]:
                uv=correccion(t,A,capa)
                fila[nombre+'_caja_uv']=np.round(np.vstack([uv.min(0),uv.max(0)]),4).tolist()
            d['lecturas'][k]=fila
            print(ano,k,'oy',round(altura,3),'az el',np.round(np.degrees(t[3:5]),4),
                    'punta',campos['punta_cruz'],'reloj',campos['reloj'],'Q',fila.get('error_agregado_px'))
        todo[ano]=d
    salida=dict(archivos={'glb':sha(glb),'camaras':sha(aqui.parent/'control_camaras.json'),'ojos':sha(aqui/'Ojos.json')},
        metrica='Píxeles sobre copias de 960 px de ancho. El desplazamiento es modelo menos observación, positivo a la derecha y hacia abajo. Los agregados excluyen el reloj de referencia y el nido cambiante.',
        referencias=ref['procedencia'],control_xyz_local={k:v.tolist()for k,v in mk.items()},mediciones=todo)
    (aqui/'Proyeccion.json').write_text(json.dumps(salida,ensure_ascii=False,indent=1)+'\n')
if __name__=='__main__':calcular()
