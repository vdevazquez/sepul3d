"""Prepara una copia temporal del HTML local, sustituyendo dos datos."""
from pathlib import Path
import re, json, sys, tempfile
D=Path(__file__).resolve().parent
def leer(d):return json.loads(Path(d).read_text())
def preparar(html):
    texto=html.read_text(encoding='utf-8')
    patron=r'\{celdas:(\[\[176,313\],[\d\[\],]+),vertices:(\[[\d\[\],\.e\-\+]+),triangulos:(\[[\d\[\],]+)\}'
    objeto,=list(re.finditer(patron,texto))
    antiguo={k:json.loads(re.sub(r'(?<!\d)\.(?=\d)','0.',grupo))for k,grupo in zip(['celdas','vertices','triangulos'],objeto.groups())}
    assert antiguo==leer(D.parents[1]/'Nube/Pie0584.json')
    pieza=leer(D/'Pie0583.json')
    assert set(map(tuple,antiguo['celdas'])).isdisjoint(map(tuple,pieza['celdas']))
    nv=len(antiguo['vertices'])
    antiguo['triangulos']+=[[a+nv,b+nv,c+nv,t]for a,b,c,t in pieza['triangulos']]
    for k in ['vertices','celdas']:antiguo[k]+=pieza[k]
    objeto2=json.dumps(antiguo,separators=(',',':'))
    salida=texto[:objeto.start()]+objeto2+texto[objeto.end():]
    antes='"583":76.52'
    assert salida.count(antes)==1
    salida=salida.replace(antes,'"583":'+str(leer(D/'Apoyo0583.json')['583']))
    return salida
if __name__=='__main__':
    origen=Path(sys.argv[1]).resolve();t=preparar(origen)
    with tempfile.NamedTemporaryFile(mode='w',prefix='PieAzogue_',suffix='.html',delete=False,dir=Path(sys.argv[2]))as f:
        f.write(t)
        print(f.name)
