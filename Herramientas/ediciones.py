"""Reproduce los dos HTML completos a partir de los ZIP de Jugar.
No se ejecuta JavaScript. Cada resultado se coteja con el inventario original.
Uso opcional para pruebas de distribución con Python 3.11 y zlib.
"""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import hashlib, base64, json, gzip, re, argparse
BASE=Path(__file__).resolve().parents[1]
def sha(b):return hashlib.sha256(b).hexdigest()

def cotejar(ficheros,manifiesto):
    lineas=manifiesto.decode('utf-8').splitlines()
    if len(lineas)!=len(ficheros):raise ValueError('Inventario incompleto')
    for r in lineas:
        h,n=r.split('  ',1)
        if sha(ficheros[n])!=h:raise ValueError('Contenido distinto de la referencia en '+n)
    if {r.split('  ',1)[1]for r in lineas}!=set(ficheros):raise ValueError('Entrada repetida')

def leer(path):
    with ZipFile(path) as z:
        if len(set(z.namelist()))!=len(z.namelist()):raise ValueError('Nombre duplicado')
        partes={k:z.read(k) for k in z.namelist() if k!='CONTENIDO.sha256'}
        cotejar(partes,z.read('CONTENIDO.sha256'))
    return partes

def juntar(datos,pasos):
    salida=bytearray()
    for k,i,n in pasos:
        if k not in (0,1) or i<0 or n<1 or i+n>len(datos[k]) or len(salida)+n>100_000_000:
            raise ValueError('Desplazamiento o longitud inválidos')
        salida.extend(datos[k][i:i+n])
    return bytes(salida)

def ediciones(base=BASE):
    archivo=base/'Jugar/Visitar.zip'
    ligera=leer(archivo)['Visitar.html']
    anexos=leer(base/'Jugar/Sepulveda.zip')
    fuente=anexos['Ampliar.html']
    # Leemos únicamente literales de la plantilla compacta del proyecto.
    campos=re.search(rb"\nconst tramos=(\[\[.*?\]\]),literal='([0-9A-Za-z+/=]+)'\nconst origen=(\{[^\n]+\})\nconst zip='([0-9A-Za-z+/=]+)'",fuente)
    if campos is None:raise ValueError('Formato de ampliación incompatible')
    plano,literal,meta,comprimido=campos.groups()
    manifiesto=json.loads(meta)
    if manifiesto['zip']!=sha(archivo.read_bytes()) or manifiesto['origen']!=sha(ligera):
        raise ValueError('Los dos ZIP pertenecen a distintas ediciones')
    texto=gzip.decompress(base64.b64decode(comprimido,validate=True))
    nuevos=juntar([literal,texto],json.loads(plano))
    extra=manifiesto['juego']
    html=juntar([ligera,nuevos[:extra['inicio']]],manifiesto['tramos'])
    juego=juntar([html,nuevos[extra['inicio']:]],extra['tramos'])
    info={}
    for nombre,contenido,q,sub in [('Visitar',html,manifiesto,'Visita'),('Jugar',juego,extra,'Jugar')]:
        if len(contenido)!=q['n'] or sha(contenido)!=q['final']:raise ValueError('HTML distinto '+nombre)
        ind=anexos[sub+'/CONTENIDO.sha256']
        items={nombre+'.html':contenido}
        for fila in ind.decode('utf-8').splitlines():
            n=fila.split('  ',1)[1]
            if n not in items:items[n]=anexos[('Jugar/'if sub=='Jugar'else '')+n]
        cotejar(items,ind)
        items['CONTENIDO.sha256']=ind
        info[nombre]=items
    return info

def empaquetar(destino,base=BASE):
    destino.mkdir(parents=True,exist_ok=True)
    rutas=[]
    for nombre,archivos in ediciones(base).items():
        dst=destino/f'Sepulveda_{nombre}_06.zip'
        with ZipFile(dst,'x') as z:
            for k,v in archivos.items():
                zi=ZipInfo(k,(2026,12,14,0,0,0));zi.create_system=3;zi.external_attr=0o100644<<16
                z.writestr(zi,v,compress_type=ZIP_DEFLATED,compresslevel=9)
        leer(dst)
        print(dst,dst.stat().st_size,sha(dst.read_bytes()))
        rutas.append(dst)
    return rutas

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('destino',type=Path,help='Directorio para los ZIP completos. No se sobrescriben archivos.')
    empaquetar(a.parse_args().destino)
