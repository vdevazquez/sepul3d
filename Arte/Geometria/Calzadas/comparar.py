"""Visor de los cuatro pares con UV, rasante y coordenadas UTM. Uso sin red."""
from pathlib import Path
import base64,hashlib,json,argparse
D=Path(__file__).resolve().parent
G=D.parent
estilo=G/'Castillo/Materiales/comparar.tmpl'
fichas=[
    ('C110','Cárcel','C110 · Plaza del Trigo','La superficie única de 24 × 12 m cubre la zona de la Cárcel. Las juntas de la banda clara toman como referencia la alineación del edificio.'),
    ('C111','Portal 1','C111 · Barbacana','El adoquín sigue el inicio de la curva. Las dos franjas de borde conservan la transición de color y transparencia del montaje anterior.'),
    ('C112','Portal 4','C112 · Barbacana','Cada hilada gira según la normal al eje. El lado interior de la curva concentra más juntas por metro de calle que el exterior.'),
    ('C113','Portal 12','C113 · Barbacana','Mirada de regreso hacia la plaza. La progresiva recorre siempre la calle desde el número 1, con independencia del sentido de la cámara.')]
def leer(f):return json.loads(Path(f).read_text(encoding='utf-8'))
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def js(t):return json.dumps(t,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
def construir(autonomo=None):
    informe=leer(D/'Vistas.json')
    for f,h in informe['sha256'].items():assert sha(G/f)==h,f
    rayos=leer(D/'Rayos.json')['vistas']
    m=leer(G/'control_miradas_calzada.json')['vistas']
    ba=leer(G.parent/'Calzada/Adoquin/Hiladas.json')
    obra={z:leer(D/('Control_'+z+'.json'))['control']for z in ('T02','BA01')}
    suelo={'T02':dict(planta=next(t['puntos']for t in leer(G/'firmes.json')if t['id']=='T02'),
                      eje=[],origen=[0.,0.],escala=[24,12],area=obra['T02']['malla_xy_m2']),
           'BA01':dict(planta=leer(G.parent/'Calzada/BA01.json')['puntos'],eje=ba['eje'],origen=ba['origen_uv'],
                       escala=[ba['periodo']]*2,area=obra['BA01']['desarrollo']['planta_m2'])}
    for z,o in obra.items():suelo[z].update(triangulos=o['triangulos'],vertices=o['vertices'],error_uv=o['error_uv_max_px'])
    def archivo(f,h):
        ruta=D/'Vistas'/f
        assert sha(ruta)==h
        if not autonomo:return 'Vistas/'+f
        return 'data:image/png;base64,'+base64.b64encode(ruta.read_bytes()).decode('ascii')
    pares=[]
    for k,titulo,lugar,nota in fichas:
        t=informe['vistas'][k]
        a,b=t.pop('A'),t.pop('B')
        vista=dict(k=k,titulo=titulo,lugar=lugar,nota=nota,datos=t,mirada=m[k],celdas=rayos[k],
                   w=a['tamano_px'][0],h=a['tamano_px'][1],medidas=[a,b])
        for v,prueba in [('A',a),('B',b)]:vista[v]=archivo(prueba['captura'],prueba['sha256'])
        pares.append(vista)
    css=estilo.read_text(encoding='utf-8').split('<style>')[1].split('</style>')[0]
    html=(D/'comparar.tmpl').read_text(encoding='utf-8')
    html=html.replace('@@estilo@@',css).replace('@@vistas@@',js(pares)).replace('@@mapa@@',js(suelo))
    docs='<a href="LEEME.md">Método</a> · <a href="Vistas.json">Medidas</a> · <a href="Rayos.json">Intersecciones</a>'
    html=html.replace('@@docs@@',''if autonomo else docs)
    f=Path(autonomo)if autonomo else D/'Comparar.html'
    f.write_text(html,encoding='utf-8')
    print(f.name,len(pares),'pares',sum(len(t['celdas'])for t in pares),'contactos',f.stat().st_size,'bytes',flush=True)
    return sha(f)
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--autonomo',type=Path)
    construir(args.parse_args().autonomo)
