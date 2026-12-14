"""Ensayo de posición conjunta de la fachada y el metal. El centro del hueco y
las observaciones de suelo no se mueven. Conserva el encuentro de las dos esquinas."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from poniente_blender import *
def adaptar(o,prof):
    b=bmesh.new();b.from_mesh(o.data)
    T=Vector([*D['ejes'][1],0.]).normalized()
    N=Vector([*D['ejes'][2],0.]).normalized()
    A=mundo(0,0,0)
    assert not o.rotation_euler.to_matrix().is_negative
    i=o.matrix_world.inverted()
    for s in (-2.74,5.62,8.61):
        p=i@(A+s*T)
        bmesh.ops.bisect_plane(b,geom=[*b.verts,*b.edges,*b.faces],dist=.000015,plane_co=p,plane_no=T)
    valores={}
    for v in b.verts:
        p=o.matrix_world@v.co
        s=(p-A).dot(T)
        e=(p-A).dot(N)
        # Espesor posterior provisional. Los tres remates exteriores siguen de cerca
        # el plano observado, pues no hay señal de una arquivolta adelantada 147 mm.
        if s< -2.741 or s>9.25:continue
        t=prof if s<5.63 else -.155
        alt={-.616:-.616,-.139:t-.085,-.13:t-.080,0.:t-.013,.045:t-.006,.147:t}
        k=min(alt,key=lambda k:abs(k-e))
        assert abs(k-e)<.00004,(s,e,k)
        valores[k]=valores.get(k,0)+1
        v.co=i@(p+N*(alt[k]-e))
    b.normal_update()
    b.to_mesh(o.data);b.free();o.data.update()
    m=o.data
    for f in m.polygons:
        n=f.normal
        t=Vector((1,0,0)) if abs(n.z)>.999 else Vector((-n.y,n.x,0)).normalized()
        u=n.cross(t)
        for jj in f.loop_indices:
            p=m.vertices[m.loops[jj].vertex_index].co
            m.uv_layers.active.data[jj].uv=(t.dot(p),u.dot(p))
    o['aviso']='Replanteo provisional del paramento en el vano. Los encuentros extremos son técnicos y la cara posterior conserva su profundidad. No desplaza la colisión ni el zócalo del juego.'
    o['e_plano_m']=prof
    return valores
def iniciar():
    z=AQUI/'Poniente_cierre.blend';ref=leer(AQUI/'Prueba_poniente.json')
    assert sha(z)==ref['blender']['sha256']
    bpy.ops.wm.open_mainfile(filepath=str(z),load_ui=False)
    s=bpy.context.scene
    origen=bpy.data.objects['Puerta oeste · posición de estudio · Piedra']
    antigua=col_nueva('10 · Fábrica de la primera prueba · desactivada',True)
    enlazar(origen,antigua)
    gg=col_nueva('11 · Paramento occidental y jambas · registro C')
    fb=origen.copy();fb.data=origen.data.copy();fb.name='C · Fábrica junto al vano de poniente';gg.objects.link(fb)
    perfiles=leer(AQUI/'Fachada_poniente.json')
    cambios=adaptar(fb,perfiles['e_prueba'])
    bpy.context.view_layer.update()
    entorno={o.name:o for o in s.objects if o.name.startswith('Templo de referencia')and o.type=='MESH'}
    entorno.update({'Fábrica de poniente':fb,'Apoyo provisional':bpy.data.objects['Losa de contraste · oeste'],'Suelo anterior':bpy.data.objects['Terreno 2025 · recorte regular']})
    metal=[o for o in s.objects if o.name.startswith('A Poniente')]
    assert len(metal)==2
    cams=sorted([o for o in s.objects if o.type=='CAMERA' and 'id'in o],key=lambda u:str(u['id']))
    pruebas=ensayar('A',metal,entorno,cams)
    u=medir(fb)
    previo={o.name:bvh(o) for o in entorno.values() if o!=fb}
    u['intersecciones']={k:len(bvh(fb).overlap(p)) for k,p in previo.items()}
    u['reserva_anterior']={k:len(bvh(origen).overlap(p)) for k,p in previo.items()}
    # Recuento exacto en las filas de lectura de las dos tomas.
    for cam in cams:
        id=str(cam['id'])
        if id not in ['17','19']:continue
        n=9 if id=='17' else 13
        indices=np.arange(n)
        vis={}
        for key,arq in [('recolocada',fb),('anterior',origen)]:
            obs={**previo,'muro':bvh(arq)}
            for tipo in ['A','B']:
                e=D['registros'][tipo]['e'];z=D['z_apoyo']+(.94 if id=='17'else .97)
                vis[key+'_'+tipo]=[cortar(cam.matrix_world.translation,mundo(D['verticales_s'][j],e,z),obs) for j in indices]
        pruebas['vistas'][id]['registro']=vis
    glb=exportar([fb,*metal],AQUI/'Poniente_C.glb')
    s.name='Poniente · cara exterior y cierre'
    s.cycles.use_denoising=False;s.cycles.samples=6;s.camera=cams[0]
    txt=bpy.data.texts.new('Registro C · cómo revisar')
    txt.write('Comparación conjunta con la cara exterior. 11 controla la geometría de la fachada reposicionada. 10 conserva la anterior. Alternar una de ellas. En 07 se encuentra el metal A, visible por defecto. Para repetir el contraste con el plano B, alternar ambas parejas 07 y 08. No hay cambios en los apoyos de suelo ni en el interior. Las aristas de unión a los extremos carecen de medición.\n')
    txt.write(json.dumps(perfiles,indent=1,ensure_ascii=False))
    f=AQUI/'Poniente_conjunto.blend'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(f),compress=True,check_existing=False)
    out=dict(copia=sha(f),base=sha(AQUI/'Poniente_cierre.blend'),apoyos=sha(AQUI/'Fachada_poniente.json'),GLB=glb,pared=u,metal=pruebas,movidos=cambios)
    guardar(AQUI/'Conjunto_poniente.json',out)
    print('Posiciones visibles',[(k,v['con_alguna_muestra_visible'])for k,v in pruebas['vistas'].items()])
if __name__=='__main__':iniciar()
