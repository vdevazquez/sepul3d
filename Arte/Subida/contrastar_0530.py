"""Contrasta pulsos de vuelo, linde catastral y geometría candidata.
python contrastar_0530.py PNOA_2025_437_4573.laz cp.zip nube.npz
No incorpora identificadores catastrales ni la fotografía de fachada.
"""
import numpy as np,sys,json,zipfile,laspy
from pathlib import Path
from xml.etree import ElementTree as ET
import shapely as sg
import pie0530 as p
R=p.R
def comprobar_parcela(zf):
 assert p.sha(zf)=='93b5bec20949ade8cf597b66c5ed4b7870129e590d86e04a665a4acf5fa2d465'
 link="https://www.catastro.hacienda.gob.es/INSPIRE/CadastralParcels/40/40227-SEPULVEDA/A.ES.SDGC.CP.40227.zip"
 segmentos=[np.array([[-1.958,15.6905],[-4.418,20.331],[-4.238,20.411],[3.2425,23.5805]]),np.array([[3.2425,23.5805],p.O,p.F,[-10.5275,30.931]])]
 hallados=[0]*len(segmentos)
 with zipfile.ZipFile(zf) as z:
  with z.open(next(v for v in z.namelist() if v.endswith('.cadastralparcel.gml'))) as f:
   for _,el in ET.iterparse(f):
    if el.tag.rsplit('}',1)[-1]!='CadastralParcel':continue
    for pos in el.iterfind('.//{*}exterior//{*}posList'):
     xy=np.fromstring(pos.text,sep=' ').reshape(-1,2)-[437250,4572050]
     if np.min(np.linalg.norm(xy-p.O,axis=1))>.01:continue
     xy=xy[:-1]
     for j,S in enumerate(segmentos):
      for idx in np.flatnonzero(np.linalg.norm(xy-S[0],axis=1)<.0001):
       a=xy[(idx+np.arange(len(S)))%len(xy)]
       if np.max(abs(a-S))<.0001:hallados[j]+=1
    el.clear()
 assert hallados==[1,1]
 return dict(zip_sha256=p.sha(zf),fuente=link,cadena_edificio=segmentos[0].tolist(),cadena_colindante=segmentos[1].tolist(),diferencia_max_bu_cp_m=round(float(np.max(np.linalg.norm(segmentos[0]-np.array([p.A,p.B,p.C,p.D]),axis=1))),6),credito='Dirección General del Catastro, 40227, edición INSPIRE CP y BU de 21/08/2026. Producto derivado sin carácter oficial.')
def leer_vuelo(src):
 assert p.sha(src)=='b3045b595c2072013df96e2b82339e80076faafc784068c0cbeb44eec6fb1af8'
 out=[]
 with laspy.open(src) as f:
  for q in f.chunk_iterator(500000):
   x=np.asarray(q.x)-437250;y=np.asarray(q.y)-4572050
   a=(abs(x+4.42)<10)&(abs(y-20.33)<10)
   if a.any():
    b=q[a];out.append(np.column_stack([x[a],y[a],np.asarray(b.z)-900,b.classification,b.intensity,b.gps_time,b.return_number,b.number_of_returns,b.point_source_id,b.scanner_channel,b.withheld,b.overlap,b.scan_angle]))
 return np.vstack(out)
def diagnosticar(src):
 W=leer_vuelo(src);x,y,z,c,intens,t,nn,tot,num,channel,w,h,ang=W.T;xy=W[:,:2]
 s,e=p.se(xy).T
 v=(p.D-p.C)/np.linalg.norm(p.D-p.C)
 e0=(xy-p.A)@p.V;e2=(xy-p.C)@np.array([-v[1],v[0]])
 interior=sg.contains_xy(sg.Polygon(p.G[530][1][0]),x,y)
 pares=[]
 for j in np.flatnonzero(interior&(c==2)&(z<92.)&(x>-4)&(x< -3.1)&(y>20)&(y<20.5)):
  pulse=(t==t[j])&(num==num[j])&(channel==channel[j]);ids=np.flatnonzero(pulse);ids=ids[np.argsort(nn[ids])]
  assert np.array_equal(nn[ids],[1,2,3]) and np.all(tot[ids]==3) and np.all((w[ids]==0)&(h[ids]==0))
  seq=[dict(xyz_local_m=W[i,:3].round(4).tolist(),retorno=int(nn[i]),clase=int(c[i]),intensidad=int(intens[i]),distancia_f000_m=round(float(e0[i]),4),distancia_f002_m=round(float(e2[i]),4),distancia_linde_m=round(float(e[i]),4)) for i in ids]
  pares.append(dict(gps_segundos_ajustados=float(t[j]),fuente=int(num[j]),canal=int(channel[j]),angulo_escaneo_grados=round(float(ang[j])*.006,4),retornos=seq))
 assert len(pares)==2
 ok=(w==0)&(h==0)
 # Solo se describe la banda alta observable. Las clases 4 y 5 pueden incluir vegetación.
 k=ok&(s>=0)&(s<=5.50)&(e>-.65)&(e<.29)&(z>95.55)&(z<95.91)
 resumen=lambda g:dict(n=int(g.sum()),clase={str(int(q)):int(np.sum(g&(c==q))) for q in set(c[g])},cotas_m=(np.quantile(z[g],[0,.5,1])+900).round(4).tolist(),distancia_al_linde_min_max_m=np.quantile(e[g],[0,1]).round(4).tolist())
 h0=ok&(s>=0)&(s<=1.5)&(e>0)&(e<1.6)&(c==2)
 l0=ok&(s>=0)&(s<=1.5)&(e<0)&(e>-1.6)&(c==2)
 assert np.min(z[h0])-np.max(z[l0])>2
 return dict(sha256=p.sha(src),signos='Positivo fuera de la huella respecto a las prolongaciones de las caras F000 y F002. Positivo hacia la calle respecto a la linde del patio.',pulsos=pares,calle_0_1_50=resumen(h0),patio_0_1_50=resumen(l0),separacion_vertical_minima_m=round(float(np.min(z[h0])-np.max(z[l0])),5),banda_elevada=resumen(k),nota_banda='Retornos seleccionados por altura de 995,55 a 995,91 m y por proximidad al límite CP entre S 0 y 5,50 m, con E de −0,65 a 0,29 m. Pueden coexistir cierre, vegetación o salientes. Esta selección no demuestra una coronación, una abertura ni el material del borde.',nota_pulsos='Los dos últimos ecos de clase 2 en el interior proyectado de 0530 son terceros retornos. Hay dos niveles de terreno próximos también en el exterior. Se desconoce la posición de la base física de los muros y su sección.')
def comprobar_apoyos(npz):
 obs=p.fuente(npz);patch=p.read(R/'Pie0530.json')
 x,y,z=obs.T;checks=[]
 inside=(x>-5.5)&(x< -3)&(y>19)&(y<21.5)
 for j in np.flatnonzero(inside):
  q,_=p.crear(np.delete(obs,j,0))
  pred=float(p.nueva(obs[[j],:2],q)[0]);checks.append(dict(xyz=obs[j].round(5).tolist(),prediccion_m=round(pred,6),error_m=round(float(pred-z[j]),6)))
 support=np.array([v['error_m'] for v in checks]);Z=np.array([v['xyz'][2] for v in checks])
 # Error con todos los puntos al contrastar la malla en coma flotante simple con el LAZ sin conversiones.
 grid=np.linspace(0,2.50,251);x,y=np.meshgrid(grid-5.50,grid+19);xy=np.column_stack([x.ravel(),y.ravel()])
 ref=p.nueva(xy,patch);alt=p.nueva(xy,patch,np.float32);delta=ref-p.antigua(xy)
 profile=sg.LineString(next(v[2] for v in p.read(R.parents[1]/'BaseOriginal/Base_Sepulveda/Calles_OSM.json') if int(v[-1])==292662915))
 av=p.A+4.70*p.U
 pk=float(profile.length-profile.project(sg.Point(av)))
 q=sg.box(-5.5,19,-3,21.5)
 pub=sg.Polygon(p.G[530][1][0])
 CP=sg.Polygon([p.O,p.F,p.F-4*p.N,p.O-4*p.N])
 u=obs[inside];sol=p.nueva(u[:,:2],patch,np.float32)
 return dict(sha256_malla=p.sha(R/'Pie0530.json'),retirar_un_eco_cada_vez=dict(calle=p.stats(support[Z>93]),patio=p.stats(support[Z<92]),total=p.stats(support),casos=checks,limites='Cada prueba retira un eco del ajuste de ambos planos y de la triangulación. La malla de contorno sigue procediendo de la superficie compartida, basada en la misma campaña. Son cifras internas de sensibilidad y no una comprobación independiente de la obra.'),
  cota_ensayo_d470=(p.nueva(np.array([av,av+.5*p.V]),patch)+900).round(5).tolist(),distancia_a_eje_m=round(profile.distance(sg.Point(av)),5),abscisa_en_eje_m=round(pk,5),distancia_min_recorte_eje_m=round(profile.distance(q),5),control_1cm=dict(n=len(xy),delta_extremos_m=np.quantile(delta,[0,1]).round(6).tolist(),max_error_float32_m=round(float(np.max(abs(ref-alt))),7),error_float32_en_apoyos_m=p.stats(sol-u[:,2])),area_ocupada_huella_m2=round(q.intersection(pub).area,5),area_en_banda_patio_aproximada_m2=round(q.intersection(CP).area,5))
if __name__=='__main__':
 assert len(sys.argv)==4
 d=dict(fecha='2026-12-14',origen_local=[437250,4572050,900],geometria='Coordenadas locales en metros sobre ETRS89 / UTM 30N. Añadir 900 a Z para obtener la cota.',parcelas=comprobar_parcela(sys.argv[2]),lidar=diagnosticar(sys.argv[1]),ensayo=comprobar_apoyos(sys.argv[3]),credito=p.read(R/'control.json')['credito'])
 p.save('contraste_0530.json',d)
 print(d['lidar']['calle_0_1_50'],d['lidar']['patio_0_1_50'],d['lidar']['banda_elevada'])
 print(d['ensayo']['retirar_un_eco_cada_vez']['total'],d['ensayo']['control_1cm'])
