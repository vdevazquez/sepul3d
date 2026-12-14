"""Interrogar los paños de la Barbacana y la pendiente de la banda sur en la maqueta.
Argumento, recorte de puntos IGN usado al preparar las cubiertas con x y z c locales.
"""
from pathlib import Path
import math,sys,subprocess,tempfile,ctypes
import numpy as np
from scipy.spatial import cKDTree

p=Path(__file__).resolve().parent
geom=p.parent
sys.path.insert(0,str(geom/'Presencia'))
import ensayo as e
from recortes import sources

def consultar(m,r,consultas,lotes,indices,labels,xyz,cl,arbol):
    frame,inv,cam,f=m.ver(r['xyz'],r['yaw'],r['pitch'],r['width'],r['height'],r['fov'],r['far'])
    puntos=[]
    for x,y in consultas:
        it=frame[y,x]-1
        assert it>=0
        z=1./inv[y,x]
        pt=cam[0,:]+z*(cam[3,:]+cam[1,:]*(x+.5-r['width']/2)/f+cam[2,:]*(r['height']/2-y-.5)/f)
        if labels[it]>=100000:frente=e.tramos[labels[it]%100000]['id']
        else:frente=None
        d,j=arbol.query(pt[:2]);local=arbol.query_ball_point(pt[:2],1.3)
        retorna=dict(distancia_xy_m=round(d,4),diferencia_z_m=round(float(xyz[j,2]-pt[2]),4),clase=int(cl[j]))
        near=[]
        for c in sorted(set(cl[local])):
            k=np.array(local)[cl[local]==c]
            near.append(dict(clase=int(c),ecos=len(k),Z_min_mediana_max_m=np.percentile(xyz[k,2],[0,50,100]).round(4).tolist()))
        puntos.append(dict(px=[x,y],lote=lotes[indices[it]],arista=frente,xyz_m=pt.round(4).tolist(),
                       eco_mas_proximo_en_planta=retorna,radio_1_3_m=near))
    codes,counts=np.unique(np.where(frame>0,labels[frame-1],0),return_counts=True)
    stats=[]
    for a,b in sorted(zip(codes,counts),key=lambda q:-q[1]):
        if a<100000:continue
        stats.append(dict(arista=e.tramos[a%100000]['id'],muestras=int(b),porcentaje=round(float(100*b/frame.size),5)))
    return dict(camara=r,consultas=puntos,aristas_primeras=stats[:6])

def preparar(path):
    img=geom.parent/'Precision/PieAzogue/f001350.jpg'
    pose=dict(xyz=[47.9060018668745,9.918544148985132,80.24108392330665],yaw=-.9213331149396805,pitch=-.3984271365703029,
              fov=56,near=.052,far=740,width=1280,height=720,sha256_toma='a3670723ef36c1a2039baebd7edcb612826987a54fd22132994a2cf4a2545bc9')
    assert e.sha(img)==pose['sha256_toma']
    r=e.leer(geom/'Opticas.json')['C82']
    fx,fy,fz=r['frente']
    p05=dict(xyz=r['xyz'],yaw=math.atan2(fx,fy),pitch=math.asin(fz),width=936,height=585,
             fov=math.degrees(math.atan(.5*r['alto_px']/r['focal_px'])*2.),far=280.)
    n=np.load(path)
    xyz=np.c_[n['x'],n['y'],n['z']].astype(float)
    cl=n['c']
    arbol=cKDTree(xyz[:,:2])
    with tempfile.TemporaryDirectory() as d:
        temp=Path(d)/'q.so'
        subprocess.run(['c++','-std=c++17','-O2','-fPIC','-shared',str(e.base/'proyeccion.cpp'),'-o',str(temp)],check=True)
        m=e.Escena(ctypes.CDLL(str(temp)))
    labels=m.k.copy()
    m.k=np.arange(len(labels),dtype=np.int32)+1
    indices=np.zeros(len(labels),dtype=np.int32)
    lotes=['Base']
    i=sum(len(t)for t,_ in e.originales())
    for nom,c in e.control.items():
        indices[i:i+c['triangulos']]=len(lotes)
        lotes.append(nom);i+=c['triangulos']
    for src in sources:
        q=e.leer(src)
        count=len(q['triangulos'])
        indices[i:i+count]=len(lotes)
        lotes.append(src.stem);i+=count
    indices[i:]=len(lotes);lotes.append('Terreno')
    def lance(r,queries):
        return consultar(m,r,queries,lotes,indices,labels,xyz,cl,arbol)
    a=lance(pose,[(125,150),(210,410),(324,249),(461,264),(665,125),(708,7),(716,112),(728,80),
                  (746,123),(755,124),(761,134),(766,126),(774,100),(762,112),(766,101)])
    b=lance(p05,[(342,164),(358,154),(355,144),(372,149),(379,142),(391,162),(352,166),(337,161),(368,159),(362,155),(390,155),(357,132),(400,164),(431,174)])
    assert a['consultas'][0]['arista']=='F0537-00-003'
    assert a['consultas'][-1]['lote']=='Remate'
    assert b['consultas'][4]['lote']=='Terreno'
    report=dict(referencia_espacial='ETRS89 / UTM 30N. Metros locales ENU. Altura menos 900 m. Imagen con origen en la esquina superior izquierda.',
        fuente=e.leer(geom/'Techos/singulares.json')['credito'],
        control_glb_sha256=e.sha(geom/'control_glb.json'),control_terreno_sha256=e.sha(geom/'control_terreno.json'),
        calculo='Primera cara visible en la escena estática vigente desde las dos poses. Solo actúan las mallas del ensayo. Los triángulos verticales se asocian al segmento DGC más próximo.',
        aviso='La toma de vídeo de la vuelta es anterior al montaje definitivo de esta revisión. Se reproducen las coordenadas de la cámara sobre las mallas vigentes. Sin personajes, mobiliario de juego, interfaz ni sombras. Cada eco se elige por distancia horizontal. Puede corresponder a otro nivel o a una clase equivocada.',
        barbacana_f001350=a,plaza_sur_C82=b)
    e.guardar(p/'Encuadres.json',report)
    for k in (a,b):print(k['aristas_primeras'][:3])
if __name__=='__main__':preparar(sys.argv[1])
