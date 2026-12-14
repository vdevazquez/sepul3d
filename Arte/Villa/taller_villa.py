"""Detalles de arquitectura de la villa con geometría independiente a escala métrica.
Requiere Blender. Este archivo conserva los nombres de material del taller original.
"""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Geometria'))
from paño import *
import taller
from mathutils import Matrix

def con_huecos(M,F,cal,teja):
    # La pared se ha cerrado en el fondo de cada rebaje. No se calcan fotos.
    M.envelope(F['malla'],F['base'],cal,teja)
    del M.mesh['Piedra']
    p=F['cuerpo']
    M.mesh['Revoco']=([Vector(v)-M.center for v in p['puntos']],p['caras'],[cal]*len(p['puntos']))

def camara_ajustada(s,c,q,nombre):
    o=Vector(q['ojo']);f=Vector(q['frente']);r=Vector(q['derecha']);u=Vector(q['arriba'])
    cam=camera(s,c,o,o+f*10)
    cam.name='Lectura · '+nombre
    base=Matrix([r,u,-f]).transposed()
    assert abs(base.determinant()-1)<1e-6
    cam.rotation_euler=base.to_euler()
    data=cam.data
    data.sensor_fit='VERTICAL';data.sensor_height=36
    data.lens=q['focal_px']*36/q['lienzo_px'][1]
    cam['provisional']='Ajuste de las líneas de fuga y apoyos exteriores. Ver camaras.py.'
    return cam

def alero(f,nivel,vuelo=.48,pendiente=.421,canalon=True,paso=.212):
    M=f.M
    madera=col('73513c');teja=col('a07153')
    # Plano y borde del faldón, con vuelo independiente del contorno del muro.
    R=f.w;n=round(R/paso)
    for i,(a,b) in enumerate(zip(f.u,f.u[1:])):
        def canto(x):
            z=nivel(x)
            h=z-vuelo*pendiente
            return [(x,d,v)for d,v in [(-.006,z-.01),(vuelo,h-.01),(vuelo,h-.119),(-.006,z-.119)]]
        M.prism(canto(a),canto(b),teja,'Teja')
        M.plate([(a,nivel(a)-.17),(b,nivel(b)-.17),(b,nivel(b)-.23),(a,nivel(a)-.23)],-.01,.13,madera,'Madera')
    for j in range(n):
        x=R*(j+.5)/n;z=nivel(x)
        if j%2==0:
            M.plate([(.0+x-.052,z-.192),(.0+x+.052,z-.192),(x+.052,z-.107),(x-.052,z-.107)],.035,.162,madera,'Madera')
        M.cyl((x,vuelo-.169,z-pendiente*(vuelo-.169)-.043),(x,vuelo+.035,z-pendiente*(vuelo+.035)-.043),.069,
            scale(teja,M.r.uniform(.76,1.14)),'Teja',6,r2=.074)
    if canalon:
        M.pipe([(s,vuelo+.041,nivel(s)-vuelo*pendiente-.127)for s in f.u],.076,col('716e67'),res=9)
        for j in range(round(R/1.26)):
            s=R*(j+.5)/round(R/1.26)
            z=nivel(s)-vuelo*pendiente-.12
            M.box(s-.014,s+.014,vuelo-.125,vuelo+.048,z-.096,z-.071,madera,'Metal')

def esquina(f,x,z,Z,tono,lado=1,ancho=.405):
    k=0
    while z<Z-.089:
        h=min(.405+f.M.r.uniform(-.041,.033),Z-z)
        a=ancho*(.83+.28*(k%2))+f.M.r.uniform(-.037,.067)
        iz=x+min(lado*a,0);dr=x+max(lado*a,0)
        f.M.box(iz,dr,-.007,.027,z,z+h-.012,scale(tono,f.M.r.uniform(.77,1.18)))
        z+=h;k+=1

def recercar(f,x,X,z,Z,d,tono,ancho=.20,sillar=True,puerta=False):
    # Vuelta del recerco en el espesor de los dos pies y el dintel.
    B=f.M.box
    C=scale(tono,f.M.r.uniform(.947,1.077))
    B(x-ancho,X+ancho,-.015,.034,Z,Z+ancho,C)
    B(x,X,-d,.033,Z-.016,Z+.012,scale(C,.92))
    for k in [0,1]:
        a,b=(x-ancho,x)if not k else(X,X+ancho)
        B(a,b,-.015,.032,z,Z,scale(tono,f.M.r.uniform(.88,1.06)))
        xi=x-.006 if not k else X-.021
        B(xi,xi+.025,-d,.031,z,Z-.016,scale(C,.94))
    if not puerta:
        B(x-ancho,X+ancho,-.017,.041,z-ancho*.83,z,C)
        B(x,X,-d,.041,z-.017,z+.012,scale(C,.95))
    elif sillar:
        B(x-.023,X+.023,-d,.057,z-.092,z+.009,col('a29072'))

def bastidor(f,x,X,z,Z,d,madera,tipo,perfil=.057):
    B=f.M.box;F=f.M
    oscuro=scale(madera,.54)
    a=-d+.035;b=perfil
    B(x+.018,X-.018,-d+.003,-d+.024,z+.018,Z-.018,oscuro,'Madera')
    n=2 if X-x>.45 else 1
    if tipo=='cochera':
        n=20
        for j in range(n):
            l=(X-x-.085)/n
            p=x+.0425+j*l
            B(p+.004,p+l-.004,a-.014,a+.035,z+.044,Z-.039,scale(madera,F.r.uniform(.65,1.18)),'Madera')
        B(x+.039,X-.039,a+.019,a+.04,Z-.117,Z-.038,madera,'Madera')
        u=x+.57*(X-x)
        B(u-.018,u+.021,a+.034,a+.056,z+.015,Z-.04,oscuro,'Madera')
        B(u-.068,u+.021,a+.033,a+.091,z+1.032,z+1.103,col('685348'),'Metal')
        return
    if tipo=='oculto' or tipo=='postigo':
        B(x+.016,X-.016,a-.012,a+.005,z+.018,Z-.015,oscuro,'Madera')
        return
    for j in range(n):
        p=x+.02+(X-x-.04)*j/n
        q=p+(X-x-.04)/n
        for i,k in [(p,p+b),(q-b,q)]:
            B(i,k,a-.014,a+.032,z+.019,Z-.018,madera,'Madera')
        puerta=tipo=='puerta'
        h=z+.63 if puerta else z+.041
        for v in [h,Z-b-.024]:
            B(p+b,q-b,a-.014,a+.031,v,v+b,madera,'Madera')
        B(p+b,q-b,a-.012,a,h+b,Z-b-.024,col('3d4c51' if tipo in ('balcon','desvan')else'40372b'),'Cristal')
        if puerta:
            B(p+b,q-b,a-.012,a+.011,z+.061,h,madera,'Madera')
            for k in [p+b+.035,(p+q)*.5]:
                B(k,k+.36*(q-p),a+.009,a+.033,z+.104,h-.067,scale(madera,1.21),'Madera')
            u=(p+q)/2
            B(u-.022,u+.022,a-.011,a+.041,h+.01,Z-.014,madera,'Madera')
            for v in [h+.33,Z-.592]:
                B(p+b,q-b,a-.014,a+.044,v,v+.057,madera,'Madera')
            if j:
                F.cyl((p+.079,a+.029,z+.847),(p+.079,a+.051,z+1.156),.018,col('735934'),res=7)
        elif tipo=='reja':
            v=z+(Z-z)*.61
            B(p+b,q-b,a+.002,a+.033,v,v+.032,madera,'Madera')

# Alfabeto de taller, diseñado aquí a partir de segmentos para letras de cartelería.
# No incrusta la fotografía de consulta ni un logotipo comercial.
letras={
 'A':[14,17,17,31,17,17,17], 'B':[30,17,17,30,17,17,30],
 'C':[15,16,16,16,16,16,15], 'D':[30,17,17,17,17,17,30],
 'E':[31,16,16,30,16,16,31], 'F':[31,16,16,30,16,16,16],
 'G':[15,16,16,23,17,17,15], 'I':[14,4,4,4,4,4,14],
 'M':[17,27,21,21,17,17,17], 'N':[17,25,25,21,19,19,17],
 'O':[14,17,17,17,17,17,14], 'P':[30,17,17,30,16,16,16],
 'R':[30,17,17,30,20,18,17], 'S':[15,16,16,14,1,1,30],
 'T':[31,4,4,4,4,4,4], 'U':[17,17,17,17,17,17,14],
 'Z':[31,1,2,4,8,16,31],' ':[0]*7}
def escribir(f,txt,x,z,d,w,h,color):
    R=f.M.box
    l=w/(6*len(txt)-1)
    for j,ch in enumerate(txt):
        if ch==' ':continue
        filas=letras[ch]
        pix={(a,b) for a in range(5)for b in range(7) if filas[6-b]&(1<<(4-a))}
        while pix:
            a,b=min(pix);c=a+1;e=b+1
            while (c,b)in pix:c+=1
            while all((k,e)in pix for k in range(a,c)):e+=1
            R(x-w*.5+l*(j*6+a),x-w*.5+l*(j*6+c),d,d+.0045,z+h*b/7,z+h*e/7,color,'Piedra')
            pix-={(k,m) for k in range(a,c)for m in range(b,e)}

def componer(material,datos,carpeta):
    bs=material.node_tree.nodes.get('Principled BSDF')
    nodes=material.node_tree.nodes;conecta=material.node_tree.links.new
    def nuevo(k,n,x,y):
        a=nodes.new('ShaderNode'+k);a.label=n;a.location=(x,y);return a
    bs.location=(440,180)
    nodes.get('Material Output').location=(811,140)
    color=next(n for n in nodes if n.type=='VERTEX_COLOR')
    color.location=(-295,391)
    uv=nuevo('TexCoord','Coordenadas del sólido',-1270,48)
    factor=nuevo('VectorMath','Metros por muestra',-1019,41)
    factor.operation='MULTIPLY'
    factor.inputs[1].default_value=(1/datos['x'],1/datos['y'],1)
    conecta(uv.outputs['UV'],factor.inputs[0])
    def imagen(clave,y):
        n=nuevo('TexImage',clave,-715,y)
        n.image=bpy.data.images.load(str(carpeta/datos[clave]['archivo']),check_existing=True)
        n.image.colorspace_settings.name='Non-Color'
        conecta(factor.outputs[0],n.inputs[0])
        return n.outputs[0]
    c=imagen('color',236);h=imagen('relieve',-77)
    canal=nuevo('SeparateColor','R relieve · G rugosidad · B oclusión',-292,-86)
    conecta(h,canal.inputs[0])
    mezcla=nuevo('MixRGB','Tinte de referencia',-13,274)
    mezcla.blend_type='MULTIPLY';mezcla.inputs[0].default_value=1
    conecta(c,mezcla.inputs[1]);conecta(color.outputs['Color'],mezcla.inputs[2])
    ajuste=nuevo('VectorMath','Reponer media',205,278)
    ajuste.operation='SCALE';ajuste.inputs['Scale'].default_value=1/datos['media']
    conecta(mezcla.outputs[0],ajuste.inputs[0]);conecta(ajuste.outputs[0],bs.inputs['Base Color'])
    normal=nuevo('Bump','Espesor de muestra',-16,-165)
    normal.inputs['Distance'].default_value=datos['distancia']
    normal.inputs['Strength'].default_value=.79
    conecta(canal.outputs[0],normal.inputs['Height'])
    conecta(normal.outputs['Normal'],bs.inputs['Normal'])
    conecta(canal.outputs[1],bs.inputs['Roughness'])
    material['relieve_m']=datos['distancia']
    material['periodo_m']=[datos['x'],datos['y']]

def suelo_estudio(s,origen):
    if not origen.exists():raise FileNotFoundError('Regenerar '+str(origen)+' con alrededor.py')
    archivo=read(origen);nombre='03 · Contacto en terreno 2025'
    c=bpy.data.collections.new(nombre);s.collection.children.link(c)
    m=bpy.data.meshes.new('Cotas del recorrido')
    m.from_pydata(archivo['puntos'],[],archivo['caras']);m.update()
    material=bpy.data.materials.new('Firme neutro de ajuste')
    material.use_nodes=True;material.diffuse_color=col('aca396')
    bs=material.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=material.diffuse_color
    bs.inputs['Roughness'].default_value=.86
    o=bpy.data.objects.new(m.name,m);c.objects.link(o);o.data.materials.append(material)
    o['fuente']='Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es.'
    o['uso']='Contacto en Blender. La visita ya incorpora estas cotas y no recibe un segundo suelo.'

class Edificio(Model):
    def export(self):
        # El GLB conserva UV métricas y tinte base. La visita sintetiza los mismos
        # mapas al abrir. Blender los lee localmente con rutas relativas al guardarlo.
        resultado=super().export()
        carpeta=Path(__file__).resolve().parent/'Texturas'
        tabla=read(carpeta/'Materiales.json')['muestras']
        for k,o in zip(self.mesh,self.objs):
            if k in tabla:componer(o.data.materials[0],tabla[k],carpeta)
        for im in bpy.data.images:
            if im.source=='FILE' and im.filepath and im.filepath.startswith('/'):
                im.filepath=bpy.path.relpath(im.filepath,start=str(taller.root))
        return resultado
