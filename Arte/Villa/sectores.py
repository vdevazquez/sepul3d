"""Transfiere el modelo del casco a la visita de la villa.
No se modifica la prueba histórica de 98 partes. Cada sólido tiene su
propio intervalo de caras glTF, en el orden de las candidatas del sector.
Es posible sustituir una parte por un levantamiento sin volver a ajustar
los faldones colindantes ni dejar una copia dentro de la casa.
"""
from datos import *
import struct,csv,sys
techo=a/'Geometria/Techos'
sys.path.insert(0,str(techo))
from metodo_cubiertas import sector,export
def sectores():
    glb=techo/'Casco_2025.glb'
    assert sha(glb)==leer(techo/'revision.json')['casco_sha256']
    with (techo/'control.csv').open(encoding='utf-8-sig',newline='')as f:
        control={int(v['id']):v for v in csv.DictReader(f,delimiter=';') if v['estado']=='aceptado'}
    raw=glb.read_bytes()
    n=struct.unpack_from('<I',raw,12)[0]
    j=json.loads(raw[20:20+n])
    def acceso(i):
        d=j['accessors'][i];b=j['bufferViews'][d['bufferView']]
        k=n+28+b.get('byteOffset',0)+d.get('byteOffset',0)
        t={'SCALAR':1,'VEC3':3}[d['type']]
        assert 'byteStride'not in b
        return np.frombuffer(raw,{5125:'<u4',5126:'<f4'}[d['componentType']],t*d['count'],k).reshape(d['count'],t)
    for o in j['nodes']:
        p,=j['meshes'][o['mesh']]['primitives']
        assert np.allclose(o['translation'],0) and 'rotation' not in o
        data=np.column_stack([acceso(p['attributes'][k]) for k in ('POSITION','NORMAL','COLOR_0')])
        ids=acceso(p['indices']).ravel()
        z=0
        for i in o['extras']['candidatas']:
            q=control[i]
            assert q['sector']==o['name']
            k=int(q['triangulos'])*3
            xyz=data[ids[z:z+k]]
            f=xyz[:,[0,2,1]]*[1,-1,1]
            assert len(f)==k and np.allclose([*f[:,:2].min(0),*f[:,:2].max(0)],huella(i).bounds,rtol=0,atol=.00002)
            yield o['name'],i,xyz
            z+=k
        assert z==len(ids)
def anterior(i,pts):
    from superficie import validation
    v=next(x for nombre,k,x in sectores() if k==i)
    s=v.reshape(-1,3,9)
    t=s[s[:,0,4]>0.0001]
    q=t.reshape(-1,9)[:,[0,2,1]]*[1,-1,1]
    return validation(q,np.arange(len(q)).reshape(-1,3),pts)
def construir(salida,sustituciones):
    salida.mkdir(exist_ok=True,parents=True)
    modelo=salida/'Casco_2025.glb'
    ss={};todos=list(sectores())
    previos=set(leer(techo/'partes.json'))
    assert len(todos)==len(previos) and set(k for _,k,_ in todos)==previos
    apartar=previos&set(sustituciones)
    tot=0;mapa={}
    for nombre,k,xyz in todos:
        if k in apartar:continue
        s=ss.setdefault(nombre,sector(nombre))
        s['partes'].append(k);s['vertices'].append(xyz)
        tot+=len(xyz)//3
        mapa[k]=hashlib.sha256(xyz.tobytes()).hexdigest()
    export(modelo,list(ss.values()))
    ids=sorted(previos-apartar)
    escribir(salida/'partes.json',ids)
    datos=dict(archivo=modelo.name,documento_original='Arte/Geometria/Techos/Casco_2025.glb',
        sha256_origen=sha(techo/'Casco_2025.glb'),sha256=sha(modelo),
        retirados=sorted(apartar),sectores=len(ss),partes=len(ids),triangulos=tot,
        sha256_caras_con_normales_y_color=mapa)
    if not apartar:assert datos['sha256']==datos['sha256_origen']
    escribir(salida/'Control.json',datos)
    print('Casco',len(ids),len(ss),tot,datos['sha256'],'relevos',sorted(apartar))
if __name__=='__main__':
    sustituciones={i for f in casa.glob('*_ensayo.json') for i in leer(f)['sustituye_visual']}
    if len(sys.argv)>1:construir(Path(sys.argv[1]),sustituciones|{int(k) for k in sys.argv[2:]})
    else:construir(casa/'Casco',sustituciones)
