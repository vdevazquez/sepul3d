"""Inspección del paseo de Barbacana a partir del control de 60 y 75 s, sin mobiliario dinámico."""
from encuadres import *
from collections import Counter

def preparar(path):
    entrada=e.leer(p/'Poses_AK.json')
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
    report=dict(juego_sha256=entrada['juego_sha256'],referencia_espacial='ETRS89 / UTM 30N. Metros locales ENU. Altura menos 900 m. Imagen con origen en la esquina superior izquierda.',
        fuente=e.leer(geom/'Techos/singulares.json')['credito'],
        control_glb_sha256=e.sha(geom/'control_glb.json'),control_terreno_sha256=e.sha(geom/'control_terreno.json'),
        calculo='Primera cara visible en las mallas estáticas del ensayo a 1024 × 576 píxeles desde las cámaras del paseo entre 54 y 84 s. Los triángulos verticales se asocian al segmento DGC más próximo.',
        aviso='Se reproducen las coordenadas de la cámara sobre las mallas vigentes. Sin personajes, vehículos del juego, otras capas dinámicas, interfaz ni sombras. Se registra el eco más cercano en planta, que puede pertenecer a otro nivel o a una clase equivocada.',
        vistas={},serie=[])
    queries={60:[(16,138),(120,173),(267,221),(334,174),(442,62),(454,183),(478,221),(485,132),(497,179),(512,185),(541,111),(564,68),(575,125),(607,157),(653,167),(683,121),(826,196),(988,225)],75:[(16,226),(242,195),(331,166),(357,157),(399,206),(436,175),(458,159),(532,101),(576,114),(616,164),(661,142),(704,142),(719,178),(770,262),(916,256),(976,189)]}
    for r in entrada['poses']:
        t=r['segundo']
        if t in queries:
            out=consultar(m,r,queries[t],lotes,indices,labels,xyz,cl,arbol)
            report['vistas'][str(t)]=out
            print(t,[(i['px'],i['lote'],i['arista'])for i in out['consultas']],flush=True)
        frame,inv,cam,f=m.ver(r['xyz'],r['yaw'],r['pitch'],r['width'],r['height'],r['fov'],r['far'])
        def hist(a,pre):
            k=np.bincount(np.where(a>0,indices[a-1],len(lotes)).ravel(),minlength=len(lotes))
            return {i:round(float(100*j/a.size),3) for i,j in zip(lotes+['Cielo'],k)if j>60}
        fila=dict(t=t,m=r['progreso_m'],izquierda=hist(frame[:,:512],0),derecha=hist(frame[:,512:],0))
        report['serie'].append(fila)
        if t in queries:print(fila,flush=True)
    e.guardar(p/'Diagnostico_AK.json',report)
if __name__=='__main__':preparar(sys.argv[1])
