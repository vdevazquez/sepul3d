"""Revisión del despiece de coronación con los originales de febrero de 2025.

Los dos puntos de referencia de la izquierda se leen en la misma superficie
que las dos juntas. A la derecha no se fija el extremo oculto junto al torreón.
"""
from pathlib import Path
import numpy as np,sys,json,itertools
from PIL import Image
from scipy.signal import find_peaks
from scipy.ndimage import gaussian_filter as gauss, map_coordinates
D=Path(__file__).resolve().parent
G=D.parents[1]
sys.path.insert(0,str(G/'Castillo/Portal1'))
from lectura import H,reproyectar,sha,leer
lect=leer(G/'Castillo/Portal1/Lectura.json')
cen=leer(G.parent/'Referencias/Contraste_F01.json')['plano_0540']
frente=np.array([[0,78.88],[9.938,78.88],[9.938,87.829],[0,87.829]])
# Coordenadas de los originales, desde la esquina superior izquierda.
puntos={
 'regidor':[[141,2445],[1145,2455],[487,2448],[785,2451],[1003,2454],
            [1534,2442],[1827,2441],[1886,2491]],
 'castillo':[[704,2434],[1198,2443],[871,2438],[1020,2440],[1132,2442],
             [1414,2437],[1565,2438],[1604,2475]]}
def medir(k,ruta):
    f=lect['fotos'][k]
    assert sha(ruta)==f['original_sha256']
    esc=np.array(f['miniatura_px'])/f['original_px']
    h=H(np.array(cen['esquinas_'+k+'_px'])/esc,frente)
    def corregir(fijos):
        u=reproyectar(h,fijos)[:,0]
        return np.r_[4.724*(u[2:5]-u[0])/(u[1]-u[0]),6.602+u[6:]-u[5]]
    p=np.asarray(puntos[k])
    u=corregir(p)
    # Sensibilidad a corregir tres píxeles en X en los dos apoyos y las dos juntas.
    z=[]
    for paso in itertools.product([-3,3],repeat=4):
        t=p.copy()
        t[:4,0]+=paso
        z.append(corregir(t)[:2])
    datos={'original':sha(ruta),'px':p.tolist(),'u_m':u.round(6).tolist(),
           'sensibilidad_izquierda_3px_m':np.array([np.min(z,0),np.max(z,0)]).round(6).tolist(),'perfiles':{}}
    with Image.open(ruta)as A:
        for i,(x1,y1,x2,y2)in enumerate(([(42,836,407,939),(552,836,778,939)]if k=='regidor'else [(275,956,489,1026),(574,956,731,1026)])):
            a,b,c,d=np.rint(np.array([x1,y1,x2,y2])/np.tile(esc,2)).astype(int)
            campo=np.asarray(A.crop((a,b,c,d)).convert('L'),dtype=float)
            sup,inf=([((867,869),(886,890)),((868,865.2),(887,885))]if k=='regidor'else [((975,977),(985,989)),((977,975.1),(989,986))])[i]
            x=np.arange(a+1,c-1)
            rr=(x-a)/(c-a)
            vs=(sup[0]+rr*(sup[1]-sup[0]))/esc[1]
            vi=(inf[0]+rr*(inf[1]-inf[0]))/esc[1]
            for nombre,r0,r1,pts in [('coronacion',.14,.86,([2,3]if i==0 else[6])),('piedra',1.08,1.71,([4]if i==0 else[7]))]:
                ys=vs[None,:]+np.linspace(r0,r1,35)[:,None]*(vi-vs)[None,:]
                lu=map_coordinates(campo,[(ys-b),np.tile(x-a,(len(ys),1))],order=1)
                fondo=gauss(lu,(0,3.8))
                contraste=(fondo-gauss(lu,(0,.85)))/np.maximum(fondo,12.)
                score=np.quantile(contraste,.35,axis=0)*.55+np.mean(contraste,axis=0)*.45
                j=find_peaks(score,distance=int(10/esc[0]))[0]
                mejores=j[np.argsort(-score[j])[:9]]
                for n in pts:
                    ix=mejores[np.argmin(np.abs(x[mejores]-p[n,0]))]
                    delta=abs(int(x[ix])-int(p[n,0]))
                    assert delta<=4,(n,k,delta)
                    datos['perfiles'][n]=dict(franja=nombre,maximo_en_px=int(x[ix]),x_en_960px=round(float(x[ix]*esc[0]),2),senal_relativa=round(float(score[ix]),5))
    return datos
def principal():
    a,b=[medir(k,Path(ruta))for k,ruta in zip(('regidor','castillo'),sys.argv[1:],strict=True)]
    valor=np.array([v['u_m']for v in [a,b]])
    promedio=valor.mean(0)[:2]
    ajuste=promedio.round(3)
    assert np.abs(ajuste-[1.615,3.029]).max()<.0001
    base=leer(D/'Portada.json')
    assert all(fila['juntas']==ajuste.tolist()for fila in base['anteriores']if len(fila['juntas'])==2)
    res={'fuentes':{str(f.relative_to(G.parent)):sha(f)for f in [G/'Castillo/Portal1/Lectura.json',G.parent/'Referencias/Contraste_F01.json',D/'Portada.json',Path(__file__)]},
         'credito':'Originales de Jl FilpoC, 18/02/2025, CC BY-SA 4.0, identificados en Portal1/Lectura.json.',
         'orden_px':['arista exterior izquierda','pie izquierdo de la jamba','junta izquierda 1','junta izquierda 2','señal oscura, sin clasificar','pie derecho de la jamba','junta derecha superior','junta derecha inferior'],
         'orden_u_m':['junta izquierda 1','junta izquierda 2','señal oscura, sin clasificar','junta derecha superior','junta derecha inferior'],
         'metodo':'Se calcula la perspectiva del frente sobre F01. En el lado izquierdo se rectifica la escala de la coronación entre el filo y la jamba a 4,724 m. A la derecha se fija la jamba en 6,602 m. La medida del extremo contrario está condicionada por el encuentro con el torreón.',
         'limite':'El ancho del zócalo procede del modelo. Los 3 px solo describen sensibilidad a la lectura. No acotan la incertidumbre de esa longitud, del plano ni del relieve. La línea inferior izquierda no tiene confirmación en una tercera vista.',
         'regidor':a,'castillo':b,'diferencia_tomas_m':np.abs(np.diff(valor,axis=0)[0]).round(6).tolist(),
         'ajuste_izquierda_m':ajuste.tolist(),'conservadas_derecha_m':[8.035,8.30]}
    (D/'Zocalo.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    for k in ('regidor','castillo'):print(k,res[k]['u_m'],res[k]['sensibilidad_izquierda_3px_m'])
if __name__=='__main__':principal()
