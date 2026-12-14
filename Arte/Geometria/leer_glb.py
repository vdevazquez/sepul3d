"""Lector de los GLB de ensayo, ejes locales E, N, H. Usa glTF 2 sin accesorios comprimidos."""
from pathlib import Path
import struct,json
import numpy as np

def primitivas(path):
    b=Path(path).read_bytes()
    assert b[:4]==b'glTF' and struct.unpack_from('<I',b,4)[0]==2
    fin=20+struct.unpack_from('<I',b,12)[0]
    doc=json.loads(b[20:fin]);cuerpo=fin+8
    def obtener(i):
        a=doc['accessors'][i];v=doc['bufferViews'][a['bufferView']]
        assert 'byteStride'not in v and 'sparse'not in a and not a.get('normalized')
        tipo={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
        offset=cuerpo+v.get('byteOffset',0)+a.get('byteOffset',0)
        return np.frombuffer(b,dtype=tipo,count=a['count']*n,offset=offset).reshape(-1,n)
    for nodo in doc['nodes']:
        assert set(nodo)<=dict.fromkeys(['name','translation','mesh','extras']).keys()
        for p in doc['meshes'][nodo['mesh']]['primitives']:
            assert p.get('mode',4)==4
            a=p['attributes']
            xyz=np.float64(obtener(a['POSITION']))+nodo.get('translation',[0,0,0])
            pos=xyz[:,[0,2,1]]*[1,-1,1]
            normal=obtener(a['NORMAL'])[:,[0,2,1]]*[1,-1,1]
            col=np.float64(obtener(a['COLOR_0']))[:,:3]
            uv=np.float64(obtener(a['TEXCOORD_0']))
            casos=obtener(p['indices']).reshape(-1,3)
            yield doc['materials'][p['material']]['name'],pos,normal,col,uv,casos
