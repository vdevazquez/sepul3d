"""Entorno visual del recorte, sin sustituir el terreno ni el límite de paseo.
El origen de cada píxel es el del centro de la celda UTM de 5 metros.
"""
from pathlib import Path
import hashlib,json,base64,sys
import zstandard as zstd,numpy as np
from PIL import Image
root=Path(__file__).resolve().parent
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def fondo(path,dst):
    img=Image.open(path)
    assert img.tag_v2[33550]==(5.,5.,0.) and img.tag_v2[33922][3:5]==(434750.,4574550.)
    g=np.asarray(img,dtype=int)-900
    ref=np.asarray(Image.open(root.parents[1]/'BaseOriginal/Base_Sepulveda/MDT05.tif'),dtype=int)-900
    assert g.shape==(1000,1000) and np.array_equal(g[350:650,350:650],ref)
    # Conservar los primeros 75 m a 5 m, pasar a 10 m y alejarse cada 25 m.
    borde=sorted(set(list(range(0,250,5))+list(range(250,335,2))+list(range(335,350))))
    centros=list(range(350,649,2))+[649]
    eje=np.array(borde+centros+[999-i for i in reversed(borde)],dtype=int)
    coords=eje*5-2497.5
    i,j=np.where(abs(coords)==747.5)[0]
    assert np.all(np.diff(eje)>0) and i+j==len(eje)-1
    V=g[eje[:,None],eje]
    V[i:j+1,i:j+1]=0
    z=np.diff(V,axis=1,prepend=0).astype('<i2')
    raw=z.view('u1').reshape(-1,2).T.copy().tobytes()
    data=zstd.ZstdCompressor(level=20).compress(raw)
    assert np.array_equal(z.astype(int).cumsum(axis=1),V)
    out=dict(inicio=int(i),fin=int(j),eje=coords.tolist(),z=base64.b64encode(data).decode('ascii'))
    dst.write_text(json.dumps(out,separators=(',',':'))+'\n')
    print(len(eje),i,j,len(data),g.min(),g.max(),sha(path),sha(dst))
if __name__=='__main__':fondo(Path(sys.argv[1]),root/'Exterior/Fondo.json')
