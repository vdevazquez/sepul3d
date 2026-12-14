"""Calibrar la vista del Ayuntamiento y estimar el despiece visible al pie del edificio.
Los ajustes se hacen sobre la miniatura íntegra, sin corregir la foto ni proyectarla.
"""
import csv
from medir import leer,carpeta,piso,xy,A,T,N,W,np,hashlib,arte,json
from lectura_moviles import proyectar,Rotation
from scipy.optimize import least_squares
ref=arte/'Referencias'
archivo=ref/'Fotografias/casa.jpg'
H,L=721,1280
C0=np.array([L/2,H/2])
# EXIF de la instantánea original sin recortar, 4.000 x 2.252, focal nominal 23 mm equivalentes.
# El formato horizontal del sensor es compatible con un recorte vertical de un cuadro 4:3.
# Usamos la anchura del fotograma efectivo y ensayamos también ±5 %.
F0=L*23/(.8*np.hypot(36,24))
az=np.arctan2(T[1],T[0])
def punto(s,d,h):return [*xy(s,d),77.2+h]
def pie(s,d,h=0):
    p=xy(s,d)
    return [*p,float(piso(*p))+h]
def referencias():
    imagen=[];malla=[]
    # Esquinas del hueco proyectadas en el plano exterior de la fachada.
    with (ref/'Trigo.csv').open(encoding='utf-8-sig',newline='')as f:
        for i,k in enumerate(csv.DictReader(f,delimiter=';')):
            if not k['archivo' if 'archivo' in k else 'foto'].endswith('casa.jpg'):continue
            planta=int(k['planta']);j=int(k['eje'])-1
            s=[1.945,4.534,7.358,10.158,12.713][j]
            w=[[1.095,1.088,1.678,1.106,1.182],[1.132,1.109,1.402,1.104,1.124]][planta][j]
            bajo=.097 if not planta and j==2 else .754 if not planta else 3.713
            alto=2.77 if not planta else 6.374
            imagen.extend(json.loads(k['cuadrilatero_IT_DT_DB_IB_px']))
            malla.extend([punto(s+x*w/2,0,z) for x,z in [(-1,alto),(1,alto),(1,bajo),(-1,bajo)]])
    assert len(malla)==40
    return np.array(malla),np.array(imagen)
def control():
    return [
        ('remate_farol_izquierdo',punto(3.217,.563,3.798),[294.7,331.7]),
        ('remate_farol_derecho',punto(11.484,.563,3.798),[951.7,332.3]),
        ('balcon_superior_izquierdo',punto(7.358-1.373,.757,4.878),[509,267]),
        ('balcon_superior_derecho',punto(7.358+1.373,.757,4.878),[747,269]),
        ('asiento_izquierdo',pie(3.237,.395,.492),[303,629]),
        ('asiento_derecho',pie(11.474,.392,.492),[965,614]),
        ('jardinera_izquierda',pie(5.319,.69,.554),[474,630]),
        ('jardinera_derecha',pie(9.287,.704,.554),[791,623]),
        ('canalon_izquierdo',punto(.05,.264,7.539),[50.2,55.1]),
        ('canalon_derecho',punto(W,.264,7.539),[1170,76])
    ]
def calibrar(f):
    m,u=referencias()
    inicial=np.array([*xy(7.119,10.778),79.,az,.21,.01])
    def error(p):
        return (proyectar(p,m,f,C0)-u).ravel()
    g=least_squares(error,inicial,loss='soft_l1',f_scale=3.)
    p=g.x
    validacion=[]
    for nombre,pos,obs in control():
        v=proyectar(p,[pos],f,C0)[0]
        validacion.append(dict(nombre=nombre,xyz_m=[round(a,5)for a in pos],uv_medidos=obs,uv_malla=v.round(2).tolist(),error_px=round(np.linalg.norm(v-obs),2)))
    malla=np.linalg.norm(error(p).reshape(-1,2),axis=1)
    libres=[a['error_px']for a in validacion]
    return dict(pose=p.tolist(),focal_px=f,focal_sensor_36_mm=36*f/L,altura_m=p[2]-piso(*p[:2]),angulo_local=np.degrees(p[3:]).tolist(),
        ajuste_px=np.percentile(malla,[50,95,100]).round(3).tolist(),control_px=np.percentile(libres,[50,95,100]).round(3).tolist(),controles=validacion)

def rayo(camara,u,v):
    # Intersección local del rayo con la superficie de 50 cm, que en los primeros
    # 2,55 m ante esta fachada se conserva. Selección de la raíz más próxima al pie.
    p=np.asarray(camara['pose'])
    x,y,z,a,b,c=p;f=camara['focal_px']
    r=Rotation.from_euler('ZYX',[a,c,b]).as_matrix()@np.array([u-C0[0],f,-v+C0[1]])
    alfa=(77.2-z)/r[2]
    for _ in range(10):
        loc=p[:2]+alfa*r[:2]
        alfa=(piso(*loc)-z)/r[2]
    return np.array([(loc-A)@T,(loc-A)@N])
def vista():
    cams=[calibrar(F0*k)for k in [.95,1.,1.05]]
    with (ref/'Fotografias.csv').open(encoding='utf-8-sig',newline='')as f:
        datos=next(k for k in csv.DictReader(f,delimiter=';') if k['archivo']=='Fotografias/casa.jpg')
    assert datos['sha256']==hashlib.sha256(archivo.read_bytes()).hexdigest()
    a=dict(titulo='Casa consistorial de Sepúlveda. Rastrojo, 11/10/2025. Lectura geométrica de una fotografía, CC BY-SA 4.0.',referencia=datos,
       original='https://upload.wikimedia.org/wikipedia/commons/c/cc/Casa_consistorial_de_Sep%C3%BAlveda.jpg',
       original_sha256='4c917b5303901d850bca1adf1733e4653ebc4df40db92658f1ed80254482d9b7',
       exif={'fecha':'2025:10:11 18:35:25','focal_mm':5.4,'equivalente_35_mm':23,'ancho':4000,'alto':2252},
       nota='La focal nominal supone anchura de captura 4:3 y recorte vertical. No se conoce el recorte exacto. Los valores de error son mediana, p95 y máximo. Las 40 esquinas y los elementos de contraste salen de la misma vista. No hay validación exterior de la pose ni de los huecos.',
       nominal=cams[1],sensibilidad=[cams[0],cams[2]])
    return a,cams
if __name__=='__main__':
    a,cams=vista()
    for c in cams:
        print(c['focal_px'],np.round(c['pose'],4),c['altura_m'],c['ajuste_px'],c['control_px'])
    print([(h['nombre'],h['uv_malla'])for h in a['nominal']['controles']])
    print('pavimento',[(v,rayo(cams[1],631,v).round(2))for v in [656,666,675,683,693,704,719]])
    (carpeta/'Optica.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

