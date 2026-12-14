"""Combinar revisiones de mando y animación en una carpeta nueva, separada del juego."""
from pathlib import Path
import argparse,shutil,json
from congelar import congelar,raiz,sha
def preparar(destino,control=None,marcha=None):
    if destino.exists() or destino==raiz or raiz in destino.parents:raise ValueError('Elegir una carpeta nueva fuera del proyecto.')
    congelar(destino)
    web=destino/'PrototipoWeb'
    registro=destino/'Suma_ensayo.json'
    fuentes=json.loads(registro.read_text())
    for original,lista in [(control,['motor.js','viraje.js','pisadas.js','control.json']),(marcha,['figuras.js','locomocion.js'])]:
        if not original:continue
        if 'motor.js' in lista and (original/'distancia.js').exists():lista.append('distancia.js')
        for nombre in lista:
            f=web/nombre
            assert destino in f.resolve().parents and not f.is_symlink()
            shutil.copyfile(original/nombre,f)
            fuentes[str(f.relative_to(destino))]=sha(f)
    if control and '../Arte/Subida/Recta/pendiente.js'in(web/'motor.js').read_text():
        nombre='Arte/Subida/Recta/pendiente.js'
        f=destino/nombre
        assert destino in f.resolve().parents and not f.is_symlink()
        f.parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(control.parent/nombre,f)
        fuentes[nombre]=sha(f)
    for k in ['figuras.js','locomocion.js','viraje.js','motor.js','pisadas.js']:
        if not (web/k).is_file():raise ValueError('La revisión elegida no proporciona '+k+'. Seleccionar copias locales de mando y marcha con --control y --marcha.')
    for f,h in fuentes.items():assert sha(destino/f)==h
    registro.write_text(json.dumps(fuentes,ensure_ascii=False,indent=1,sort_keys=True)+'\n')
    print('Revisión de mando',sha(web/'motor.js')[:10],'marcha',sha(web/'locomocion.js')[:10])
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('destino',type=Path);p.add_argument('--control',type=Path);p.add_argument('--marcha',type=Path)
    a=p.parse_args()
    preparar(a.destino.resolve(),a.control,a.marcha)
