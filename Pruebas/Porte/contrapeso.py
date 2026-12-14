"""Mide el paso de la saya y las mangas por el costado del carro, en milímetros."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess as sp
import tempfile

base=Path(__file__).resolve().parents[2]
dir_p=base/'Pruebas/Porte'
args=argparse.ArgumentParser(description=__doc__)
args.add_argument('--guardar',action='store_true',help='Actualizar Contrapeso.json tras las pruebas')
args.add_argument('--comprobar',action='store_true',help='Cotejar con el registro del proyecto')
args.add_argument('--csv',type=Path,help='Carpeta para conservar las distancias, por postura y malla')
op=args.parse_args()
assert not (op.guardar and op.comprobar)
if op.csv:
    op.csv.mkdir(parents=True,exist_ok=True)

def medir(tmp,actual):
    tag='actual' if actual else 'sin_contrapeso'
    salida=tmp/(tag+'.txt')
    informe=tmp/(tag+'.json')
    orden=['node','--no-warnings','Pruebas/Porte/rueda.mjs']
    if not actual:
        orden+=['--sin-contrapeso']
    with salida.open('wb') as out:
        with sp.Popen(orden,cwd=base,stdout=sp.PIPE,env=dict(os.environ,ACTA=str(informe))) as fuente:
            with sp.Popen([str(tmp/'medir')],stdin=fuente.stdout,stdout=out) as prueba:
                fuente.stdout.close()
                assert prueba.wait()==0
            assert fuente.wait()==0
    a=json.loads(informe.read_text())
    assert a['actual']==actual and a['hz']==240 and len(a['medidas'])==2
    filas=salida.read_text().splitlines()
    assert len(filas)==900
    for m in a['medidas']:
        saco=m['saco']
        mm=[list(map(float,x.split())) for x in filas if x.startswith(f'{saco} ')]
        assert m['agarres']==568 and m['cuadros']==len(mm)==450 and m['maximo_palma_mm']<.01 and m['deriva_zapato_mm']<.001
        assert m['carro']==['Carro y pértigas','Lona móvil']
        assert all(x[1]==i and len(x)==2+len(m['piezas']) for i,x in enumerate(mm))
        assert all(0.<d<=80. for x in mm for d in x[2:])
        if op.csv:
            nombres=['muestra','tiempo_s']+[f'{k+1} {n}' for k,n in enumerate(m['piezas'])]
            lineas=[';'.join(nombres)]
            for i,x in enumerate(mm):
                lineas.append(';'.join(map(str,[i,round(min(i/a['hz'],m['tiempo_s']),6),*x[2:]])))
            (op.csv/f'S{saco}_{tag}.csv').write_text('\n'.join(lineas)+'\n')
        m['cerca']=[]
        for j,nombre in enumerate(m['piezas']):
            d,i=min((x[j+2],i) for i,x in enumerate(mm))
            if d<80.:
                m['cerca'].append(dict(malla=nombre,indice=j,menor_mm=round(d,4),muestra=i,tiempo_s=round(min(i/a['hz'],m['tiempo_s']),6)))
        m['menor_mm']=min(v['menor_mm'] for v in m['cerca'])
        m['maximo_palma_mm']=round(m['maximo_palma_mm'],6)
        m['deriva_zapato_mm']=round(m['deriva_zapato_mm'],6)
        print(tag,saco,m['menor_mm'],'mm',m['agarres'],'agarres')
    return a

with tempfile.TemporaryDirectory() as carpeta:
    tmp=Path(carpeta)
    sp.run([os.environ.get('CXX','g++'),'-std=c++20','-O3','-Wall','-Wextra','-Wshadow','-Werror','-pedantic',
            '-ISource/Sepulveda','-IPruebas/UE','Pruebas/Porte/rueda.cpp','-o',str(tmp/'medir')],check=True,cwd=base)
    anterior,actual=medir(tmp,False),medir(tmp,True)
for a,b in zip(anterior['medidas'],actual['medidas']):
    assert a['topologia']==b['topologia'] and a['piezas']==b['piezas']
    assert b['menor_mm']>=10. and b['menor_mm']>a['menor_mm']
assert anterior['archivos']==actual['archivos']
datos=dict(metodo='Three.js y C++20. Muestreo de cada carga desde la aproximación de las manos hasta que comienza la marcha. Distancia entre las superficies visibles del cuerpo y el carro con lona. Búsqueda limitada a 80 mm. Se excluyen otros sacos, vecinos y la mula. En A se anula solo el retroceso de cadera. 240 Hz es el muestreo de poses, independiente de la frecuencia de dibujo. Ninguna prueba en Unreal Editor.',
    hz=actual['hz'],archivos=actual['archivos'],
    fuentes={str(p.relative_to(base)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (dir_p/'rueda.cpp',dir_p/'rueda.mjs',dir_p/'mesa.mjs',base/'Pruebas/UE/triangulos.h')},
    sin_contrapeso=anterior['medidas'],con_contrapeso=actual['medidas'])
registro=dir_p/'Contrapeso.json'
if op.guardar:
    registro.write_text(json.dumps(datos,ensure_ascii=False,indent=2)+'\n')
if op.comprobar:
    assert datos==json.loads(registro.read_text())
