"""Empaqueta el visor de las 29 secciones en un único HTML local."""
from comprobar_borde import D,B,BPATH,altura,terreno,banda,ficha,np,u,w,z,c,leer
import hashlib, base64, json
from pathlib import Path
assert hashlib.sha256(BPATH.read_bytes()).hexdigest()==leer(D/'Validacion_integracion.json')['sha256_borde']
BASE=D.parents[2]/'BaseOriginal'/'Base_Sepulveda'
IGN=D.parents[1]/'Referencias'/'IGN'/'PNOA_2023_07_25cm.jpg'
imagen=base64.b64encode(IGN.read_bytes()).decode('ascii')
red=[q[2] for q in leer(BASE/'Calles_OSM.json') if q[5]=='32451172'][0]
st=ficha['secciones']
U,W=np.meshgrid(np.array([s['u'] for s in st]),np.linspace(-6.25,3.50,976),indexing='ij')
pts=banda(U,W)
m0=terreno(pts.reshape(-1,2)).reshape(U.shape)
m1=altura(pts)
def simplificar(y):
    # Se conserva el quiebro de cada segmento. La discretización es de 1 cm en W.
    keep=np.r_[True,abs(y[2:]+y[:-2]-2*y[1:-1])>1e-8,True]
    return np.round(np.column_stack([W[0,keep],y[keep]+900]),3).tolist()
for j,s in enumerate(st):
    s['base']=simplificar(m0[j])
    s['integrada']=simplificar(m1[j])
contenidos=dict(borde=ficha,red=red,puntos=np.column_stack([u,w,z+900,c]).tolist())
doc=(D/'visor.plantilla').read_text(encoding='utf-8')
doc=doc.replace('@@FOTO@@',imagen).replace('@@DATOS@@',json.dumps(contenidos,ensure_ascii=False,separators=(',',':'),allow_nan=False))
(D/'Visor.html').write_text(doc,encoding='utf-8')
