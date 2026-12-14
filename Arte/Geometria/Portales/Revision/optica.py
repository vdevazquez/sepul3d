"""Control de la vista oeste tras incorporar en escena el pretil de Los Fueros.
Desde Arte/Geometria, blender -b Estudio_Sepulveda.blend -t 2 --python-exit-code 1 -P Portales/Revision/optica.py
"""
import json,hashlib
from pathlib import Path
import bpy
from mathutils import Vector
D=Path(__file__).resolve().parent
G=D.parents[1]
previas=D/'Previas.json'
vigentes=G/'Opticas.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def radio(s,deps,cam):
    O=Vector(cam['xyz'])
    frente=Vector(cam['frente']).normalized()
    arriba=Vector(cam['arriba']).normalized()
    derecha=frente.cross(arriba).normalized()
    escala=cam['focal_px']
    cx,cy=cam['centro_px']
    cont=0
    minimo=1e6
    proximo=None
    malla={}
    for i in range(17):
        for j in range(13):
            x,y=cam['ancho_px']*i/16,cam['alto_px']*j/12
            dir=frente+derecha*((x-cx)/escala)+arriba*((cy-y)/escala)
            ok,p,n,fi,ob,t=s.ray_cast(deps,O,dir.normalized(),distance=300)
            if ok:
                profundidad=(p-O).dot(frente)
                if profundidad<minimo:minimo=profundidad;proximo=ob.name
                if profundidad < .25:cont+=1
                if i==8 and j==6:malla={'distancia_m':(p-O).length,'objeto':ob.name,'impacto_m':list(p)}
    return {'ojo_m':list(O),'altura_al_suelo_m':cam['altura_m'],'centro':malla,'impactos_antes_de_25cm':cont,'profundidad_min_m':minimo,'obstaculo_mas_cercano':proximo}
s=next(s for s in bpy.data.scenes if s.name.startswith('03 ·'))
bpy.context.window.scene=s
bpy.context.view_layer.update()
deps=bpy.context.evaluated_depsgraph_get()
archivo=json.loads(previas.read_text())
actual=json.loads(vigentes.read_text())
historico=D/'Alturas_previas.json'
alturas=json.loads(historico.read_text())
prueba={'sha256':{f.name:sha(f) for f in [previas,historico,vigentes,G/'control_terreno.json',G/'control_glb.json']},
    'criterio':'221 rayos por posición a esquinas, eje óptico y pasos iguales en pantalla. Ambas poses miran la escena vigente de Blender con el pretil. Se comprueba profundidad axial mayor de 25 cm. El muestreo de cámara no es una verificación de accesibilidad peatonal.'}
opticas_foto={'C48','C76'}
caminables=sorted(set(actual)-opticas_foto,key=lambda k:int(k[1:]))
ultimo=max(int(k[1:])for k in actual)
assert ultimo>=114 and set(actual)=={f'C{i:02d}'for i in range(1,ultimo+1)if i!=17}
assert all(actual[k]==alturas[k] for k in opticas_foto)
rasante=next(o for o in s.objects if o.name.startswith('Rasante de ensayo'))
conjunto=[]
for k in caminables:
    cam=actual[k]
    eje=Vector(cam['frente'])
    ojo=Vector(cam['xyz'])
    ok,p,_,_=rasante.ray_cast(Vector((ojo.x,ojo.y,180)),Vector((0,0,-1)),distance=220)
    assert ok and abs(ojo.z-p.z-1.65)<.001 and abs(cam['altura_m']-1.65)<.001,k
    control={'id':k,'altura_comprobada_m':round(ojo.z-p.z,7)}
    if k in alturas:
        previo=alturas[k]
        assert cam['xyz'][:2]==previo['xyz_anterior'][:2] and abs(cam['focal_mm']-previo['focal_mm'])<.0001,k
        d=Vector(previo['objetivo'])-ojo
        residual=eje.cross(d).length
        assert residual<.0001 and d.dot(eje)>0,k
        control.update(error_objetivo_m=round(residual,8),correccion_z_m=round(ojo.z-previo['xyz_anterior'][2],6))
    conjunto.append(control)
prueba.update(caminables=conjunto,calibradas_conservadas=sorted(opticas_foto))
datos={}
for k,cam in archivo.items():
    datos[k]={'anterior':radio(s,deps,cam),'vigente':radio(s,deps,actual[k])}
    r=datos[k]['vigente']
    print(k,datos[k]['anterior']['centro'].get('distancia_m'), r['centro'].get('distancia_m'), r['profundidad_min_m'],r['impactos_antes_de_25cm'])
    assert r['centro']['distancia_m']>3 and r['impactos_antes_de_25cm']==0
for k in [f'C{i}' for i in range(18,26)]+[f'C{i}'for i in range(90,ultimo+1)]:
    if k in actual:
        r=radio(s,deps,actual[k])
        datos[k]={'vigente':r}
        assert r['impactos_antes_de_25cm']==0 and r['centro']['distancia_m']>1 and abs(r['altura_al_suelo_m']-1.65)<.001
old,new=datos['C49'].values()
assert 'Fueros_ensayo' in old['centro']['objeto'] and .134 < old['centro']['distancia_m'] < .137
assert 'Oeste_ensayo' in new['centro']['objeto'] and 9.60 < new['centro']['distancia_m'] < 9.62
prueba['vistas']=datos
(D/'Control.json').write_text(json.dumps(prueba,indent=2,ensure_ascii=False)+'\n')
