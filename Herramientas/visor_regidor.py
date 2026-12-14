"""Comparación portátil de la Casa del Regidor a partir de las fotos autorizadas."""
import argparse,csv,hashlib,json,zipfile
from pathlib import Path
raiz=Path(__file__).resolve().parents[1]
datos=raiz/'Arte/Geometria/Castillo/Portal1'
fotos=raiz/'Arte/Referencias'
def sha(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()
def leer(f):
    return json.loads((datos/f).read_text(encoding="utf-8"))
def armar(destino,original):
    lectura=leer('Lectura.json')
    vistas=leer('Vistas.json')['lotes']
    info=dict(fotos=lectura['fotos'],placa=lectura['placa'],vistas=vistas['B']['vistas'],
              desfase=lectura['diferencia_entre_fotos_local_m'][:2])
    archivos={}
    creditos=['SEPÚLVEDA · EL PESO DEL AGUA','La plaza, de cerca','',
              'Extrae todo y abre Regidor.html. Funciona sin conexión.',
              'Usa las flechas de dirección para pasar al detalle siguiente o anterior.',
              'En la foto, alterna el encuadre y la vista completa para localizar cada placa.',
              'Mueve la barra de la segunda imagen para comparar las capas de Blender.',
              '','Las fotografías se distribuyen en archivos independientes, sin modificar. El marco de lectura y el enfoque son superposiciones desactivables del visor. Las referencias enlazadas requieren conexión.','']
    with (fotos/'Fotografias.csv').open(encoding='utf-8-sig')as f:
        control={Path(r['archivo']).stem:r for r in csv.DictReader(f,delimiter=';')}
    for k,item in info['fotos'].items():
        r=control[k]
        item.update(url=r['origen'],titulo=r['titulo'])
        src=fotos/r['archivo']
        alta=original and k=='regidor'
        if alta:src=original
        assert sha(src)==item['original_sha256' if alta else 'miniatura_sha256']
        archivos[k+'.jpg']=src
        creditos.extend([k+'.jpg · '+r['titulo'],' · '.join(r[x]for x in ['autor','fecha_ficha','licencia']),
                         r['origen'],r['condiciones'],'Original' if alta else r['modificacion'],''])
    for lote in vistas.values():
        for v in lote['vistas'].values():
            f=datos/'Vistas'/v['captura']
            if sha(f)!=v['sha256']:raise ValueError('Captura no verificada en Vistas.json. '+f.name)
            archivos[f.name]=f
    for f in ['Lectura.json','Vistas.json','Esfera.json']:
        archivos[f]=datos/f
    assert len(archivos)==15
    tpl=raiz/'Pruebas/Plaza/Regidor.plantilla'
    pagina=tpl.read_text(encoding='utf-8').replace('__DATOS__',json.dumps(info,ensure_ascii=False).replace('</','<\\/'))
    creditos.extend(['Vistas de arquitectura en Blender, modelado propio en estudio. Lecturas y controles en los tres JSON adjuntos. La proyección y la homografía no sustituyen un levantamiento de la fachada.','',(raiz/'Content/Datos/Creditos.txt').read_text(encoding='utf-8')])
    destino.parent.mkdir(exist_ok=True,parents=True)
    with zipfile.ZipFile(destino,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9)as z:
        def añadir(n,contenido):
            cab=zipfile.ZipInfo(n,(2026,12,14,0,0,0))
            cab.external_attr=0o644<<16
            z.writestr(cab,contenido,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
        añadir('Regidor.html',pagina)
        añadir('Créditos.txt','\n'.join(creditos)+'\n')
        for k,ruta in sorted(archivos.items()):añadir(k,ruta.read_bytes())
    with zipfile.ZipFile(destino)as z:assert z.testzip() is None
    print(destino.name,destino.stat().st_size,sha(destino))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('destino',type=Path)
    p.add_argument('--regidor',type=Path,help='JPG original de Jl FilpoC, 2672 × 2809 px. Valida la huella antes de usarlo.')
    a=p.parse_args()
    armar(a.destino,a.regidor)
