"""Prueba sin motor del GLB de fachada. El primer GLB es el ensayado y el segundo, si existe, una variante opcional.
Se miden siluetas de la malla aislada, incluidos los fragmentos que otras construcciones pueden ocultar.
"""
from contraste import *
from PIL import Image,ImageDraw
def geometria(nombre):
    data=Path(nombre).read_bytes()
    def entero(k):return struct.unpack_from('<I',data,k)[0]
    assert data[:4]==b'glTF' and entero(4)==2 and entero(8)==len(data)
    l=entero(12)
    d=json.loads(data[20:20+l]);inicio=28+l
    def datos(ind):
        a=d['accessors'][ind];b=d['bufferViews'][a['bufferView']]
        n={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]
        t=np.dtype({5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']])
        off=inicio+b.get('byteOffset',0)+a.get('byteOffset',0)
        item=t.itemsize
        return np.ndarray((a['count'],n),dtype=t,buffer=data,offset=off,strides=(b.get('byteStride',item*n),item))
    malla={}
    for obj in d['nodes']:
        assert not any(k in obj for k in ['matrix','rotation','scale'])
        m=d['meshes'][obj['mesh']];a=m['name'].split(' · ')[-1]
        assert len(m['primitives'])==1
        q=m['primitives'][0]
        p=datos(q['attributes']['POSITION']).astype(float)+obj['translation']
        assert all(k in q['attributes']for k in ('COLOR_0','NORMAL','TEXCOORD_0'))
        X=p[:,[0,2,1]]*[1,-1,1]
        F=datos(q['indices']).reshape(-1,3)
        if a=='Mampostería clara':
            v=datos(q['attributes']['TEXCOORD_0'])
            R=datos(q['attributes']['NORMAL'])[:,[0,2]]*[1,-1]
            t=np.abs(R@N)>.95
            u=(X[:,:2]-Y[0])@T
            assert np.max(abs(v[t]-np.column_stack([u[t],81-X[t,2]])))<.000025
        caras=X[F]
        norma=np.linalg.norm(np.cross(caras[:,1]-caras[:,0],caras[:,2]-caras[:,0]),axis=1)
        assert np.isfinite(X).all() and min(norma)>1e-8
        malla[a]=(X,F)
    return malla
def mascara(malla,cam,factor=5):
    img=Image.new('1',(cam['ancho']*factor,cam['alto']*factor))
    pincel=ImageDraw.Draw(img)
    for X,F in malla.values():
        v=proyectar(cam,X)
        v=np.rint(v*factor).astype(int)
        for t in v[F]:pincel.polygon(t.ravel().tolist(),1)
    return np.array(img)
def valida(nombre):
    mesh=geometria(nombre)
    lote=leer(Path(nombre).with_suffix('.json'))
    aristas=Polygon(parts[554][1][0])
    ref=leer(D/'Opticas.json')['Ruta']
    cuentas={k:len(F)for k,(_,F)in mesh.items()}
    assert sum(cuentas.values())==lote['malla']['triangulos']
    X=np.vstack([x for x,_ in mesh.values()]);x=local556(X)
    vuelos=[]
    for u,U,z,v in lote['balcones']:
        # Restringir al slab en proyección real del canto, incluido en el voladizo.
        m=(x[:,0]>=u-.045)&(x[:,0]<=U+.045)&(x[:,2]>z-.19)&(x[:,2]<z+.06)&(x[:,1]>.19)
        assert np.count_nonzero(m)>0
        h=MultiPoint(X[m,:2]).convex_hull
        espacio=h.distance(aristas)
        assert espacio>0
        vuelos.append(dict(z_m=z,u_canto=res([min(x[m,0]),max(x[m,0])]),v_max_m=r(max(x[m,1])),separacion_minima_0554_xy_m=r(espacio),
            minimo_m_bajo_canto=r(np.min(X[m,2]-suelo(*X[m,:2].T)))))
    reten=x[x[:,2]<77.5,1]
    return mesh,dict(sha256_glb=sha(nombre),triangulos=cuentas,bytes=Path(nombre).stat().st_size,
        vuelos=vuelos,saliente_menor_de_z77_5_m=r(max(reten)),pantalla_aislada=dict(pixeles_equivalentes=r(mascara(mesh,ref).sum()/25),factor=5))
def programa_solidez(args):
    m,a=valida(args[0])
    r0=dict(nota='Silueta en la vista de 85 s sin oclusión de otras piezas. Separación en XY entre el canto exterior de cada losa y el polígono 0554 de BU. El vuelo de teja del vecino no figura en esa huella.',actual=a)
    if len(args)==2:
        previo,b=valida(args[1])
        cam=leer(D/'Opticas.json')['Ruta']
        h,g=mascara(m,cam),mascara(previo,cam)
        r0.update(otra=b,solape=dict(interseccion_div_union=r((h&g).sum()/(h|g).sum()),exclusivos_pixeles=r((h^g).sum()/25),
            relativo_triangulos=r(sum(a['triangulos'].values())/sum(b['triangulos'].values()))))
    return r0
if __name__=='__main__':
    if len(sys.argv)not in (3,4):raise SystemExit('Uso: python solidez.py modelo.glb [variante.glb] comprobacion.json')
    guardar(sys.argv[-1],programa_solidez(sys.argv[1:-1]))
