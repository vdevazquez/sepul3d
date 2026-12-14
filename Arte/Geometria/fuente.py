"""Restitución local y sensibilidad de los elementos del paño F0590-00-001. Mantener la profundidad propuesta."""
from restituir import *
origin=B
axis=(R-B)/np.linalg.norm(R-B)
n=np.array([axis[1],-axis[0]])
pose=read(root/'control_restitucion.json')['camara_local_xyz_fpx_azimutrad_centrov_px']
def lift_obj(px,py,depth,foot,j):
    a=origin+depth*n
    x,y,z,f,th,v=j
    L=np.array([math.cos(th),math.sin(th)])
    horiz=np.array([L[1],-L[0]])-L*(px-480)/f
    pos=np.array([x,y])
    u=float(np.dot(pos-a,horiz)/np.dot(axis,horiz))
    h=z+(v-py)/f*np.dot(a+axis*u-pos,L)
    return u,h-ground(*(origin+axis*u+n*foot))
# Punto en el extremo inferior del grifo y punto en el borde alto de la papelera.
# La altura se refiere al apoyo central del elemento en el suelo de ensayo.
points=[('grifo',751,787,.479,.391),('coronacion_fuente',736,753,.295,.391),('borde_papelera',857,764,.385,.36)]
rng=np.random.default_rng(591)
out={'fuente':'azogue2025.jpg · Jl FilpoC, 18/02/2025 · 960 × 1280 · CC BY-SA 4.0','metodo':'Se fija el plano de cada pieza según su fondo de ensayo desde la fachada DGC. La dirección del rayo corta ese plano. La cota relativa es la diferencia entre el cruce y la malla de terreno al pie. Se comprueba sensibilidad de lente, puntos de control, desviación de 10 cm en profundidad y 6 píxeles en imagen.',
     'origen_xy':origin.tolist(),'direccion':axis.round(6).tolist(),'normal_exterior':n.round(6).tolist(),'puntos':{},'nota':'La misma imagen interviene en la colocación y en la evaluación. Los percentiles de perturbación no son intervalos de confianza. No se conoce la profundidad ni la cota de apoyo in situ.'}
stats={name:[]for name,*_ in points}
for i in range(192):
    xyz=pts.copy()
    xyz[:,2]+=rng.uniform(-.18,.18,len(pts))
    xyz[:,:2]+=rng.uniform(-.10,.10,(len(pts),2))
    j,ok=adjust(xyz,pix+rng.uniform(-1,1,pix.shape)*tolerances,rng.uniform(840,1320),rng.uniform(1.47,1.82))
    if not ok:continue
    for name,x,y,d,h in points:
        delta=rng.uniform(-.10,.10)
        stats[name].append(lift_obj(x+rng.uniform(-6,6),y+rng.uniform(-6,6),d+delta,h+delta,j))
for name,x,y,d,h in points:
    out['puntos'][name]={'pixeles':[x,y],'plano_frontal_m':d,'apoyo_desde_fachada_m':h,'columnas':['abscisa_fachada_m','altura_sobre_apoyo_m'],
        'estimacion':np.round(lift_obj(x,y,d,h,pose),4).tolist(),
        'ensayos':len(stats[name]),'p05_p50_p95':np.percentile(stats[name],[5,50,95],axis=0).round(4).tolist()}
print(json.dumps(out,ensure_ascii=False,indent=2))
(root/'control_fuente.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
