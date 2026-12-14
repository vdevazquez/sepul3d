"""Posiciones de control a partir de los movimientos Vicon de CMU.

http://mocap.cs.cmu.edu/ y http://mocap.cs.cmu.edu/faqs.php.
The data used in this project was obtained from mocap.cs.cmu.edu.
The database was created with funding from NSF EIA-0196217.

Solo para las parejas ASF y AMC enumeradas. No se estiman dedos ni se utiliza
el extremo de la punta del pie como si fuera un marcador anatómico medido.
Crea los NPZ de trabajo localmente. Al proyecto pasan medidas agregadas.
"""
import argparse, json, hashlib, re
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation

SERIES = '07_01 07_02 07_07 07_09 09_01 09_03 09_07 09_11 16_15 16_16 16_17 16_18 16_19 16_20 16_21 16_22 16_27 16_28 16_29 16_30 16_31 16_32 16_41 16_42 16_43 16_44 16_47 16_51 16_52 16_53 16_54 16_55 16_58 36_02 36_03 36_09 39_11 47_01 79_25 83_27 83_35 83_36 83_37 83_38 83_39 139_02 143_11 143_17'.split()
BASE = 'http://mocap.cs.cmu.edu/subjects/'
# Se prioriza la cabecera C3D verificada frente al índice web de 139 y 143.
HZ = {k:60 if k in ('79_25','139_02','143_11','143_17') else 120 for k in SERIES}

def huella(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()

def matriz(v):
    return Rotation.from_euler('xyz',v,degrees=True).as_matrix()

def modelo(f):
    # Estos modelos tienen el eje Y vertical y la rotación global tras la traslación.
    s=f.read_text(encoding='latin1')
    assert all(v in s for v in ('order TX TY TZ RX RY RZ','axis XYZ','orientation 0 0 0','angle deg'))
    factor=.0254/float(re.search(r'(?m)^\s*length\s+(\S+)',s)[1])
    assert abs(factor-.0254/.45)<1e-7
    huesos={}
    texto,arbol=s.split(':hierarchy')
    for linea in texto.split(':bonedata')[1].split('begin')[1:]:
        datos={}
        for q in linea.splitlines():
            if q.strip():
                k,*v=q.split()
                datos[k]=v
        assert datos['axis'][3]=='XYZ'
        nombres=datos.get('dof',[])
        grados=['rx ry rz'.split().index(k) for k in nombres]
        assert grados==sorted(grados)
        huesos[datos['name'][0]]=(
            matriz(np.array(datos['axis'][:3],float)),
            np.array(datos['direction'],float)*float(datos['length'][0])*factor,
            grados)
    padres={}
    for q in arbol.splitlines():
        if len(q.split())>1:
            padre,*hijos=q.split()
            assert padre=='root' or padre in padres
            for nombre in hijos: padres[nombre]=padre
    assert set(huesos)==set(padres)
    return factor,huesos,padres

def movimiento(f):
    filas={}
    n=0
    for s in f.read_text(encoding='latin1').splitlines():
        if not s.strip() or s[0] in '#:':continue
        clave,*v=s.split()
        if not v:
            n+=1
            assert int(clave)==n
        else:filas.setdefault(clave,[]).append(v)
    assert n>0 and all(len(a)==n for a in filas.values())
    return {k:np.asarray(v,float) for k,v in filas.items()}

def posiciones(base,toma):
    sujeto=toma.split('_')[0]
    escala,huesos,padres=modelo(base/(sujeto+'.asf'))
    m=movimiento(base/(toma+'.amc'))
    n=len(m['root'])
    p={'root':escala*m['root'][:,:3]}
    r={'root':matriz(m['root'][:,3:])}
    for k,j in padres.items():
        e,v,grados=huesos[k]
        if grados:
            giro=np.zeros((n,3))
            giro[:,grados]=m[k]
            # Con vectores columna, rotar en los ejes locales de reposo.
            r[k]=r[j]@e@matriz(giro)@e.T
        else:r[k]=r[j]
        p[k]=p[j]+r[k]@v
        assert np.isfinite(p[k]).all()
        assert np.max(abs(np.linalg.norm(p[k]-p[j],axis=1)-np.linalg.norm(v)))<1e-8
    for k in ('lfingers','rfingers','lthumb','rthumb'): p.pop(k)
    for k in ('root','lowerback','thorax','head','lfoot','rfoot'):p['R_'+k]=r[k]
    p['hz']=HZ[toma]
    p['t']=np.arange(n)/p['hz']
    return p

def archivos(series=SERIES):
    return sorted(set(k.split('_')[0]+'.asf' for k in series)|set(k+'.amc' for k in series))

def url(f):
    return BASE+f.split('.')[0].split('_')[0]+'/'+f

def preparar(base,inv=None,series=SERIES):
    if inv:
        inv={f:inv[f] for f in archivos(series)}
        assert all(huella(base/f)==a['sha256'] for f,a in inv.items())
    else:
        inv={f:dict(url=url(f),sha256=huella(base/f)) for f in archivos()}
    for toma in series:
        p=posiciones(base,toma)
        h=p['root'][:,1]
        inferior=np.minimum(p['lfoot'][:,1],p['rfoot'][:,1])
        print(toma,p['hz'],len(h),round(len(h)/p['hz'],3),np.round([h.min(),h.max(),inferior.min(),inferior.max()],3),flush=True)
        temporal=base/(toma+'.tmp.npz')
        np.savez(temporal,**p)
        temporal.replace(base/(toma+'.npz'))
    return inv

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('destino',type=Path)
    a.add_argument('--inventario',action='store_true')
    a.add_argument('--enlaces',action='store_true')
    a.add_argument('--solo',nargs='+',choices=SERIES,help='Tomas cuyo ASF y AMC se van a comprobar y convertir')
    args=a.parse_args()
    if args.inventario and args.solo:a.error('El inventario exige las 48 tomas.')
    series=list(dict.fromkeys(args.solo or SERIES))
    if args.enlaces:
        for f in archivos(series): print(url(f))
    else:
        indice=Path(__file__).with_name('Tomas_CMU.json')
        inv=preparar(args.destino,None if args.inventario else json.loads(indice.read_text()),series)
        if args.inventario:indice.write_text(json.dumps(inv,indent=2,ensure_ascii=False)+'\n')
