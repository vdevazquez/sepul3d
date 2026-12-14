"""Ampliación del inventario histórico, conservando el CSV que usan los cuadernos.
Cada número es una parte DGC, no una unidad completa de vivienda o comercio.
"""
from datos import *
import struct
def cimas(doc,j,ids):
    """Resaltar la cubierta propia incluso en conjuntos con elementos altos
    de mobiliario exterior. Los cantos sobre la linde se recortan por parte.
    """
    import shapely as sh
    base=20+struct.unpack_from('<I',doc,12)[0]+8
    lotes=[]
    def cargar(k):
        a=j['accessors'][k]
        v=j['bufferViews'][a['bufferView']]
        n={'VEC3':3,'SCALAR':1}[a['type']]
        t={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        b=base+v.get('byteOffset',0)+a.get('byteOffset',0)
        q=np.dtype(t).itemsize
        return np.ndarray((a['count'],n),t,doc,b,strides=(v.get('byteStride',q*n),q))
    for nodo in j['nodes']:
        if 'mesh'not in nodo:continue
        assert not any(t in nodo for t in ['rotation','scale','matrix'])
        for p in j['meshes'][nodo['mesh']]['primitives']:
            if j['materials'][p['material']]['name'].split(' · ')[0]!='Teja':continue
            v=cargar(p['attributes']['POSITION']).astype(float)+nodo.get('translation',[0,0,0])
            xyz=v[:,[0,2,1]]*[1,-1,1]
            lote=xyz[cargar(p['indices']).reshape(-1,3)]
            area=.5*np.linalg.det(lote[:,1:,:2]-lote[:,:1,:2])
            lotes.append(lote[area>.004])
    t=np.concatenate(lotes)
    pol=sh.polygons(t[:,:,:2])
    tabla={}
    for i in sorted(ids):
        p=huella(i)
        margen=p.buffer(-.196,join_style='mitre')
        if margen.area<p.area*.32:margen=p.buffer(-.04)
        area=sh.area(sh.intersection(pol,margen))
        candidatos=t[area>.00083]
        assert len(candidatos)>0,(i,p.area)
        # Interpolar la altura de los cortes de la frontera. En una
        # partición catastral el triángulo puede extenderse al vecino.
        utiles=sh.intersection(pol[area>.00083],p)
        pts,qui=sh.get_coordinates(utiles,return_index=True)
        planos=np.linalg.solve(np.concatenate((candidatos[:,:,:2],np.ones((len(candidatos),3,1))),2),candidatos[:,:,2:3])[:,:,0]
        z=(planos[qui,:2]*pts).sum(1)+planos[qui,2]
        tabla[str(i)]=round(float(max(z)),3)
    return tabla
def cargar():
    previos=set(leer(casa/'Exterior/Claves.json'))|set(leer(casa/'Faldones/Indices.json'))

    retirados=set(leer(casa/'Casco/Control.json')['retirados'])
    assert set(leer(casa/'Casco/partes.json'))|retirados==set(leer(a/'Geometria/Techos/partes.json'))
    en_casco=dominio()-retirados
    frentes={l.split(';')[0] for l in (a/'Geometria/Frentes.csv').read_text(encoding='utf-8-sig').splitlines()[1:]}
    usados=set();datos=[]
    for f in sorted(casa.glob('*_ensayo.json')):
        meta=leer(f)
        archivo=f.with_suffix('.glb')
        assert archivo.exists() and archivo.stat().st_size==meta['malla']['bytes']
        ids=set(meta['sustituye_visual'])
        assert not ids.intersection(usados|en_casco)
        usados.update(ids)
        assert all(i<len(partes)for i in ids)
        assert all(s in frentes and int(s[1:5]) in ids for s in meta['aproximados'])
        doc=archivo.read_bytes()
        j=json.loads(doc[20:20+struct.unpack_from('<I',doc,12)[0]])
        cima=max(nodo.get('translation',[0,0,0])[1]+j['accessors'][prim['attributes']['POSITION']]['max'][1]
              for nodo in j['nodes']if 'mesh'in nodo for prim in j['meshes'][nodo['mesh']]['primitives'])
        datos.append(dict(lote=f.stem,partes=sorted(ids),anteriores=sorted(ids&previos),aproximados=meta['aproximados'],cima=round(cima,3),cimas=cimas(doc,j,ids)))
    assert retirados<=usados
    escribir(casa/'Exterior/Alzados.json',datos)
    print(datos)
if __name__=='__main__':cargar()
