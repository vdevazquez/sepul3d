"""Contrasta el índice nativo -Vistas -Capturas con la proyección independiente del paquete."""
from pathlib import Path
import argparse
import csv
import hashlib
import math
import struct
from tempfile import TemporaryDirectory
import zlib

def tabla(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f,delimiter=';'))

def revisar_png(path):
    # Se verifican estructura, tamaño y CRC. No se decodifican ni se alteran píxeles.
    data=path.read_bytes()
    if data[:8]!=b'\x89PNG\r\n\x1a\n':raise ValueError(f'No es PNG {path}')
    posicion=8
    dimensiones=None
    contenido=[]
    while posicion<len(data):
        if len(data)-posicion<12:raise ValueError(f'Bloque incompleto en {path.name}')
        largo,tipo=struct.unpack_from('>I4s',data,posicion)
        inicio=posicion+8
        fin=inicio+largo
        if fin+4>len(data):raise ValueError(f'Bloque truncado en {path.name}')
        esperado=struct.unpack_from('>I',data,fin)[0]
        if zlib.crc32(data[posicion+4:fin])!=esperado:raise ValueError(f'CRC incorrecto {path.name}')
        if tipo==b'IHDR':
            if largo!=13 or posicion!=8:raise ValueError(f'Cabecera inválida en {path.name}')
            w,h,bits,tipo_color,compresion,filtro,entrela=struct.unpack_from('>2I5B',data,inicio)
            dimensiones=(w,h)
            if not w or not h or compresion or filtro or entrela>1:
                raise ValueError(f'Formato inválido en {path.name}')
        if tipo==b'IDAT' and largo>0:contenido.append(data[inicio:fin])
        if tipo==b'IEND' and largo==0 and dimensiones and contenido and fin+4==len(data):
            # Las capturas habituales de Unreal son RGB/RGBA sin entrelazar.
            # Se comprueban las filas filtradas, sin generar una imagen nueva.
            if tipo_color in (2,6) and bits in (8,16) and not entrela:
                paso=1+w*(3 if tipo_color==2 else 4)*(bits//8)
                descompresor=zlib.decompressobj()
                huella=hashlib.sha256()
                total=0
                try:
                    for bruto in contenido:
                        if descompresor.eof:raise ValueError(f'Exceso de bloques en {path.name}')
                        while bruto:
                            lote=descompresor.decompress(bruto,65536)
                            if descompresor.unused_data:
                                raise ValueError(f'Exceso de datos en {path.name}')
                            bruto=descompresor.unconsumed_tail
                            if any(f>4 for f in lote[(-total)%paso::paso]):
                                raise ValueError(f'Filtro inválido en {path.name}')
                            total+=len(lote)
                            if total>h*paso:raise ValueError(f'Demasiadas filas en {path.name}')
                            huella.update(lote)
                except zlib.error as exc:
                    raise ValueError(f'Flujo PNG ilegible en {path.name}') from exc
                if total!=h*paso or not descompresor.eof or descompresor.unused_data:
                    raise ValueError(f'Filas incompletas en {path.name}')
                return dimensiones,huella.hexdigest()
            return dimensiones,hashlib.sha256(b''.join(contenido)).hexdigest()
        posicion=fin+4
    raise ValueError(f'Imagen truncada {path.name}')

campos=[
    ('este_m','este_m',.001),('norte_m','norte_m',.001),('cota_ojo_m','cota_ojo_m',.01),
    ('azimut_grados','azimut_deg',.01),('inclinacion_grados','inclinacion_deg',.035),
    ('focal_mm','focal_mm',.001),('campo_horizontal_grados','campo_horizontal_deg',.002)]
def referencia(filas,desde,hasta,minuto):
    if not 0<=minuto<1440:raise ValueError('Minuto fuera de la jornada')
    claves=[int(r['id'][1:]) for r in filas]
    a=claves.index(desde or claves[0])
    b=claves.index(hasta or claves[-1])
    if a>b:raise ValueError('Rango de estaciones invertido')
    for f in filas[a:b+1]:
        valores={nombre:f[k] for nombre,k,_ in campos}
        for capa in ('A_masas','B_estudio'):
            yield dict(archivo=f"{f['id']}_{capa}.png",minuto_solar=str(minuto),**valores)

def revisar(muestra,esperada,directorio=None):
    if len(muestra)!=len(esperada):raise ValueError(f'Faltan o sobran tomas, se esperaban {len(esperada)}')
    previa=None
    for fila,control in zip(muestra,esperada):
        nombre=control['archivo']
        if fila['archivo']!=nombre or fila['minuto_solar']!=control['minuto_solar']:
            raise ValueError(f'Revisar orden de captura u hora de {nombre}')
        for k,_,margen in campos:
            error=float(fila[k])-float(control[k])
            if k=='azimut_grados':error=(error+180)%360-180
            if not math.isfinite(error) or abs(error)>margen:raise ValueError(f'{nombre} {k} error {error:.6f}')
        w,h=int(fila['ancho']),int(fila['alto'])
        if w<320 or h<180 or abs(w*9-h*16)>16:raise ValueError(f'Se esperaba 16/9 en {nombre}')
        if directorio:
            if not (directorio/nombre).is_file():raise ValueError(f'Falta la imagen {nombre}')
            dimensiones,huella=revisar_png(directorio/nombre)
            if (w,h)!=dimensiones:raise ValueError(f'Resolución del PNG distinta a la ficha en {nombre}')
            if '_B_' in nombre and previa==huella:raise ValueError(f'Capas idénticas en {nombre}')
            previa=huella

def prueba(filas):
    plan=list(referencia(filas,None,None,540))
    buenas=[dict(r,ancho='320',alto='180',azimut_grados=str(float(r['azimut_grados'])-360.)) for r in plan]
    revisar(buenas,plan)
    fallos=[buenas[:-1],buenas[::-1]]
    for k,v in [('minuto_solar','999'),('ancho','1080'),('cota_ojo_m','4'),('focal_mm','nan'),('este_m','1')]:
        fallos.append([dict(buenas[0],**{k:v})]+buenas[1:])
    for caso in fallos:
        try:revisar(caso,plan)
        except ValueError:continue
        raise AssertionError('Se aceptó una ficha errónea')

    # Dos patrones temporales de color plano, sin capturas reales. Incluyen
    # dos bloques y una división situada en mitad de una fila.
    from png8 import FIRMA,bloque
    def sintetica(tono,w=320,filas=180,filtro=0,nivel=1):
        ihdr=struct.pack('>2I5B',w,180,8,6,0,0,0)
        muestras=(bytes([filtro])+bytes([tono,tono,tono,255])*w)*filas
        datos=zlib.compress(muestras,nivel)
        k=len(datos)//3
        return (FIRMA+bloque(b'IHDR',ihdr)+bloque(b'IDAT',datos[:k])+
                bloque(b'IDAT',datos[k:])+bloque(b'IEND',b''))
    with TemporaryDirectory() as carpeta:
        raiz=Path(carpeta)
        imagenes=[sintetica(75),sintetica(137)]
        for indice,f in enumerate(buenas):
            (raiz/f['archivo']).write_bytes(imagenes[indice%2])
        revisar(buenas,plan,raiz)
        recorte=list(referencia(filas,81,82,540))
        assert len(recorte)==4 and recorte[0]['focal_mm']=='21.5'
        seleccion=[f for f in buenas if f['archivo'] in {v['archivo'] for v in recorte}]
        revisar(seleccion,recorte,raiz)
        muestra=raiz/'C81_B_estudio.png'
        alterada=bytearray(imagenes[1])
        alterada[-15]^=1
        erroneas=[None,imagenes[1][:-3],bytes(alterada),sintetica(75,nivel=9),sintetica(137,w=321),
                  sintetica(137,filas=179),sintetica(137,filas=181),sintetica(137,filtro=5)]
        for caso in erroneas:
            if caso is None:muestra.unlink()
            else:muestra.write_bytes(caso)
            try:revisar(seleccion,recorte,raiz)
            except ValueError:continue
            raise AssertionError('Se aceptó una imagen errónea en C81')
    print(f'68 OK  Control de capturas · {len(plan)} fichas y PNG sintéticos. Se rechazaron '
          f'{len(fallos)} errores de índice y {len(erroneas)} de imagen. Sin capturas del motor.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('directorio',type=Path,nargs='?')
    p.add_argument('--desde',type=int)
    p.add_argument('--hasta',type=int)
    p.add_argument('--minuto',type=int,default=540)
    p.add_argument('--prueba',action='store_true')
    a=p.parse_args()
    base=tabla(Path(__file__).with_name('Visibilidad.csv'))
    if a.prueba:prueba(base)
    elif a.directorio:
        real=tabla(a.directorio/'Camaras.csv')
        revisar(real,list(referencia(base,a.desde,a.hasta,a.minuto)),a.directorio)
        print(f'{len(real)} imágenes y fichas, proyección y formato compatibles. Pendiente el juicio visual.')
    else:p.error('Indicar carpeta de capturas o --prueba')
