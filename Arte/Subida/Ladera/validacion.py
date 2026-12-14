"""Medidas de movimiento, cámara y coste del índice. Las tres variantes usan las mismas entradas."""
from nube import *
import platform,subprocess,gzip
def filas(x):return json.load(gzip.open(x))
def nombre(k,extra):return 'Camaras_'+k+('_adicional' if extra else '')+'.json'
def equipo():
    with open('/proc/cpuinfo')as f:cpu=next(x.split(':')[1].strip()for x in f if x.startswith('model name'))
    limite=lambda nombre:Path('/sys/fs/cgroup',nombre).read_text().strip()
    return dict(cpu=cpu,cuota_us=limite('cpu.max'),limite_ram_bytes=limite('memory.max'),sistema=platform.system(),arquitectura=platform.machine(),
                node=subprocess.check_output(['node','--version']).decode().strip(),tipo='Un proceso Node sin render. Carga compartida. Reloj de pared performance.now() durante World.camera. Medianas y percentiles en µs por llamada, sensibles a la planificación del equipo.')
def grupos(extra,k):
    if extra:return 'giros_andando'
    if k>=16:return 'giros_parada'
    if k in [0,3,8,11]:return 'paseo'
    if k in [2,6,10,14]:return 'picado'
    if k in [4,12]:return 'primera'
    return 'contrapicado'
def resumir(q):
    z=q[:,7]-q[:,4]-1.38
    d=np.hypot(*(q[:,5:7]-q[:,2:4]).T)
    a=np.hypot(z,d)
    entre=np.diff(q[:,0])==0
    paso=np.linalg.norm(np.diff(q[:,5:8],axis=0),axis=1)[entre]
    comp=np.abs(np.diff(q[:,8:10],axis=0))[entre]
    info=lambda h:red(np.quantile(h,[0,.05,.5,.95,.99,1]),5)
    return dict(cuadros=len(q),cuerpo_mostrado=cta(q[:,-1]==0),alternancias=cta(np.diff(q[:,-1])[entre]),pitch_deg=info(np.rad2deg(comp[:,1])),yaw_deg=info(np.rad2deg(comp[:,0])),distancia=info(a),paso=info(paso),mas_25_cm=cta(paso>.25),mas_50_cm=cta(paso>.50))
def ejecutar():
    informe=dict(equipo=equipo(),cuantiles='mínimo, p5, p50, p95, p99, máximo. El coste de cámara conserva p50, p95 y p99 y la media.',criterio='base quita el muro y el ajuste. muro añade los 43 prismas y reproduce la cámara anterior. protegida usa los mismos prismas y tiene en cuenta las copas. Índice compara las mismas entradas con y sin descarte por caja. Los rayos contrastan las dos últimas variantes con la misma vegetación en Rayos.json.')
    for variante in ['base','muro','protegida']:
        out=dict(grupos={},pruebas={},coste={})
        for extra in [False,True]:
            f=nombre(variante,extra)
            antes=TMP/f;despues=TMP/'Indice'/f
            a,b=leer(antes),leer(despues)
            assert a['pruebas']==b['pruebas']
            traza=TMP/(f+'.gz')
            assert sha(traza)==sha(TMP/'Indice'/(f+'.gz'))
            if not extra:
                out.update(cruces=b['cruces'],fuentes=b['sumas'],hz=b['hz'])
            base=leer(TMP/nombre('base',extra))
            assert all(i['sha_p']==j['sha_p']for i,j in zip(base['pruebas'],b['pruebas']))
            for k in ['marcha','giro']:
                if k not in b['rendimiento']:continue
                h='giro_marcha'if extra else k
                out['pruebas'][h]=b[k]
                out['coste'][h]=dict(anterior=a['rendimiento'][k],indice=b['rendimiento'][k],sha_traza=sha(traza))
            p=np.asarray(filas(traza));idx=np.array([grupos(extra,k)for k in p[:,0]])
            for h in np.unique(idx):
                out['grupos'][h]=resumir(p[idx==h])
        informe[variante]=out
    guardar('Validacion.json',informe)
    print('Hoy',informe['equipo'])
    for k in ['base','muro','protegida']:
        print(k,{g:[round(h[n]['tiempo_us'][0],1) for n in ('anterior','indice')]for g,h in informe[k]['coste'].items()})
if __name__=='__main__':ejecutar()
