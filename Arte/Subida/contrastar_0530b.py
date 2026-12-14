"""Revisión del segundo ensayo del pie de 0530. Requiere NumPy, Shapely y SciPy.
python contrastar_0530b.py nube.npz
"""
from pie0530b import *
def sensibilidad(obs,patch):
 _,region=zona()
 hits=np.flatnonzero(sg.contains_xy(region,*obs[:,:2].T))
 checks=[]
 for j in hits:
  partial,_=crear(np.delete(obs,j,0))
  pred=float(nueva(obs[[j],:2],partial)[0]);checks.append(dict(xyz=obs[j].round(5).tolist(),prediccion_m=round(pred,6),error_m=round(float(pred-obs[j,2]),6)))
 support=np.array([v['error_m'] for v in checks]);Z=np.array([v['xyz'][2] for v in checks])
 return dict(calle=stats(support[Z>93]),recinto=stats(support[Z<93]),total=stats(support),casos=checks,
   limites='Cada prueba retira un eco del ajuste de ambos planos, de la extensión y de la triangulación. La malla de contorno sigue procediendo de la superficie compartida, basada en la misma campaña. Son cifras internas de sensibilidad y no una comprobación independiente de la obra.')
def cuantificar(patch):
 first=read(R/'Pie0530.json')
 data=[]
 for e in [.2751,.3,.35,.4,.45,.5,.75,.9,1,1.1]:
  ss=np.arange(45,715)*.01;pt=O+ss[:,None]*T+e*N
  out=dict(distancia_m=e)
  for tag,z in [('malla_regular',antigua(pt)),('recorte_primero',nueva(pt,first)),('ampliacion',nueva(pt,patch))]:
   idx=int(np.argmax(np.abs(z[5:]-z[:-5])))
   out[tag]=dict(diferencia_max_por_5cm_m=round(float(abs(z[idx+5]-z[idx])),5),s_m=round(float(ss[idx]),3),retroceso_maximo_m=round(float(np.max(np.maximum.accumulate(z)-z)),5))
  data.append(out)
 return data
def margen(obs):
 G2=np.array([-10.5275,30.931]);T2=(G2-F)/np.linalg.norm(G2-F);N2=np.array([-T2[1],T2[0]])
 s=(obs[:,:2]-F)@T2;e=(obs[:,:2]-F)@N2
 H=obs[:,2]
 k=(s>=0)&(s<=np.linalg.norm(G2-F))&(e>=0)&(e<=1.1)&(H>93.4)
 assert k.sum()==1
 return dict(longitud_linde_1_m=round(float(np.linalg.norm(F-O)),4),longitud_linde_2_m=round(float(np.linalg.norm(G2-F)),4),extremo_linde_2=G2.tolist(),ecos_calle_alta_primeros_110cm_linde_2=int(k.sum()),unico_eco_xyz=obs[k][0].round(5).tolist(),abscisa_del_segundo_tramo_m=round(float(s[k][0]),4),observacion='A partir del giro de la linde se pierde apoyo directo de calle cerca del borde. La unión con la malla anterior se abre hasta su arista entre X −10 y −9,5 a Y 29. No se asigna al ensanchamiento un ancho de muro real.')
if __name__=='__main__':
 obs=fuente(sys.argv[1]);patch=read(R/'Pie0530B.json')
 assert crear(obs)[0]==patch
 c=read(R/'control_0530b.json')
 assert sha(R/'Pie0530B.json')==c['sha256_malla']
 d=dict(sha256_malla=c['sha256_malla'],fuente=read(R/'contraste_0530.json')['parcelas'],intervalo_de_comprobacion_m=[.45,7.14],entorno=margen(obs),cortes=cuantificar(patch),sensibilidad=sensibilidad(obs,patch),credito=c['credito'])
 save('contraste_0530b.json',d)
 print(d['sensibilidad']['total']);print(d['entorno'])
