"""Dos rasantes del borde sur de la iglesia de El Salvador, fuera de la pieza Desembarco.
python pie_pretil.py --guardar
Requiere observaciones_pretil.json y medicion_pretil.json producidos por medir_pretil.py.
"""
from medir_pretil import *
from scipy.spatial import Delaunay
from pie0530 import nueva
outerEnd=32.23
toe=-2.35
giro=-.356
def despl(s):return np.minimum(s,0.)*giro
def pos(s,e):return xy(s,e+despl(s))
def v_se(pt):
 q=se(pt);q[...,1]-=despl(q[...,0]);return q

edgeHi=-.217
edgeLo=.059
# Modelo apoyado en la primera y última banda. El redondeo de 3,5 mm cabe dentro de la incertidumbre.
half=.24;centre=-.076
def smooth(v):
 q=np.clip(v,0,1)
 return q*q*(3-2*q)
def extent(s):
 return 1.87+1.26*smooth((s-15.35)/1.62)
def area():
 # Franja disjunta de los cuatro ajustes anteriores. Reservar un margen exacto para empalmar en los bordes.
 others=[R.parent/'Nube'/'Pie0584.json',R.parent/'Nube'/'Borde.json',R/'Pie0530B.json',R/'Desembarco.json']
 prior={tuple(q) for f in others for q in read(f)['celdas']}
 cells=[];boxes=[]
 for i in range(212,241):
  for j in range(114,195):
   x=j*.5-152.5;y=152.5-i*.5
   s,e=v_se(np.array([x+.25,y-.25]))
   if (i,j) in prior:continue
   if -2.91<s<32.77 and -extent(s)-.14<e<1.10:
    cells.append([i,j]);boxes.append(sg.box(x,y-.5,x+.5,y))
 union=sg.union_all(boxes)
 assert union.is_valid and isinstance(union,sg.Polygon) and not union.interiors
 return cells,union
def fn(data,kind,s):
 return evaluar(data['perfiles'][kind]['ajuste'],np.clip(s,0,end))
def transversal(s,e,k=5):
 blend=smooth((s-14)/4)
 return np.column_stack([matriz(np.clip(s,0,end),k),(1-blend)*(np.clip(e,-1.59,-.45)+1),blend*(np.clip(e,-1.15,-.45)+.7)])
def validar_transversal(k=5,reg=.5):
 w=np.array(read(R/'observaciones_pretil.json')['datos'])
 a=w[seleccionar(w)['alto']];s,e,z=a[:,:3].T;X=transversal(s,e,k)
 residual=s*0
 for omit in list(np.unique(np.floor(s)))+[-1]:
  train=np.floor(s)!=omit
  init=np.linalg.lstsq(X[train],z[train],rcond=None)[0]
  best=least_squares(lambda B:np.r_[X[train]@B-z[train],reg*B[-2:]],init,loss='soft_l1',f_scale=.025)
  assert best.success
  residual[~train]=X[~train]@best.x-z[~train]
 return dict(tramos=k,regularizacion=reg,coef=best.x.round(8).tolist(),retirar_1m=valorar(residual),retirar_1m_portico=valorar(residual[s>=16]))
def retorno(data):
 from medir_desembarco import se as abscisa
 w=np.array(read(R/'observaciones_pretil.json')['datos'])
 s,e,z,c,i,n,nn,s0,e0,z0,c0,s1,e1,z1,c1=w.T
 sr,er=abscisa(xy(s,e)).T;r=e-centre-despl(s)
 # Control específico del retorno en pendiente. Separar impactos de ambos lados y conservar un ancho común.
 sel=(s>=-2.65)&(s<0)
 cap=sel&(sr>89.10)&(sr<91.60)&(er>2.68)&(er<3.31)&(z>106.29+.65*(sr-89.22))&(c>=3)&(c<=4)&(n==1)
 h=sel&(c<=2)&(r<-.28)&(r>-1.2)
 l=sel&(c<=2)&(r>.20)&(r<1.2)
 pairs=cap&(nn>1)&(z-z1>.60)
 assert cap.sum()==8 and pairs.sum()==4
 assert not (cap&h).any() and not (cap&l).any()
 d=dict(desde_s=toe,hasta_s=0,coef_desvio=giro,centro_e_m=centre,longitud_m=round(abs(toe)*math.hypot(1,giro),6),apoyos=rangeq(sr[cap]),lateral_eje_subida=rangeq(er[cap]),residuo_xy_eje=rangeq(r[cap]),primer_ultimo=int(pairs.sum()),coordenadas=pos([toe,0],centre).round(6).tolist())
 for key,mask,ng,h0 in [('alto',h,3,data['ajuste_transversal']['coef'][0]+data['ajuste_transversal']['coef'][-2]*.55),('bajo',l,2,fn(data,'bajo',0)),('coronacion',cap,2,fn(data,'coronacion',0))]:
  X=np.column_stack([s,s**2,s*r])[:,:ng]
  a=np.linalg.lstsq(X[mask],z[mask]-h0,rcond=None)[0];res=X[mask]@a-z[mask]+h0
  a1=[]
  for j in np.flatnonzero(mask):
   keep=mask.copy();keep[j]=False
   b=np.linalg.lstsq(X[keep],z[keep]-h0,rcond=None)[0];a1.append(X[j]@b-z[j]+h0)
  d[key]=dict(n=int(mask.sum()),indices=np.flatnonzero(mask).tolist(),clases=hist(c[mask]),coef=np.r_[h0,a].round(8).tolist(),residuo=valorar(res),retirada_un_eco=valorar(np.array(a1)))
 return d
def curva(data,key,s,e):
 c=data['retorno'][key]['coef']
 return c[0]+s*(c[1]+c[2]*s+(c[3]*(e-centre) if len(c)>3 else 0))
def hcap(data,s):
 return np.where(s<0,curva(data,'coronacion',s,0),fn(data,'coronacion',s))
def heights(data,pts):
 s,e=v_se(pts).T;regular=antigua(pts)
 c=data['ajuste_transversal'];hi=transversal(s,e,c['tramos'])@np.array(c['coef']);lo=fn(data,'bajo',s)
 # Extender el ajuste por debajo del paño del pórtico solo donde lo oculta el alero.
 # Conservar el acceso elevado de la portada al este del pórtico.
 hi=np.where(s<0,curva(data,'alto',s,np.clip(e,-1.27,-.28)),hi)
 lo=np.where(s<0,curva(data,'bajo',s,e),lo)
 north=extent(s)
 weight=smooth((e+north)/.65)*smooth((s+2.67)/.55)*smooth((32.36-s)/.93)
 zhi=regular+weight*(hi-regular)
 zlo=regular+weight*smooth((.81-e)/.54)*(lo-regular)
 edge=np.clip((e-edgeHi)/(edgeLo-edgeHi),0,1)
 return zhi*(1-edge)+zlo*edge
def make(data):
 data['ajuste_transversal']=validar_transversal();data['retorno']=retorno(data);cells,union=area();rim=list(union.exterior.coords)[:-1];n=len(rim)
 assert all(math.isclose(math.dist(a,b),.50) for a,b in zip(rim,rim[1:]+rim[:1]))
 nodes=set()
 for i,j in cells:
  for a in range(2):
   for b in range(2):nodes.add(((j+a)*.5-152.5,152.5-(i+b)*.5))
 inner=np.array(sorted(nodes-set(rim)))
 s,e=v_se(inner).T
 # Se vuelve a triangular la porción oculta por el remate para que el salto permanezca entre sus dos caras.
 k=(s>toe-.05)&(s<32.25)&(e>edgeHi-.135)&(e<edgeLo+.135)
 ends=np.r_[np.linspace(toe+.045,0,9),np.linspace(.3215,32.15,100)]
 rails=np.vstack([pos(ends,g) for g in [edgeHi,edgeLo]])
 assert all(union.contains(sg.Point(p)) for p in rails)
 kd0=cKDTree(rails);near=kd0.query(inner)[0]
 grid=inner[~k&(near>.04)]
 points=np.vstack([rim,grid,rails]);v=heights(data,points)
 v[:n]=antigua(rim)
 V=np.column_stack([points,v])
 orig={tuple(a):j for j,a in enumerate(points)}
 tris=[];regions=[]
 def tri(ijk):
  a,b,c=ijk;u=points[b]-points[a];v=points[c]-points[a];s=u[0]*v[1]-u[1]*v[0];assert abs(s)>1e-8
  if s<0:b,c=c,b
  tris.append([int(a),int(b),int(c),0])
 for indices in Delaunay(points).simplices:
  t=sg.Polygon(points[indices])
  if t.area>1e-8 and union.covers(t):
   tri(indices);regions.append(t)
 rest=union.difference(sg.union_all(regions))
 if rest.area>1e-8:
  for poly in sg.constrained_delaunay_triangles(rest).geoms:
   if poly.area>1e-8:tri([orig[q] for q in list(poly.exterior.coords)[:-1]])
 segments=collections.Counter(tuple(sorted((a,b))) for i,j,k,_ in tris for a,b in [(i,j),(j,k),(k,i)])
 border={tuple(sorted((i,(i+1)%n))) for i in range(n)}
 assert {v for v,k in segments.items() if k==1}==border
 assert all(count==(1 if q in border else 2) for q,count in segments.items())
 for a in [n+len(grid),n+len(grid)+len(ends)]:
  assert all((i,i+1) in segments for i in range(a,a+len(ends)-1))
 assert len({i for r in tris for i in r[:3]})==len(points)
 F=np.array(tris)[:,:3]
 t=V.astype('float32').astype(float)[F]
 cross=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
 assert np.min(cross[:,2])>0. and abs(cross[:,2].sum()*.5-union.area)<1.e-7
 assert sg.union_all(sg.polygons(t[:,:,:2])).symmetric_difference(union).area<1e-8
 assert max(abs(antigua(V[:n,:2])-V[:n,2]))<1e-7
 # Con suelo y colisión compartidos, una transición abrupta debe quedar bajo la pieza maciza.
 z_component=cross[:,2]/np.linalg.norm(cross,axis=1)
 steep=z_component<1/np.sqrt(2)
 E=v_se(t[steep,:,:2].reshape(-1,2))[:,1]
 zdelta=v-antigua(points);dz=zdelta[n:n+len(grid)];touched=abs(dz)>1.e-5
 info=dict(retorno=data['retorno'],ajuste_transversal=data['ajuste_transversal'],sha256_medicion=sha(R/'medicion_pretil.json'),origen_local=[437250,4572050,900],codigo_crs='EPSG:25830',celda_m=.5,celdas=len(cells),area_m2=round(union.area,5),lados_perimetro=n,nodos_regulares=n+len(grid),nodos_interiores_actualizados=int(touched.sum()),diferencia_cota_nodos_en_malla_anterior_m=rangeq(dz[touched]),diferencia_cota_nodos_totales_m=rangeq(zdelta),limites=list(union.bounds),vertices=len(V),triangulos=len(tris),normal_minima_z=round(float(min(z_component)),6),area_minima_en_planta=round(float(cross[:,2].min())*.5,7),rango_e_caras_mas_de_45_grados=rangeq(E),zona_de_cambio_nivel_e_m=[edgeHi,edgeLo],anchura_ensayo=2*half,centro_e_m=centre,longitud_ensayo=outerEnd,disjunta_de=['Borde','Pie0584','Pie0530B','Desembarco'],credito=data['credito'])
 return dict(celdas=cells,vertices=V.tolist(),triangulos=tris),info
def contrast(data,patch,info):
 obs=read(R/'observaciones_pretil.json');a=np.array(obs['datos']);s,e,z=a[:,:3].T;pts=xy(s,e)
 groups=seleccionar(a)
 masks={'alto':groups['alto'],'alto_c2':groups['alto']&(a[:,3]==2),'bajo':groups['bajo'],'alto_portico':groups['alto']&(s>=16)&(s<=29),'alto_portico_segundo':groups['alto']&(s>=16)&(s<=29)&(a[:,5]>1)&(a[:,10]==6)}
 for name in ['alto','bajo']:
  sel=np.zeros(len(a),bool);sel[data['retorno'][name]['indices']]=True;masks['retorno_'+name]=sel
 reg=antigua(pts);cur=nueva(pts,patch,np.float32)
 info['residuos_m']={k:dict(n=int(q.sum()),antes=valorar(reg[q]-z[q]),ensayo=valorar(cur[q]-z[q]),empeoramiento_individual_maximo=round(float(max(0,max(abs(cur[q]-z[q])-abs(reg[q]-z[q])))),5)) for k,q in masks.items()}
 pretil=sg.Polygon(pos([toe,0,end,end,0,toe],[centre-half]*3+[centre+half]*3))
 axes=read(R.parents[1]/'BaseOriginal/Base_Sepulveda/Calles_OSM.json')
 calle={str(v[-1]):sg.LineString(v[2]) for v in axes if int(v[-1]) in (292662915,292739246,222653974)}
 assert len(calle)==3
 info['distancia_ejes_m']={k:round(pretil.distance(p),6) for k,p in calle.items()}
 frame=sg.Polygon(G[396][1][0])
 info['distancia_0396_m']=round(pretil.distance(frame),6)
 F=np.array(patch['triangulos'])[:,:3]
 t=np.array(patch['vertices'])[F];cross=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
 slopes=cross[:,2]/np.linalg.norm(cross,axis=1)
 steep=slopes<1/np.sqrt(2)
 outside=~sg.covers(pretil,sg.polygons(t[:,:,0:2]))&~sg.covers(frame,sg.polygons(t[:,:,0:2]))
 info['caras_inclinadas']=dict(mas_45_grados=int(steep.sum()),fuera_de_huellas=int((steep&outside).sum()),localizacion_s_e=se(t[steep&outside,:,:2].mean(axis=1)).round(5).tolist())
 print(info['caras_inclinadas'])
 info['distancia_planta_a_otras_huellas_m']=round(min(pretil.distance(sg.Polygon(g[1][0])) for j,g in enumerate(G) if g[1] and j!=396),6)
 # Contraste longitudinal con la posición de la vía OSM.
 p=np.array(calle['222653974'].coords);sc,ec=se(p).T
 t=np.arange(0.,32.51,.01)
 out={};pt=[]
 for i in range(len(sc)-1):
  u=(t>=sc[i])&(t<sc[i+1])
  if u.sum():pt.extend(xy(t[u],ec[i]+(ec[i+1]-ec[i])*(t[u]-sc[i])/(sc[i+1]-sc[i])).tolist())
 paths={'222653974':np.array(pt)}
 for q in [-.60,-.75,-1.,-1.20,.46,.60,.90]:
  paths[str(q)]=xy(t,np.full(t.shape,q))
 for k,pp in paths.items():
  g=se(pp)[:,0]
  def profile(h):
   step=np.abs(h[12:]-h[:-12])
   im=int(np.argmax(step))
   return dict(cambio_max_en_12cm=round(float(step[im]),6),s=round(float(g[im]),6),inversion_acumulada_m=round(float(np.sum(np.maximum(0,-np.diff(h)))),6),cota_min_max=rangeq(h)[::4])
  b=antigua(pp);h=nueva(pp,patch,np.float32)
  out[k]=dict(anterior=profile(b),ensayo=profile(h),cambios_m=rangeq(h-b))
 info['perfiles']=out
 return info
def mobiliario(data,patch):
 a=np.r_[np.linspace(toe,0,9)[:-1],np.linspace(0,outerEnd,34)]
 ring=[]
 for i,j in zip(a,a[1:]):
  ll=[i,j,j,i];ee=[centre+half,centre+half,centre-half,centre-half]
  ring.append(pos(ll,ee).round(5).tolist())
 x=np.array([p[0] for p in ring]);z=nueva(x,patch,np.float32)
 top=hcap(data,a[1:])+.018
 bottom=np.minimum(nueva(np.array([p[1] for p in ring]),patch,np.float32),z)-.055
 h=top-z
 assert min(h)>.5 and max(h)<1.9
 return [dict(puntos=p,alto=round(float(v),5),Zsuperior=round(float(u),5),Zinferior=round(float(l),5)) for p,v,u,l in zip(ring,h,top,bottom)]
if __name__=='__main__':
 data=read(R/'medicion_pretil.json');patch,info=make(data)
 print(info,flush=True)
 contrast(data,patch,info)
 cont=mobiliario(data,patch)
 print(info['residuos_m'],flush=True)
 print(info['distancia_ejes_m'],info['distancia_0396_m'],flush=True)
 for k,q in info['perfiles'].items():print(k,q['anterior']['inversion_acumulada_m'],q['ensayo']['inversion_acumulada_m'],q['ensayo']['cambio_max_en_12cm'],q['ensayo']['s'])
 if '--guardar' in sys.argv:
  save('PiePretil.json',patch);info['sha256_malla']=sha(R/'PiePretil.json')
  save('mobiliario_pretil.json',cont);info['sha256_mobiliario']=sha(R/'mobiliario_pretil.json')
  save('control_pretil.json',info)
