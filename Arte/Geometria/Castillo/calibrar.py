"""Resuelve marcas comunes de varias vistas exteriores con anclaje en alzado y cotas LiDAR.
Los puntos son estimaciones, las galerías quedan cerradas en el fondo."""
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
import sys,json,csv
root=Path(__file__).parent.resolve()
refs=root.parents[1]/'Referencias'
read=lambda p:json.loads(Path(p).read_text(encoding="utf-8"))
sys.path.insert(0,str(refs))
from silueta import vistas,puntos
control=read(refs/'Camaras_moviles.json')
data=read(root/'Control.json')
z0=data['fachada']['z_local_m']
P,Q=np.array([47.35,-20.64]),np.array([50.69,-11.28])
t=(Q-P)/np.linalg.norm(Q-P);n=t[::-1]*[1,-1]
orient=np.array([t,n])
def to_local(xy):return (np.array(xy)-P)@orient.T
def to_xy(uv):return P+np.array(uv)@orient
def xyz(u,v,h):return np.array([*to_xy([u,v]),h])
def project(p,pts,he):
    a,b,w,q=p[3:7]
    rot=Rotation.from_euler('ZYX',[a,w,b]).as_matrix()
    x,y,z=((np.asarray(pts)-p[:3])@rot).T
    return np.array([480+q*x/y,he/2-q*z/y]).T
positions=[]
for i,(year,h,f0,uv,alto) in enumerate(vistas):
    if i<2:
        cur=np.stack([xyz(u,-v,z+z0)for u,v,z in puntos])
        ob=np.array(uv)
        def res(p):
            return np.r_[((project(p,cur,h)-ob)/5).flatten(),(p[2]-z0-1.6)/.3,p[5]/.035]
        a=least_squares(lambda p:res([*p,f0]),[73,-25,80.48,1.27,.25,0]).x
        positions.append(([*a,f0],h))
    else:
        pos=control['castillo'][0]
        positions.append((pos['pose']+[pos['focal_px']],h))
def proj(q,i):
    a,h=positions[i]
    return project(a,q,h)
# Lectura manual. Cada fila nombra una coincidencia posible, con las oclusiones marcadas por None.
# Orden 2016, 2018, 2025. En 2016 la torre izquierda está oculta.
marks={
 'LI_viga':[(245,268),(384,190),(165,408)],
 'LC_viga':[(302,262),(431,178),(239,384)],
 'LD_viga':[(355,257),(480,169),(320,351)],
 'LI_pie':[(247,322),(384,239),(166,505)],
 'LC_pie':[(302,316),(432,230),(240,485)],
 'LD_pie':[(355,309),(480,219),(319,464)],
 'DI_viga':[(490,273),(625,171),(589,357)],
 'DD_viga':[(534,269),(667,164),(658,344)],
 'DI_pie':[(490,306),(626,211),(589,440)],
 'DD_pie':[(534,303),(669,204),(658,431)],
 'alta_derecha':[(626,233),(773,119),(852,233)],
 'espadaña_izquierda':[(385,153),(514,56),(376,119)],
 'espadaña_derecha':[(424,152),(554,51),(449,91)],
 'espadaña_apoyo_izq':[(386,205),(514,109),(382,221)],
 'espadaña_apoyo_der':[(425,207),(555,106),(453,203)],
 'punta_cruz':[(406,111),(537,13),(420,4)],
 'reloj_floron':[(502,279),(605,184),(538,365)],
}
# Relectura con apoyos altos. Descentrado vertical y horizontal posibles,
# pues se desconoce el recorte de origen de cada copia fotográfica.
def det(geom,scene):
    # Vector observado aproximado al eje por línea de tiro.
    p,h=scene
    return project(p,geom,h)+p[7:9]
def refined(i):
    bas,h=positions[i]
    if i<2:
        cur=np.stack([xyz(u,-v,z+z0)for u,v,z in puntos])
        ob=np.array(vistas[i][3])
        sig=[3.5]*len(cur)
    else:
        cur=np.array(control['castillo_puntos_xyz_m'])
        ob=np.array(control['castillo_puntos_px'])
        seats=[q['asiento_xyz_m']for q in read(refs/'Lectura_moviles.json')['bancos'][:3]]
        cur=np.r_[cur,seats]
        ob=np.r_[ob,control['castillo_asientos_px']]
        sig=[7.5]*(len(cur)-3)+[10.0]*3
    # El remate alto es la banda de nido y alero a izq y dcha. El vuelo devuelve 5 y 6.
    anchor=[([.02,-4.97,100.89],marks['espadaña_izquierda'][i]),
            ([2.31,-4.27,100.83],marks['espadaña_derecha'][i]),
            ([12.26,-5.42,95.91],marks['alta_derecha'][i]),
            ([10.16,-2.81,94.07],[(593,249),(738,142),(760,269)][i]),
            ([-1.4,-5.15,97.30],[(357,211),(487,120),(329,252)][i]),
            ([5.5,-.35,91.78],marks['reloj_floron'][i])]
    if i>0:anchor.extend([([-8.62,-6.29,94.59],[(359,186),(126,405)][i-1])])
    a=np.stack([xyz(*v)for v,_ in anchor]);b=np.array([v for _,v in anchor])
    f0=bas[-1]
    def delta(p):
        return np.r_[((det(cur,(p,h))-ob)/np.array(sig)[:,None]).ravel(),
            ((det(a,(p,h))-b)/[6,7,10][i]).ravel(),
            (p[2]-bas[2])/.22,(p[6]/f0-1)/.065,p[5]/.036,p[7]/62,p[8]/117]
    res=least_squares(delta,[*bas,0.,0.],loss='soft_l1',f_scale=1.)
    assert res.success
    return (res.x,h),{'frente_px':np.linalg.norm(det(cur,(res.x,h))-ob,axis=1).round(2).tolist(),'apoyos_altos_px':np.linalg.norm(det(a,(res.x,h))-b,axis=1).round(2).tolist()}
optica=[];pruebas=[]
for i in range(3):
    op,ctrl=refined(i)
    optica.append(op)
    pruebas.append(ctrl)

def residuo(mm,op):
    def f(q):
        return np.concatenate([(det(xyz(*q),op[i])-uv)/[4.,5.,8.][i]for i,uv in enumerate(mm)if uv])
    return least_squares(f,[0,-6,94.]).x
# Las verticales de las galerías se leen en las tres tomas. Fijada una planta
# próxima al límite LiDAR, ajustamos cada par de cotas continuas al conjunto.
galerias=[([[-6.94,-6.14],[-4.056,-5.24],[-1.28,-4.38]],['LI','LC','LD']),
          ([[5.391,-5.83],[7.434,-5.53]],['DI','DD'])]
def galeria(xy,ids):
    def err(z):
        out=[]
        for (u,v),name in zip(xy,ids):
            for j,k in enumerate(['pie','viga']):
                for i,sc in enumerate(optica):
                    out.append((det(xyz(u,v,z[j]),sc)[1]-marks[name+'_'+k][i][1])/[4,5,8][i])
        return np.array(out)
    z=least_squares(err,[91.8,94.3],loss='cauchy').x
    return {'apoyos_uv_m':xy,'pie_y_viga_estimados_m':z.round(4).tolist()}
def project_marks(selected,op):
    rec={};r=[]
    for k,v in selected.items():
        err=[np.linalg.norm(det(xyz(*v),sc)-marks[k][i])for i,sc in enumerate(op)]
        rec[k]=dict(modelo_uvz_m=v,distancia_px=np.round(err,2).tolist(),lectura_px=marks[k])
        r.append(err)
    return dict(por_marca=rec,medianas_por_toma_px=np.median(r,axis=0).round(2).tolist(),maximos_por_toma_px=np.max(r,axis=0).round(2).tolist())
def reps(pres,z):
    return {i+'_'+k:[*v,h]for i,v in pres.items()for k,h in zip(['pie','viga'],z)}
def estudio():
    # Las columnas de la primera maqueta se deducen de sus límites visibles.
    left_old={'LI':[-7.003,-6.65],'LC':[-3.963,-6.30],'LD':[-.923,-5.958]}
    right_old={'DI':[3.467,-5.821],'DD':[9.013,-5.364]}
    prev={**reps(left_old,[90.38,93.06]),**reps(right_old,[91.07,93.21])}
    left_new=dict(zip(galerias[0][1],galerias[0][0]))
    right_new=dict(zip(galerias[1][1],galerias[1][0]))
    revised={**reps(left_new,[91.83,94.24]),**reps(right_new,[92.28,94.31])}
    shift=[(np.r_[p[:7],0,0],h)for p,h in positions]
    out={'procedencia':['Benjamín Núñez González, 02/07/2016, CC BY-SA 4.0','Jose Luis Cernadas Iglesias, 01/04/2018, CC BY 2.0','Jl FilpoC, 18/02/2025, CC BY-SA 4.0'],
         'ejes':'u en metros de la izquierda a la derecha de 0540, v positivo hacia plaza, Z local. Descentrados en píxeles desde el centro de imagen.',
         'camaras':[dict(ancho=960,alto=h,pose_foco_descentrado=p.round(9).tolist(),residuos=ctrl) for (p,h),ctrl in zip(optica,pruebas)],
         'galerias':[galeria(xy,tags)for xy,tags in galerias],
         'sensibilidad_libre_uvz_m':{k:dict(centrada=residuo(v,shift).round(4).tolist(),descentrada=residuo(v,optica).round(4).tolist())for k,v in marks.items()},
         'antes':project_marks(prev,optica),'despues':project_marks(revised,optica),
         'control_sin_descentrado':{'antes':project_marks(prev,shift),'despues':project_marks(revised,shift)},
         'criterio':'Lecturas visuales, sin calibración del objetivo ni correspondencia garantizada. Las dos galerías tienen planos restringidos a la zona de cubierta, con alturas comunes aproximadas. Un desfase de varios metros en profundidad es posible si se libera la orientación de cámara. No se asigna precisión de campo.'}
    (root/'control_camaras.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
    print(out['galerias'],out['antes']['medianas_por_toma_px'],out['despues']['medianas_por_toma_px'])
if __name__=='__main__':estudio()
