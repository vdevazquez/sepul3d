"""Contraste a distancia larga con las aristas exactas, incluidas las ocultas por ladera."""
from pathlib import Path
import sys,csv,collections
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.dont_write_bytecode=True
from lectura import *
geo=base.parents[2]/'Geometria'
pt=base.parents[3]/'BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json'
pol=leer(pt)
# Etiquetado de los triángulos de fábrica por arista exterior. El canto de teja cuenta como cubierta.
labels=np.zeros_like(v[1])
ejes={}
clave={0:'fuera'}
for i in ids:
    p=np.array(pol[i][1][0],float)
    e=np.roll(p,-1,axis=0)-p
    kk=np.where(v[1]==i)[0]
    z=v[0][kk]
    vertical=np.min(np.linalg.norm(z[:,:,:2]-np.roll(z[:,:,:2],1,axis=1),axis=2),axis=1)<.000001
    medio=z[vertical,:,:2].mean(axis=1)
    dif=medio[:,None,:]-p[None,:,:]
    proj=np.clip(np.sum(dif*e,axis=-1)/np.sum(e*e,axis=-1),0.,1.)
    distancia=np.linalg.norm(dif-proj[:,:,None]*e,axis=-1)
    linea=np.argmin(distancia,axis=1)
    assert distancia.min(axis=1).max()<.0001,(i,distancia.min(axis=1).max())
    labels[kk[vertical]]=100*i+linea
    labels[v[1]==10000+i]=100*i+99
    assert len(p)<98
    clave.update({100*i+j:f'F{i:04d}-00-{j:03d}'for j in range(len(p))})
    clave[100*i+99]=f'T{i:04d}'
    ejes[i]=p
def leer_csv(f):
    with f.open(encoding='utf-8-sig')as fp:
        return list(csv.DictReader(fp,delimiter=';'))
rutas=geo/'Presencia/Sectores_camaras.csv'
fov=leer(base.parents[3]/'PrototipoWeb/control.json')['fovVertical']
def sector(pos,a,e,lados=640):
    w=lados;h=round(lados*9/16)
    return dict(pose=[*pos,-a,e,0.],tamano_px=[w,h],focal_px=h*.5/math.tan(math.radians(fov*.5)))
# Hacer girar la cámara directamente hacia los cuatro edificios y acercar ópticamente
# hasta dejar margen de 2 % alrededor de todos sus vértices. Sin mover los ojos.
objetivos=[726,727,732,781]
caja=v[0][np.isin(v[1]%10000,objetivos)].reshape(-1,3)
def hacia(pos):
    centro=(caja.min(axis=0)+caja.max(axis=0))*.5
    delta=centro-pos
    x,y,z=delta
    a=-math.atan2(x,y);e=math.atan2(z,math.hypot(x,y))
    r=Matrix.Rotation(a,3,'Z')@Matrix.Rotation(e,3,'X')
    camp=(caja-pos)@np.array(r)
    assert camp[:,1].min()>0
    xs,ys=np.max(abs(camp[:,[0,2]]/camp[:,1:2]),axis=0)
    return dict(pose=[*pos,a,e,0.],tamano_px=[1280,720],focal_px=.98*min(640/xs,360/ys))
def tabla(comp,d):
    lab,q=raster(comp,d,v[0],labels)
    if not np.any(lab):return {}
    _,m=raster(comp,d,*g)
    a=lab[(q>m)&(lab>0)]
    ll,nn=np.unique(a,return_counts=True)
    return {clave[i]:int(n)for i,n in zip(ll,nn)}
def resumen(r):
    c=collections.defaultdict(list)
    for k,a in r.items():
        for p,n in a.items():
            c[p].append((n,k))
    return {p:dict(vistas=len(a),max_pixeles=max(a)[0],vista=max(a)[1])for p,a in sorted(c.items())}
def marca(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def trabajo():
    with tempfile.TemporaryDirectory()as tmp:
        so=Path(tmp)/'presencia.so'
        cpp=geo/'Presencia/proyeccion.cpp'
        subprocess.run(['c++','-std=c++17','-O2','-fPIC','-shared',str(cpp),'-o',str(so)],check=True)
        comp=ctypes.CDLL(str(so)).evaluar
        I=ctypes.c_int;P=ctypes.c_void_p;D=ctypes.c_double
        comp.restype=None;comp.argtypes=[I,P,P,I,I,P,D,D,D,P,P]
        resultado={k:tabla(comp,d)for k,d in leer(base/'Camaras.json').items()}
        for k in ['Torre','Aerea','SC27','SC21','SG1']:print(k,resultado[k],flush=True)
        imagenes=leer(base/'Oclusiones.json')
        if marca(Path(bpy.data.filepath))==imagenes['sha256_Estudio']:
            for k,t in resultado.items():
                for i in ids:
                    previo=imagenes['lecturas'][k]['parte_antes_ahora'].get(str(i),[0,0])[1]
                    assert previo==sum(n for p,n in t.items() if int(p[1:5])==i),(k,i,previo)
        directas={};giros={};normal={};datos=leer_csv(rutas)
        # Cámaras de obra adicionales. Directas sólo cuando el objetivo es centrado.
        omitidas=[]
        for cam in sorted((q for q in s.objects if q.type=='CAMERA'),key=lambda q:q.name):
            f=cam.data
            if f.type!='PERSP' or f.shift_x or f.shift_y or f.sensor_fit=='VERTICAL':
                omitidas.append(cam.name);continue
            m=cam.matrix_world
            r=m.to_3x3()@Matrix.Rotation(-math.pi/2,3,'X')
            e,g0,a=r.to_euler('XYZ')
            d=dict(pose=[*m.translation,a,e,g0],tamano_px=[1280,720],focal_px=1280*f.lens/f.sensor_width)
            normal[cam.name]=tabla(comp,d)
        print('Cámaras en Blender',len(normal),'con impacto',resumen(normal),flush=True)
        for j,q in enumerate(datos):
            k=q['vista'];pos=np.array([q[x]for x in 'xyz'],float)
            d=sector(pos,float(q['rumbo_rad_desde_norte']),float(q['elevacion_rad']))
            directas[k]=tabla(comp,d)
            if q['sentido']=='ida':giros[k]=tabla(comp,hacia(pos))
            if j%100==0:print('Ruta',j,'de',len(datos),flush=True)
        def resumen_vistas(v):
            return dict(vistas=len(v),vistas_con_impacto=sum(bool(a)for a in v.values()),
                        desglose=resumen(v),detalle={k:s for k,s in v.items()if s})
        out=dict(sha256_Estudio=marca(Path(bpy.data.filepath)),sha256_camaras=marca(rutas),sha256_estudio_GLb=marca(base/'Cubiertas.glb'),
                 partes=ids,partes_buscadas_en_giro=objetivos,fov_vertical_ruta=fov,distancia_limite_m=3500.,
                 resolucion_ruta=[640,360],resolucion_de_control=[1280,720],clave='F indica arista de fábrica y T incluye el canto bajo teja',
                 ruta=resumen_vistas(directas),giro_desde_la_ruta=resumen_vistas(giros),
                 vistas_de_ensayo=resultado,camaras_del_montaje=resumen_vistas(normal),omitidas_por_proyeccion=omitidas)
        (base/'Alcance.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
        print('Directas',resumen(directas),'giros',resumen(giros),flush=True)
trabajo()
