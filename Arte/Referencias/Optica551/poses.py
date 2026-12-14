"""Contraste de la Casa Consistorial. Lectura desde archivos en producción, escritura solo local.
La variante óptica mantiene todos los vértices sin modificar. El marco local s,d,Z usa metros.
"""
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
import sys,json,csv,hashlib
sys.dont_write_bytecode=True
aqui=Path(__file__).parent.resolve()
ref=aqui.parent
arte=ref.parent
sys.path.insert(0,str(ref))
from lectura_moviles import piso,proyectar,leer
import puntos as P
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
ruta=arte/'Trigo/Firme/Optica.json'
datos=leer(ruta)
nom=datos['nominal']
p0=np.array(nom['pose'])
f0=nom['focal_px']
centro=np.array([640,360.5])
origen=np.array([2000,1126])
def mini(uv):return (np.array(uv)-origen)*.32+centro
def grande(uv):return (np.array(uv)-centro)/.32+origen
planta=np.asarray(leer(arte.parent/'BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json')[551][1][0])
A=planta[2];W=np.linalg.norm(planta[1]-A)
T=(planta[1]-A)/W
N=np.array([T[1],-T[0]])
def xyz(q):
    s,d,z=np.asarray(q).T
    return np.c_[A+s[:,None]*T+d[:,None]*N,z]
def sdz(q):
    X=q[:,:2]-A
    return np.c_[X@T,X@N,q[:,2]]
def exterior():
    anclas=leer(ref/'Trigo7/Apoyos_551.json')['anclajes']
    apoyos=[anclas[i]['punto_xyz_m'][2]-77.2 for i in [0,3,6,7]]
    return P.contornos(W,apoyos)
def vanos():
    v=[]
    for i,cuadrilatero in enumerate(P.vanos):
        j=i%5
        planta=i//5
        z1=6.374 if planta else 2.77
        z0=3.713 if planta else .097 if j==2 else .754
        w=P.anchos[planta][j]
        for k,((x,z),uv) in enumerate(zip([(-.5,z1),(.5,z1),(.5,z0),(-.5,z0)],cuadrilatero)):
            v.append(dict(grupo='vanos',nombre='V'+str(planta)+str(j+1)+'_'+['IT','DT','DB','IB'][k],
                sdz_m=[P.ejes[j]+w*x,0,z+77.2],uv_4000=uv,incertidumbre_px=5 if k<2 else 7,
                observacion='Oculto'if len(v)in P.ocultos else 'Contraste exterior, sin cambiar el hueco.'))
    return v
def previas():
    with (ref/'Trigo.csv').open(encoding='utf-8-sig',newline='')as f:
        return np.vstack([json.loads(k['cuadrilatero_IT_DT_DB_IB_px']) for k in csv.DictReader(f,delimiter=';') if k['foto']=='Fotografias/casa.jpg'])
registros=exterior()+vanos()
s=np.array([r['sdz_m']for r in registros])
m=xyz(s)
u=mini([r['uv_4000']for r in registros])
g=np.array([r['grupo']for r in registros])
sig=np.array([r['incertidumbre_px']for r in registros])*.32
externo=g!='vanos'
válido=np.array([r['observacion']!='Oculto' for r in registros])
vano=(~externo)&válido
fijo=externo&(~np.isin(g,['mastiles','asientos','tiestos','jardineras']))
familias=sorted(set(g[externo]))
ant=previas()
def uv(p,m=m):
    return proyectar(p[:6],m,p[6],centro)
def ajustar(mask,k=1.,libre=False,malla=m):
    # Escalas de observación de 2 a 4 px más incertidumbre del modelo en la miniatura.
    # Cada familia recibe un peso global similar. Evita que dominen las 40 esquinas.
    grupo,cuenta=np.unique(g[mask],return_counts=True)
    pesos=dict(zip(grupo,cuenta))
    desv=np.sqrt(sig**2+np.where(externo,4.0,1.8)**2)
    W=np.array([np.sqrt((4 if j!='vanos'else 20)/max(pesos.get(j,1),2))for j in g])
    W[~mask]=0.
    def resid(p):
        c=np.r_[p[:6],p[6]if libre else f0*k]
        bruto=uv(c,malla)-u
        err=bruto[mask]/desv[mask,None]
        # Residuo radial por punto con pérdida pseudo-Huber, no por componente.
        err=err*np.sqrt(2/(1+np.sqrt(1+(err**2).sum(axis=1)/1.8**2)))[:,None]
        return np.r_[(err*W[mask,None]).ravel(),(c[6]/f0-1)/.05]
    q=least_squares(resid,np.r_[p0,f0]if libre else p0,max_nfev=120)
    assert q.success
    return np.r_[q.x[:6],q.x[6]if libre else f0*k]
def dec(a,k=3):return np.round(a,k).tolist()
def dist(v):return np.linalg.norm(v,axis=-1)
def res(v,k=3):
    return dict(n=len(v),mediana_p95_max=dec(np.percentile(v,[50,95,100]),k))
def desviacion(p,mask=None):
    e=uv(p)-u
    h=p[2]-piso(*p[:2])
    return dict(pose=dec(p[:6],10),focal_px=round(p[6],6),focal_sensor_36_mm=round(36*p[6]/1280,6),
        altura_m=round(h,4),exteriores=res(dist(e[externo])),exteriores_fijos=res(dist(e[fijo])),
        reserva_movil=res(dist(e[externo&~fijo])),huecos_contraste_38=res(dist(e[vano])),
        esquinas_Trigo_csv_40=res(dist(uv(p)[~externo]-ant)),
        familias={j:res(dist(e[g==j]))for j in familias})
def diferencias():
    delta=u[~externo]-ant
    resultados=[]
    for j in range(5):
        indices=[4*(j+5*k)+i for k in range(2)for i in range(4)if 4*(j+5*k)+i not in P.ocultos]
        a=delta[indices]
        resultados.append(dict(eje=j+1,esquinas=len(indices),sesgo_uv_px=dec(np.median(a,axis=0)),
              mediana_p95_max_px=res(dist(a))['mediana_p95_max'],max_esquina=registros[len(exterior())+indices[np.argmax(dist(a))]]['nombre']))
    return resultados
def anteriores():
    originales=[(922,1037),(2972,1039),(1619,839),(2330,840),(946,1956),(3014,1910),(1481,1963),(2472,1941),(158,172),(3663,246)]
    uv_nuevas=mini(originales)
    r=[]
    for c,uv_nueva in zip(nom['controles'],uv_nuevas):
        r.append(dict(nombre=c['nombre'],uv_antes=c['uv_medidos'],uv_ahora=dec(uv_nueva),
            diferencia_px=dec(uv_nueva-c['uv_medidos']),misma_ancla='canalon' not in c['nombre'] and 'jardinera'not in c['nombre']))
    return r
def inversa(p,uvs,prof):
    # Intersecar cada rayo con un plano vertical a una distancia d dada.
    q=np.c_[uvs[:,0]-centro[0],np.full(len(uvs),p[6]),centro[1]-uvs[:,1]]
    R=Rotation.from_euler('ZYX',[p[3],p[5],p[4]]).as_matrix()
    r=q@R.T
    a=(prof-(p[:2]-A)@N)/(r[:,:2]@N)
    return sdz(p[:3]+r*a[:,None])
def comparar(poses):
    inv=[inversa(poses[k],u,s[:,1])for k in ['nominal','conjunto','fijos','focal_095','focal_105']]
    filas=[]
    for i,r in enumerate(registros):
        if not válido[i]:continue
        inicio=poses['nominal'];fin=poses['conjunto']
        v0,v1=uv(inicio)[i],uv(fin)[i]
        candidato=np.asarray([Q[i]for Q in inv])
        dd=candidato-s[i]
        filas.append(dict(nombre=r['nombre'],grupo=r['grupo'],uv_4000=r['uv_4000'],uv_1280=dec(u[i]),sdz_m=dec(s[i],5),
            nominal_px=dec(v0),error_nominal=round(dist(v0-u[i]),2),conjunto_px=dec(v1),error_conjunto=round(dist(v1-u[i]),2),
            propuesta_s_z_m=dec(candidato[1,[0,2]],4),cambio_s_z_cm=dec(100*dd[1,[0,2]],1),
            rango_s_z_cm=dec(100*np.ptp(candidato[:,[0,2]],axis=0),1),nota=r['observacion']))
    return filas
def ejecutar():
    poses=dict(nominal=np.r_[p0,f0],fijos=ajustar(fijo),exteriores=ajustar(externo),
         vanos=ajustar(vano),conjunto=ajustar(fijo|vano),focal_095=ajustar(fijo|vano,.95),
         focal_105=ajustar(fijo|vano,1.05),focal_variable=ajustar(fijo|vano,libre=True))
    for k,p in poses.items():
        v=desviacion(p)
        print(k,dec(p,4),'fijos/móviles/huecos38/csv40',
            [v[x]['mediana_p95_max'][0]for x in ['exteriores_fijos','reserva_movil','huecos_contraste_38','esquinas_Trigo_csv_40']])
    salida=dict(credito='Rastrojo, Casa consistorial de Sepúlveda, 11/10/2025, Wikimedia Commons, CC BY-SA 4.0. Interpretación geométrica.',
        ficha=datos['referencia']['origen'],hash_original=datos['original_sha256'],sha256_optica=digest(ruta),
        sha256_glb=digest(aqui/'Anterior.glb'),notas='Todas las coordenadas de imagen y errores salvo uv_4000 están en el marco de 1280 × 721. Misma proyección que Optica.json. Las hipótesis no cambian vértices ni rasantes.',
        fuente_3d='Marco s,d,Z en m. s desde el extremo este, d positivo hacia la plaza, Z ortométrica menos 900 m. Los cambios de s y Z suponen d fijo. Son ensayos de sensibilidad, no datos de campo.',
        esquinas_excluidas=['V13_DB','V13_IB'],por_eje=diferencias(),controles_previos=anteriores(),variantes={k:desviacion(p)for k,p in poses.items()})
    sal=salida['omitidos_por_familia']={}
    for j in familias:
        sel=g==j
        if not np.any(sel&fijo):continue
        p=ajustar((fijo|vano)&~sel)
        sal[j]=dict(cambio_pose_cm=dec(100*(p[:3]-poses['conjunto'][:3]),2),
                    reserva_px=res(dist(uv(p)[sel]-u[sel])))
    guardar('Consenso.json',salida)
    guardar('Marcas.json',comparar(poses))
def guardar(nombre,v):
    (aqui/nombre).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':ejecutar()
