"""Blender 4.3. Materiales comunes del estudio. Los RGB de fotografía están
en sRGB. Los dos mapas métricos y la modulación de los troncos son lineales.
"""
from pathlib import Path
import bpy,json
aqui=Path(__file__).resolve().parent
ign=aqui.parent/'Referencias/IGN'
class Material:
    def __init__(self,nombre,ui):
        m=self.mat=bpy.data.materials.new(nombre)
        m.use_nodes=True;m.diffuse_color=(*ui,1)
        self.n=m.node_tree.nodes;self.enlace=m.node_tree.links.new
        self.s=self.n.get('Principled BSDF')
        self.s.location=(1040,100)
        self.s.inputs['Roughness'].default_value=.9
        self.s.inputs['Specular IOR Level'].default_value=.23
        self.n.get('Material Output').location=(1370,100)
    def valor(self,i,q):
        if isinstance(q,bpy.types.NodeSocket):self.enlace(q,i)
        else:i.default_value=q
    def crear(self,t,titulo,x,y,*args):
        p=self.n.new('ShaderNode'+t)
        p.label=titulo;p.location=(x,y)
        for i,q in enumerate(args):
            if q is not None:self.valor(p.inputs[i],q)
        return p
    def foto(self,f,entrada,x,y,srgb=True,ext='REPEAT',interpolacion='Linear'):
        n=self.crear('TexImage',f.stem,x,y,entrada)
        n.image=bpy.data.images.load(str(f),check_existing=True)
        n.image.colorspace_settings.name='sRGB'if srgb else 'Non-Color'
        n.extension=ext;n.interpolation=interpolacion
        return n
    def calc(self,k,x,y,a,b=None):
        n=self.crear('Math',k,x,y,a,b)
        n.operation=k
        return n.outputs[0]
    def mezcla(self,k,e,f,p,c,x,y):
        n=self.crear('MixRGB',e,x,y,p,f,c);n.blend_type=k
        return n.outputs[0]
    def rango(self,a,b,t,n,x,y):
        node=self.crear('MapRange',n,x,y,t,a,b,0.,1.)
        node.interpolation_type='SMOOTHSTEP'
        return node.outputs[0]
    def escalar(self,a,n,x,y):
        q=self.crear('VectorMath','Nivel',x,y,a)
        q.operation='SCALE';q.inputs['Scale'].default_value=n
        return q.outputs[0]
    def atlas(self):
        pos=self.crear('NewGeometry','Lugar · E,N,Z',-2350,150).outputs['Position']
        sep=self.crear('SeparateXYZ','Este y norte',-2150,70,pos)
        dx,dy=sep.outputs[:2]
        norte=self.calc('GREATER_THAN',-1640,415,dy,0)
        este=self.calc('GREATER_THAN',-1640,253,dx,0)
        a=self.calc('ABSOLUTE',-1895,15,dx);b=self.calc('ABSOLUTE',-1895,-130,dy)
        borde=self.calc('MAXIMUM',-1671,41,a,b)
        def mapa(f,paso,x,y,reg):
            q=self.crear('VectorMath','Proyección de '+str(paso)+' m',-1330,reg,pos,(1/paso,1/paso,0),(.5-x/paso,.5-y/paso,0))
            q.operation='MULTIPLY_ADD'
            return self.foto(ign/f,q.outputs[0],-1110,reg,True,'EXTEND','Linear').outputs[0]
        tiles=[]
        for i in [1,-1]:
            p=[]
            for j in [-1,1]:
                sy=('N' if i>0 else 'S')+('O' if j<0 else 'E')
                p.append(mapa('Villa/'+sy+'3016.jpg',754,375*j,375*i,(2*i-j)*155+312))
            tiles.append(self.mezcla('MIX','IGN · corte este',p[0],este,p[1],-766,i*304+246))
        villa=self.mezcla('MIX','IGN · lado de 1500 m',tiles[1],norte,tiles[0],-498,254)
        casco=mapa('PNOA_2023_07_25cm.jpg',450,0,0,-475)
        campo=mapa('Villa/Campo2500.jpg',5000,0,0,-803)
        margen=self.rango(208,224.8,borde,'Unión del casco',-565,-431)
        villa=self.mezcla('MIX','Julio de 2023',casco,margen,villa,-260,81)
        margen=self.rango(745.25,747.5,borde,'Unión con el MDT05',-494,-634)
        return self.mezcla('MIX','Cauce y paramera',villa,margen,campo,-31,63)
    def relieve(self,h,f,d,rough=None):
        n=self.crear('Bump','Microrelieve óptico',791,-98)
        self.valor(n.inputs['Height'],h)
        self.valor(n.inputs['Strength'],f);self.valor(n.inputs['Distance'],d)
        self.valor(self.s.inputs['Normal'],n.outputs[0])
        if rough is not None:self.valor(self.s.inputs['Roughness'],rough)
def georreferencia():
    m=Material('PNOA · suelo y escarpes',(.392,.331,.24))
    plano=m.atlas()
    pos=m.crear('NewGeometry','Afloramiento · E,N,Z',-1856,1621)
    eje=m.crear('SeparateXYZ','Suavizado',-1585,1484,pos.outputs['Normal'])
    planoN=m.crear('SeparateXYZ','Triángulo',-1585,1210,pos.outputs['True Normal'])
    coord=m.crear('SeparateXYZ','Coordenada en metros',-1571,1884,pos.outputs['Position'])
    zrel=m.calc('ABSOLUTE',-1328,1521,eje.outputs[2])
    zreal=m.calc('ABSOLUTE',-1328,1254,planoN.outputs[2])
    z=m.calc('MINIMUM',-1096,1456,zrel,m.calc('ADD',-1150,1232,zreal,.135))
    r=m.rango(.422,.813,z,'Paso de roca a pasto',-878,1301)
    roca=m.calc('SUBTRACT',-566,1226,1.,r)
    u=m.rango(.226,.912,m.calc('ABSOLUTE',-1226,1656,eje.outputs[0]),'Orientación',-931,1634)
    variacion=m.crear('TexNoise','Veladuras de mayor escala',-994,1023)
    m.valor(variacion.inputs['Vector'],pos.outputs['Position'])
    variacion.inputs['Scale'].default_value=.117
    variacion.inputs['Detail'].default_value=4.5
    variacion.inputs['Distortion'].default_value=.28
    def muestra(i,X,Y,xx,yy,col='color'):
        uv=m.crear('CombineXYZ','Horizontal, cota',xx,yy,coord.outputs[i],coord.outputs[2],0.)
        q=m.crear('VectorMath','Escala de los estratos',xx+181,yy,uv.outputs[0],(1/X,-1/Y,0.))
        q.operation='MULTIPLY'
        return m.foto(aqui/'Texturas'/('Escarpe_'+col+'.png'),q.outputs[0],xx+379,yy,False).outputs[0]
    a=m.mezcla('MIX','Dos orientaciones',muestra(0,5.75,4.52,-491,2354),u,muestra(1,5.75,4.52,-491,2010),180,2197)
    b=m.mezcla('MIX','Trama oblicua',muestra(0,-11.8,9.9,-491,1635),u,muestra(1,9.35,7.75,-491,1314),180,1470)
    color=m.mezcla('MIX','Escarpes',a,variacion.outputs['Fac'],b,421,1770)
    tinte=m.escalar(color,.686,643,1621)
    final=m.mezcla('MIX','Afloramiento',plano,roca,tinte,916,625)
    altura=m.mezcla('MIX','Desgaste',muestra(0,5.75,4.52,-101,1082,'relieve'),u,muestra(1,5.75,4.52,-101,761,'relieve'),571,1083)
    h=m.crear('SeparateColor','Canales',770,928,altura)
    m.valor(m.s.inputs['Base Color'],final)
    m.relieve(h.outputs[0],m.calc('MULTIPLY',447,621,roca,.493),.184)
    m.mat['procedencia']='Ortofotos IGN / SCNE. Textura interpretativa de roca en superficies muy inclinadas. La geometría no se desplaza.'
    return m.mat
def cubierta(a_teja=False):
    if not a_teja:
        m=Material('Ortofoto · cubierta por identificar',(.47,.35,.28))
        m.valor(m.s.inputs['Base Color'],m.atlas())
        return m.mat
    m=Material('Cubierta · indicio de teja',(.535,.316,.231))
    p=json.loads((aqui/'Texturas/Materiales.json').read_bytes())['muestras']['Teja']
    uv=m.crear('TexCoord','Dirección de pendiente',-939,310).outputs['UV']
    def cargar(k,y):
        return m.foto(aqui/'Texturas'/p[k]['archivo'],uv,-673,y,False).outputs[0]
    c,h=cargar('color',265),cargar('relieve',-153)
    tinta=m.crear('VertexColor','Tinta de cubierta y confianza',-601,646)
    tinta.layer_name='Cubierta'
    mezcla=m.mezcla('MULTIPLY','Orientación por faldón',tinta.outputs[0],1.,c,-264,340)
    tono=m.escalar(mezcla,1./p['media'],45,325)
    m.valor(m.s.inputs['Base Color'],tono)
    q=m.crear('SeparateColor','Canales',57,-200,h)
    m.relieve(q.outputs[0],.67,p['distancia'],q.outputs[1])
    m.mat['procedencia']='Dirección y pendiente según los planos de LiDAR. Patrón métrico orientativo y tinte derivado de vuelos. Material pendiente de inspección.'
    return m.mat
def paredes():
    mm=Material('Volumen pendiente · mortero provisional',(.556,.476,.384))
    uv=mm.crear('TexCoord','Proyección por cara',-744,310).outputs['UV']
    p=json.loads((aqui/'Texturas/Materiales.json').read_bytes())['muestras']['Revoco']
    def cargar(k,y):
        return mm.foto(aqui/'Texturas'/p[k]['archivo'],uv,-380,y,False).outputs[0]
    c,h=cargar('color',270),cargar('relieve',-68)
    tono=mm.crear('VertexColor','Tinte provisional',-346,583)
    tono.layer_name='Tinte'
    b=mm.mezcla('MULTIPLY','Modulación',tono.outputs[0],1.,c,43,275)
    mm.valor(mm.s.inputs['Base Color'],mm.escalar(b,1/p['media'],310,292))
    q=mm.crear('SeparateColor','Canales',55,-131,h)
    mm.relieve(q.outputs[0],.77,p['distancia'],q.outputs[1])
    mm.mat['estado']='A falta de documentación del frente. Escala métrica del patrón sin huecos supuestos ni huecos fotografiados.'
    return mm.mat
def hoja(follaje):
    nombre='Follaje'if follaje else 'Corteza'
    m=Material('Copa · '+nombre,(.12,.154,.061)if follaje else (.214,.166,.101))
    uv=m.crear('TexCoord','Plantilla métrica',-690,120).outputs['UV']
    p=m.foto(aqui/'Vegetacion'/(nombre+'.png'),uv,-411,151,follaje)
    a=m.crear('VertexColor','Luz del estrato',-412,403);a.layer_name='Tinte'
    b=m.mezcla('MULTIPLY','Tono de grupo',a.outputs[0],1.,p.outputs[0],32,145)
    m.valor(m.s.inputs['Base Color'],b)
    if follaje:
        mask=m.calc('GREATER_THAN',124,-128,p.outputs['Alpha'],.39)
        m.valor(m.s.inputs['Alpha'],mask)
        m.valor(m.s.inputs['Emission Color'],b)
        m.s.inputs['Emission Strength'].default_value=.144
    else:m.relieve(p.outputs[0],.45,.006)
    return m.mat
