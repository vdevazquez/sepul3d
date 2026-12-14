"""Verificar el sólido y cruzar los recorridos con los GLB en Blender.
blender -b --factory-startup --python-exit-code 1 --python prueba_pretil_blender.py
"""
from pathlib import Path
import sys,math,bpy,json,subprocess
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R))
from prueba_mallas import verify,read,hashf,suelo_juego,meshdata,probe,BVHTree,Vector
meta=read(R/'control_pretil.json');reg=read(R/'medicion_pretil.json');ret=meta['retorno']
cfg=read(R/'Pretil_ensayo.json');obj=read(R/'mobiliario_pretil.json')
active=read(R.parents[1]/'PrototipoWeb/contornos.json')
assert len([i for i in active if i['id']=='Pretil'])==len(obj)
assert hashf(R/'PiePretil.json')==meta['sha256_malla']
assert hashf(R/'mobiliario_pretil.json')==meta['sha256_mobiliario']
info,(tree,materials)=verify('Pretil')
glb=R.parent/'Referencias/Salvador_ensayo.glb'
bpy.ops.import_scene.gltf(filepath=str(glb),merge_vertices=False)
_,_,P,F,mats=meshdata('Salvador_ensayo',False)
templo=BVHTree.FromPolygons(P,F,all_triangles=True)
trees={'Pretil':(tree,materials),'Salvador':(templo,mats)}
S=reg['P'];T=reg['T'];N=reg['N'];gc=ret['coef_desvio'];ec=meta['centro_e_m'];toe=ret['desde_s'];end=meta['longitud_ensayo']
def xy(s,e):return tuple(S[j]+s*T[j]+(ec+e+min(0,s)*gc)*N[j] for j in [0,1])
coef=ret['coronacion']['coef']
z0,z1=reg['perfiles']['coronacion']['ajuste']['z']
def top(s):
 if s<0:return coef[0]+s*(coef[1]+s*coef[2])
 return z0+(z1-z0)*s/end
cases=[]
for i in range(math.ceil((end-toe)*40)):
 s=toe+(i+.5)*(end-toe)/math.ceil((end-toe)*40)
 for e in [-.185,0,.185]:cases.append((s,e,xy(s,e)))
spots=[q for _,_,q in cases]+[q for o in obj for q in o['puntos']]
support=suelo_juego(spots);failed=[];diff=[];h1=[];h0=[]
for (s,e,q),h in zip(cases,support):
 bot=tree.ray_cast((*q,99.),(0,0,1),20)[0]
 cap=tree.ray_cast((*q,117.),(0,0,-1),20)[0]
 if bot is None or cap is None or cap.z<=h or bot.z>=h:
  failed.append(dict(s=round(s,6),e=e,cap=cap.z if cap else None,bot=bot.z if bot else None,z=h))
  continue
 h1.append(cap.z-h);h0.append(h-bot.z)
 if e==0:diff.append(abs(cap.z-top(s)))
print('Inspección de contacto',len(cases),len(failed),failed[:3],max(diff),flush=True)
deltas=[]
for i,o in enumerate(obj):
 z=support[len(cases)+i*4];deltas.append(abs(z+o['alto']-o['Zsuperior']))
assert max(deltas)<.0001
print('Cierres de mobiliario',len(obj),max(deltas),flush=True)
res=dict(blender=bpy.app.version_string,metodo='Apertura del modelo de pretil y lectura de los GLB del pretil y la iglesia. Las tres líneas de control de contacto toman muestras cada 2,5 cm a lo largo de la abscisa, en el eje y a 18,5 cm a ambos lados. En cada marcha se comprueban los pasos dentro de la banda longitudinal de −10 a 40 m, con cámara, ojos y seis puntos del cuerpo. Pruebas puntuales de geometría, sin afirmar transitabilidad universal ni validación de la sección en campo.',malla=info,archivo_cota_sha256=meta['sha256_malla'],templo_sha256=hashf(glb),templo_triangulos=len(F),secciones_de_mobiliario=len(obj),error_maximo_cota_colision_m=max(deltas),cortes_terreno=len(cases),sin_cruce_del_terreno=len(failed),primeras_excepciones=failed[:16],min_altura_sobre_suelo=min(h1),min_solape_bajo_suelo=min(h0),error_max_coronacion_central_m=max(diff),pasos=0,marchas=[])
rows=json.loads(subprocess.check_output(['node',str(R/'prueba_pretil.mjs'),'integrado','--filas']))
assert len(rows)==76
for k,g in enumerate(rows):
 vals=g.pop('list');r={**g,'n':len(vals)}
 res['pasos']+=len(vals);r['rows']=[]
 for x,y,z,X,Y,Z in vals:
  pk=(x-S[0])*T[0]+(y-S[1])*T[1]
  r['rows'].append([pk,x,y,z,X,Y,Z,0,0])
 probe(r,trees)
 res['marchas'].append(r)
res['cercania_bajo_umbral_fotogramas']={i:sum(r['cercania_bajo_umbral_fotogramas'][i] for r in res['marchas']) for i in ['camara','ojos','cuerpo']}
res['oclusiones']=sum(v['n'] for r in res['marchas'] for s in r['oclusion_por_mallas'].values() for v in s.values())
res['minimos_m']={i:min((r['minimos_3d_mallas'][i]['distancia_m'] for r in res['marchas'] if i in r['minimos_3d_mallas']),default=None) for i in ['camara','ojos','cuerpo']}
print('Pasos, contactos, ocultaciones, mínimos',res['pasos'],res['cercania_bajo_umbral_fotogramas'],res['oclusiones'],res['minimos_m'],flush=True)
(R/'prueba_pretil_blender.json').write_text(json.dumps(res,ensure_ascii=False,indent=1)+'\n','utf-8')
