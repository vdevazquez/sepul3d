"""Plan de comparación por pieza en UE 5.5. Solo --ejecutar lanza procesos en Windows.
La prueba del analizador no crea imágenes, mediciones ni resultados de juego.
"""
from pathlib import Path
import argparse
import csv
import hashlib
import io
import json
import math
import os
import platform
import re
import secrets
import struct
import subprocess

ROOT=Path(__file__).resolve().parents[2]
DEST=ROOT/'Saved'/'Ensayos'/'Banco'
RES=(1920,1080)


def recursos():
    with Path(__file__).with_name('recursos.csv').open(encoding='utf-8-sig',newline='') as f:
        ids={int(r['id']):r['nombre'] for r in csv.DictReader(f,delimiter=';')}
    if set(ids)!=set(range(32)): raise ValueError('Revisar recursos.csv')
    return {-1:'vacio',**ids}


def preparar(editor,numeros,horas,serie,duracion):
    plan=[]
    for hora in horas:
        for i in [-1,*numeros]:
            etiqueta=f'{i:02d}_{hora:02d}h'
            mapa='L_Vacio' if i==-1 else 'L_Recursos'
            args=[str(editor),str(ROOT/'Sepulveda.uproject'),f'/Game/Mapas/{mapa}',
                  '-game','-windowed',f'-ResX={RES[0]}',f'-ResY={RES[1]}','-NoSound','-SinGuardar',
                  '-unattended','-nop4','-nosplash','-NoVSync',f'-HoraSolar={hora}',f'-SerieBanco={serie}']
            if i>=0: args.append(f'-Recurso={i}')
            plan.append((i,hora,etiqueta,'imagen',args+['-Capturas']+(['-Patron'] if i>=0 else [])))
            plan.append((i,hora,etiqueta,'medida',args+[f'-Medir={duracion}']))
    return plan


def comprobar_imagen(archivo):
    with archivo.open('rb') as f: cab=f.read(24)
    if cab[:8]!=b'\x89PNG\r\n\x1a\n' or cab[12:16]!=b'IHDR' or len(cab)!=24:
        raise ValueError(f'La captura {archivo} no tiene cabecera PNG válida')
    if struct.unpack('>II',cab[16:])!=RES:
        raise ValueError(f'Resolución inesperada en {archivo}. Usa escritorio a 1080p o superior y comprueba la escala.')


def analizar(entrada):
    muestras=[]
    for n,r in enumerate(csv.DictReader(entrada)):
        valor=float(r['ms'])
        if int(r['i'])!=n or valor<=0 or not math.isfinite(valor):
            raise ValueError('Intervalo, numeración o duración no válidos')
        muestras.append(valor)
    if not muestras: raise ValueError('Serie vacía')
    muestras.sort()
    def percentil(p):
        r=p*(len(muestras)-1)
        v=muestras[int(r)]
        return v+(r-int(r))*(muestras[math.ceil(r)]-v)
    def exceso(hz): return 100*sum(v>1000/hz for v in muestras)/len(muestras)
    return dict(muestras=len(muestras),duracion_s=round(sum(muestras)/1000,3),
                mediana_ms=round(percentil(.5),4),p95_ms=round(percentil(.95),4),
                p99_ms=round(percentil(.99),4),maximo_ms=max(muestras),
                exceso_60_pct=round(exceso(60),3),exceso_30_pct=round(exceso(30),3))


def validar_ficha(entrada,numero,hora):
    if (f'Recurso {numero}, hora de banco {hora}, patrón 0.' not in entrada or
            f'visor {RES[0]} × {RES[1]},' not in entrada or 'banco 1, subida 0' not in entrada):
        raise ValueError('La ficha no corresponde a las condiciones de control')
    encontrada=re.search(r'proceso al terminar ([0-9.]+) MiB',entrada)
    if not encontrada: raise ValueError('Memoria del proceso sin registrar')
    return float(encontrada[1])


def probar():
    tabla=recursos()
    plan=preparar('editor',list(range(32)),[9,14,17],1300,15)
    assert len(plan)==198 and len({(e,m) for _,_,e,m,_ in plan})==198
    for i,_,_,modo,cmd in plan:
        assert i in tabla
        assert ('-Patron' in cmd)==(i>=0 and modo=='imagen')
        assert ('-Capturas' in cmd)==(modo=='imagen')
        assert ('-Medir=15' in cmd)==(modo=='medida')
    ejemplo=analizar(io.StringIO('i,ms\n0,30\n1,40\n2,15\n3,20\n4,10\n'))
    assert [ejemplo[k] for k in ('mediana_ms','p95_ms','p99_ms','exceso_60_pct','exceso_30_pct')]==[20,38,39.6,60,20]
    assert validar_ficha('banco 1, subida 0, visor 1920 × 1080, Recurso 5, hora de banco 9, patrón 0. proceso al terminar 1300.7 MiB',5,9)==1300.7
    for cadena in ('','0,-1','0,nan','0,inf','1,12'):
        try: analizar(io.StringIO('i,ms\n'+cadena+'\n'))
        except ValueError: continue
        raise AssertionError('Se aceptó un registro inválido')
    print('Banco · 32 piezas y mapa vacío, tres horas, 198 órdenes verificadas sin lanzarlas. Percentiles y rechazo de cinco series inválidas. Sin motor.')


def ejecutar(editor,plan,serie,duracion):
    if os.name!='nt': raise OSError('La ejecución requiere Windows con UE 5.5. Usa --prueba para verificar el plan sin ejecutarlo.')
    for f in [editor,ROOT/'Sepulveda.uproject',*(ROOT/'Content'/'Mapas'/f'L_{nombre}.umap' for nombre in ('Recursos','Vacio'))]:
        if not f.is_file(): raise FileNotFoundError(f'Falta {f}. Ejecuta Preparar.ps1 antes del ensayo.')
    salida=DEST/str(serie)
    salida.mkdir(parents=True,exist_ok=False)
    leyenda=recursos()
    control={}
    registro=dict(serie=serie,plataforma=platform.platform(),resolucion_solicitada=RES,
                  reposo_inicial_s=5,duracion_s=duracion,ordenes=[x[-1] for x in plan],
                  figuras_sha256=hashlib.sha256((ROOT/'Content/Datos/Figuras.spl').read_bytes()).hexdigest(),
                  alcance='Tiempo entre ticks y memoria del proceso. Piezas en reposo. Sin aislamiento de CPU, GPU ni memoria de vídeo. Calidad, dispositivo, controlador, resolución interna y revisión visual pendientes.')
    (salida/'Plan.json').write_text(json.dumps(registro,indent=2,ensure_ascii=False),encoding='utf-8')
    with (salida/'Comparativa.csv').open('x',encoding='utf-8-sig',newline='') as f:
        resumen=None
        for k,(i,hora,etiqueta,modo,cmd) in enumerate(plan,1):
            print(f'{k}/{len(plan)} · {leyenda[i]} · {hora} h · {modo}',flush=True)
            subprocess.run(cmd,cwd=ROOT,check=True,timeout=900)
            base=salida/etiqueta
            if modo=='imagen':
                comprobar_imagen(base.with_suffix('.png'))
                continue
            ficha=base.with_suffix('.txt').read_text(encoding='utf-8-sig')
            memoria=validar_ficha(ficha,i,hora)
            with base.with_suffix('.csv').open(encoding='utf-8-sig',newline='') as muestras:
                fila=analizar(muestras)
            if fila['duracion_s']<duracion-.02:
                raise ValueError('La medición no alcanzó el tiempo solicitado')
            if i==-1: control[hora]=fila
            deltas={'delta_'+col:round(fila[col]-control[hora][col],4) for col in ('mediana_ms','p95_ms','p99_ms')}
            registro=dict(id=i,pieza=leyenda[i],hora=hora,captura=etiqueta+'.png',**fila,**deltas,
                          memoria_proceso_MiB=memoria,CPU='sin medir',GPU='sin medir',revision_visual='pendiente')
            if resumen is None:
                resumen=csv.DictWriter(f,fieldnames=registro,delimiter=';')
                resumen.writeheader()
            resumen.writerow(registro)
            f.flush()
    print('Resultados',salida)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--editor',type=Path,default=Path(r'C:\Program Files\Epic Games\UE_5.5\Engine\Binaries\Win64\UnrealEditor.exe'))
    parser.add_argument('--horas',type=int,nargs='+',default=[9])
    grupo=parser.add_mutually_exclusive_group()
    grupo.add_argument('--recursos',type=int,nargs='+',default=[7])
    grupo.add_argument('--todos',action='store_true')
    parser.add_argument('--duracion',type=int,default=15)
    modo=parser.add_mutually_exclusive_group()
    modo.add_argument('--ejecutar',action='store_true')
    modo.add_argument('--prueba',action='store_true')
    opciones=parser.parse_args()
    if opciones.prueba: return probar()
    numeros=list(range(32)) if opciones.todos else list(dict.fromkeys(opciones.recursos))
    horas=list(dict.fromkeys(opciones.horas))
    if not all(0<=i<=31 for i in numeros): parser.error('Recursos de 0 a 31')
    if not all(0<=i<=23 for i in horas): parser.error('Horas de 0 a 23')
    if not 5<=opciones.duracion<=300: parser.error('Duración de 5 a 300 s')
    serie=secrets.randbelow(900000000)+100000000
    plan=preparar(opciones.editor,numeros,horas,serie,opciones.duracion)
    if not opciones.ejecutar:
        print(f'Plan de {len(plan)} ejecuciones independientes. Ningún proceso iniciado. Para realizarlo añade --ejecutar.')
        for _,_,_,_,cmd in plan: print(subprocess.list2cmdline(cmd))
        return
    ejecutar(opciones.editor,plan,serie,opciones.duracion)


if __name__=='__main__': main()
