"""Contraste de la maceta y del registro de la entrada, Arinaga 25/09/2024 y PNOA 13/09/2025.
Uso: python acceso_museo.py PNOA_2025_437_4573.laz ../../BaseOriginal
"""
from lectura_moviles import *
from scipy.optimize import brentq
from shapely import Polygon
obs=np.array([[119,574],[122,252],[259,523],[500,504],[794,510],[428,350],[640,340],[526,337],[343,252],[531,233],[745,217],[344,365],[530,356],[748,345],[154,571]])
q0=[[0,0,80.88],[0,.15,86.21],[4.22,2.65,81.89],[7.13,2.60,82.04],[10.13,2.72,81.94],[5.55,.19,83.66],[8.25,.19,83.66],[6.79,.23,84.025],[3.89,.1,85.48],[6.93,.1,85.48],[9.96,.1,85.48],[3.89,.1,83.59],[6.93,.1,83.59],[9.96,.1,83.59],[.68,.15,80.85]]
registro=[(448,682),(473,666),(518,674),(491,690)]
def preparar(path):
 import laspy
 d=laspy.read(path)
 x,y,z=(np.asarray(a)-k for a,k in zip([d.x,d.y,d.z],[437250,4572050,900]))
 m=(x>-35)&(x<-10)&(y>94)&(y<120)
 a=np.c_[x[m],y[m],z[m],d.intensity[m],d.point_source_id[m],np.asarray(d.classification)[m]]
 return a,a[:,2]-piso(*a[:,:2].T)
def sur(u,v):return A+t*u+n*v
def pose(f):
 def res(p):
  err=proyectar(p,pts,f,[480,360])-obs
  e=err/np.array([6,9,6,6,6,10,10,11,11,11,11,11,11,11,6])[:,None]
  return np.r_[e.ravel(),(p[2]-piso(*p[:2])-1.64)/.19,p[-1]/.04]
 x0=[*sur(8.,11.),82.25,-.28,.14,.02]
 p=least_squares(res,x0,loss='soft_l1').x
 return p,f,[480,360]
def corte(po,px):
 p,f,c=po
 X,Y,Z,az,el,bank=p
 R=Rotation.from_euler('ZYX',[az,bank,el]).as_matrix()
 a,b=(np.array(px)-c)/f
 r=np.array([a,1,-b])@R.T
 def dif(s):
  x,y,z=p[:3]+s*r
  return z-piso(x,y)
 s=next(j*.05 for j in range(1,801)if dif(j*.05)<0)
 return p[:3]+brentq(dif,s-.05,s)*r
def variante(factor):
 po=pose(28*1200/np.hypot(36,24)*factor)
 p,f,c=po
 err=np.linalg.norm(proyectar(p,pts,f,c)-obs,axis=1)
 Q=np.array([corte(po,pt) for pt in registro])
 luces=[]
 for u,v,px in [(5.75,.315,[470,511]),(8.86,.165,[672,506])]:
  sol=least_squares(lambda a:proyectar(p,[[*sur(a[0],v),a[1]]],f,c)[0]-px,[u,81.4])
  luces.append(dict(marca_px=px,profun_m=v,abscisa_z_m=sol.x.round(4).tolist()))
 return dict(factor=factor,focal_px=round(f,6),pose=p.round(9).tolist(),altura_m=round(p[2]-piso(*p[:2]),3),
   centro_registro_m=Q.mean(axis=0).round(4).tolist(),esquinas_registro_m=Q.round(4).tolist(),
   largos_registro_m=np.linalg.norm(Q-np.roll(Q,1,axis=0),axis=1).round(4).tolist(),
   solape_M01=round(firme.intersection(Polygon(Q[:,:2])).area/Polygon(Q[:,:2]).area,3),
   error_mediana_max_px=np.percentile(err,[50,100]).round(3).tolist(),
   planta_anterior_nueva_px=proyectar(p,[[*sur(u,v),piso(*sur(u,v))]for u,v in [(1.31,.68),(2.51,1.12)]],f,c).round(2).tolist(),
   centro_planta_foto_m=corte(po,[191,589]).round(3).tolist(),accesorios_puerta=luces)
if __name__=='__main__':
 G=np.array(leer(Path(sys.argv[2])/'Base_Sepulveda'/'Volumenes_Catastro.json')[586][1][0])
 A=G[1];t=(G[0]-G[1])/np.linalg.norm(G[0]-G[1]);n=np.array([t[1],-t[0]])
 pts=np.array([[*sur(u,v),h]for u,v,h in q0])
 firme=Polygon(next(q['puntos']for q in leer(geom/'firmes.json')if q['id']=='M01'))
 a,h=preparar(Path(sys.argv[1]))
 u=(a[:,:2]-A)@t;v=(a[:,:2]-A)@n
 base=(abs(u-1.31)<.26)&(abs(v-.68)<.26)
 nuevo=(abs(u-2.51)<.26)&(abs(v-1.12)<.26)
 altos=(h>.16)&(h<.83)
 punto=[-19.945,104.069]
 r=np.linalg.norm(a[:,:2]-punto,axis=1)
 zona=a[(r>.27)&(r<1)&(abs(h)<.09),3]
 angulo=np.deg2rad(-40.2)
 e=np.array([np.cos(angulo),np.sin(angulo)])
 p=np.array(punto)
 esquinas=[p+x*e+y*np.array([-e[1],e[0]])for x,y in [[-.205,-.205],[.205,-.205],[.205,.205],[-.205,.205]]]
 salida=dict(foto='Fotografias/principal.jpg · Arinaga, 25/09/2024, CC0 1.0, ver Fotografias.csv',
   vuelo='13/09/2025 · tesela 437-4573',credito=leer(raiz/'Lectura_moviles.json')['credito'],
   referencia='ETRS89 / UTM 30N. Coordenadas locales E−437250, N−4572050 y H−900. Frente 0586 desde vértice 1 hacia 0, distancia positiva a la calle.',
   metodo='Se ajustan pose y orientación a 15 apoyos de la fachada y del murete. Para el registro se cruzan cuatro rayos con el terreno de 2025. Se usa una focal supuesta de 28 mm equivalentes sobre la diagonal, con dos variantes del 5 %. La marca de la maceta y las del registro quedan fuera del ajuste.',
   controles_xyz_m=pts.round(4).tolist(),controles_px=obs.tolist(),registro_px=registro,
   camaras=[variante(k)for k in [.95,1.,1.05]],
   maceta=dict(anterior_xy_m=sur(1.31,.68).round(5).tolist(),nueva_xy_m=sur(2.51,1.12).round(5).tolist(),
     z_suelo_m=round(float(piso(*sur(2.51,1.12))),5),traslado_m=round(np.linalg.norm(sur(2.51,1.12)-sur(1.31,.68)),4),
     retornos_suelo_anterior=int(sum(base&(a[:,5]==2))),altos_antes=int(sum(base&altos)),altos_ahora=int(sum(nuevo&altos)),
     alturas_clase3_m=h[nuevo&altos&(a[:,5]==3)].round(3).tolist(),
     reserva='La posición del pie en la foto de 2024 cae entre las dos proyecciones. Los tres ecos de 2025 son compatibles con una planta pequeña, sin identificación inequívoca. Es un elemento móvil.'),
   registro=dict(centro_xy_m=punto,lado_m=.41,angulo_desde_este_grados=-40.2,intensidad_cercana=int(a[np.argmin(r),3]),
     n_vecindad=len(zona),intensidad_mediana_vecindad=float(np.median(zona)),
     solape_M01=round(firme.intersection(Polygon(esquinas)).area/.41**2,4),
     reserva='Un solo retorno de menor intensidad que la mediana próxima es insuficiente para confirmar el centro. La posición responde a la foto y varía con la óptica. Forma, acabado y junta aproximados. Sin colisión.'),
   puerta='Hay una placa pequeña a la izquierda y una ranura oscura a la derecha. Se mantiene la relación visual con el cerco. Función, dimensiones y posición de los dos objetos sin medir.')
 (raiz/'Acceso_museo.json').write_text(json.dumps(salida,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(salida['maceta'],salida['registro'])
