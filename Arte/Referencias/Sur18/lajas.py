"""Material de trabajo para el suelo de galería en Blender. Sin fotografías, mapas externos ni desplazamiento."""
import bpy
from mathutils import Vector
def pavimento(mesh,e):
    if any(m.name.startswith('España 18 · Lajas')for m in mesh.materials):return
    m=bpy.data.materials.new('España 18 · Lajas · Escala tentativa')
    m.use_nodes=True
    n=m.node_tree.nodes
    conectar=m.node_tree.links.new
    def crear(nombre,x,y):
        o=n.new(nombre);o.location=(x,y)
        return o
    bs=n.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=.84
    geom=crear('ShaderNodeNewGeometry',-2100,110)
    origen=crear('ShaderNodeVectorMath',-1900,110);origen.operation='SUBTRACT'
    conectar(geom.outputs['Position'],origen.inputs[0]);origen.inputs[1].default_value=(*e['origen'],0)
    uv=crear('ShaderNodeCombineXYZ',-1450,110)
    for i,nom in enumerate(('eje','exterior')):
        vec=crear('ShaderNodeVectorMath',-1670,180-i*222);vec.operation='DOT_PRODUCT'
        conectar(origen.outputs[0],vec.inputs[0]);vec.inputs[1].default_value=(*e[nom],0)
        conectar(vec.outputs['Value'],uv.inputs[i])
    escala=crear('ShaderNodeVectorMath',-1240,260);escala.operation='MULTIPLY'
    conectar(uv.outputs[0],escala.inputs[0]);escala.inputs[1].default_value=(2.65,3.55,0.)
    dist=crear('ShaderNodeTexNoise',-1240,-110)
    dist.inputs['Scale'].default_value=7.6;dist.inputs['Detail'].default_value=3.
    conectar(uv.outputs[0],dist.inputs['Vector'])
    mul=crear('ShaderNodeVectorMath',-1020,-110);mul.operation='SCALE'
    conectar(dist.outputs['Color'],mul.inputs[0]);mul.inputs['Scale'].default_value=.245
    suma=crear('ShaderNodeVectorMath',-800,260);suma.operation='ADD'
    conectar(escala.outputs[0],suma.inputs[0]);conectar(mul.outputs[0],suma.inputs[1])
    def voronoi(mod,y):
        o=crear('ShaderNodeTexVoronoi',-600,y);o.voronoi_dimensions='2D';o.feature=mod
        conectar(suma.outputs[0],o.inputs['Vector'])
        o.inputs['Scale'].default_value=1.;o.inputs['Randomness'].default_value=.83
        return o
    juntas=voronoi('DISTANCE_TO_EDGE',220);tono=voronoi('F1',-90)
    def rampa(s,X,Y,minimo,maximo,c1,c2):
        o=crear('ShaderNodeValToRGB',X,Y)
        p,q=o.color_ramp.elements
        p.position=minimo;q.position=maximo;p.color=(*c1,1.);q.color=(*c2,1.)
        conectar(s,o.inputs[0]);return o.outputs[0]
    piedra=rampa(tono.outputs['Color'],-370,-90,.12,.87,(.215,.127,.097),(.425,.313,.272))
    relieve=rampa(juntas.outputs['Distance'],-370,230,.021,.057,(0.,0.,0.),(1.,1.,1.))
    mezcla=crear('ShaderNodeMixRGB',-65,210)
    conectar(relieve,mezcla.inputs[0]);mezcla.inputs[1].default_value=(.472,.437,.396,1.)
    conectar(piedra,mezcla.inputs[2])
    granito=crear('ShaderNodeTexNoise',-610,-430);granito.inputs['Scale'].default_value=95.
    granito.inputs['Detail'].default_value=2.
    conectar(uv.outputs[0],granito.inputs['Vector'])
    moteado=crear('ShaderNodeMixRGB',-65,-145);moteado.blend_type='OVERLAY'
    moteado.inputs[0].default_value=.88;conectar(mezcla.outputs[0],moteado.inputs[1])
    conectar(granito.outputs['Fac'],moteado.inputs[2]);conectar(moteado.outputs[0],bs.inputs['Base Color'])
    normal=crear('ShaderNodeBump',-70,-345)
    normal.inputs['Distance'].default_value=.008;normal.inputs['Strength'].default_value=.72
    conectar(relieve,normal.inputs['Height']);conectar(normal.outputs['Normal'],bs.inputs['Normal'])
    bs.location=(200,170);n.get('Material Output').location=(490,170)
    # Limitar la prueba con planos verticales en UV. Al otro lado continúa exactamente el soporte gris.
    comp=crear('ShaderNodeSeparateXYZ',-1260,1040)
    conectar(uv.outputs[0],comp.inputs[0])
    def operacion(tipo,a,b,x,y):
        nodo=crear('ShaderNodeMath',x,y)
        nodo.operation=tipo
        for ind,value in enumerate((a,b)):
            if isinstance(value,(int,float)):nodo.inputs[ind].default_value=value
            else:conectar(value,nodo.inputs[ind])
        return nodo.outputs[0]
    u,v=comp.outputs[0],comp.outputs[1]
    d0=operacion('SUBTRACT',u,4.528,-1050,1100)
    d1=operacion('SUBTRACT',8.946,u,-1050,920)
    d2=operacion('SUBTRACT',v,.018,-1050,725)
    delta=operacion('MULTIPLY',d0,(1.98-1.833)/(8.946-4.528),-835,540)
    maxv=operacion('SUBTRACT',1.98,delta,-650,540)
    d3=operacion('SUBTRACT',maxv,v,-450,540)
    largo=operacion('MINIMUM',d0,d1,-360,1100)
    ancho=operacion('MINIMUM',d2,d3,-230,800)
    limite=operacion('MINIMUM',largo,ancho,5,945)
    margen=crear('ShaderNodeMapRange',225,945)
    margen.inputs['From Min'].default_value=-.001
    margen.inputs['From Max'].default_value=.004
    conectar(limite,margen.inputs['Value'])
    gris=crear('ShaderNodeBsdfPrincipled',245,653)
    gris.inputs['Base Color'].default_value=mesh.materials[0].diffuse_color
    gris.inputs['Roughness'].default_value=.5
    fondo=crear('ShaderNodeMixShader',630,503)
    conectar(margen.outputs['Result'],fondo.inputs[0])
    conectar(gris.outputs[0],fondo.inputs[1]);conectar(bs.outputs[0],fondo.inputs[2])
    salida=n.get('Material Output')
    salida.location=(890,471)
    conectar(fondo.outputs[0],salida.inputs['Surface'])
    mesh.materials.append(m)
    A=Vector(e['origen']);T=Vector(e['eje']);N=Vector(e['exterior'])
    # Extensión tentativa a la boca occidental. El material solo pertenece al soporte de ensayo.
    for f in mesh.polygons:
        d=f.center.xy-A
        if 3.80<d.dot(T)<9.67 and -.72<d.dot(N)<2.71:
            f.material_index=len(mesh.materials)-1
