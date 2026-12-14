"""Verificación reproducible sobre el corredor inferior. Requiere Node 24."""
from medir_lateral import *
import subprocess,json
r=json.loads(subprocess.check_output(['node',str(R/'prueba_lateral.mjs')]))
w=np.array(read(R/'observaciones_lateral.json')['datos'])
support=w[clasificar(w)['calle_baja'],:3]
d=r['out'];p=np.vstack(r['filas'])
d['controles']={}
for limite in [.9,1.10,1.30]:
 t,f,v,area=tin(support,limite)
 # Probar la superficie contra cada posición de simulación, no solo el eje.
 ok=sg.contains_xy(area,*p[:,:2].T)
 q=proyectar(support,t,v,p[:,:2]);delta=q-p[:,2]
 h=sg.distance(sg.points(p[:,:2]),area.boundary);inside=ok&(h>=d['radio_m'])
 d['controles'][str(limite)]=dict(muestras=len(p),dentro=int(ok.sum()),con_margen_de_cuerpo=int(inside.sum()),distancia_minima_borde_m=round(float(min(h)),6),diferencia_altura_juego_frente_estudio_m=valorar(delta[ok]))
 print('cobertura',limite,d['controles'][str(limite)])
d['observacion']='El radio de apoyo se contrasta en planta con el recorte de triángulos de control. No equivale al espacio libre bajo un vuelo ni acredita los cantos de cada escalón.'
print({k:v for k,v in d.items() if not isinstance(v,(dict,list))})
save('prueba_lateral.json',d)
assert d['sin_acabar']==d['toques']==d['camara_bajo_margen']==0
