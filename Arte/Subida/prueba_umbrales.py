"""Revisión de los contactos de los cuatro portales. La superficie del juego no se modifica.
blender -b --factory-startup --python-exit-code 1 --python prueba_umbrales.py -- nube.npz
"""
from pathlib import Path
import bpy,sys,json,subprocess,csv,math,numpy as np
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p))
from prueba_mallas import meshdata,hashf,read,zsuelo,parts
web=p.parents[1]/'PrototipoWeb'
ruta=Path(sys.argv[sys.argv.index('--')+1])
raw=np.load(ruta)
P=(raw['x']>-13)&(raw['x']<30)&(raw['y']>-20)&(raw['y']<28)
X,Y,Z,C=(raw[q][P].astype(float) for q in 'xyzc');XY=np.column_stack([X,Y])
data=[];rows=[]
def suelos(q):
 js="import {height} from './geo.js';import fs from 'node:fs';process.stdout.write(JSON.stringify(JSON.parse(fs.readFileSync(0,'utf-8')).map(height)))"
 actual=np.array(json.loads(subprocess.check_output(['node','--input-type=module','-e',js],cwd=web,input=json.dumps(q).encode('utf-8'))))
 curva=np.array([zsuelo(t) for t in q])
 assert np.max(abs(actual-curva))<1e-6
 return actual
def materiales(pre):
 glb=p/(pre+'_ensayo.glb')
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(glb),merge_vertices=False)
 _,_,v,f,m=meshdata(pre+'_ensayo',False)
 return BVHTree.FromPolygons(v,f,all_triangles=True),m,hashf(glb)
def test(id,pre,f,g,s,w,H,nombre,malla):
 tree,mats,sha=malla
 pp=np.array(parts[id][1][0]);A=pp[f%len(pp)];B=pp[g%len(pp)];u=(B-A)/np.linalg.norm(B-A);v=np.array([-u[1],u[0]])
 pos=A+s*u
 S=(XY-pos)@u;E=(pos-XY)@v
 win=(abs(S)<=w*.5)&(E>=0)
 sel=win&(C==2)&(E<=4)
 near=win&(E<=1)
 other=near&(C!=2)&(np.abs(Z-H)<.7)
 mind=float(np.min(E[sel]))
 qmin=np.flatnonzero(sel)[np.argmin(E[sel])]
 info=dict(parte=id,nombre=nombre,glb=pre+'_ensayo.glb',sha256=sha,centro_xy=pos.round(5).tolist(),direccion_derecha=u.round(7).tolist(),salida_hacia_calle=(-v).round(7).tolist(),ancho_representado_m=w,base_digital_local_m=H,
    ecos_suelo_primer_metro=int(np.sum(near&(C==2))),otros_ecos_primer_metro_cerca_de_la_base_70cm={str(int(k)):int(np.sum(other&(C==k))) for k in set(C[other])},
    ecos_suelo_a_cuatro_metros=int(sel.sum()),c2_mas_proximo_en_la_banda=dict(salida_m=round(mind,4),lateral_m=round(float(S[qmin]),4),z_local_m=round(float(Z[qmin]),4)))
 # Primer corte en madera al mirar horizontalmente a la puerta desde la calle.
 # Los remates de piedra y las piezas de otro material pueden ocultar total o parcialmente el paño.
 raw_points=[];visible=[]
 for j in range(101):
  offset=w*(j-50)/100
  origin=pos+offset*u
  raw_points.append((origin-.09*v).tolist())
  hit=None
  for k in range(241):
   z=H-.069+k*.002
   q=origin-v*1.1
   point,_,idx,_=tree.ray_cast((float(q[0]),float(q[1]),z),(float(v[0]),float(v[1]),0.),1.13)
   if point and mats[idx]=='Madera':
    hit=[float(point.x),float(point.y),z];break
  visible.append(hit)
 q=[h[:2] for h in visible if h]
 assert len(q)>60
 ground=suelos(raw_points+q)
 R=ground[:101]-H;delta=[];index=101
 for j,pt in enumerate(visible):
  row=[id,j,round(w*(j-50)/100,5),*np.round(raw_points[j],5).tolist(),round(float(ground[j]),5),H,round(float(R[j]),5)]
  if pt:
   out=float(ground[index]-pt[2]);delta.append(out)
   row.extend([round(val,5) for val in [*pt,ground[index],out]])
   index+=1
  else:row.extend(['']*5)
  rows.append(row)
 def values(Y):
  t=np.array(Y)
  return dict(n=len(t),min_m=round(float(np.min(t)),5),mediana_m=round(float(np.median(t)),5),max_m=round(float(np.max(t)),5),muestras_sobre_5cm=int((t>.05).sum()),muestras_sobre_15cm=int((t>.15).sum()))
 info.update(terreno_menos_base_a_9cm_m=values(R),terreno_menos_primera_madera_m=values(delta),muestras_sin_madera_baja=101-len(delta))
 data.append(info);print(id,'suelo',info['ecos_suelo_primer_metro'],'base',values(R),'madera',values(delta),flush=True)
fer=materiales('Fernan')
test(509,'Fernan',6,5,2.36522,1.812,84.35,'Fernán González 1',fer)
test(508,'Fernan',5,4,3.68535,1.296,86.665,'Fernán González 3',fer)
test(535,'Teatro',3,2,2.715,1.51,86.624,'Teatro Bretón',materiales('Teatro'))
test(530,'Codo',7,5,1.47,.964,90.98,'Subida El Salvador 4 y 6',materiales('Codo'))
doc=dict(fecha='2026-12-14',origen_local=[437250,4572050,900],coordenadas='ETRS89 / UTM 30N. Sumar el origen local para recuperar XYZ en metros.',nube_sha256=hashf(ruta),geo_js_sha256=hashf(web/'geo.js'),malla_suelo_sha256=hashf(p.parent/'Nube/suelo2025.json'),credito=read(p/'control.json')['credito'],
 metodo='Banda de anchura igual a la luz de cada hoja digital. Distancia hacia la calle desde el plano local de fachada. Se cuenta la clase 2 en uno y en cuatro metros. Se registran por clase otros ecos dentro del primer metro y a menos de 70 cm de la base digital. En 101 transversales se mide la rasante de juego a 9 cm del frente y junto al primer punto de madera visto desde la calle. Los rayos horizontales avanzan desde 1,10 m hacia la fachada en niveles cada 2 mm desde 6,9 cm bajo la base hasta 41,1 cm sobre ella. Se comprueba cada muestra de suelo contra la función height de geo.js sin cambiar el juego.',
 lectura='Valor positivo cuando el suelo continuo corta por encima de la referencia. Un valor negativo puede corresponder a un zócalo o una grada. El acceso de Fernán González 3 tiene peldaños privados de ensayo. Las alturas corresponden al modelo y la banda de búsqueda a sus puertas aproximadas. El análisis no permite corregir las cotas reales ni saber si se modificaron las entradas desde la observación exterior.',controles=data)
(p/'prueba_umbrales.json').write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n','utf8')
with (p/'Umbrales.csv').open('w',encoding='utf-8-sig',newline='') as f:
 out=csv.writer(f,delimiter=';');out.writerow(['parte','muestra','desplazamiento_desde_centro_m','x_a_9cm_m','y_a_9cm_m','suelo_a_9cm_m','base_modelo_m','suelo_menos_base_m','x_madera_m','y_madera_m','z_primera_madera_m','suelo_en_madera_m','suelo_menos_madera_m']);out.writerows(rows)
