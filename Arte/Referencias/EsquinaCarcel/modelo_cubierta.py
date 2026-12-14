"""Conjunto alternativo de la fachada oriental y faldones. Combinar con Carcel31 y Castillo29 sin teja en la parte 0542.
La forma de la teja y la modulación de los canales no proceden de una toma de detalle."""
from pathlib import Path
import sys,hashlib,os
carpeta=Path(__file__).parent.resolve()
sys.dont_write_bytecode=True
sys.path.insert(0,str(carpeta))
import modelo_esquina as E
from modelo_esquina import col,Vector,bpy,json,taller
def cubre(M,datos):
    B=datos['cuerpo']
    V,F,C=M.mesh.setdefault('Teja',([],[],[]))
    n=len(B['puntos']);start=len(V)
    # Un cuerpo cerrado. Los triángulos del faldón de arriba respetan bordes y limas.
    # El fondo se entierra en la extrusión original.
    for i in [0,1]:
        k=col('79503d')if i==0 else col('986953')
        fondo=B.get('fondo',[87.37]*n)
        V.extend([Vector((x,y,z if i else fondo[j]))-M.center for j,(x,y,z) in enumerate(B['puntos'])])
        C.extend([k]*n)
    for f in B['tri']:
        F.append([start+v for v in reversed(f)])
        F.append([start+n+v for v in f])
    for a,b in B['limite']:F.append([start+a,start+b,start+n+b,start+n+a])
    M.r.seed(5422025)
    # Hileras cerradas de teja curva. Separación de trabajo aproximada de 20 cm.
    # El arco se hunde en la teja inferior y queda abierto visualmente hacia el canal.
    gamas=['aa785d','95644e','ac775b','a87459','ad7962','996a53','9f7560','a67a5e','b7886b']
    for h in datos['hileras']:
        p=list(map(Vector,h['puntos']))
        d=p[-1]-p[0];t=Vector((d.y,-d.x,0)).normalized()
        ancho=M.r.uniform(.066,.075)
        k=col(M.r.choice(gamas),M.r.uniform(.87,1.05))
        base=len(V)
        perfil=[(-1.,-.029),(-.78,.023),(0.,.062),(.78,.023),(1.,-.029)]
        for j,q in enumerate(p):
            ring=[q+t*(u*ancho)+Vector((0.,0.,h))-M.center for u,h in perfil]
            V.extend(ring);C.extend([k]*5)
            if j:
                for a in range(5):
                    b=base+(j-1)*5
                    e=b+a;f=b+(a+1)%5;F.append([e,f,f+5,e+5])
        F.append([base+q for q in reversed(range(5))])
        F.append([len(V)-5+q for q in range(5)])
    # Hay una limahoya entre el plano segundo y el tercero.
    # El resto de líneas de encuentro se señalan con un caballete de escala provisional.
    for p in datos['encuentros']:
        if p['planos']==[2,1]:
            M.pipe(p['puntos'],.04,col('82604d'),'Teja',6)
        else:
            M.pipe([[x,y,z+.01]for x,y,z in p['puntos']],.101,col('ab7358'),'Teja',9)
def grupo(detalle=False,clara=False):
    M=E.conjunto(True,detalle)
    M.name='Esquina_caliza'if detalle else 'Esquina_cubierta'
    M.reference+=' · Ajuste de 0542 con LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es.'
    perfil='Perfiles_542D.json'if detalle else 'Perfiles_542.json'
    cubre(M,json.loads((carpeta/perfil).read_text(encoding='utf-8')))
    if clara:
        assert detalle and 'Mampostería'in M.mesh
        M.mesh={('Mampostería clara' if k=='Mampostería'else k):v for k,v in M.mesh.items()}
        M.name='Esquina_clara'
    return M
def aplicar_caliza(M,clara=False,destino=None):
    from Castillo.mamposteria import aplicar
    o=next(o for o in M.objs if o.name.endswith(' · Mampostería'+(' clara'if clara else '')))
    referencia=carpeta.parents[1]/'Geometria/Planeamiento/Control' if clara and destino is None else None
    if clara:aplicar(o,clara=True,control=referencia)
    else:aplicar(o)
    destino=carpeta if destino is None else Path(destino)
    ruta=os.path.relpath(referencia or carpeta.parents[1]/'Luz/Caliza',destino).replace(os.sep,'/')
    o['coordenadas_mamposteria']='U longitudinal del lienzo respecto al centro local. V en metros con origen en Z local 80. V glTF = 1 − V de Blender.'
    for mat in o.data.materials:
        for node in mat.node_tree.nodes:
            if node.type=='TEX_IMAGE':
                assert node.image.packed_file
                node.image.filepath='//'+ruta+'/'+Path(node.image.filepath).name
if __name__=='__main__':
    s,c=E.preparar_escena()
    codigo=os.getenv('VARIANTE','C')
    assert codigo in ('C','D','F')
    detalle=codigo in ('D','F');clara=codigo=='F'
    M=grupo(detalle,clara)
    M.finish(c)
    sizes=M.export()
    meta=dict(sector='Encuentro del Trigo y España. Reloj solar y cubierta baja del conjunto de la Cárcel.',
        sustituye_visual=[],sobre_parte=[542,747,748],frentes=['F0542-00-030','F0747-00-000','F0748-00-008'],
        referencia=M.reference,malla=sizes,sha256=hashlib.sha256((carpeta/(M.name+'.glb')).read_bytes()).hexdigest(),
        uso='Prueba aislada con Geometria/Planeamiento/Carcel31C y Castillo29C. Se retiran Encuentro, Carcel y Castillo de la vista. No altera colisiones.',
        limites='Interpolación de la cubierta baja, 2025. No se resuelven huecos interiores ni las zonas ocultas bajo 0539. Hileras de representación, sin medición. Ver LEEME.md.')
    if detalle:
        meta['uso']='Ensayo con las variantes de Carcel31 y Castillo29 sin teja en 0542. Se retiran Encuentro, Carcel y Castillo de la vista. No altera colisiones.'
        meta['material']='Mampostería · Esquina_caliza. Enlace al material Caliza de la colección. Coordenadas UV en metros, periodo 3 m, altura de sombreado. Ver LEEME.md.'
        if clara:
            meta['material']='Mampostería clara · Esquina_clara. Enrasada, UV en metros y periodo de 3 m, relieve de iluminación. Ver LEEME.md.'
        aplicar_caliza(M,clara)
    (carpeta/(M.name+'.json')).write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(carpeta/(M.name+'.blend')),compress=True)
