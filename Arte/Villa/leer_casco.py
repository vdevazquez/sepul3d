"""Lectura del derivado del GLB histórico sin dependencias geográficas.
Los intervalos de las candidatas y las texturas son idénticos en Blender
y en Three. La comprobación de reapertura utiliza las caras ya guardadas.
"""
from pathlib import Path
import numpy as np
import hashlib,json,struct,base64
d=Path(__file__).resolve().parent/'Casco'
def leer(n):return json.loads((d/(n+'.json')).read_bytes())
def firma(a):return hashlib.sha256(a).hexdigest()
def caras():
    control=leer('Control');tabla=leer('Tonos');tono=leer('Orientaciones')
    glb=(d/control['archivo']).read_bytes()
    assert firma(glb)==control['sha256']==tono['geometria']
    assert firma((d/'Tonos.json').read_bytes())==tono['sha256']
    n=struct.unpack_from('<I',glb,12)[0]
    doc=json.loads(glb[20:20+n])
    def datos(i):
        acc=doc['accessors'][i];vis=doc['bufferViews'][acc['bufferView']]
        a=n+28+acc.get('byteOffset',0)+vis.get('byteOffset',0)
        col={'VEC3':3,'SCALAR':1}[acc['type']]
        assert 'byteStride'not in vis
        return np.frombuffer(glb,{5126:'<f4',5125:'<u4'}[acc['componentType']],col*acc['count'],a).reshape(-1,col)
    for o in doc['nodes']:
        assert ('rotation'not in o and 'matrix'not in o and 'scale' not in o and not any(o.get('translation',[])))
        m,=doc['meshes'][o['mesh']]['primitives']
        xyz=datos(m['attributes']['POSITION'])[:,[0,2,1]]*[1,-1,1]
        f=datos(m['indices']).reshape(-1,3);k=0
        for i in o['extras']['candidatas']:
            tot,cantidad,rgb,pendientes,atributo=tabla[str(i)]
            tri=xyz[f[k:k+tot]].astype('<f4');k+=tot
            a=np.frombuffer(base64.b64decode(atributo),dtype='u1')
            assert len(a)==cantidad
            yield i,tri,proyectar(tri,a,pendientes),rgb,len(pendientes)
        assert k==len(f)
def proyectar(tri,a,pendientes):
    u=tri.astype(float)
    n=len(a)
    tx=np.zeros(len(u),dtype=np.int32);tx[:n]=1+(a>0).astype('i4')
    lado=u[:,1]-u[:,0]
    uv=np.stack([np.where((abs(lado[:,0])>=abs(lado[:,1]))[:,None],u[:,:,0],u[:,:,1]),u[:,:,2]],axis=2)/3.54
    uv[:n]=u[:n,:,:2]/3.54
    for indice,(p,q,h)in enumerate(pendientes,1):
        p*=1e-5;q*=1e-5;k=np.hypot(p,q)
        seleccion=np.nonzero(a==indice)[0]
        assert len(seleccion)>0 and h>120 and k>.01
        x,y=[u[seleccion,:,j]for j in (0,1)]
        uv[seleccion,:,0]=(x*q-y*p)/k/2.926
        uv[seleccion,:,1]=-(x*p+y*q)*np.hypot(1.,k)/k/2.696
    return tx,uv.astype('<f4')
