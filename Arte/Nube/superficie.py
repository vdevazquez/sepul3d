"""Superficie de control PNOA 2025. En cm para el almacenamiento. Los escalones no se discretizan.
python superficie.py /tmp/nube.npz. Requiere numpy y scipy.
"""
import numpy as np,sys,json
from pathlib import Path
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'Geometria'))
from pie_carcel import ajustar_pie_carcel
src=root.parent.parent/'BaseOriginal/Base_Sepulveda'
d=np.load(sys.argv[1])
idx=d['c']==2
xy=np.stack((d['x'][idx],d['y'][idx]),axis=-1).astype(float);z=d['z'][idx].astype(float)
dem=np.array(json.loads((src/'MDT05.json').read_text()),dtype=float)-900
def original(p):
 return map_coordinates(dem,[(747.5-p[:,1])/5,(747.5+p[:,0])/5],order=1)
def robust(p,tree,obs,values):
 # Plano local con pesos por distancia y recorte robusto de discrepancias.
 # Una pared, una cubierta o un talud vecino no deben dominar el apoyo en el eje.
 distance,k=tree.query(p,14,workers=2)
 v=values[k];diff=obs[k]-p[:,None,:]
 X=np.concatenate([np.ones((*k.shape,1)),diff],axis=-1)
 weights=np.exp(-np.square(distance/np.maximum(.68,distance[:,0:1]+.38)))
 median=np.median(v[:,:7],axis=1)
 initial=weights/(1+np.square((v-median[:,None])/.55))
 w=initial.copy()
 for _ in range(3):
  B=X.transpose(0,2,1)*w[:,None,:]
  coeff=np.linalg.solve(B@X+np.diag([.0000001,.02,.02]),B@v[...,None])
  res=v-(X@coeff)[...,0]
  w=weights/(1+np.square(res/.145))
 fitted=coeff[:,0,0]
 fitted=np.clip(fitted,v[:,:6].min(1)-.04,v[:,:6].max(1)+.04)
 # No se extrapola una rasante medida al interior de un edificio.
 far=np.clip((distance[:,0]-.54)/.88,0,1)
 value=fitted*(1-far)+median*far
 mdt=original(p)
 alpha=np.clip((3.5-distance[:,0])/2.3,0,1)*np.clip((152.5-np.max(abs(p),axis=-1))/9,0,1)
 alpha=alpha*alpha*(3-2*alpha)
 return alpha*value+(1-alpha)*mdt,distance[:,0]
def grid(p,sel):
 points=xy[sel];values=z[sel];tree=cKDTree(points)
 out=np.concatenate([np.array(robust(q,tree,points,values)).T for q in np.array_split(p,1+len(p)//12000)])
 # Hueco aéreo sin suelo visible. Interpolar SOLO el tramo entre muestras de las bocas.
 # Los extremos son puntos sobre el segmento cartografiado, nunca se crean escalones.
 d0=np.array([5.81,73.61]);d1=np.array([-3.83,76.62]);u=(d1-d0)/np.linalg.norm(d1-d0)
 v=np.array([-u[1],u[0]]);inicio=1.48;fin=8.05
 longitudinal=(p-d0)@u;transversal=abs((p-d0)@v)
 use=(longitudinal>=inicio)&(longitudinal<=fin)&(transversal<2.5)
 t=(longitudinal[use]-inicio)/(fin-inicio)
 laterales=(p[use]-d0)@v
 extremos=[]
 for s in (inicio,fin):
  e=d0+s*u+np.clip(laterales,-.84,.84)[:,None]*v
  extremos.append(robust(e,tree,points,values)[0])
 a=np.clip((2.5-transversal[use])/.68,0,1)
 out[use,0]=(1-a)*out[use,0]+a*((1-t)*extremos[0]+t*extremos[1])
 # En la interpretación de 2025 el paso discurre 1,13 m al sur de la línea
 # de OSM. Extender la transición longitudinal hasta la nueva jamba. El
 # apoyo de terreno observado prima sobre la interpolación de las bocas.
 # Un nodo a más de 75 cm de un retorno no forma parte de su celda de 50 cm.
 previo=np.round(out[:,0],2)
 ancho_sur=3.48
 nueva_faja=(longitudinal>=inicio)&(longitudinal<=fin)&((p-d0)@v>1.82)&((p-d0)@v<ancho_sur)&(out[:,1]>.75)
 L=longitudinal[nueva_faja];V=(p[nueva_faja]-d0)@v
 w=np.clip((ancho_sur-V)/.65,0,1)*np.clip((out[nueva_faja,1]-.75)/.36,0,1)
 w=w*w*(3-2*w)
 q=(L-inicio)/(fin-inicio)
 alpha=np.clip((V-1.82)/.7,0,1)
 # Toma transversal sobre el borde medido. Al enlazar con el centro,
 # conservar una transición de la anchura de un pie de muro.
 vbase=.84+alpha*(np.clip(V,.84,2.18)-.84)
 h0,h1=[robust(d0+u*m+vbase[:,None]*v,tree,points,values)[0] for m in (inicio,fin)]
 out[nueva_faja,0]+=w*((1-q)*h0+q*h1-out[nueva_faja,0])
 if sel.all():
  nuevo=np.round(out[:,0],2);diff=abs(nuevo-previo)
  cambio=diff>.0001
  assert cambio.any() and np.min(out[cambio,1])>.75
  ii,jj=2*(152.5-points[:,1]),2*(152.5+points[:,0])
  dentro=(ii>=0)&(jj>=0)&(ii<610)&(jj<610)
  i,j=ii[dentro].astype(int),jj[dentro].astype(int)
  marca=cambio.reshape((611,611))
  tocada=marca[i,j]|marca[i+1,j]|marca[i,j+1]|marca[i+1,j+1]
  assert not np.any(tocada)
  informe={'desvio_sur_eje_osm_m':1.13,'anchura_caja_m':2.1,'nodos_modificados':int(cambio.sum()),
    'mayor_correccion_m':round(float(diff.max()),3),'distancia_minima_a_eco_m':round(float(out[cambio,1].min()),4),
    'celdas_con_eco_alteradas':int(tocada.sum()),'ecos_controlados':int(dentro.sum()),
    'limites':'Ajuste de interpolación bajo la bóveda de ensayo. No se conoce la sección real del firme interior.'}
  (root/'control_azogue.json').write_text(json.dumps(informe,indent=2,ensure_ascii=False)+'\n')
 before=np.round(out[:,0],2)
 ajustar_pie_carcel(p,out,points,values)
 if sel.all():
  changed=abs(before-np.round(out[:,0],2))>.0001
  assert np.min(out[changed,1])>.75
  rows,cols=2*(152.5-points[:,1]),2*(152.5+points[:,0])
  valid=(rows>=0)&(cols>=0)&(rows<610)&(cols<610)
  a=rows[valid].astype(int);b=cols[valid].astype(int)
  mask=changed.reshape((611,611))
  blocked=mask[a,b]|mask[a+1,b]|mask[a,b+1]|mask[a+1,b+1]
  assert not np.any(blocked)
  report={'nodos_interpolados':int(changed.sum()),'distancia_minima_a_apoyo_m':float(out[changed,1].min()),'puntos_comprobados':int(valid.sum()),'cambios_en_celdas_con_eco':int(blocked.sum()),'correccion_max_m':float(abs(before-np.round(out[:,0],2)).max())}
  (root/'control_carcel.json').write_text(json.dumps(report,indent=2,ensure_ascii=False))
 # Vértice que queda 0,584 m dentro de la planta 0585. La interpolación desde
 # la cornisa alta formaba una punta visible hasta 0,10 m hacia la calle.
 # Usar el lado bajo solo si ninguna celda tocada tiene apoyo de terreno.
 k=198*611+324
 if np.allclose(p[k],[9.5,53.5]) and out[k,0]>81 and not np.any((np.abs(points-p[k])<.5).all(axis=1)):
  l,r=out[k-611,0],out[k+1,0]
  if max(l,r)<77 and abs(l-r)<.3:out[k,0]=(l+r)/2
 return out
def stats(arr):
 a=abs(arr)
 return {'n':len(a),'mediana_m':round(float(np.median(a)),4),'p95_m':round(float(np.quantile(a,.95)),4),'max_m':round(float(a.max()),4)}
a=np.arange(-152.5,152.51,.5)
uv=np.stack(np.meshgrid(a,a[::-1]),axis=-1).reshape(-1,2)
g=grid(uv,np.ones(len(xy),bool));dem25=np.round(g[:,0].reshape(len(a),len(a)),2)
assert dem25.shape==(611,611) and np.isfinite(dem25).all()
assert np.max(abs(dem25[[0,-1]]-original(uv).reshape(dem25.shape)[[0,-1]]))<.006
def save(f,data): (root/f).write_text(json.dumps(data,separators=(',',':'),ensure_ascii=False))
save('suelo2025.json',dem25.tolist())
np.rint(dem25*100).astype('<i2').tofile(root/'suelo2025.bin')
np.clip(np.rint(g[:,1]*10),0,255).astype('u1').tofile(root/'distancia.bin')
roads={r[-1]:r[2] for r in json.loads((src/'Calles_OSM.json').read_text())}
def line(q):
 q=np.array(q);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
 t=np.linspace(0,s[-1],1+int(np.ceil(s[-1]*4)))
 return np.stack([np.interp(t,s,v) for v in q.T],axis=-1)
def at(p,array):
 col=2*(p[:,0]+152.5);row=2*(152.5-p[:,1]);i=col.astype(int);j=row.astype(int)
 t=col-i;u=row-j
 return np.where(t+u<=1,array[j,i]*(1-t-u)+array[j,i+1]*t+array[j+1,i]*u,array[j+1,i+1]*(t+u-1)+array[j+1,i]*(1-t)+array[j,i+1]*(1-u))
lines={'Trigo':line(roads['292739224']),'España':line(roads['32451203']),'Barbacana':line(roads['32451172']),'Azogue':line(roads['31729919'][:6]),'Subida':line(roads['292662915'][::-1])}
# Validación interna. Nunca usar estas cifras como exactitud externa.
rng=np.random.default_rng(2025)
test=rng.random(len(xy))<.1
valid=test&(np.max(abs(xy),axis=1)<140)
sample=xy[valid];h=z[valid]
testGrid=np.round(grid(uv,~test)[:,0].reshape(611,611),2)
pred=at(sample,testGrid)
rep={'clase':2,'puntos_suelo':len(z),'retencion':.1,'semilla':2025,'control_reservado_sector':stats(pred-h),'tramos':{}}
for k,L in lines.items():
 ht=at(L,dem25);delta=ht-original(L);dist=cKDTree(xy).query(L)[0]
 mask=cKDTree(L).query(sample)[0]<1.4
 rep['tramos'][k]={'z_inicio':round(float(ht[0]+900),3),'z_final':round(float(ht[-1]+900),3),'diferencia_MDT05':stats(delta),'distancia_XY_a_clase2':stats(dist),'control_reservado_franja_1.4m':stats((pred-h)[mask]),'max_pendiente_local_1m':float(max(abs(ht[4:]-ht[:-4])))}
 (root/(k+'.csv')).write_text('E;N;MDT05;ensayo2025;distancia_clase2_m\n'+'\n'.join(';'.join(f'{v:.3f}' for v in row) for row in np.c_[L+[437250,4572050],original(L)+900,ht+900,dist]))
(root/'estadistica.json').write_text(json.dumps(rep,indent=2,ensure_ascii=False));print(rep)
