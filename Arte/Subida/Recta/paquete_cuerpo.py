"""Empaquetar el comparador autónomo con dos vistas validadas y una guía breve."""
from pathlib import Path
import hashlib,os,json,zipfile
D=Path(__file__).resolve().parent
SAL=Path(os.environ.get('RECTA_OUT',D)).resolve()
def leer(nombre):
    p=SAL/nombre
    return (p if p.is_file()else D/nombre).read_bytes()
def sha(b):return hashlib.sha256(b).hexdigest()
def paquete():
    prueba=json.loads(leer('Comparador_web.json'))
    datos=json.loads(leer('Comparador.json'))
    html='Elvira_en_El_Salvador.html'
    archivos={'LEEME.txt':leer('Guia_del_paso.txt'),html:leer(html)}
    assert prueba['completo'] and not any(prueba[k]for k in ['externos','errores'])
    assert len(prueba['series'])==4 and not sum(v['distintos_apoyos']for v in prueba['series'])
    assert prueba['html_sha256']==sha(archivos[html])==datos['html']
    assert len(archivos[html])==prueba['bytes']==datos['bytes']
    fotos={v['png']:v['sha256']for v in prueba['vistas']}
    for nombre in ['Perfil_subida.png','Botas_bajada.png']:
        b=leer('Apoyos/'+nombre)
        assert sha(b)==fotos[nombre] and b.startswith(b'\x89PNG')
        archivos['Capturas/'+nombre]=b
    salida=SAL/'Elvira_en_El_Salvador.zip'
    with zipfile.ZipFile(salida,'w')as z:
        for nombre,b in archivos.items():
            f=zipfile.ZipInfo(nombre)
            f.external_attr=0o100644<<16
            z.writestr(f,b,zipfile.ZIP_DEFLATED,compresslevel=9)
    with zipfile.ZipFile(salida,'r')as z:
        assert z.testzip()is None and all(z.read(n)==b for n,b in archivos.items())
    manifiesto=dict(archivo=salida.name,sha256=sha(salida.read_bytes()),bytes=salida.stat().st_size,
                    ficheros={n:dict(sha256=sha(b),bytes=len(b))for n,b in archivos.items()})
    (SAL/'Paquete_cuerpo.json').write_text(json.dumps(manifiesto,ensure_ascii=False,indent=1)+'\n')
    print(salida,manifiesto['bytes'],manifiesto['sha256'])
if __name__=='__main__':paquete()
