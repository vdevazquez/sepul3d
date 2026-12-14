"""Ampliación del inventario histórico, conservando el CSV que usan los cuadernos.
Cada número es una parte DGC, no una unidad completa de vivienda o comercio.
"""
from datos import *
import struct
def cargar():
    previos=set(leer(casa/'Exterior/Claves.json'))
    en_casco=dominio()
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
        datos.append(dict(lote=f.stem,partes=sorted(ids),anteriores=sorted(ids&previos),aproximados=meta['aproximados'],cima=round(cima,3)))
    escribir(casa/'Exterior/Alzados.json',datos)
    print(datos)
if __name__=='__main__':cargar()
