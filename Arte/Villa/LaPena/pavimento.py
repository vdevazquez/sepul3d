"""Superficies vistas en Campo de la Virgen. Proyección sin aplanar al suelo
de la visita. Las líneas de cambio de material se interpretan sobre la
ortofoto IGN y las vistas 0, 22, 36 y 40. Los bordes son aproximaciones.
"""
from ajuste import *
from math import sin,cos
from shapely import Polygon
from proyeccion import proyeccion
traza=[(-15.53,-.497),(-10.213,4.729),(-7.337,4.66),(-5.641,3.682),(-5.543,-.071),
        (23.609,-.021),(23.749,-4.063),(24.475,-4.063),(24.486,-8.589),(26.523,-9.438),(28.504,-10.117),
        (27.966,-17.982),(20.194,-18.095),(15.417,-17.218),(7.653,-18.099),
        (6.103,-24.4),(4.686,-30.26),(-.091,-48.35),(-4.213,-47.682),(.287,-30.31),(1.547,-24.311),
        (3.204,-17.983),(.532,-17.73),(-4.195,-17.604),(-8.969,-14.653),
        (-13.456,-17.103),(-15.268,-16.829)]
baja=[(26.036,.004),(26.175,-4.063),(24.475,-4.063),(24.486,-8.589),(26.523,-9.438),(28.504,-10.117),
      (28.918,-4.313),(29.039,-4.299),(28.192,-17.832),(31.826,-9.613),(35.277,-5.43),(35.329,-.547),(41.858,-1.288),(40.547,8.483),
      (30.515,8.583),(29.402,7.584),(27.374,6.822),(27.383,6.163),(25.737,6.055)]
def motivo():
    datos=leer(ruta/'Cruz.json')
    x,y,a,l,t,b,w,r,m,n=datos['ajuste']
    form=[(0,t),(w,t),(w,w),(l,w),(l,-w),(w,-w),(w,-m),(r,-n),(r,-b),(0,-b)]
    form+= [(-u,v)for u,v in form[-2:0:-1]]
    pol=Polygon([(x+u*cos(a)+v*sin(a),y-u*sin(a)+v*cos(a))for u,v in form])
    return pol,pol.buffer(-.095,join_style='mitre')
def construir(carpeta):
    proj=proyeccion(leer(ruta/'Barrio.json'),aLocal)
    # Ámbito meramente informativo del nombre de lugar. Los portales de
    # Campo de la Virgen 1, 2 y 3 se consultan en Direcciones INSPIRE 40227.
    escribir(carpeta/'Rotulo.json',dict(nombre='Campo de la Virgen',limite=aGlobal(traza).round(5).tolist()))
    o,c=motivo()
    # Las placas tienen un pequeño resguardo gráfico. La cota del paseo no cambia.
    a=Polygon(traza);b=Polygon(baja)
    assert a.is_valid and b.is_valid and a.contains(o) and a.intersection(b).area<1e-8
    medidas=dict(fuente='Pavimento de ensayo según PNOA, fotointerpretación y Cruz.json. Límite orientativo de los cambios de material sin levantamiento. El relieve conserva cada arista de la malla de contacto.',
           paseo=proj(a,.008),patio=proj(b,.008),cinta=proj(o,.013),cruz=proj(c,.017))
    (carpeta/'Pavimento.json').write_text(json.dumps(medidas,separators=(',',':'),ensure_ascii=False)+'\n',encoding='utf-8')
if __name__=='__main__':construir(Path(sys.argv[1])if len(sys.argv)>1 else ruta)

