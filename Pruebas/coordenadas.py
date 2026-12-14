"""Control independiente de la conversión web. Requiere libproj y Node."""
from pathlib import Path
import ctypes as C,sys,json,subprocess,hashlib,math,csv
from ctypes.util import find_library
src=Path(__file__).resolve().parents[1]
lib=C.CDLL(find_library('proj') or 'libproj.so')
class XY(C.Structure):
    _fields_=[(i,C.c_double) for i in 'xyzt']
def fn(n,ret,*args):
    f=getattr(lib,'proj_'+n)
    f.restype=ret;f.argtypes=args;return f
ptr=C.c_void_p
create=fn('create_crs_to_crs',ptr,ptr,C.c_char_p,C.c_char_p,ptr)
vis=fn('normalize_for_visualization',ptr,ptr,ptr)
tran=fn('trans',XY,ptr,C.c_int,XY)
p=vis(None,create(None,b'EPSG:25830',b'EPSG:4258',None))
assert p
raw=subprocess.check_output(['node','--input-type=module','-e',"""
import {fichas,exportar}from'./PrototipoWeb/tramos.js'
import {geografica}from'./PrototipoWeb/direccion.js'
const f=fichas(),M=exportar(f,new Map(f.map(d=>[d.id,''])),null)
const a=f.map(d=>[d.A,d.B,d.p,...d.toma?[d.toma.p]:[]].map(p=>[p,geografica(p)]))
process.stdout.write(JSON.stringify([M,a]))
"""],cwd=src)
meta,datos=json.loads(raw)
def tabla(k):
    with (src/'Arte/Geometria'/k).open(encoding='utf-8-sig',newline='')as f:
        return list(csv.DictReader(f,delimiter=';'))
frentes=tabla('Frentes.csv')
tomas={r['id']:r for r in tabla('Tomas.csv')}
assert len(meta['tramos'])==len(frentes)==len(datos)
assert meta['registro_sha256']==hashlib.sha256((src/'Arte/Geometria/Frentes.csv').read_bytes()).hexdigest()
errores=[];salida=[]
for d,q,f in zip(meta['tramos'],datos,frentes,strict=True):
    assert d['id']==f['id'] and d['estado_inventario']==f['estado']
    assert d['via_candidata']==f['via_candidata']
    assert abs(d['ancho_en_planta_m']-float(f['ancho_m']))<=.001
    if d['id']in tomas:
        t=tomas[d['id']]
        assert len(q)==4 and q[-1][0]==[round(float(t['E_control_sugerido'])-437250,2),round(float(t['N_control_sugerido'])-4572050,2)]
    else:assert len(q)==3
    for (pt,(lat,lon)),k in zip(q,('inicio','fin','media_arista','punto_sugerido')):
        x,y=pt[0]+437250,pt[1]+4572050
        test=tran(p,1,XY(x,y,0,0))
        assert abs(test.x-lon)<1.e-6 and abs(test.y-lat)<1.e-6
        back=tran(p,-1,XY(lon,lat,0,0))
        red=tran(p,-1,XY(d[k]['longitud'],d[k]['latitud'],0,0))
        errores.append(math.hypot(back.x-x,back.y-y))
        salida.append(math.hypot(red.x-x,red.y-y))
assert max(errores)<.001 and max(salida)<.008
out={'tramos':len(datos),'puntos_de_toma':len(tomas),'posiciones':len(errores),
    'metodo':'Web, serie inversa UTM 30N ETRS89. Contraste con libproj EPSG:25830 y EPSG:4258 en ambos sentidos, extremos, centros y tomas. La precisión de conversión no mide el error de la posición original.',
    'registro_sha256':meta['registro_sha256'],'maximo_numerico_m':max(errores),'maximo_exportado_7_decimales_m':max(salida),
    'fuentes':{f:hashlib.sha256((src/f).read_bytes()).hexdigest()for f in ('PrototipoWeb/registro.json','PrototipoWeb/tramos.js','PrototipoWeb/direccion.js')}}
print(out['posiciones'],max(errores),max(salida))
if '--guardar'in sys.argv:
    (src/'Arte/Callejero').mkdir(exist_ok=True)
    (src/'Arte/Callejero/Comprobacion.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
