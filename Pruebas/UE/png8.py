"""Intercambio PNG8 local de Caliza, Plaza y Trigo, sin conversión de color.

Restringido a los PNG generados por este proyecto. Filtros None y Sub.
Los valores de un mapa de altura o rugosidad se conservan lineales.
"""
from pathlib import Path
import hashlib
import struct
import sys
import zlib

AQUI=Path(__file__).resolve().parent
FIRMA=b'\x89PNG\r\n\x1a\n'
TIPOS={1:0,3:2,4:6}
ETIQUETAS={'sRGB':(b'sRGB',b'\0'),'lineal':(b'gAMA',struct.pack('>I',100000))}
def sha(datos):
    return hashlib.sha256(datos).hexdigest()

def dimensiones(lado):
    return lado if isinstance(lado,tuple) else (lado,lado)

def leer(datos,lado,canales=3,curva=None):
    ancho,alto=dimensiones(lado)
    assert datos[:8]==FIRMA
    pos=8
    bloques=bytearray()
    marcas=[]
    fin=False
    while pos<len(datos):
        assert not fin
        largo,k=struct.unpack_from('>I4s',datos,pos)
        c=datos[pos+8:pos+8+largo]
        crc=struct.unpack_from('>I',datos,pos+8+largo)[0]
        assert zlib.crc32(k+c)==crc
        if pos==8:
            assert k==b'IHDR' and struct.unpack('>2I5B',c)==(ancho,alto,8,TIPOS[canales],0,0,0)
        elif k==b'IDAT':bloques.extend(c)
        elif k==b'IEND':
            assert not c
            fin=True
        else:marcas.append((k,c))
        pos+=largo+12
    assert fin and marcas==([ETIQUETAS[curva]] if curva else [])
    d=zlib.decompress(bloques)
    paso=1+canales*ancho
    assert len(d)==paso*alto
    pixeles=bytearray()
    for pos in range(0,len(d),paso):
        fila=bytearray(d[pos+1:pos+paso])
        if d[pos]==1:
            for i in range(canales,len(fila)):
                fila[i]=(fila[i]+fila[i-canales])&255
        else:assert d[pos]==0
        pixeles.extend(fila)
    return bytes(pixeles)

def bloque(tipo,d):
    return struct.pack('>I',len(d))+tipo+d+struct.pack('>I',zlib.crc32(tipo+d))

def codificar(pixeles,lado,canales=3,curva=None):
    ancho,alto=dimensiones(lado)
    paso=ancho*canales
    assert len(pixeles)==alto*paso
    d=bytearray((paso+1)*alto)
    for i in range(alto):
        a=i*(paso+1)
        d[a+1:a+1+paso]=pixeles[i*paso:(i+1)*paso]
    return (FIRMA+bloque(b'IHDR',struct.pack('>2I5B',ancho,alto,8,TIPOS[canales],0,0,0))+
            (bloque(*ETIQUETAS[curva]) if curva else b'')+
            bloque(b'IDAT',zlib.compress(d,6))+bloque(b'IEND',b''))

def guardar(nombre,pixeles,lado,canales=3,curva=None):
    ruta=AQUI/(nombre+'.png')
    if '--comprobar' in sys.argv:
        assert leer(ruta.read_bytes(),lado,canales,curva)==pixeles,ruta
    else:ruta.write_bytes(codificar(pixeles,lado,canales,curva))
    return sha(pixeles)
