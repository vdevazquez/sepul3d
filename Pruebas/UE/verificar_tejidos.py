"""Verifica los atributos de material y, opcionalmente, compila la expresión de píxel sin UE."""
import ast
import argparse
import collections
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import tempfile

raiz=Path(__file__).resolve().parents[2]
banco=raiz/'Pruebas'/'UE'
contenido=raiz/'Content'
datos=contenido/'Datos'
def huella(b):return hashlib.sha256(b).hexdigest()
def leer(nombre):return json.loads(nombre.read_text(encoding='utf-8'))

def verificar():
    glb=leer(datos/'Figuras.json')['fuentes']
    ficha=leer(banco/'Tejidos.json')
    b=(datos/'Hilos.spl').read_bytes()
    trama=(banco/'Tramas.tga').read_bytes()
    assert huella(b)==ficha['sha256_spl'] and huella(trama)==ficha['sha256_tga']
    assert len(trama)==18+256*256*4 and trama[:3]==bytes([0,0,2]) and struct.unpack_from('<HHBB',trama,12)==(256,256,32,40)
    muestras=bytearray(trama[18:])
    muestras[0::4],muestras[2::4]=muestras[2::4],muestras[0::4]
    assert huella(muestras)==ficha['sha256_rgba']
    assert struct.unpack_from('<4sI',b)==(b'HIL1',16)
    cursor=8
    for m in ficha['modelos']:
        modelo,n=struct.unpack_from('<II',b,cursor)
        cursor+=8
        pieza=glb[modelo]
        assert pieza['sha256']==m['sha256_glb']==huella((raiz/pieza['archivo']).read_bytes())
        assert n==pieza['vertices']==m['vertices'] and modelo==m['modelo']
        trama=b[cursor:cursor+n*16]
        assert huella(trama)==m['sha256_hilo']
        assert collections.Counter(str(int(t)) for x,y,z,t in struct.iter_unpack('<4f',trama))==m['clases']
        cursor+=n*16
    assert cursor==len(b)
    ast.parse((contenido/'Python'/'crear_mapas.py').read_text(encoding='utf-8'))
    print(f"Tejidos · {len(ficha['modelos'])} GLB cotejados, {ficha['total']} coordenadas, cuatro canales de máscara lineal.")
    return ficha

def shader(exe,ficha,registrar):
    adaptador=banco/'material.hlsl'
    hlsl=contenido/'Python'/'Tejidos.ush'
    version=subprocess.run([exe,'--version'],text=True,capture_output=True,check=True).stdout.splitlines()[0]
    with tempfile.TemporaryDirectory() as d:
        salida=Path(d)/'material.spv'
        opciones=['-D','-V','-S','frag','-e','main']
        subprocess.run([exe,*opciones,str(adaptador),'-o',str(salida)],check=True)
        b=salida.read_bytes()
    assert len(b)>100 and struct.unpack_from('<I',b)[0]==0x07230203
    registro=dict(version=version,opciones=opciones,hlsl_sha256=huella(hlsl.read_bytes()),
                  entrada_sha256=huella(adaptador.read_bytes()),mascara_sha256=ficha['sha256_rgba'],
                  bytes_spirv=len(b),sha256_spirv=huella(b),
                  alcance='Compilación de la expresión de píxel con glslang y envoltura independiente. Sin Unreal, DXC ni imagen renderizada.')
    print(registro['alcance'])
    if registrar:(banco/'Material.json').write_text(json.dumps(registro,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--glslang',help='Ruta al validador de Khronos')
    p.add_argument('--registrar',action='store_true')
    a=p.parse_args()
    tabla=verificar()
    if a.glslang:shader(a.glslang,tabla,a.registrar)
