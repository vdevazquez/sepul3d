"""Contraste de trece rasgos visibles en principal.jpg sobre el alzado provisional del Museo."""
import json,sys,csv,math
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
def proyecto(o,x):
    ang,pitch,lens,x0,y0,z0=o
    tr=np.array([[np.cos(ang),np.sin(ang),0],[-np.sin(ang),np.cos(ang),0],[0,0,1]])
    rho=np.array([[1,0,0],[0,np.cos(pitch),np.sin(pitch)],[0,-np.sin(pitch),np.cos(pitch)]])
    u,v,w=rho@tr@(x-np.array((x0,y0,z0)))
    return np.array([480.+lens*u/v,360.-lens*w/v])
puntos=[
    ((0,-.05,5.23),(117,267),'esquina_alero'),
    ((.68,-.135,5.12),(153,255),'bajante_alta'),
    ((.68,-.135,.49),(153,572),'bajante_baja'),
    ((3.89,-.169,2.77),(343,382),'ventana_1_base'),
    ((3.89,-.155,4.769),(342,243),'ventana_1_superior'),
    ((6.93,-.169,2.77),(528,371),'ventana_2_base'),
    ((6.93,-.155,4.769),(525,219),'ventana_2_superior'),
    ((9.96,-.169,2.77),(758,360),'ventana_3_base'),
    ((9.96,-.155,4.769),(750,193),'ventana_3_superior'),
    ((4.75,-.345,2.69),(399,377),'cornisa_izq'),
    ((9.05,-.345,2.69),(659,363),'cornisa_der'),
    ((11.15,-.121,5.02),(839,183),'lona_alta'),
    ((11.15,-.121,1.06),(857,484),'lona_baja')]
def modificar(xyz):
    x,y,z=xyz
    return (x,y,.14+z*(6.36-.14)/5.33)
sin_ajuste=puntos
def residuos(o):return np.array([proyecto(o,x)-y for x,y,id in puntos]).ravel()
# 28 mm es una hipótesis de trabajo sobre 36 mm. El dato de 3,99 mm de la ficha
# corresponde al objetivo físico. Recorte y escala del sensor pendientes de contraste.
raiz=Path(__file__).resolve().parent
src=Path(sys.argv[1]) if len(sys.argv)>1 else raiz.parents[2]/'Original'
D=np.array(json.loads((src/'Base_Sepulveda/MDT05.json').read_text()))
A=np.array([-24.60,111.32])
t=np.array([11.86,-5.93]);t/=np.linalg.norm(t);n=np.array([-t[1],t[0]])
def altura(x,y):
    x,y=A+x*t+y*n
    i,j=(747.5-y)/5,(747.5+x)/5
    a,b=int(i),int(j)
    u,v=i-a,j-b
    return (1-u)*((1-v)*D[a][b]+v*D[a][b+1])+u*((1-v)*D[a+1][b]+v*D[a+1][b+1])-980+1.65
def parametros(libres,focal):
    a,p,x,y=libres
    return (a,p,960*focal/36,x,y,altura(x,y))
def ajuste(focal):
    f=lambda libres:residuos(parametros(libres,focal))
    sol=least_squares(f,[.26,.085,9.,-10.],bounds=([-1.,-.3,3.,-20.],[.9,.4,17.,-3.]))
    return parametros(sol.x,focal)
with (raiz/'Museo.csv').open('w',encoding='utf-8',newline='') as out:
    table=csv.writer(out,delimiter=';')
    table.writerow(['variante','focal_hipotetica_mm','ID','foto_u','foto_v','proy_u','proy_v','error_px'])
    for variante in ["foto","lidar"]:
      puntos=sin_ajuste if variante=="foto" else [(modificar(x),y,id) for x,y,id in sin_ajuste]
      for lens in [25.,28.,32.]:
        o=ajuste(lens)
        d=-o[4]/np.cos(o[0])
        print('focal',lens,'mm · cámara local a la fachada',o[3:],'objetivo',(float(o[3]-d*np.sin(o[0])),0,float(o[5]+d*np.tan(o[1]))))
        val=[]
        for x,y,id in puntos:
            p=proyecto(o,x)
            val.append(np.linalg.norm(p-y))
            table.writerow([variante,lens,id,*y,*np.round(p,2),round(val[-1],2)])
        print('mediana y máximo en píxeles',np.median(val),max(val))
