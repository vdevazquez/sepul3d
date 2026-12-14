"""Incorporar el control de carrera únicamente en una copia externa generada para la prueba."""
from pathlib import Path
import json,shutil,argparse
from congelar import sha,raiz,D
def probar(origen,destino,opciones,retirar=False):
    if raiz==destino or raiz in destino.parents or origen in destino.parents or not (origen/'Suma_ensayo.json').is_file():raise ValueError('Usar una copia externa de los módulos del proyecto y otra carpeta nueva.')
    if destino.exists():raise FileExistsError(destino)
    shutil.copytree(origen,destino,symlinks=True)
    web=destino/'PrototipoWeb';motor=web/'motor.js'
    original=motor.read_text();antes=sha(motor)
    clave='if(!stairs&&!f&&!s.ramal&&input.run)targetSpeed=pasoLateral(d.p,dir,targetSpeed)'
    assert original.count(clave)==1
    adenda="import {carreraAlta} from '../Arte/Subida/Recta/pendiente.js'\n"
    linea='if(usarNube&&d.lab&&!stairs&&!f&&!s.ramal)targetSpeed=carreraAlta(ejeFinal,height,d.p,dir,targetSpeed,C.andar,C.correr'+(','+json.dumps(opciones)if opciones else '')+')'
    assert all(not f.is_symlink() and destino in f.resolve().parents for f in [motor,destino/'Arte/Subida'])
    if retirar:
        if opciones:raise ValueError('Retirar solo la variante ordinaria.')
        assert original.count(adenda)==1 and original.count('  '+linea+'\n')==1
        motor.write_text(original.replace(adenda,'').replace('  '+linea+'\n',''))
        assert 'carreraAlta'not in motor.read_text()
        registro=destino/'Suma_ensayo.json'
        fuentes=json.loads(registro.read_text())
        fuentes['PrototipoWeb/motor.js']=sha(motor)
        registro.write_text(json.dumps(fuentes,indent=1,ensure_ascii=False,sort_keys=True)+'\n')
        print('Control anterior',sha(motor)[:12],destino)
        return
    if 'carreraAlta'in original:raise ValueError('Esa copia ya incorpora la limitación. Preparar primero una copia con --retirar.')
    carpeta=destino/'Arte/Subida/Recta'
    carpeta.mkdir(exist_ok=True)
    shutil.copyfile(D/'pendiente.js',carpeta/'pendiente.js')
    motor.write_text(adenda+original.replace(clave,clave+'\n  '+linea))
    datos=dict(antes=antes,despues=sha(motor),codigo=sha(D/'pendiente.js'),opciones=opciones)
    (destino/'Pendiente.json').write_text(json.dumps(datos,ensure_ascii=False,indent=1)+'\n')
    print('Control experimental',datos['despues'][:12],destino)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('origen',type=Path);p.add_argument('destino',type=Path);p.add_argument('--opciones',default='{}')
    p.add_argument('--retirar',action='store_true',help='Preparar una referencia anterior a la ayuda en un destino nuevo.')
    a=p.parse_args()
    probar(a.origen.resolve(),a.destino.resolve(),json.loads(a.opciones),a.retirar)
