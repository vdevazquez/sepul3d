"""Lector del lote de Three.js independiente del generador. También para Blender."""
from pathlib import Path
import numpy as np
import struct,hashlib,base64,json
directorio=Path(__file__).resolve().parent/'Exterior'
def sha(s):return hashlib.sha256(s).hexdigest()
def extraer(ruta=directorio,copia=None):
    import zstandard as zstd
    datos=json.loads((ruta/'Capas.json').read_text(encoding='utf-8'))
    fuente={}
    for nombre in ('Terreno','Cubiertas'):
        bloque=base64.b64decode(datos[nombre],validate=True)
        tabla='Terreno' if nombre=='Terreno' else 'Cobertura'
        obj=json.loads((ruta/(tabla+'.json')).read_text(encoding='utf-8'))
        control=obj.get('modelo',obj)
        assert sha(bloque)==control['sha256']
        s=fuente[nombre]=zstd.ZstdDecompressor().decompress(bloque)
        assert sha(s)==control['sha256_original']
        if copia:
            copia.mkdir(parents=True,exist_ok=True)
            (copia/(nombre+'.raw')).write_bytes(s)
    return fuente
def decoder(s,dtype,n,ancho=1):
    nbytes=np.dtype(dtype).itemsize
    array=np.frombuffer(s,'u1').reshape(nbytes*ancho,-1).T.copy()
    return array.view(dtype).reshape(-1,n)
def terreno(blob):
    m=decoder(blob,'<i2',1197)
    assert m.shape==(1197,1197)
    return m.cumsum(axis=0).cumsum(axis=1).astype('<i2')
def techos(blob):
    version,num,n,m=struct.unpack_from('<HHII',blob)
    assert version==2
    v=12+23*num
    assert len(blob)==v+10*n+6*m
    xy=decoder(blob[v:v+8*n],'<i4',2,2)
    z=decoder(blob[v+8*n:v+10*n],'<i2',1)
    f=decoder(blob[v+10*n:],'<u2',3,3)
    casas={}
    i=k=0
    for j in range(num):
        clave,nn,nt,nl,x0,y0,base,h,r,g,b=struct.unpack_from('<HHHHiihhBBB',blob,12+j*23)
        alzado=np.column_stack(((xy[i:i+nn].cumsum(axis=0)+[x0,y0])/25600,(h+z[i:i+nn].astype(int))*.01))
        i+=nn
        t=f[k:k+nt].astype(int)
        limites=f[k+nt:k+nt+nl]
        assert (limites[:,2]==65535).all()
        anillo=limites[:,:2].astype(int)
        k+=nt+nl
        assert t.max()<nn and anillo.max()<nn and clave not in casas
        casas[clave]=(alzado,t,anillo,base*.01,(r,g,b))
    assert i==n and k==m
    return casas
def caras(casa):
    v,t,l,piso,_=casa
    a,b=v[l[:,0]],v[l[:,1]]
    c,d=a.copy(),b.copy()
    c[:,2]=d[:,2]=piso
    return np.concatenate([v[t],np.stack((c,d,b),1),np.stack((c,b,a),1)])
if __name__=='__main__':
    import sys
    p=Path(sys.argv[1]) if len(sys.argv)>1 else None
    d=extraer(copia=p)
    g=terreno(d['Terreno'])
    tech=techos(d['Cubiertas'])
    print(sha(g.tobytes()),len(tech),sum(len(caras(q)) for q in tech.values()))
