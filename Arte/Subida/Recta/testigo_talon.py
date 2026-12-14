"""Recuperar en otra carpeta el primer enlace de marcha de la escalera para cotejar la entrada."""
from pathlib import Path
import argparse,hashlib,shutil
D=Path(__file__).resolve().parent
def testigo(d):
    if d.exists()or D==d or D in d.parents:raise ValueError('Usar otra carpeta nueva.')
    d.mkdir(parents=True)
    for k in ['compas.mjs','recta.mjs','enlace.mjs','paso_cmu.mjs','Taller.json','Perfil_recta.json','medir_ladera.mjs']:
        shutil.copyfile(D/k,d/k)
    actual=(D/'pasaje.mjs').read_text()
    cambio={
       ',talon:q.talon':'',
       'entraBaja=.94,entraAlta=1.48':'entraBaja=1.10,entraAlta=1.16',
       'q.recta=Math.abs(giroInicio)>.00001?null:e.suelo.acceso':'q.recta=e.suelo.acceso'
    }
    for a,b in cambio.items():
        assert actual.count(a)==1
        actual=actual.replace(a,b)
    descartar=('// En el corte sincronizado','// de abajo. En descenso','let giroInicio=','// Conservar la rodadura','// Forzar el talón','giroInicio=a.talon','q.talon=giroInicio')
    anterior=''.join(v for v in actual.splitlines(True)if not v.lstrip().startswith(descartar))
    codigo=hashlib.sha256(anterior.encode()).hexdigest()
    assert codigo=='a156c0486374d5d5a62ed0fe6a878251eab8e20e6e954c1e93143d4c1b3aaa3a'
    (d/'pasaje.mjs').write_bytes(anterior.encode())
    print('Prueba previa en',d,'con enlace',codigo)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('destino',type=Path)
    testigo(p.parse_args().destino.resolve())
