"""Cuatro teselas de la tercera cobertura PNOA, recortadas en la caja de la ortofoto.
El archivo NPY de trabajo se deja fuera del proyecto. Las clases son las del vuelo.
"""
from pathlib import Path
import numpy as np
import laspy,sys,hashlib,json

DT=np.dtype([('E','<i4'),('N','<i4'),('Z','<i4'),('clase','u1'),('rgb','3u1'),('ret','u1'),('n','u1'),('linea','<u2')])
def extraer(rutas,destino):
    datos=dict(procedencia='Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es · © Junta de Castilla y León / ITACyL · Cartografía disponible gratuitamente en www.jcyl.es',epsg=25830,origen_m=[437250,4572050,900],
      limites_m=[436500,4571300,438000,4572800],resolucion_xyz_m=.001,filtro='Puntos no marcados withheld. Se mantienen todas las clases, incluso ruido, identificadas por su código.',teselas=[])
    salida=[]
    for f in rutas:
        entrada=dict(archivo=f.name,sha256=hashlib.sha256(f.read_bytes()).hexdigest())
        t=[]
        with laspy.open(f) as lector:
            h=lector.header
            entrada.update(n=h.point_count,resolucion=h.scales.tolist(),minimo=h.mins.tolist(),maximo=h.maxs.tolist())
            for a in lector.chunk_iterator(500000):
                x=np.rint((np.asarray(a.x)-437250)*1000).astype(np.int32)
                y=np.rint((np.asarray(a.y)-4572050)*1000).astype(np.int32)
                m=(np.abs(x)<=750000)&(np.abs(y)<=750000)&(np.asarray(a.withheld)==0)
                n=int(m.sum())
                if not n:continue
                q=np.empty(n,dtype=DT)
                q['E'],q['N']=x[m],y[m]
                q['Z']=np.rint((np.asarray(a.z)[m]-900)*1000).astype(np.int32)
                q['clase']=a.classification[m]
                q['rgb']=np.column_stack([a.red[m],a.green[m],a.blue[m]])//256
                q['linea']=a.point_source_id[m]
                q['ret'],q['n']=np.asarray(a.return_number)[m],np.asarray(a.number_of_returns)[m]
                t.append(q)
        entrada['usados']=sum(map(len,t))
        datos['teselas'].append(entrada);salida.extend(t)
        print(f.name,entrada['usados'],flush=True)
    total=sum(map(len,salida))
    resultado=np.lib.format.open_memmap(destino,'w+',dtype=DT,shape=(total,))
    pos=0
    for q in salida:resultado[pos:pos+len(q)]=q;pos+=len(q)
    resultado.flush()
    hist=np.bincount(resultado['clase'])
    datos['muestras']=total;datos['clases']={str(i):int(n) for i,n in enumerate(hist) if n}
    with destino.open('rb') as f:datos['sha256_npy']=hashlib.file_digest(f,'sha256').hexdigest()
    print(datos['clases'])
    return datos
if __name__=='__main__':
    origen=Path(sys.argv[1]);destino=Path(sys.argv[2])
    destino.parent.mkdir(exist_ok=True,parents=True)
    lista=[origen/('PNOA_2025_%d_%d.laz'%(i,j)) for i in (436,437) for j in (4572,4573)]
    d=extraer(lista,destino)
    Path(__file__).with_name('Muestras.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
