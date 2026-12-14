"""Carga en memoria la única pieza de suelo y el límite A01 sobre la copia AL."""
from pathlib import Path
import tempfile,re,json,os,sys
from escanear import motor,sha,D,R
Q=R/'Arte/Precision/Paso591'
def leer(d):return json.loads(Path(d).read_text())
def preparar(html):
    texto=html.read_text(encoding='utf-8')
    patron=r'\{celdas:(\[\[176,313\],[\d\[\],]+),vertices:(\[[\d\[\],\.e\-\+]+),triangulos:(\[[\d\[\],]+)\}'
    objeto,=list(re.finditer(patron,texto))
    antiguo={k:json.loads(re.sub(r'(?<!\d)\.(?=\d)','0.',grupo))for k,grupo in zip(['celdas','vertices','triangulos'],objeto.groups())}
    assert antiguo==leer(R/'Arte/Nube/Pie0584.json')
    pieza=leer(Q/'Pie0591.json')
    assert set(map(tuple,antiguo['celdas'])).isdisjoint(map(tuple,pieza['celdas']))
    nv=len(antiguo['vertices'])
    antiguo['triangulos']+=[[a+nv,b+nv,c+nv,t]for a,b,c,t in pieza['triangulos']]
    for k in ['vertices','celdas']:antiguo[k]+=pieza[k]
    objeto2=json.dumps(antiguo,separators=(',',':'))
    salida=texto[:objeto.start()]+objeto2+texto[objeto.end():]
    antes='id:"A01",tipo:"adoquin_azogue",puntos:'
    assert salida.count(antes)==1
    pos=salida.index(antes)+len(antes);fin=salida.index(',azimut:',pos)
    assert json.loads(salida[pos:fin])==leer(Q/'Referencia_A01.json')['puntos']
    return salida[:pos]+json.dumps(leer(Q/'A01.json')['puntos'],separators=(',',':'))+salida[fin:]
if __name__=='__main__':
    os.environ['MESA']='1'
    if hasattr(os,'sched_getaffinity'):os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    origen=Path(sys.argv[1]).resolve();t=preparar(origen)
    with tempfile.TemporaryDirectory(dir=D)as d:
        h=Path(d)/'PruebaAL.html';h.write_text(t)
        motor(h,'Prueba',D,R/'Pruebas')
